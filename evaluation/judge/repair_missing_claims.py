"""Retry only unresolved claims, preserving settled verdicts and the frozen rubric.

Example (from evaluation/): python judge/repair_missing_claims.py --only-codes P-TKBT --run
Uses batches of five, then isolates unresolved claims individually. Cached repair calls
are reused, including empty responses; unresolved evidence is never counted as zero errors.
"""
import argparse
import csv
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import judge
import yaml


def apply_verdicts(claims, indices, result):
    if result.get('error'):
        return
    seen, duplicates = {}, set()
    for v in (result.get('data') or {}).get('verdicts', []):
        try:
            i = int(v['id'])
        except (TypeError, KeyError, ValueError):
            continue
        if i in seen:
            duplicates.add(i)
        seen[i] = v
    for i, verdict in seen.items():
        if i not in duplicates and 1 <= i <= len(indices) and verdict.get('label') in judge.CLAIM_LABELS:
            claims[indices[i - 1]].update({k: verdict.get(k, '')
                                         for k in ['label', 'paper_evidence', 'reason']})


def repair(claims, ask):
    pending = [i for i, c in enumerate(claims) if c.get('label') not in judge.CLAIM_LABELS]
    for start in range(0, len(pending), 5):
        indices = pending[start:start + 5]
        apply_verdicts(claims, indices, ask(indices))
        if len(indices) > 1:
            for i in indices:
                if claims[i].get('label') not in judge.CLAIM_LABELS:
                    apply_verdicts(claims, [i], ask([i]))
    return claims


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data-dir', default='data/latex_v3_2026-11-14_run01')
    ap.add_argument('--config', default='config/claims_batch_10.yaml')
    ap.add_argument('--only-codes', required=True)
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--source-pages', default='', help='optional comma-separated PDF pages supplied as additional source images')
    args = ap.parse_args()
    data = judge.resolve(args.data_dir)
    cfg = yaml.safe_load(judge.resolve(args.config).read_text())
    sha = judge.prompt_sha256()
    model, tag = 'openai.gpt-4o', 'openai.gpt-4o__r1'
    manifest = {r['poster_code']: r for r in csv.DictReader((data / 'judge_manifest.csv').open())}
    settings = {**cfg['judge_settings'], **next(m for m in cfg['judges']['models'] if m['id'] == model),
                'max_transport_retries': cfg['gateway'].get('max_transport_retries', 2),
                'poster_size_in': (cfg['fixed']['paper2poster']['poster_width_inches'],
                                   cfg['fixed']['paper2poster']['poster_height_inches'])}
    client = None
    paths = dict(papers=judge.resolve('papers'), paper_text=judge.resolve('data/paper_text'),
                 raw=data / 'judge_raw', images=data / 'judge_images', prompt_sha=sha, reuse=True)
    for code in args.only_codes.split(','):
        folder = data / 'judge_raw' / code
        task = folder / f'{tag}__claims.json'
        saved = json.loads(task.read_text())
        if saved['judge_prompt_sha256'] != sha:
            sys.exit(f'{code}: saved claims use a different rubric')
        claims = (saved.get('parsed') or {}).get('claims') or []
        if not claims:
            sys.exit(f'{code}: no extracted claims to reuse; run the normal judge first')
        count = sum(c.get('label') not in judge.CLAIM_LABELS for c in claims)
        print(f'{code}: {count} unresolved / {len(claims)} claims', flush=True)
        if not count or not args.run:
            continue
        # Both other tasks must be reusable: never silently rejudge them here.
        for name in ['coverage', 'quality']:
            if judge.reusable(folder / f'{tag}__{name}.json', sha) is None:
                sys.exit(f'{code}: {name} is not reusable; run the normal judge')
        if client is None:
            from openai import OpenAI
            g = cfg['gateway']
            client = judge.JudgeClient(OpenAI(base_url=os.environ[g['base_url_env']],
                api_key=os.environ[g['api_key_env']], timeout=g.get('timeout_s', 600)), model, settings)
        row = manifest[code]
        paper = judge.paper_text_for(row['input_paper_id'], paths['papers'], paths['paper_text'])
        paper = paper[:settings.get('paper_char_limit', 400000)]
        images = []
        for number in filter(None, args.source_pages.split(',')):
            page = int(number)
            if page < 1:
                ap.error('--source-pages must contain positive page numbers')
            png = folder / 'missing_claim_repairs' / f'source_page_{page}.png'
            if not png.exists():
                png.parent.mkdir(exist_ok=True)
                subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-singlefile',
                                '-r', '110', '-png', str(paths['papers'] / f'{row["input_paper_id"]}.pdf'),
                                str(png.with_suffix(''))], check=True, capture_output=True)
            images.append(png)
        image_hashes = ''.join(hashlib.sha256(p.read_bytes()).hexdigest() for p in images)
        history, usage = [], []
        def ask(indices):
            listing = '\n'.join(f'{i}. {claims[n]["text"]}' for i, n in enumerate(indices, 1))
            prompt = judge.load_prompt('claims_verify', paper_text=paper, claims=listing)
            fingerprint = hashlib.sha256((sha + client.system + model + str(client.max_tokens)
                                           + prompt + image_hashes).encode()).hexdigest()
            cached = folder / 'missing_claim_repairs' / f'{fingerprint}.json'
            if cached.exists():
                result = json.loads(cached.read_text())
            else:
                print(f'  verifying {len(indices)} unresolved claim(s)', flush=True)
                result = asdict(client.ask(prompt, images=images or None))
                cached.parent.mkdir(exist_ok=True)
                cached.write_text(json.dumps({**result, 'prompt': prompt, 'global_claim_ids':
                    [claims[n]['id'] for n in indices], 'source_page_images':
                    [str(p.relative_to(data)) for p in images]}, indent=2, ensure_ascii=False))
                usage.append(result)
            history.append(str(cached.relative_to(data)))
            return result
        claims = repair(claims, ask)
        remaining = sum(c.get('label') not in judge.CLAIM_LABELS for c in claims)
        fingerprint = hashlib.sha256(task.read_bytes()).hexdigest()[:12]
        backup = folder / f'{tag}__claims.before_missing_repair_{fingerprint}.json'
        if not backup.exists():
            shutil.copyfile(task, backup)
        new = {**saved, 'parsed': {'claims': claims}, 'error': f'{remaining} claims without verdict' if remaining else None,
               'repair_calls': history, 'previous_claims_file': backup.name}
        # Usage below is incremental. Earlier costs remain in judge_scores.csv and the backup.
        for name in ['tokens_in', 'tokens_out', 'tokens_cached']:
            new[name] = sum(r.get(name, 0) for r in usage)
        task.write_text(json.dumps(new, indent=2, ensure_ascii=False))
        if remaining:
            print(f'  {remaining} still unresolved; retained as incomplete for review', flush=True)
            with (data / 'judge_scores.csv').open(newline='') as f:
                previous = [r for r in csv.DictReader(f) if r['poster_code'] == code
                            and r['judge_model'] == model and r['judge_repeat'] == '1'
                            and r['judge_prompt_sha256'] == sha]
            rec = {**previous[-1], 'parse_ok': 0, 'failed_tasks': 'claims',
                   'n_claims_total': '', 'n_claims_unsupported': '', 'n_claims_contradicted': '',
                   'halluc_per1k': '', 'judged_at': judge.datetime.now(judge.timezone.utc).isoformat(),
                   'flagged_claims': json.dumps([c for c in claims if c.get('label') in
                                                {'unsupported', 'contradicted'}])}
        else:
            rec = judge.judge_poster(client, row, 1, settings, paths)
        for name in ['tokens_in', 'tokens_out', 'tokens_cached']:
            rec[name] = new[name]
        rec['latency_s'] = round(sum(r['latency'] for r in usage), 2)
        with (data / 'judge_scores.csv').open(newline='') as f:
            fields = next(csv.reader(f))
        with (data / 'judge_scores.csv').open('a', newline='') as f:
            csv.DictWriter(f, fieldnames=fields, extrasaction='ignore').writerow(rec)
        if not remaining:
            print(f'  complete; {len(claims)} audited claims', flush=True)


if __name__ == '__main__':
    main()

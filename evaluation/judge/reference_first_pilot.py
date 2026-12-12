"""Compare reference-first verification with saved human/full-paper calibration.

No API calls unless --run is supplied. Only claims are rejudged; extraction,
coverage and quality are reused. Original calibration files are never modified.
Run from evaluation/: python judge/reference_first_pilot.py --limit 2
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
import hashlib
import json
from pathlib import Path

import judge as original
import yaml

BASE = "data/latex_v3_2026-11-14_run01"
MODEL = "openai.gpt-4o"
REFERENCE_PROMPT = """Check these atomic poster claims against ONLY this reference sheet.
The sheet is incomplete. Absence from it is NOT evidence that a claim is false.
For each id return supported ONLY if the sheet explicitly supports every part,
including subject, metric, units, numbers, uncertainty, comparator and setting.
Uncertain items and their drafts are not settled evidence. Otherwise return
needs_paper, including every possible contradiction or unsupported assertion.
For supported give an exact reference quotation in paper_evidence and a short
reason. For needs_paper leave paper_evidence empty. Preserve ids and do not
combine claims. No outside knowledge. Return one verdict per id as JSON:
{"verdicts": [{"id": 1, "label": "supported|needs_paper",
"paper_evidence": "exact quotation or empty", "reason": "brief explanation"}]}

REFERENCE SHEET:
{{reference}}

CLAIMS:
{{claims}}
"""


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def cost(result, prices):
    tin, tout = result["tokens_in"], result["tokens_out"]
    cached = result.get("tokens_cached", 0)
    return ((tin - cached) * prices["input_per_mtok"]
            + cached * prices.get("cache_read_per_mtok", prices["input_per_mtok"])
            + tout * prices["output_per_mtok"]) / 1e6


def listed(claims):
    return "\n".join(f'{i}. {c["text"]}' for i, c in enumerate(claims, 1))


def verdict_map(result):
    """Duplicate or invalid ids cannot provide a settled verification."""
    out, duplicates = {}, set()
    for v in (result.get("data") or {}).get("verdicts", []):
        if not isinstance(v, dict):
            continue
        try:
            i = int(v["id"])
        except (KeyError, TypeError, ValueError):
            continue
        if i in out:
            duplicates.add(i)
        out[i] = v
    return {i: v for i, v in out.items() if i not in duplicates}


def reference_supported(result, claims, reference):
    """Accept only supported verdicts with a literal reference quotation."""
    if result.get("error"):
        return {}
    accepted = {}
    for i, v in verdict_map(result).items():
        quote = original.norm(str(v.get("paper_evidence", "")))
        if (1 <= i <= len(claims) and v.get("label") == "supported"
                and quote and quote in original.norm(reference)):
            accepted[i - 1] = {**v, "evidence_source": "reference"}
    return accepted


def verify(claims, reference, paper, ask, batch_size=40):
    """ask saves each call for resume; indexes are remapped within every batch."""
    settled, calls = {}, []
    for start in range(0, len(claims), batch_size):
        batch = claims[start:start + batch_size]
        prompt = REFERENCE_PROMPT.replace("{{reference}}", reference).replace("{{claims}}", listed(batch))
        result = ask(f"reference_{start // batch_size}", prompt)
        calls.append(result)
        for i, v in reference_supported(result, batch, reference).items():
            settled[start + i] = v
    reference_count = len(settled)
    pending = [i for i in range(len(claims)) if i not in settled]
    for start in range(0, len(pending), batch_size):
        indices = pending[start:start + batch_size]
        prompt = original.load_prompt("claims_verify", paper_text=paper,
                                      claims=listed([claims[i] for i in indices]))
        result = ask(f"paper_{start // batch_size}", prompt)
        calls.append(result)
        if result.get("error"):
            continue
        for i, v in verdict_map(result).items():
            if 1 <= i <= len(indices) and v.get("label") in original.CLAIM_LABELS:
                # A direct source quote is required for paper-supported/conflicting claims.
                quote = str(v.get("paper_evidence", ""))
                if v["label"] != "unsupported" and not original.quote_found(quote, paper):
                    continue
                settled[indices[i - 1]] = {**v, "evidence_source": "paper"}
    final = [{**c, **settled.get(i, {"label": "unverified", "evidence_source": "none",
                                   "paper_evidence": "", "reason": "Verification incomplete"}),
              "id": i + 1} for i, c in enumerate(claims)]
    return final, reference_count, calls


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config/experiment_2026-11-14_run01.yaml")
    ap.add_argument("--baseline-dir", default=f"{BASE}/calibration_v3_rev2")
    ap.add_argument("--human", default=f"{BASE}/human_scores.csv")
    ap.add_argument("--out-dir", default=f"{BASE}/reference_first_pilot")
    ap.add_argument("--limit", type=int, default=2, help="first N human-scored posters, sorted by code")
    ap.add_argument("--run", action="store_true", help="make paid API calls; otherwise preview only")
    args = ap.parse_args()
    if args.limit < 1:
        ap.error("--limit must be positive")
    cfg = yaml.safe_load(original.resolve(args.config).read_text())
    baseline, out = original.resolve(args.baseline_dir), original.resolve(args.out_dir)
    if out in {baseline, original.resolve(BASE)}:
        ap.error("use a separate output directory")
    human_rows = read_csv(original.resolve(args.human))
    humans = {}
    for r in human_rows:
        if r.get("n_claims_total") and r.get("n_claims_unsupported"):
            humans.setdefault(r["poster_code"], []).append(r)
    previous = {}
    for r in read_csv(baseline / "judge_scores.csv"):
        if r["judge_model"] == MODEL and r["judge_repeat"] == "1" and r["parse_ok"] == "1":
            previous[r["poster_code"]] = r
    codes = sorted(set(humans) & set(previous))[:args.limit]
    if not codes:
        ap.error("no completed GPT-4o repeat-1 evaluations matched completed human scores")
    settings = {**cfg["judge_settings"], **next(m for m in cfg["judges"]["models"] if m["id"] == MODEL),
                "max_transport_retries": cfg["gateway"].get("max_transport_retries", 2)}
    price_config = yaml.safe_load(original.resolve(cfg["fixed"]["prices_file"]).read_text())
    prices = price_config["models"][MODEL]
    jobs = []
    for code in codes:
        old = previous[code]
        raw = json.loads((baseline / "judge_raw" / code / f"{MODEL}__r1__claims.json").read_text())
        claims = raw["parsed"]["claims"]
        if raw.get("error") or not claims:
            ap.error(f"{code}: baseline claims are incomplete")
        ref_path = original.resolve(f'papers/{old["input_paper_id"]}.reference.json')
        ref = json.loads(ref_path.read_text())
        original.check_reference(ref, ref_path)
        # Supply only settled facts; uncertain drafts cannot settle claims.
        reference = json.dumps({"summary": ref.get("summary", ""), "items": {
            k: {"status": v["status"], "value": v.get("value", "")}
            for k, v in ref["items"].items() if v["status"] == "accepted"}}, ensure_ascii=False)
        if old.get("reference_sha256") != hashlib.sha256(ref_path.read_bytes()).hexdigest():
            ap.error(f"{code}: reference changed since calibration; use the original reference for comparison")
        # Reuse the existing paper text; do not create/overwrite baseline inputs.
        text_path = original.resolve(f'data/paper_text/{old["input_paper_id"]}.txt')
        paper = text_path.read_text()[:settings.get("paper_char_limit", 400000)]
        jobs.append((code, old, claims, reference, paper, raw))
    print(f"Pilot: {len(jobs)} posters, GPT-4o only, one pass; existing claims reused.")
    print("Codes: " + ", ".join(codes))
    print(f"Output: {out}")
    print("Coverage/quality and original calibration are unchanged. Fallback uses the full paper.")
    if not args.run:
        print("Preview only. Add --run to make paid calls; cost depends on how many claims need the paper.")
        return
    from openai import OpenAI
    import os
    gateway = cfg["gateway"]
    client = original.JudgeClient(OpenAI(base_url=os.environ[gateway["base_url_env"]],
                                        api_key=os.environ[gateway["api_key_env"]],
                                        timeout=gateway.get("timeout_s", 600)), MODEL, settings)
    records = []
    for code, old, claims, reference, paper, old_raw in jobs:
        folder = out / "judge_raw" / code
        folder.mkdir(parents=True, exist_ok=True)
        identity = hashlib.sha256(json.dumps({"claims": claims, "reference": reference,
            "paper": paper, "settings": settings, "original_prompts": original.prompt_sha256(),
            "script": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, sort_keys=True).encode()).hexdigest()
        def ask(name, prompt):
            path = folder / f"{name}.json"
            if path.exists():
                saved = json.loads(path.read_text())
                if saved.get("identity") != identity:
                    raise SystemExit(f"{path}: pilot inputs changed; choose a new --out-dir")
                return saved  # Failed calls are retained too; no silent paid retries.
            print(f"[{code}] {name}", flush=True)
            result = {**asdict(client.ask(prompt)), "identity": identity, "prompt": prompt}
            path.write_text(json.dumps(result, indent=2, ensure_ascii=False))
            return result
        final, nref, calls = verify(claims, reference, paper, ask, settings.get("claims_batch_size", 40))
        complete = all(c["label"] in original.CLAIM_LABELS for c in final)
        flagged = sum(c["label"] in {"unsupported", "contradicted"} for c in final)
        human_pct = sum(100 * float(r["n_claims_unsupported"]) / float(r["n_claims_total"])
                        for r in humans[code]) / len(humans[code])
        old_pct = 100 * float(old["n_claims_unsupported"]) / float(old["n_claims_total"])
        new_pct = 100 * flagged / len(final) if complete else None
        limit = cfg["spec_limits"]["hallucination_rate"]["usl"]
        human_pass = human_pct < limit
        row = {"poster_code": code, "paper": old["input_paper_id"], "complete": complete,
               "claims": len(final), "reference_supported": nref, "paper_fallback": len(final) - nref,
               "human_hallucination_pct": human_pct, "baseline_hallucination_pct": old_pct,
               "pilot_hallucination_pct": new_pct, "human_pass": human_pass,
               "baseline_pass": old_pct < limit, "pilot_pass": new_pct < limit if complete else None,
               "human_agreement": (new_pct < limit) == human_pass if complete else None,
               "baseline_claim_cost_usd": cost(old_raw, prices),
               "pilot_verification_cost_usd": sum(cost(c, prices) for c in calls),
               "changed_claim_labels": sum(c["label"] != old_c["label"] for c, old_c in zip(final, claims))}
        (folder / "result.json").write_text(json.dumps({"identity": identity, "summary": row,
                                                       "claims": final}, indent=2, ensure_ascii=False))
        records.append(row)
        # Incremental output survives a later budget stop. Re-running reuses saved calls.
        with (out / "comparison.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(row))
            writer.writeheader()
            writer.writerows(records)
        print(f"{code}: sheet {nref}/{len(final)}, complete={complete}, "
              f"verification cost=${row['pilot_verification_cost_usd']:.3f}, "
              f"human agreement={row['human_agreement']}", flush=True)
    print(f"Comparison saved to {out / 'comparison.csv'}")
    print("Baseline cost includes extraction; pilot cost excludes reused extraction. "
          "This is a calibration experiment, not independent validation or approval to judge all posters.")


if __name__ == "__main__":
    main()

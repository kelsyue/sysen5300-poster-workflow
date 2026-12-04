"""Summarize terminal E_PIPELINE errors from local generation logs, without model calls."""
import csv
from collections import Counter
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
RUN_SET = 'latex_v3_2026-11-14_run01'


def classify(error):
    if 'Figure selected more than once' in error:
        return 'Duplicate figure selection'
    if 'Unknown figure selection' in error:
        return 'Nonexistent figure/table selection'
    if 'Painter output must be a JSON object' in error:
        return 'Invalid Painter JSON structure'
    if 'Painter gave' in error and 'bullets' in error:
        return 'Painter bullet limit exceeded'
    raise ValueError(f'Unclassified pipeline error: {error}')


def main():
    data = HARNESS / 'data' / RUN_SET
    latest = {}
    for name in ['runs.csv', 'recovery_attempts.csv']:
        with (data / name).open(newline='') as f:
            for row in csv.DictReader(f):
                latest[(row['input_paper_id'], row['llm_model'])] = row
    records = []
    for row in sorted(latest.values(), key=lambda r: int(r['run_id'])):
        if row['workflow_success'] == '1' or row['failure_reason'] != 'E_PIPELINE':
            continue
        path = HARNESS / 'outputs' / RUN_SET / row['run_id'] / 'run.log'
        errors = [line for line in path.read_text(errors='replace').splitlines()
                  if 'Error:' in line or 'Exception:' in line]
        if not errors:
            raise ValueError(f'No terminal error in {path}')
        error = errors[-1]
        records.append(dict(run_id=row['run_id'], input_paper_id=row['input_paper_id'],
                            llm_model=row['llm_model'], cause=classify(error), error=error,
                            local_log=str(path.relative_to(HARNESS))))
    out = HARNESS / 'results' / RUN_SET / 'final'
    out.mkdir(parents=True, exist_ok=True)
    counts = Counter(r['cause'] for r in records)
    for name, rows, fields in [
        ('pipeline_failures.csv', records, ['run_id', 'input_paper_id', 'llm_model', 'cause', 'error', 'local_log']),
        ('pipeline_failure_causes.csv', [dict(cause=c, failures=n) for c, n in counts.most_common()],
         ['cause', 'failures']),
    ]:
        with (out / name).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    print(f'{len(records)} local pipeline logs diagnosed: {dict(counts)}')
    print('These are terminal validation errors; they do not establish why a model chose invalid output.')


if __name__ == '__main__':
    main()

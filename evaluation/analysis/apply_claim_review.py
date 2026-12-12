"""Apply human verdicts on claims the GPT-4o judge left without a verdict (no model calls).

Reads results/latex_v3_2026-11-14_run01/final/claims_needing_human_review.csv. Every row must have
human_verdict (supported, unsupported or contradicted), reviewer and reviewed_at filled in.
For each poster it takes the judge's own labels from judge_raw/<poster>/openai.gpt-4o__r1__claims.json,
fills the missing ones with the human verdicts, and appends one completed GPT-4o row to
data/latex_v3_2026-11-14_run01/judge_scores.csv. build_dataset.py keeps the last row per poster, so
the appended row replaces the incomplete one; the earlier rows stay as the audit trail.
The appended row has zero latency and tokens, which marks it as a human adjudication, not a judge call.

Usage (from harness/):
    .venv/bin/python analysis/apply_claim_review.py            # check and apply
    .venv/bin/python analysis/apply_claim_review.py --dry-run  # check and show, write nothing
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

HARNESS = Path(__file__).resolve().parent.parent
DATA = HARNESS / "data/latex_v3_2026-11-14_run01"
REVIEW = HARNESS / "results/latex_v3_2026-11-14_run01/final/claims_needing_human_review.csv"
JUDGE = "openai.gpt-4o"
VERDICTS = {"supported", "unsupported", "contradicted"}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    review = pd.read_csv(REVIEW, dtype=str).fillna("")
    review["human_verdict"] = review.human_verdict.str.strip().str.lower()
    bad = review[~review.human_verdict.isin(VERDICTS) | (review.reviewer.str.strip() == "")
                 | (review.reviewed_at.str.strip() == "")]
    if not bad.empty:
        sys.exit(f"Not ready: claims {', '.join(bad.poster_code + '#' + bad.claim_id)} need human_verdict "
                 f"({' / '.join(sorted(VERDICTS))}), reviewer and reviewed_at.")

    scores = pd.read_csv(DATA / "judge_scores.csv", dtype=str, keep_default_na=False)
    new_rows = []
    for code, rows in review.groupby("poster_code"):
        current = scores[(scores.poster_code == code) & (scores.judge_model == JUDGE)]
        if current.empty:
            sys.exit(f"{code}: no {JUDGE} row in judge_scores.csv")
        last = current.iloc[-1].copy()
        if last.n_claims_total != "":
            sys.exit(f"{code}: the last {JUDGE} row already has a claim count; nothing to apply")

        raw = json.loads((DATA / f"judge_raw/{code}/{JUDGE}__r1__claims.json").read_text())
        claims = raw["parsed"]["claims"]
        human = dict(zip(rows.claim_id.astype(int), rows.human_verdict))
        missing = [c["id"] for c in claims if c.get("label") is None]
        if sorted(missing) != sorted(human):
            sys.exit(f"{code}: claims without a judge verdict are {missing}, the review file has {sorted(human)}")

        flagged = []
        for c in claims:
            label = c.get("label") or human[c["id"]]
            if label != "supported":
                reason = c.get("reason") or f"human adjudication ({rows.reviewer.iloc[0]})"
                flagged.append({"text": c["text"], "label": label, "reason": reason})
        n_total = len(claims)
        n_contra = sum(f["label"] == "contradicted" for f in flagged)
        n_unsup = len(flagged)                     # unsupported includes contradicted
        words = float(last.poster_word_count)

        last["n_claims_total"] = str(n_total)
        last["n_claims_unsupported"] = str(n_unsup)
        last["n_claims_contradicted"] = str(n_contra)
        last["halluc_per1k"] = f"{1000 * n_unsup / words:.2f}"
        last["flagged_claims"] = json.dumps(flagged, ensure_ascii=False)
        last["parse_ok"] = "1"
        last["failed_tasks"] = ""
        for col in ("latency_s", "tokens_in", "tokens_out", "tokens_cached"):
            last[col] = "0"
        last["judged_at"] = rows.reviewed_at.max()
        new_rows.append(last)
        print(f"{code}: {n_total} claims, {n_unsup} unsupported ({n_contra} contradicted) "
              f"-> hallucination {100 * n_unsup / n_total:.2f}%")

    if args.dry_run:
        print("Dry run: judge_scores.csv not changed.")
        return
    out = pd.concat([scores, pd.DataFrame(new_rows)], ignore_index=True)
    out.to_csv(DATA / "judge_scores.csv", index=False)
    print(f"Appended {len(new_rows)} row(s) to {DATA / 'judge_scores.csv'}")


if __name__ == "__main__":
    main()

"""Judge validation (no model calls): each judge x prompt version against the team's hand scores
on the calibration posters, and the two judges against each other on the main posters.

Human scores here are the per-poster totals from the manual scoring sheet
(data/latex/gpt4o_calibration_2/human_summary_manual_scoring.csv). Per-item agreement and the rest
of the pilot statistics need data/latex/gpt4o_calibration_2/human_scores.csv and judge/pilot_agreement.py.

Writes to results/latex/analysis/:
  judge_validation.csv   judge (prompt) vs human: bias, MAE, exact / within-1, weighted kappa,
                         Spearman, coverage ICC(2,1), hallucination flags
  judge_vs_judge.csv     Gemini vs GPT-4o on the main posters (same measures, plus Wilcoxon)

Usage (from harness/, after build_dataset.py):
    python analysis/judge_validation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

HARNESS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HARNESS / "judge"))
from pilot_agreement import halluc_pct, icc_2_1, kappa  # noqa: E402

RES = HARNESS / "results/latex/analysis"
HUMAN = HARNESS / "data/latex/gpt4o_calibration_2/human_summary_manual_scoring.csv"
# (judge, prompt label, scores file): every judge x prompt version scored on the calibration posters
CALIBRATION = [
    ("openai.gpt-4o", "original", "data/latex/judge_scores.csv"),
    ("openai.gpt-4o", "revision 1", "data/latex/gpt4o_calibration_revision_1/judge_scores.csv"),
    ("openai.gpt-4o", "revision 2", "data/latex/gpt4o_calibration_2/judge_scores.csv"),
    ("gemini-3.5-flash", "original", "data/latex/judge_scores.csv"),
    ("gemini-3.5-flash", "revision 2", "data/latex/gpt4o_calibration_2/judge_scores.csv"),
]
JUDGES = ("gemini-3.5-flash", "openai.gpt-4o")
MEASURES = ("quality_score", "coverage_pct", "halluc_pct")


def judge_rows(path: str, judge: str) -> pd.DataFrame:
    j = pd.read_csv(HARNESS / path)
    j = j[j.judge_model == judge].drop_duplicates("poster_code", keep="last").set_index("poster_code")
    j["halluc_pct"] = halluc_pct(j)
    failed = j.failed_tasks.fillna("").astype(str)
    j.loc[failed.str.contains("claims"), "halluc_pct"] = np.nan
    j.loc[failed.str.contains("coverage"), "coverage_pct"] = np.nan
    j.loc[failed.str.contains("quality"), "quality_score"] = np.nan
    return j


def compare(a: pd.Series, b: pd.Series) -> dict:
    """Agreement of b (judge) with a (reference), on the posters both scored."""
    d = pd.DataFrame({"a": a, "b": b}).dropna()
    out = {"n": len(d), "mean_ref": d.a.mean(), "mean_judge": d.b.mean(), "bias": (d.b - d.a).mean(),
           "mae": (d.b - d.a).abs().mean()}
    rho = spearmanr(d.a, d.b) if len(d) >= 3 and d.a.nunique() > 1 and d.b.nunique() > 1 else None
    out["spearman"], out["spearman_p"] = (rho.statistic, rho.pvalue) if rho else (np.nan, np.nan)
    out["wilcoxon_p"] = wilcoxon(d.a, d.b).pvalue if (d.a != d.b).sum() >= 1 else np.nan
    return out | {"_d": d}


def measure_rows(ref: pd.DataFrame, jud: pd.DataFrame, **labels) -> list[dict]:
    rows = []
    for m in MEASURES:
        r = compare(ref[m], jud[m])
        d = r.pop("_d")
        if m == "quality_score":
            r |= {"exact": int((d.a == d.b).sum()), "within_1": int(((d.a - d.b).abs() <= 1).sum()),
                  "weighted_kappa": kappa(d.a.astype(int), d.b.astype(int), weights="quadratic",
                                          categories=[1, 2, 3, 4, 5])}
        if m == "coverage_pct":
            r |= {"icc_2_1": icc_2_1(d.a.values, d.b.values)}
        if m == "halluc_pct":
            r |= {"flagged_ref": int((d.a > 0).sum()), "flagged_judge": int((d.b > 0).sum()),
                  "flagged_both": int(((d.a > 0) & (d.b > 0)).sum()), "icc_2_1": icc_2_1(d.a.values, d.b.values)}
        rows.append({**labels, "measure": m, **r})
    return rows


def main() -> None:
    human = pd.read_csv(HUMAN).set_index("poster_code")
    rows = []
    for judge, prompt, path in CALIBRATION:
        j = judge_rows(path, judge)
        if j.empty:
            continue
        sha = j.judge_prompt_sha256.unique()
        if len(sha) != 1:
            sys.exit(f"{path}: {judge} has {len(sha)} prompt versions")
        rows += measure_rows(human, j, judge=judge, prompt=prompt, prompt_sha256=sha[0][:12])
    val = pd.DataFrame(rows)
    val.to_csv(RES / "judge_validation.csv", index=False)

    df = pd.read_csv(RES / "dataset.csv")
    df = df[(df.split == "main") & (df.workflow_success == 1)]
    a, b = (df[[f"{m}__{j}" for m in MEASURES]].set_axis(MEASURES, axis=1) for j in JUDGES)
    vs = pd.DataFrame(measure_rows(a, b, reference=JUDGES[0], judge=JUDGES[1]))
    vs.to_csv(RES / "judge_vs_judge.csv", index=False)

    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    for name, t in (("judge vs human (calibration posters)", val), ("GPT-4o vs Gemini (main posters)", vs)):
        print(f"\n{name}")
        print(t.drop(columns=[c for c in ("prompt_sha256",) if c in t]).round(3).to_string(index=False))
    print(f"\nwrote {(RES / 'judge_validation.csv').relative_to(HARNESS)}, {(RES / 'judge_vs_judge.csv').relative_to(HARNESS)}")


if __name__ == "__main__":
    main()

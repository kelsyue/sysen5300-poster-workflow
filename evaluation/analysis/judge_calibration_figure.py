"""Figure: latex-v3 judge calibration, quality scores before and after the prompt revision (no model calls).

Judge vs human quality on the same posters, one row per judge (GPT-4o, the primary judge, first):
  column 1  calibration set P01-P03, original prompt (4ec65050..., judge repeat 1)
  column 2  calibration set P01-P03, revision 2, frozen (d68c41ba...)
  column 3  holdout set P04-P05, frozen prompt, scored by the human before any judge output existed
Each panel shows the quadratic-weighted kappa, the share within +-1 and the bias (judge minus human),
computed with judge/pilot_agreement.py's kappa, so the values match reports/latex_v3_*/judge_pilot.md.
Dot area is the number of posters at that (human, judge) pair; the shaded band is +-1.

Usage (from evaluation/):
    python analysis/judge_calibration_figure.py
Writes results/latex_v3_2026-11-14_run01/report_figures/fig_judge_calibration_v3.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HARNESS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HARNESS / "judge"))
from pilot_agreement import kappa  # noqa: E402

RUN = HARNESS / "data/latex_v3_2026-11-14_run01"
HOLD = HARNESS / "data/latex_v3_holdout_P04_P05"
OUT = HARNESS / "results/latex_v3_2026-11-14_run01/report_figures"
PANELS = [  # (column title, judge scores, human scores, prompt hash prefix)
    ("Calibration P01–P03\noriginal prompt", RUN / "judge_scores.csv", RUN / "human_scores.csv", "4ec65050"),
    ("Calibration P01–P03\nrevision 2 (frozen)", RUN / "calibration_v3_rev2/judge_scores.csv", RUN / "human_scores.csv", "d68c41ba"),
    ("Holdout P04–P05 (unseen)\nfrozen prompt", HOLD / "judge_scores.csv", HOLD / "human_scores.csv", "d68c41ba"),
]
JUDGES = {"openai.gpt-4o": "GPT-4o (primary)", "gemini-3.5-flash": "Gemini 3.5 Flash"}
KAPPA_MIN, WITHIN1_MIN = 0.60, 0.90          # config judge_validation
INK, MUTED, DOT, BAND = "#1F2937", "#6B7280", "#0F766E", "#E5E7EB"

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9CA3AF", "xtick.color": MUTED, "ytick.color": MUTED})


def pairs(judge_csv: Path, human_csv: Path, judge: str, prompt: str) -> pd.DataFrame:
    j = pd.read_csv(judge_csv)
    j = j[(j.judge_model == judge) & (j.judge_repeat == 1) & j.judge_prompt_sha256.str.startswith(prompt)]
    j = j.drop_duplicates("poster_code", keep="last").set_index("poster_code")
    h = pd.read_csv(human_csv).groupby("poster_code").quality_score.mean()
    return pd.DataFrame({"human": h, "judge": j.quality_score}).dropna()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(len(JUDGES), len(PANELS), figsize=(9.6, 6.6), sharex=True, sharey=True)
    for r, (judge, judge_label) in enumerate(JUDGES.items()):
        for c, (title, jcsv, hcsv, prompt) in enumerate(PANELS):
            ax = axes[r, c]
            d = pairs(jcsv, hcsv, judge, prompt)
            ax.fill_between([0.5, 5.5], [-0.5, 4.5], [1.5, 6.5], color=BAND, lw=0, zorder=0)
            ax.plot([0.5, 5.5], [0.5, 5.5], color="#9CA3AF", lw=1, zorder=1)
            counts = d.groupby(["human", "judge"]).size().reset_index(name="n")
            ax.scatter(counts.human, counts.judge, s=55 * counts.n, color=DOT, edgecolor="white", lw=1.5, zorder=3)
            for _, p in counts[counts.n > 1].iterrows():
                ax.annotate(f"×{int(p.n)}", (p.human, p.judge), xytext=(9, -3), textcoords="offset points",
                            fontsize=8, color=INK)
            wk = kappa(d.human, d.judge, weights="quadratic", categories=[1, 2, 3, 4, 5])
            within = ((d.judge - d.human).abs() <= 1).mean()
            bias = (d.judge - d.human).mean()
            ok = wk >= KAPPA_MIN and within >= WITHIN1_MIN
            # the lower-right corner is outside the +-1 band and empty in every panel
            ax.text(0.97, 0.05, f"weighted κ {wk:.2f}\nwithin ±1 {within:.0%}\nbias {bias:+.2f}  (n = {len(d)})\n",
                    transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=INK, linespacing=1.4)
            ax.text(0.97, 0.05, "meets targets" if ok else "below target", transform=ax.transAxes,
                    ha="right", va="bottom", fontsize=8, fontweight="bold", color=INK if ok else MUTED)
            ax.set_xlim(0.5, 5.5)
            ax.set_ylim(0.5, 5.5)
            ax.set_xticks(range(1, 6))
            ax.set_yticks(range(1, 6))
            ax.set_aspect("equal")
            if r == 0:
                ax.set_title(title, fontsize=9.5, fontweight="bold", color=INK)
            if c == 0:
                ax.set_ylabel(f"{judge_label}\njudge quality score", color=INK)
            if r == len(JUDGES) - 1:
                ax.set_xlabel("Human quality score", color=INK)
    fig.suptitle("Judge quality scores against blind human scores, before and after calibration",
                 fontsize=11, fontweight="bold", color=INK)
    fig.text(0.5, 0.01, "Diagonal = perfect agreement; shaded band = within ±1. Dot size = number of posters. "
             f"Targets: weighted κ ≥ {KAPPA_MIN:.2f} and within ±1 ≥ {WITHIN1_MIN:.0%}.",
             ha="center", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    path = OUT / "fig_judge_calibration_v3.png"
    fig.savefig(path, dpi=200)
    print(f"wrote {path.relative_to(HARNESS)}")


if __name__ == "__main__":
    main()

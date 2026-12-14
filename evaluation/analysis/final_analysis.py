"""Final-report analysis for the latex-v3 run (no model calls).

Methods follow the course text (Fraser, SIGMA: "Design of Experiments", "Factorial Design",
"Multivariate Regression", "Indices and Confidence Intervals for SPC", "Statistical Process Control").

  1. Model-building table (per outcome), nested from simplest to fullest:
       M0  y ~ 1                                  intercept only
       M1  y ~ LLM                                one-way ANOVA (reference level = Claude Opus 5)
       M2  y ~ LLM + paper                        two-way ANOVA, paper as a fixed block (RCBD)
       M3  y ~ LLM + (1 | paper)                  linear mixed model, paper as a random block (ML fit)
     The analysis model is M2 for every outcome: each paper is a block of the randomized complete
     block design, so the block stays in the model whatever its significance (Montgomery 2017, ch. 4).
     Reported: R^2, adj. R^2, overall F (vs M0), nested F for the paper block (M2 vs M1),
     F for the LLM given the paper (type II), log-likelihood, AIC, LR test of M3 vs M1
     (variance on the boundary: p = 0.5 * P(chi2_1 > LR)), ICC, Shapiro-Wilk on M2 residuals.
  2. Workflow success: k/n with exact (Clopper-Pearson) one-sided 95% bounds; Cochran's Q across the
     four LLMs on the papers with all four attempts valid (blocked); chi-square shown for comparison.
  3. Requirements and capability per LLM: mean with 95% bootstrap CI vs the spec limit,
     one-sided Ppk with its normal-approximation 95% CI, share of attempts meeting
     every requirement (yield) and the equivalent process sigma (Z + 1.5 shift).
  4. Figures: success + defect Pareto, content outcomes vs limits, cost per poster, I-MR baseline.

Attempts that failed because the shared gateway key ran out of budget (E_BUDGET) are an external
cause, not an LLM failure: they are left out of the success rate and yield denominators (they have
no content scores either way). Content outcomes use the primary judge (GPT-4o, frozen prompt
d68c41ba); Gemini 3.5 Flash is reported as a robustness check.

Usage (from evaluation/, after build_dataset.py for the v3 run):
    .venv/bin/python analysis/final_analysis.py
"""
from __future__ import annotations

import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.stats.anova import anova_lm  # noqa: E402
from statsmodels.stats.multitest import multipletests  # noqa: E402
from PIL import Image  # noqa: E402
from plotnine import (aes, annotate, coord_cartesian, element_blank, element_line, element_rect,  # noqa: E402
                      element_text, geom_col, geom_hline, geom_line, geom_linerange, geom_point, geom_rect, geom_segment, geom_text, ggplot,
                      labs, position_stack, scale_fill_manual, scale_x_continuous, scale_y_continuous, theme,
                      theme_matplotlib)

HARNESS = Path(__file__).resolve().parent.parent
RUN = HARNESS / "results/latex_v3_2026-11-14_run01"
DATASET = RUN / "analysis/dataset.csv"
OUT = RUN / "final"
FIG = OUT / "figures"

REF = "claude-opus-5"
MODELS = ["claude-opus-5", "gpt-5.6-sol", "meta.llama-4-maverick-17b-instruct", "qwen.qwen3-vl-235b-a22b"]
LABELS = {"claude-opus-5": "Claude Opus 5", "gpt-5.6-sol": "GPT-5.6 Sol",
          "meta.llama-4-maverick-17b-instruct": "Llama 4 Maverick", "qwen.qwen3-vl-235b-a22b": "Qwen3-VL 235B"}
COLORS = {"claude-opus-5": "#C2410C", "gpt-5.6-sol": "#0F766E",
          "meta.llama-4-maverick-17b-instruct": "#1D4ED8", "qwen.qwen3-vl-235b-a22b": "#7C3AED"}
PRIMARY, SECOND = "openai.gpt-4o", "gemini-3.5-flash"
EXTERNAL = {"E_BUDGET"}            # not a fault of the LLM under test
SEED, BOOT = 5300, 2000

# outcome -> (column, label, spec side, limit); cost/latency have no spec limit
OUTCOMES = {
    "coverage": ("coverage_pct", "Coverage (%)", "lsl", 90.0),
    "quality": ("quality_score", "Quality (1-5)", "lsl", 4.0),
    "halluc": ("halluc_pct", "Hallucination (% of claims)", "usl", 5.0),
    "cost": ("log10_cost", "log10 cost (USD)", None, None),
    "latency": ("log10_latency", "log10 latency (s)", None, None),
}
SUCCESS_LSL = 95.0

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 11, "axes.titleweight": "bold"})


# --------------------------------------------------------------------------- data

def load() -> pd.DataFrame:
    d = pd.read_csv(DATASET)
    d = d[d.split == "main"].copy()
    d["valid_trial"] = ~d.final_failure_reason.isin(EXTERNAL)
    ok = d.workflow_success == 1
    d["log10_cost"] = np.where(ok, np.log10(d.generation_cost.where(d.generation_cost > 0)), np.nan)
    d["log10_latency"] = np.where(ok, np.log10(d.latency.where(d.latency > 0)), np.nan)
    for key in ("coverage", "quality", "halluc"):
        col = OUTCOMES[key][0]
        d[col] = d[f"{col}__{PRIMARY}"]
        d[f"{col}_2nd"] = d[f"{col}__{SECOND}"]
    d["llm"] = pd.Categorical(d.llm_model, MODELS)
    return d


# --------------------------------------------------------------------------- 1. model table

def term(model: str) -> str:
    return f"C(llm, Treatment('{REF}'))[T.{model}]"


def fit_sequence(d: pd.DataFrame, y: str) -> dict:
    x = d[[y, "llm", "input_paper_id"]].dropna().copy()
    x["llm"] = x.llm.astype(str)
    rhs = f"C(llm, Treatment('{REF}'))"
    m0 = smf.ols(f"{y} ~ 1", x).fit()
    m1 = smf.ols(f"{y} ~ {rhs}", x).fit()
    m2 = smf.ols(f"{y} ~ {rhs} + C(input_paper_id, Sum)", x).fit()   # sum-coded: intercept = reference LLM at the average paper
    block = anova_lm(m1, m2)                       # nested F: does the paper block help?
    a2 = anova_lm(m2, typ=2)                       # F for the LLM, given the paper
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        m3 = smf.mixedlm(f"{y} ~ {rhs}", x, groups=x.input_paper_id).fit(reml=False)
    tau2, sig2 = float(m3.cov_re.iloc[0, 0]), float(m3.scale)
    lr = max(2 * (m3.llf - m1.llf), 0.0)
    k3 = len(m3.fe_params) + 2                     # fixed effects + tau2 + sigma2
    llm_row = a2.loc[rhs]
    return dict(
        n=int(m1.nobs), papers=x.input_paper_id.nunique(), m0=m0, m1=m1, m2=m2, m3=m3,
        m1_r2=m1.rsquared, m1_adj=m1.rsquared_adj, m1_F=m1.fvalue, m1_df=(int(m1.df_model), int(m1.df_resid)),
        m1_p=m1.f_pvalue,
        m2_r2=m2.rsquared, m2_adj=m2.rsquared_adj, m2_F=m2.fvalue, m2_df=(int(m2.df_model), int(m2.df_resid)),
        m2_p=m2.f_pvalue, m2_sigma=float(np.sqrt(m2.scale)),
        block_F=float(block.F.iloc[1]), block_df=(int(block.df_diff.iloc[1]), int(block.df_resid.iloc[1])),
        block_p=float(block["Pr(>F)"].iloc[1]),
        llm_F=float(llm_row.F), llm_df=(int(llm_row.df), int(a2.loc["Residual", "df"])), llm_p=float(llm_row["PR(>F)"]),
        ll=(m0.llf, m1.llf, m2.llf, m3.llf), aic=(m0.aic, m1.aic, m2.aic, -2 * m3.llf + 2 * k3),
        lr=lr, lr_p=0.5 * stats.chi2.sf(lr, 1) if lr > 0 else 1.0, icc=tau2 / (tau2 + sig2) if tau2 + sig2 > 0 else np.nan,
        m3_warn="; ".join(sorted({str(i.message).split(".")[0] for i in w})),
        shapiro_p=stats.shapiro(m2.resid).pvalue,
        holm=multipletests([m2.pvalues[term(m)] for m in MODELS[1:]], method="holm")[1],
        levene_p=stats.levene(*[g[y].to_numpy() for _, g in x.groupby("llm")], center="median").pvalue,
        kruskal_p=stats.kruskal(*[g[y].to_numpy() for _, g in x.groupby("llm")]).pvalue,
    )


def stars(p: float) -> str:
    return "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else ""


def fmt_p(p: float) -> str:
    return "< 0.001" if p < .001 else f"{p:.3f}"


def model_table(d: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    fits = {k: fit_sequence(d, v[0]) for k, v in OUTCOMES.items()}
    second = {k: fit_sequence(d, OUTCOMES[k][0] + "_2nd") for k in ("coverage", "quality", "halluc")}

    rows, main_rows = {}, {}
    for k, f in fits.items():
        dec = 2 if k in ("coverage", "halluc") else 3
        # RCBD: the paper block is part of the design and stays in the model (Montgomery 2017, ch. 4).
        # The nested F (M2 vs M1) is reported as information, not used to drop the block.
        use_block = True
        sel, sel_name = (f["m2"], "M2 two-way ANOVA (LLM + paper)") if use_block else (f["m1"], "M1 one-way ANOVA (LLM)")
        f["selected"], f["selected_name"] = sel, sel_name
        coef = {f"Intercept: {LABELS[REF]}": f"{sel.params['Intercept']:.{dec}f}{stars(sel.pvalues['Intercept'])} ({sel.bse['Intercept']:.{dec}f})"}
        for m in MODELS[1:]:
            coef[LABELS[m]] = f"{sel.params[term(m)]:+.{dec}f}{stars(sel.pvalues[term(m)])} ({sel.bse[term(m)]:.{dec}f})"
        sF, sdf, sp = (f["m2_F"], f["m2_df"], f["m2_p"]) if use_block else (f["m1_F"], f["m1_df"], f["m1_p"])
        sr2, sadj = (f["m2_r2"], f["m2_adj"]) if use_block else (f["m1_r2"], f["m1_adj"])
        sel_rows = {
            "Analysis model": sel_name.split(" (")[0],
            "N posters / papers": f"{f['n']} / {f['papers']}",
            "M2: R² / adj. R²": f"{sr2:.2f} / {sadj:.2f}",
            "M2: F vs intercept-only (p)": f"F({sdf[0]},{sdf[1]}) = {sF:.2f} ({fmt_p(sp)})",
            "M2: F for LLM given paper (p)": f"F({f['llm_df'][0]},{f['llm_df'][1]}) = {f['llm_F']:.2f} ({fmt_p(f['llm_p'])})",
            "Holm-adjusted p, each LLM vs Claude": " / ".join(fmt_p(v) for v in f["holm"]),
            "M2: residual SE": f"{np.sqrt(sel.scale):.{dec}f}",
        }
        seq = {
            "M1 + LLM: R² ; F vs M0 (p)": f"{f['m1_r2']:.2f} ; F({f['m1_df'][0]},{f['m1_df'][1]}) = {f['m1_F']:.2f} ({fmt_p(f['m1_p'])})",
            "M2 + paper block: nested F vs M1 (p)": f"F({f['block_df'][0]},{f['block_df'][1]}) = {f['block_F']:.2f} ({fmt_p(f['block_p'])})",
            "M3 random paper: LR χ²(1) vs M1 (p) ; ICC": f"{f['lr']:.2f} ({fmt_p(f['lr_p'])}) ; {f['icc']:.2f}",
            "Log-likelihood M0 / M1 / M2 / M3": " / ".join(f"{v:.1f}" for v in f["ll"]),
        }
        main_rows[OUTCOMES[k][1]] = {**coef, **sel_rows, **seq}
        col = dict(coef)
        col["Paper block in selected model"] = "yes" if use_block else "no"
        col.update(sel_rows)
        col["M0 intercept only: log-lik / AIC"] = f"{f['ll'][0]:.1f} / {f['aic'][0]:.1f}"
        col["M1 + LLM (one-way ANOVA): R² / adj. R²"] = f"{f['m1_r2']:.2f} / {f['m1_adj']:.2f}"
        col["M1: F vs M0 (p)"] = f"F({f['m1_df'][0]},{f['m1_df'][1]}) = {f['m1_F']:.2f} ({fmt_p(f['m1_p'])})"
        col["M1: log-lik / AIC"] = f"{f['ll'][1]:.1f} / {f['aic'][1]:.1f}"
        col["M2 + paper (two-way ANOVA): R² / adj. R²"] = f"{f['m2_r2']:.2f} / {f['m2_adj']:.2f}"
        col["M2: F vs M0 (p)"] = f"F({f['m2_df'][0]},{f['m2_df'][1]}) = {f['m2_F']:.2f} ({fmt_p(f['m2_p'])})"
        col["M2 vs M1: nested F for paper block (p)"] = f"F({f['block_df'][0]},{f['block_df'][1]}) = {f['block_F']:.2f} ({fmt_p(f['block_p'])})"
        col["M2: F for LLM given paper (p)"] = f"F({f['llm_df'][0]},{f['llm_df'][1]}) = {f['llm_F']:.2f} ({fmt_p(f['llm_p'])})"
        col["M2: log-lik / AIC"] = f"{f['ll'][2]:.1f} / {f['aic'][2]:.1f}"
        col["M3 LLM + random paper (LMM, ML): log-lik / AIC"] = f"{f['ll'][3]:.1f} / {f['aic'][3]:.1f}"
        col["M3 vs M1: LR χ²(1) (p)"] = f"{f['lr']:.2f} ({fmt_p(f['lr_p'])})"
        col["M3: ICC (share of variance between papers)"] = f"{f['icc']:.2f}"
        col["Shapiro–Wilk p, M2 residuals"] = fmt_p(stats.shapiro(sel.resid).pvalue)
        col["Kruskal–Wallis p (nonparametric check of LLM effect)"] = fmt_p(f["kruskal_p"])
        if k in second:
            s2 = second[k]
            g = s2["m2"] if use_block else s2["m1"]
            col["Robustness, Gemini judge: same model, F for LLM (p)"] = (
                f"F({s2['llm_df'][0]},{s2['llm_df'][1]}) = {s2['llm_F']:.2f} ({fmt_p(s2['llm_p'])})" if use_block else
                f"F({s2['m1_df'][0]},{s2['m1_df'][1]}) = {s2['m1_F']:.2f} ({fmt_p(s2['m1_p'])})")
        else:
            col["Robustness, Gemini judge: same model, F for LLM (p)"] = "—"
        rows[OUTCOMES[k][1]] = col
    main_table = pd.DataFrame(main_rows)
    table = pd.DataFrame(rows)

    long = []
    for k, f in fits.items():
        for name, r2, adj, F, df, p, ll, aic in [
            ("M0", np.nan, np.nan, np.nan, None, np.nan, f["ll"][0], f["aic"][0]),
            ("M1", f["m1_r2"], f["m1_adj"], f["m1_F"], f["m1_df"], f["m1_p"], f["ll"][1], f["aic"][1]),
            ("M2", f["m2_r2"], f["m2_adj"], f["m2_F"], f["m2_df"], f["m2_p"], f["ll"][2], f["aic"][2]),
            ("M3", np.nan, np.nan, np.nan, None, np.nan, f["ll"][3], f["aic"][3]),
        ]:
            long.append(dict(outcome=k, model=name, n=f["n"], r2=r2, adj_r2=adj, F=F, df=df, p=p, loglik=ll, aic=aic,
                             block_F=f["block_F"] if name == "M2" else np.nan,
                             block_p=f["block_p"] if name == "M2" else np.nan,
                             llm_F_given_paper=f["llm_F"] if name == "M2" else np.nan,
                             llm_p_given_paper=f["llm_p"] if name == "M2" else np.nan,
                             lr_vs_m1=f["lr"] if name == "M3" else np.nan, lr_p=f["lr_p"] if name == "M3" else np.nan,
                             icc=f["icc"] if name == "M3" else np.nan, note=f["m3_warn"] if name == "M3" else ""))
    return table, main_table, pd.DataFrame(long), fits


# --------------------------------------------------------------------------- 2-3. success, capability

def clopper(k: int, n: int, conf: float = 0.95, one_sided: bool = True) -> tuple[float, float]:
    a = 1 - conf if one_sided else (1 - conf) / 2
    lo = stats.beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi


def boot_mean(v: np.ndarray, rng) -> tuple[float, float]:
    if len(v) < 2:
        return np.nan, np.nan
    means = rng.choice(v, (BOOT, len(v)), replace=True).mean(axis=1)
    return tuple(np.percentile(means, [2.5, 97.5]))


def ppk(v: np.ndarray, side: str, limit: float) -> tuple[float, float, float]:
    """One-sided Ppk = (mean - LSL) / (3 s) or (USL - mean) / (3 s): negative when the mean is on the wrong
    side of the limit. 95% CI from the normal approximation (Bissell, 1990), written as
    SE = sqrt(Ppk^2 / (2(n-1)) + 1/(9n)), which stays positive and is defined at Ppk = 0."""
    n, mu, s = len(v), v.mean(), v.std(ddof=1)
    if n < 2 or s == 0:
        return np.nan, np.nan, np.nan
    est = (mu - limit) / (3 * s) if side == "lsl" else (limit - mu) / (3 * s)
    se = np.sqrt(est ** 2 / (2 * (n - 1)) + 1 / (9 * n))
    z = stats.norm.ppf(0.975)
    return est, est - z * se, est + z * se


def decide(lo: float, hi: float, side: str, limit: float, n: int) -> str:
    if n < 5 or np.isnan(lo):
        return "Insufficient"
    if side == "lsl":
        return "Pass" if lo >= limit else "Fail" if hi < limit else "Inconclusive"
    return "Pass" if hi < limit else "Fail" if lo >= limit else "Inconclusive"


def meets_all(r: pd.Series) -> float:
    if r.workflow_success != 1:
        return 0.0
    checks = [r.coverage_pct >= 90 if pd.notna(r.coverage_pct) else None,
              r.quality_score >= 4 if pd.notna(r.quality_score) else None,
              r.halluc_pct < 5 if pd.notna(r.halluc_pct) else None]
    if any(c is False for c in checks):
        return 0.0                                   # fails a scored requirement: a known defect
    if any(c is None for c in checks):
        return np.nan                                # passes what was scored, a score is missing: unknown
    return 1.0


def capability(d: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rng = np.random.default_rng(SEED)
    valid = d[d.valid_trial]
    table = pd.crosstab(valid.llm_model, valid.workflow_success).reindex(MODELS)
    chi2, chi_p, chi_df, expected = stats.chi2_contingency(table.values)
    # Cochran's Q: the blocked test for a 0/1 outcome, on papers where all four attempts are valid
    w = valid.pivot(index="input_paper_id", columns="llm_model", values="workflow_success")[MODELS].dropna()
    X = w.to_numpy(float); cs, rs, k4 = X.sum(0), X.sum(1), X.shape[1]
    q = (k4 - 1) * (k4 * (cs ** 2).sum() - X.sum() ** 2) / (k4 * X.sum() - (rs ** 2).sum())
    rows = []
    for m in MODELS:
        g, gv = d[d.llm_model == m], valid[valid.llm_model == m]
        k, n = int(gv.workflow_success.sum()), len(gv)
        lo, hi = clopper(k, n)
        row = dict(llm_model=m, attempts=len(g), external_failures=int((~g.valid_trial).sum()), valid_trials=n,
                   successes=k, success_pct=100 * k / n, success_lb95=100 * lo, success_ub95=100 * hi,
                   success_decision="Pass" if 100 * lo >= SUCCESS_LSL else "Fail" if 100 * hi < SUCCESS_LSL else "Inconclusive")
        for key in ("coverage", "quality", "halluc"):
            col, _, side, limit = OUTCOMES[key]
            v = g[col].dropna().to_numpy(float)
            blo, bhi = boot_mean(v, rng)
            p, plo, phi = ppk(v, side, limit)
            row.update({f"{key}_n": len(v), f"{key}_mean": v.mean() if len(v) else np.nan, f"{key}_sd": v.std(ddof=1) if len(v) > 1 else np.nan,
                        f"{key}_ci_lo": blo, f"{key}_ci_hi": bhi, f"{key}_decision": decide(blo, bhi, side, limit, len(v)),
                        f"{key}_share_meeting": float(np.mean(v >= limit if side == "lsl" else v < limit)) if len(v) else np.nan,
                        f"{key}_ppk": p, f"{key}_ppk_lo": plo, f"{key}_ppk_hi": phi})
        y_all = gv.apply(meets_all, axis=1)
        y = y_all.dropna()                            # unknown (a judge task missing) is left out
        yk, yn = int(y.sum()), len(y)
        ylo, yhi = clopper(yk, yn, one_sided=False)
        row.update(yield_k=yk, yield_n=yn, yield_unknown=int(y_all.isna().sum()),
                   yield_pct=100 * yk / yn, yield_lo=100 * ylo, yield_hi=100 * yhi,
                   process_sigma=stats.norm.ppf(yk / yn) + 1.5 if 0 < yk < yn else np.nan,
                   cost_total=g.generation_cost.sum(),
                   # all spend (failed attempts included) / successfully generated posters
                   cost_per_generated=g.generation_cost.sum() / max(k, 1),
                   # all spend / posters meeting every requirement; undefined when none qualify
                   cost_per_conforming=g.generation_cost.sum() / yk if yk > 0 else np.nan,
                   cost_mean_poster=g.loc[g.workflow_success == 1, "generation_cost"].mean(),
                   latency_mean_poster=g.loc[g.workflow_success == 1, "latency"].mean(),
                   words_median=g.poster_word_count.median())
        decisions = [row["success_decision"], row["coverage_decision"], row["quality_decision"], row["halluc_decision"]]
        row["overall"] = "Reject" if "Fail" in decisions else "Accept" if all(x == "Pass" for x in decisions) else "Not yet decided"
        rows.append(row)
    cap = pd.DataFrame(rows)
    return cap, dict(chi2=chi2, p=chi_p, df=chi_df, min_expected=expected.min(), n=int(table.values.sum()),
                     q=q, q_p=stats.chi2.sf(q, k4 - 1), q_papers=len(w))


def capability_markdown(cap: pd.DataFrame, chi: dict) -> str:
    def cell(r, key, dec):
        return (f"{r[f'{key}_mean']:.{dec}f} [{r[f'{key}_ci_lo']:.{dec}f}, {r[f'{key}_ci_hi']:.{dec}f}] "
                f"**{r[f'{key}_decision']}**<br>Ppk {r[f'{key}_ppk']:.2f} [{r[f'{key}_ppk_lo']:.2f}, {r[f'{key}_ppk_hi']:.2f}]")
    lines = ["| LLM | Workflow success ≥ 95% | Mean coverage ≥ 90% | Mean hallucination < 5% | Mean quality ≥ 4.0 | Decision |",
             "|---|---|---|---|---|---|"]
    for _, r in cap.iterrows():
        lines.append(
            f"| {LABELS[r.llm_model]} | {r.successes}/{r.valid_trials} = {r.success_pct:.0f}% (LB {r.success_lb95:.0f}%) **{r.success_decision}** "
            f"| {cell(r, 'coverage', 1)} | {cell(r, 'halluc', 2)} | {cell(r, 'quality', 2)} "
            f"| **{r.overall}** |")
    lines.append("")
    lines.append("| LLM | Posters with coverage ≥ 90% | Posters with hallucination < 5% | Posters with quality ≥ 4 | "
                 "Yield: valid attempts meeting all four [95% CI] | Cost per successfully generated poster | "
                 "Cost per poster meeting all four |")
    lines.append("|---|---|---|---|---|---|---|")
    for _, r in cap.iterrows():
        sig = f"; {r.process_sigma:.2f}σ" if not np.isnan(r.process_sigma) else ""
        share = lambda key: f"{round(r[f'{key}_share_meeting'] * r[f'{key}_n'])}/{r[f'{key}_n']}"
        conf = f"${r.cost_per_conforming:.2f}" if not np.isnan(r.cost_per_conforming) else "undefined (none)"
        lines.append(f"| {LABELS[r.llm_model]} | {share('coverage')} | {share('halluc')} | {share('quality')} "
                     f"| {r.yield_k}/{r.yield_n} = {r.yield_pct:.0f}% [{r.yield_lo:.0f}, {r.yield_hi:.0f}]{sig} "
                     f"| ${r.cost_per_generated:.3f} | {conf} |")
    lines.append("")
    lines.append(f"Success differs by LLM: Cochran's Q(3) = {chi['q']:.2f}, p = {fmt_p(chi['q_p'])} "
                 f"({chi['q_papers']} papers with all four attempts valid). For comparison, χ²({chi['df']}) = "
                 f"{chi['chi2']:.2f}, p = {fmt_p(chi['p'])} (n = {chi['n']} valid trials, treated as independent).")
    return "\n".join(lines)


# --------------------------------------------------------------------------- 4. figures

def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)
    print(f"wrote {(FIG / name).relative_to(HARNESS)}")


def strip(ax, vals, seed=0, show_n=False):
    rng = np.random.default_rng(seed)
    for i, (m, v) in enumerate(zip(MODELS, vals)):
        ax.scatter(i + rng.uniform(-.14, .14, len(v)), v, s=20, alpha=.7, color=COLORS[m], edgecolor="white", lw=.5, zorder=3)
    ax.set_xticks(range(len(MODELS)), [LABELS[m].replace(" ", "\n", 1) + (f"\n(n = {len(v)})" if show_n else "")
                                       for m, v in zip(MODELS, vals)], fontsize=8)


def right_label(ax, y, text, color="#374151"):
    ax.annotate(text, xy=(1.01, y), xycoords=("axes fraction", "data"), va="center", ha="left", fontsize=8, color=color,
                annotation_clip=False)


GG_PT = 1 / np.sqrt(np.pi)   # plotnine line widths and point sizes are in units of sqrt(pi) points
GG_DPI = 200


def gg_theme(**extra) -> theme:
    """plotnine theme matching this script's Matplotlib settings: DejaVu Sans 10 pt, bold 11 pt titles,
    left and bottom spines only, outward 3.5 pt ticks, 8 pt category labels."""
    return theme_matplotlib() + theme(
        text=element_text(family="DejaVu Sans", size=10, color="black"),
        # Matplotlib puts the title baseline 6 pt above the axes and the y title 4 pt from the tick labels;
        # plotnine measures from the text box and counts the tick length again, hence the smaller margins
        plot_title=element_text(size=11, weight="bold", ha="center", margin={"b": 3.85, "units": "pt"}),
        axis_title_x=element_blank(),
        axis_title_y=element_text(size=10, margin={"r": 1.4, "units": "pt"}),
        axis_text_x=element_text(size=8, color="black", linespacing=1.2, va="top", margin={"t": 3.5, "units": "pt"}),
        axis_text_y=element_text(size=10, color="black", margin={"r": 3.5, "units": "pt"}),
        axis_line_x=element_line(color="black", size=.8),
        axis_line_y=element_line(color="black", size=.8),
        axis_ticks_major=element_line(color="black", size=.8),
        axis_ticks_minor=element_blank(),
        axis_ticks_length_major=3.5,
        axis_ticks_direction="out",
        panel_border=element_blank(),
        panel_grid=element_blank(),
        panel_background=element_blank(),
        plot_background=element_rect(fill="white", color="white"),
        legend_position="none",
        dpi=GG_DPI,
    ) + theme(**extra)


def gg_save(panels, size_px, top_px, bottom_px, name):
    """Draw each ggplot panel on a transparent canvas of the full figure size and layer them, as
    plt.subplots(1, n) placed them.

    panels: (builder, panel left px, panel right px), the positions the Matplotlib tight_layout of these
    figures gave. A builder takes the panel's (x, y) data units per point and returns (ggplot, (points the
    panel extends past its right data edge, and below its baseline)): ticks and labels outside the data
    range are drawn as geoms there, since plotnine has no secondary axis or unclipped annotation. The plot
    margins are adjusted until the panel lands on its target box, and the titles are centred on the data
    area, as Matplotlib centres them on the axes."""
    FIG.mkdir(parents=True, exist_ok=True)
    width, height = size_px
    canvas = Image.new("RGBA", size_px, "white")
    for build, left, right in panels:
        per_pt, margin, title_just, ytitle_just = (.01, .1), np.array([.05, .05, .05, .05]), .5, .5   # margins: l, r, t, b
        for _ in range(10):
            p, (extend_right, extend_down) = build(per_pt)
            fig = (p + theme(figure_size=((width + .01) / GG_DPI, (height + .01) / GG_DPI),
                             plot_margin_left=margin[0], plot_margin_right=margin[1],
                             plot_margin_top=margin[2], plot_margin_bottom=margin[3],
                             plot_title=element_text(ha=title_just), axis_title_y=element_text(va=ytitle_just),
                             plot_background=element_rect(fill="none", color="none"))).draw()
            fig.canvas.draw()
            box = fig.axes[0].bbox
            extend_px, drop_px = extend_right * GG_DPI / 72, extend_down * GG_DPI / 72
            got = np.array([box.x0, box.x1 - extend_px, height - box.y1, height - box.y0 - drop_px])
            want = np.array([left, right, top_px, bottom_px])
            margin = margin + np.array([1, -1, 1, -1]) * (want - got) / width   # plotnine margins are fractions of the width
            per_pt = (np.ptp(fig.axes[0].get_xlim()) / (box.width * 72 / GG_DPI),
                      np.ptp(fig.axes[0].get_ylim()) / (box.height * 72 / GG_DPI))
            title = next(t for t in fig.texts if t.get_text() == p.labels.get("title", None))
            w = title.get_window_extent().width
            title_just = (box.width - extend_px - w) / (2 * (box.width - w))
            ytitle = next(t for t in fig.texts if t.get_text() == p.labels.get("y", None))
            h = ytitle.get_window_extent().height
            ytitle_just = (drop_px + (box.height - drop_px - h) / 2) / (box.height - h)
            layer = Image.frombuffer("RGBA", size_px, bytes(fig.canvas.buffer_rgba()))
            plt.close(fig)
        canvas.alpha_composite(layer)
    canvas.save(FIG / name, dpi=(GG_DPI, GG_DPI))
    print(f"wrote {(FIG / name).relative_to(HARNESS)}")


def gg_errorbar(df, x, lo, hi, cap_pt, px):
    """Matplotlib's errorbar: a 1.5 pt bar with 1 pt caps cap_pt long at both ends."""
    return [geom_linerange(df, aes(x=x, ymin=lo, ymax=hi), inherit_aes=False, size=1.5 * GG_PT),
            geom_segment(df, aes(x=f"{x} - {cap_pt / 2 * px}", xend=f"{x} + {cap_pt / 2 * px}", y=lo, yend=lo),
                         inherit_aes=False, size=GG_PT),
            geom_segment(df, aes(x=f"{x} - {cap_pt / 2 * px}", xend=f"{x} + {cap_pt / 2 * px}", y=hi, yend=hi),
                         inherit_aes=False, size=GG_PT)]


def fig_success_pareto(d: pd.DataFrame, cap: pd.DataFrame):
    c = cap.set_index("llm_model").loc[MODELS]
    x = np.arange(len(MODELS))
    succ = pd.DataFrame({"x": x, "llm": pd.Categorical(MODELS, MODELS), "pct": c.success_pct.to_numpy(float),
                         "lb": c.success_lb95.to_numpy(float),
                         "lab": [f"{r.successes}/{r.valid_trials}" for _, r in c.iterrows()]})
    span = len(x) - 1 + .6
    lo_a, hi_a = -.3 - .05 * span, len(x) - .7 + .05 * span   # Matplotlib's 5% margin around the bars

    def panel_a(per_pt):
        return (ggplot(succ, aes("x", "pct"))
                + geom_col(aes(fill="llm"), width=.6)
                + gg_errorbar(succ, "x", "lb", "pct", 8, per_pt[0])
                + geom_hline(yintercept=SUCCESS_LSL, color="#B91C1C", linetype="dashed", size=1.2 * GG_PT)
                + annotate("text", x=3.45, y=SUCCESS_LSL + 1, label="target 95%", color="#B91C1C", ha="right",
                           va="baseline", size=8)
                + geom_text(aes(y=3, label="lab"), color="white", size=9, fontweight="bold", va="baseline")
                + scale_fill_manual(values=COLORS)
                + scale_x_continuous(breaks=list(x), labels=[LABELS[m].replace(" ", "\n", 1) for m in MODELS])
                + scale_y_continuous(breaks=list(range(0, 101, 20)))
                + coord_cartesian(xlim=(lo_a, hi_a), ylim=(0, 105), expand=False)
                + labs(title="(a) Workflow success, one-sided 95% lower bound", y="Workflow success (%)")
                + gg_theme()), (0, 0)

    valid = d[d.valid_trial]
    cats = {
        "Quality < 4.0": lambda g: ((g.workflow_success == 1) & (g.quality_score < 4)).sum(),
        "Pipeline failure\n(no poster)": lambda g: (g.final_failure_reason == "E_PIPELINE").sum(),
        "Coverage < 90%": lambda g: ((g.workflow_success == 1) & (g.coverage_pct < 90)).sum(),
        "Text overflow\n(no poster)": lambda g: (g.final_failure_reason == "E_OVERFLOW").sum(),
        "Hallucination ≥ 5%": lambda g: ((g.workflow_success == 1) & (g.halluc_pct >= 5)).sum(),
    }
    counts = pd.DataFrame({k: [f(valid[valid.llm_model == m]) for m in MODELS] for k, f in cats.items()}, index=MODELS)
    order = counts.sum().sort_values(ascending=False).index
    counts = counts[order]
    tot = counts.sum()
    pos = np.arange(len(order))
    stack = pd.DataFrame([{"x": i, "llm": m, "n": counts.loc[m, k]} for m in MODELS for i, k in enumerate(order)])
    stack["llm"] = pd.Categorical(stack.llm, MODELS)
    top = tot.max() * 1.15
    cum = pd.DataFrame({"x": pos, "y": (100 * tot.cumsum() / tot.sum()).to_numpy() * top / 105})   # right axis 0-105
    totals = pd.DataFrame({"x": pos, "y": tot.to_numpy() + 1, "lab": [str(int(v)) for v in tot]})
    span = len(pos) - 1 + .65
    lo_b, hi_b = -.325 - .05 * span, len(pos) - .675 + .05 * span
    right_ticks = np.arange(0, 101, 20)
    extend = 50   # points past the data for the right axis

    def panel_b(per_pt):
        px, py = per_pt
        drop = 6 * py   # room below the baseline for the right axis's "0", as Matplotlib's unclipped tick label
        ry = right_ticks * top / 105
        # legend as Matplotlib's loc="center right", frameon=False: 7 pt labels, 14 x 4.9 pt keys, 10.3 pt apart
        # (drawn as geoms: plotnine 0.13 draws every legend key square, ignoring legend_key_height)
        key_x = hi_b - (3.5 + 2.8 + 61.6 + 5.6 + 14) * px
        key_y = top / 2 + (1.5 - np.arange(len(MODELS))) * 10.32 * py
        legend = pd.DataFrame({"x0": key_x, "x1": key_x + 14 * px, "y": key_y, "y0": key_y - 2.45 * py,
                               "y1": key_y + 2.45 * py, "llm": pd.Categorical(MODELS, MODELS),
                               "lab": [LABELS[m] for m in MODELS]})
        return (ggplot(stack, aes("x", "n"))
                + geom_col(aes(fill="llm"), width=.65, position=position_stack(reverse=True))
                + geom_text(totals, aes("x", "y", label="lab"), size=9, va="baseline")
                + geom_rect(legend, aes(xmin="x0", xmax="x1", ymin="y0", ymax="y1", fill="llm"), inherit_aes=False)
                + geom_text(legend, aes(x=key_x + 19.6 * px, y=key_y + .9 * py, label="lab"), inherit_aes=False, size=7,
                            ha="left", va="center_baseline")
                + geom_line(cum, aes("x", "y"), color="black", size=1.2 * GG_PT)
                + geom_point(cum, aes("x", "y"), color="black", size=3 * GG_PT, stroke=GG_PT)   # ms 4, 1 pt edge
                # spines and bottom ticks, which stop at the data range
                + annotate("segment", x=lo_b, xend=hi_b, y=0, yend=0, size=.8 * GG_PT)
                + annotate("segment", x=lo_b + .4 * px, xend=lo_b + .4 * px, y=0, yend=top, size=.8 * GG_PT)
                + annotate("segment", x=pos, xend=pos, y=0, yend=-3.5 * py, size=.8 * GG_PT)
                # right axis: cumulative % of defects, on the count scale
                + annotate("segment", x=hi_b, xend=hi_b + 3.5 * px, y=ry, yend=ry, size=.8 * GG_PT)
                + annotate("text", x=hi_b + 7 * px, y=ry, label=[str(t) for t in right_ticks], ha="left",
                           va="center_baseline", size=10)
                + annotate("text", x=hi_b + (7 + 19.1 + 4) * px, y=top / 2, label="Cumulative % of defects",
                           angle=90, ha="left", va="center", size=10)
                + scale_fill_manual(values=COLORS)
                + scale_x_continuous(breaks=list(pos), labels=list(order))
                + scale_y_continuous(breaks=list(range(0, int(top) + 1, 10)))
                + coord_cartesian(xlim=(lo_b, hi_b + extend * px), ylim=(-drop, top), expand=False)
                + labs(title=f"(b) Pareto of requirement defects, {len(valid)} valid attempts", y="Defects (count)")
                + gg_theme(axis_line_x=element_blank(), axis_line_y=element_blank(), axis_ticks_major_x=element_blank(),
                           axis_ticks_length_major_x=0, axis_text_x=element_text(margin={"t": 1, "units": "pt"}))), (extend, 6)

    # panel boxes of the Matplotlib layout: figsize (11, 4), width ratios 1 : 1.25, tight_layout, 200 dpi
    gg_save([(panel_a, 141.4, 938.4), (panel_b, 1062.2, 2058.6)], (2200, 800), 70.6, 707.4, "fig_success_pareto.png")
    return counts


def fig_content(d: pd.DataFrame, cap: pd.DataFrame):
    c = cap.set_index("llm_model")
    specs = [("coverage", (0, 105), "Coverage (%)", "(a) Key-information coverage", np.arange(0, 101, 20), "{:g}"),
             ("halluc", (-1, 30), "Hallucination (% of claims)", "(b) Hallucination", np.arange(0, 31, 5), "{:g}"),
             ("quality", (0.8, 5.2), "Quality (1–5)", "(c) Poster quality", np.arange(1, 5.01, .5), "{:.1f}")]

    def builder(key, ylim, ylab, title, breaks, fmt):
        col, _, side, limit = OUTCOMES[key]
        vals = [d.loc[d.llm_model == m, col].dropna().to_numpy(float) for m in MODELS]
        jitter_y = [v + np.random.default_rng(1).uniform(-.08, .08, len(v)) for v in vals] if key == "quality" else vals
        rng = np.random.default_rng(0)   # the same horizontal jitter as before
        pts = pd.concat([pd.DataFrame({"x": i + rng.uniform(-.14, .14, len(v)), "y": v, "llm": m})
                         for i, (m, v) in enumerate(zip(MODELS, jitter_y))])
        pts["llm"] = pd.Categorical(pts.llm, MODELS)
        ci = pd.DataFrame([dict(zip(("mean", "lo", "hi"), c.loc[m, [f"{key}_mean", f"{key}_ci_lo", f"{key}_ci_hi"]]),
                                x=i + .3) for i, m in enumerate(MODELS)])
        names = [LABELS[m].replace(" ", "\n", 1) + f"\n(n = {len(v)})" for m, v in zip(MODELS, vals)]
        x_lo, x_hi = min(pts.x.min(), ci.x.min()), max(pts.x.max(), ci.x.max())
        lo, hi = x_lo - .05 * (x_hi - x_lo), x_hi + .05 * (x_hi - x_lo)
        spec = f"{'LSL' if side == 'lsl' else 'USL'}\n{limit:g}"
        extend = 18   # points past the data for the spec-limit label

        def panel(per_pt):
            px, py = per_pt
            label_x = hi + .01 * (hi - lo)
            return (ggplot(pts, aes("x", "y"))
                    + annotate("segment", x=lo, xend=hi, y=limit, yend=limit, color="#B91C1C", linetype="dashed",
                               size=1.2 * GG_PT)
                    + geom_point(aes(fill="llm"), color="white", shape="o", size=(np.sqrt(20) - .5) * GG_PT,
                                 stroke=.5 * GG_PT, alpha=.7)
                    + gg_errorbar(ci, "x", "lo", "hi", 6, px)
                    + geom_point(ci, aes("x", "mean"), inherit_aes=False, shape="D", color="black", fill="black",
                                 size=4 * GG_PT, stroke=GG_PT)   # ms 5 with Matplotlib's 1 pt marker edge
                    + annotate("text", x=label_x, y=limit, label=spec, color="#B91C1C", ha="left", va="center",
                               size=8, lineheight=1.2)
                    + annotate("segment", x=lo, xend=hi, y=ylim[0] + .4 * py, yend=ylim[0] + .4 * py, size=.8 * GG_PT)
                    + scale_fill_manual(values=COLORS)
                    + scale_x_continuous(breaks=list(range(len(MODELS))), labels=names)
                    + scale_y_continuous(breaks=list(breaks), labels=[fmt.format(b) for b in breaks])
                    + coord_cartesian(xlim=(lo, hi + extend * px), ylim=ylim, expand=False)
                    + labs(title=title, y=ylab)
                    + gg_theme(axis_line_x=element_blank())), (extend, 0)
        return panel

    # panel boxes of the Matplotlib layout: figsize (12, 3.9), three equal panels, tight_layout, 200 dpi
    gg_save([(builder(*specs[0]), 141.4, 748.6), (builder(*specs[1]), 929.6, 1537.0), (builder(*specs[2]), 1718.0, 2325.2)],
            (2400, 780), 70.6, 664.2, "fig_content_vs_limits.png")


def fig_cost(d: pd.DataFrame, cap: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ok = d[d.workflow_success == 1]
    vals = [ok.loc[ok.llm_model == m, "generation_cost"].to_numpy(float) for m in MODELS]
    ax.boxplot(vals, positions=range(len(MODELS)), widths=.5, showfliers=False, medianprops={"color": "black"})
    strip(ax, vals)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:g}"))
    c = cap.set_index("llm_model")
    for i, m in enumerate(MODELS):
        ax.text(i, vals[i].max() * 1.6, f"${c.loc[m, 'cost_per_generated']:.3f}\nper generated", ha="center", fontsize=7.5)
    ax.set_ylim(top=max(v.max() for v in vals) * 6)
    ax.set_ylabel("Generation cost per poster (USD, log)")
    ax.set_title("Cost per poster by LLM")
    save(fig, "fig_cost.png")


def imr(x: np.ndarray):
    mr = np.abs(np.diff(x))
    mrbar = mr.mean()
    sigma_s = mrbar / 1.128                       # d2 for n = 2
    return x.mean(), sigma_s, mrbar


def fig_imr(d: pd.DataFrame, model: str, key: str = "coverage") -> dict:
    col, label, side, limit = OUTCOMES[key]
    g = d[(d.llm_model == model) & d[col].notna()].sort_values("run_order")
    x = g[col].to_numpy(float)
    xbar, sig, mrbar = imr(x)
    ucl, lcl = xbar + 3 * sig, xbar - 3 * sig
    mr = np.abs(np.diff(x))
    fig, (a, b) = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, gridspec_kw={"height_ratios": [1.6, 1]})
    idx = np.arange(1, len(x) + 1)
    out = (x > ucl) | (x < lcl)
    a.plot(idx, x, color=COLORS[model], marker="o", ms=4, lw=1)
    a.scatter(idx[out], x[out], color="#B91C1C", zorder=4, s=36)
    for v, ls, t in [(xbar, "-", f"mean {xbar:.1f}"), (ucl, "--", f"UCL {ucl:.1f}"), (lcl, "--", f"LCL {lcl:.1f}")]:
        a.axhline(v, color="#374151", ls=ls, lw=1)
        right_label(a, v, t)
    a.axhline(limit, color="#B91C1C", ls=":", lw=1.2)
    right_label(a, limit - 2.5, f"LSL {limit:g}", "#B91C1C")
    a.set_ylabel(label)
    a.set_title(f"Individuals chart: {LABELS[model]} {label.lower()} in run order")
    b.plot(idx[1:], mr, color="#374151", marker="o", ms=3, lw=1)
    b.axhline(mrbar, color="#374151", lw=1)
    b.axhline(3.267 * mrbar, color="#374151", ls="--", lw=1)
    right_label(b, 3.267 * mrbar, f"UCL {3.267 * mrbar:.1f}")
    right_label(b, mrbar, f"mean MR {mrbar:.1f}")
    b.set_xlim(0.5, len(x) + 0.5)
    b.set_ylabel("Moving range")
    b.set_xlabel("Poster in run order (paper P06 → P30)")
    save(fig, f"fig_imr_{key}.png")
    return dict(model=model, measure=key, n=len(x), mean=xbar, sigma_short=sig, mrbar=mrbar, ucl=ucl, lcl=lcl,
                mr_ucl=3.267 * mrbar, points_out=int(out.sum()), out_papers=list(g.input_paper_id[out]))


def fig_monitoring_map():
    """Control plan diagram: GoLeanSixSigma monitoring plan map (swimlanes x process steps, I/P/O measures)."""
    lanes = ["Harness owner", "LLM judge (automated)", "QA reviewer (human)", "Product owner"]
    steps = [  # (lane, x, text, measure tag, kind)
        (0, 0, "Fix configuration;\nswap candidate LLM", "I1  Config hashes", "I"),
        (0, 1, "Generate posters\n(25-30 papers)", "P1  Workflow success\nP2  Cost per generated poster", "P"),
        (1, 2, "Blind + score\nevery poster", "O1  Coverage\nO2  Hallucination\nO3  Quality", "O"),
        (2, 3, "Audit 10% + all\nnear-limit posters", "P3  Judge-human\nagreement", "P"),
        (3, 4, "Gate decision:\naccept / reject", "Spec limits +\ncontrol limits", ""),
        (3, 5, "Deploy; monitor\neach batch", "I-MR / p-charts\non P1, O1-O3", ""),
    ]
    colors = {"I": "#FEF3C7", "P": "#DBEAFE", "O": "#DCFCE7", "": "#F3F4F6"}
    fig, ax = plt.subplots(figsize=(12, 4.6))
    H = 1.0
    for i, lane in enumerate(lanes):
        y = (len(lanes) - 1 - i) * H
        ax.add_patch(plt.Rectangle((-1.75, y), 7.65, H, fc="white" if i % 2 else "#F9FAFB", ec="#D1D5DB", lw=.8))
        ax.text(-1.7, y + H / 2, lane, va="center", ha="left", fontsize=9, fontweight="bold")
    prev = None
    for lane, x, text, tag, kind in steps:
        y = (len(lanes) - 1 - lane) * H + H / 2
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x - .38, y - .3), .76, .6, boxstyle="round,pad=0.02",
                                                       fc="white", ec="#374151", lw=1))
        ax.text(x, y, text, ha="center", va="center", fontsize=7.5)
        ax.text(x, y - .36, tag, ha="center", va="top", fontsize=6.8,
                bbox=dict(boxstyle="round,pad=0.2", fc=colors[kind], ec="#9CA3AF", lw=.5))
        if prev is not None:
            ax.annotate("", xy=(x - .4, y), xytext=(prev[0] + .4, prev[1]),
                        arrowprops=dict(arrowstyle="->", color="#374151", lw=1))
        prev = (x, y)
    ax.annotate("", xy=(0 + .0, (len(lanes) - 1) * H + H / 2 + .32), xytext=(5, H / 2 + .32),
                arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1, ls="--", connectionstyle="arc3,rad=0.25"))
    ax.text(2.5, 3.95, "trigger point crossed: react per response plan, re-run gate", color="#B91C1C", fontsize=7.5, ha="center")
    ax.text(5.85, -0.25, "I = input, P = process, O = output measure (adapted from GoLeanSixSigma)", ha="right", fontsize=7, color="#6B7280")
    ax.set_xlim(-1.8, 5.95)
    ax.set_ylim(-0.4, len(lanes) * H + .3)
    ax.axis("off")
    ax.set_title("Control plan: monitoring plan map for the LLM replacement gate")
    save(fig, "fig_monitoring_plan_map.png")


# --------------------------------------------------------------------------- robustness

def robustness(d: pd.DataFrame, fits: dict) -> pd.DataFrame:
    """Checks that support, not replace, the main analysis."""
    rows = []
    ok = d[d.workflow_success == 1].copy()
    for k in ("coverage", "quality", "halluc"):
        col = OUTCOMES[k][0]
        x = ok.dropna(subset=[col]).copy(); x["llm"] = x.llm.astype(str)
        r = smf.ols(f"{col} ~ C(llm, Treatment('{REF}'))", x).fit(cov_type="HC3")
        rows.append(dict(check=f"{k}: Levene (median) p", value=fits[k]["levene_p"]))
        for m in MODELS[1:]:
            rows.append(dict(check=f"{k}: one-way HC3 p, {LABELS[m]} vs Claude", value=r.pvalues[term(m)]))
    # paper length: does log cost / latency rise with log input tokens, given the LLM?
    for y in ("log10_cost", "log10_latency"):
        f = smf.ols(f"{y} ~ C(llm) + np.log10(input_tokens)", ok.assign(llm=ok.llm.astype(str))).fit()
        rows.append(dict(check=f"{y}: slope on log10 input tokens", value=f.params["np.log10(input_tokens)"]))
        rows.append(dict(check=f"{y}: slope p", value=f.pvalues["np.log10(input_tokens)"]))
    # workflow success counting the budget failures as failures (all 100 attempts)
    for m in MODELS:
        g = d[d.llm_model == m]
        rows.append(dict(check=f"success incl. E_BUDGET as failure: {LABELS[m]}",
                         value=f"{int(g.workflow_success.sum())}/{len(g)}"))
    # defects: occurrences versus defective attempts
    v = d[d.valid_trial]
    bad = (v.workflow_success != 1) | (v.coverage_pct < 90) | (v.quality_score < 4) | (v.halluc_pct >= 5)
    rows.append(dict(check="valid attempts with at least one defect", value=f"{int(bad.sum())}/{len(v)}"))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- main

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = load()
    table, main_table, long, fits = model_table(d)
    pd.DataFrame([dict(outcome=k, n=f['n'], papers=f['papers'],
                       selected_model='M2', levene_p=f['levene_p'],
                       holm_gpt=f['holm'][0], holm_llama=f['holm'][1], holm_qwen=f['holm'][2],
                       m1_F=f['m1_F'], m1_p=f['m1_p'],
                       kruskal_p=f['kruskal_p'], m2_shapiro_p=f['shapiro_p'],
                       selected_shapiro_p=f['shapiro_p'],
                       block_p=f['block_p']) for k, f in fits.items()]).to_csv(
                           OUT / 'model_diagnostics.csv', index=False)
    # Sensitivity: the one-way model (M1, paper block dropped) against the analysis model (M2) for the
    # content outcomes. M2 compares each LLM with Claude on the same papers.
    blocked = []
    for k in ("coverage", "quality", "halluc"):
        f = fits[k]
        row = dict(outcome=k, n=f["n"], m1_F=f["m1_F"], m1_p=f["m1_p"],
                   m2_llm_F=f["llm_F"], m2_llm_df1=f["llm_df"][0], m2_llm_df2=f["llm_df"][1], m2_llm_p=f["llm_p"])
        for m in MODELS[1:]:
            row[f"{LABELS[m]} M1"] = f["m1"].params[term(m)]
            row[f"{LABELS[m]} M2"] = f["m2"].params[term(m)]
            row[f"{LABELS[m]} M2 p"] = f["m2"].pvalues[term(m)]
        blocked.append(row)
    pd.DataFrame(blocked).to_csv(OUT / "blocked_sensitivity.csv", index=False)
    table.to_csv(OUT / "model_table_full.csv")
    long.to_csv(OUT / "model_sequence.csv", index=False)
    note = ("\n\nCoefficients from the analysis model M2 (two-way ANOVA, paper block sum-coded) (estimate, SE in parentheses); reference level = Claude Opus 5, "
            "so each LLM row is its difference from Claude. Cost and latency on log10 scale. "
            "* p < .05, ** p < .01, *** p < .001.\n")
    for t, name in [(main_table, "model_table.md"), (table, "model_table_full.md")]:
        md = ["| | " + " | ".join(t.columns) + " |", "|---" * (len(t.columns) + 1) + "|"]
        md += [f"| {i} | " + " | ".join(str(v) for v in r) + " |" for i, r in t.iterrows()]
        (OUT / name).write_text("\n".join(md) + note)
    cap, chi = capability(d)
    cap.to_csv(OUT / "capability.csv", index=False)
    (OUT / "capability.md").write_text(capability_markdown(cap, chi) + "\n")
    pareto = fig_success_pareto(d, cap)
    pareto.to_csv(OUT / "defect_pareto.csv")
    robustness(d, fits).to_csv(OUT / "robustness.csv", index=False)
    fig_content(d, cap)
    fig_cost(d, cap)
    fig_monitoring_map()
    best = "gpt-5.6-sol"
    spc = pd.DataFrame([fig_imr(d, best, "coverage")])
    spc.to_csv(OUT / "imr_baseline.csv", index=False)
    print(main_table.to_string())
    print(cap.T.to_string())
    print(chi)
    print(pareto.to_string())
    print(spc.T)
    print(long[["outcome", "model", "note"]][long.note != ""])


if __name__ == "__main__":
    main()

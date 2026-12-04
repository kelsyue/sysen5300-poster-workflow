# Final report: Measure, Analyze and Control sections (latex-v3, 30 papers)

Drop-in text for the final report. All numbers come from `analysis/final_analysis.py` (run 2026-12-03 on
`results/latex_v3_2026-11-14_run01/analysis/dataset.csv`). Tables are in this folder and figures in
`figures/`; rerun the script to regenerate them. The figure and table numbers below assume the exhibit plan in §0.

---

## 0. For the team: what changed, and how we answered the instructor

**Data now:** 30 papers × 4 LLMs = 120 attempts. P01–P05 were used to calibrate and validate the judge.
The main comparison is **P06–P30: 25 papers, 100 attempts and 67 posters**. The rough draft said 15 papers
and 60 attempts. Update every count in the draft, including the abstract, the charter results and the financial section.

| Instructor feedback | What we did |
|---|---|
| About 10 figures and tables in total | §0.1: 5 analysis exhibits in the main text, the rest moved to the appendix |
| "ANOVA is enough; the linear mixed model looks overpowered" | We use **one-way and two-way ANOVA**. The mixed model appears only as the last row of the model-building sequence, to show it changes nothing (§2.3) |
| Model table: simplest model, then add one thing at a time | Table 1: M0 intercept only → M1 + LLM → M2 + paper block → M3 random paper |
| Benchmark model as the intercept | Claude Opus 5 (the incumbent frontier model) is the reference level |
| Report the likelihoods and the LR test | Table 1 gives the log-likelihood of M0–M3 and the LR χ² for M3 vs M1 |
| Equations, R², F, and "better than the intercept-only model" | Equations 1–9. Table 1 gives R², adjusted R² and the F test against the intercept-only model |
| Capability index: equations, source, spec-limit rationale, plain explanation | §2.2 justifies the limits, §2.4 gives Equations 6–8, citing Fraser (n.d.), Montgomery (2019) and Bissell (1990) |
| Implementation and control plan from the templates | §6 follows the implementation plan template (action item / person / due date). §7 follows the control plan template (monitoring plan map plus the monitoring and response plan) |

### 0.1 Exhibit plan (10 in the main text)

The rubric requires the charter, SIPOC, process map, VoC tree, research design form, implementation plan
and control plan. Several of these are already "not in the word count" items. To stay near 10 exhibits, we
suggest putting the **charter and research design form in the appendix**, because both are forms rather than
evidence.

| # | Main text | Supports |
|---|---|---|
| Fig 1 | SIPOC | Define |
| Fig 2 | Process map | Define |
| Fig 3 | VoC tree (CTQs → spec limits) | Define |
| Table 1 | Model-building table (ANOVA) | Analyze: does the LLM matter? |
| Fig 4 | Workflow success + Pareto of defects (`fig_success_pareto.png`) | Analyze: where the defects come from |
| Fig 5 | Content outcomes vs spec limits (`fig_content_vs_limits.png`) | Analyze: which CTQs pass |
| Table 2 | Requirements, capability (Ppk), yield and cost per usable poster | Analyze: the gate decision |
| Fig 6 | Judge vs blind human scores (`../report_figures/fig_judge_calibration_v3.png`) | Measure: is the judge trustworthy? (MSA) |
| Table 3 | Implementation plan | Improve |
| Fig 7 | Control plan: monitoring plan map (`fig_monitoring_plan_map.png`) + Table A4 monitoring and response plan | Control |

Appendix: A1 full model table (`model_table_full.md`), A2 I-MR baseline chart (`fig_imr_coverage.png`),
A3 cost per poster (`fig_cost.png`), A4 monitoring and response plan (§7), the price table, the charter, the
research design form and the code. If the instructor counts the A4 table as main text, merge it with Fig 7.

### 0.2 Open-item cleanup (2026-12-03)

| Item | Status |
|---|---|
| Private key | All 87 paper/word-count matches verified against the original local key; private dataset Git-ignored |
| Generation failure logs | All 26 logs diagnosed; per-run errors and category counts supplied in this folder |
| Eight incomplete main GPT-4o audits | Seven repaired; P-TKBT/P10 has two unresolved claims in `claims_needing_human_review.csv`; hallucination now n = 66 of 67 |
| Remaining Gemini main poster | P-FFJH/P29 still unscored: the retry stalled without a response and was stopped; Gemini main n = 66 of 67 |
| Financial Word section | `financial_analysis/Financial_Impacts.docx` rebuilt for v3 and visually checked (two pages) |
| Charter validation time | Not measured; no claim that the 4 h → 1 h target was achieved |
| Named plan owners | Role placeholders retained; team confirmation required |
| Main Word report integration | Updated report text is ready; the main Word file was not present locally or connected to this session |

---

## 2. Methodology

### 2.1 Data

The unit of observation is one generation attempt: one LLM turns one paper into one poster. Thirty papers
were drawn at random from the eligible arXiv categories. Each of the four LLMs was run on every paper with
the same prompts, settings and Paper2Poster version, so each paper is a **block**. The design is a
randomized complete block design (RCBD) with 4 treatments and 30 blocks. Papers P01–P05 were used only to
calibrate (P01–P03) and validate (P04–P05) the LLM judge. The main comparison uses the other 25 papers
(P06–P30), or 100 attempts.

Four attempts failed because the shared gateway key hit its $150 spending cap (`E_BUDGET`; Claude 2,
Llama 1, Qwen 1). This is a cause in the test setup, not a fault of the LLM. These attempts are left out of
the success-rate denominator, so 96 valid trials remain. The 67 successful posters form the blinded
judge manifest. GPT-4o is the primary judge because it passed the holdout validation (§3.5). Gemini 3.5
Flash is a robustness check with results on 66 of 67 main posters; P-FFJH/P29 remains unscored after a
retry stalled without a response. Initially, eight main posters had incomplete GPT-4o claim audits, so
only 59 of 67 had a hallucination score. On 2026-12-03, the same frozen rubric was rerun with
10 claims per call, reusing completed coverage and quality tasks. Seven audits completed. The last
(P10, poster P-TKBT) was narrowed to two unresolved claims out of 56 using smaller batches and
individual checks, with source-page images also supplied. GPT-4o continued returning empty verdicts
for those two claims. Therefore the hallucination analysis now includes **66 of 67 posters**; P-TKBT
remains missing for this measure, rather than being counted as zero errors. The two claims and source
passages are in `claims_needing_human_review.csv`; suggested dispositions there are not recorded human
ratings or GPT-4o verdicts. Coverage and quality remain complete for all 67 posters.

### 2.2 Measures and specification limits

| CTQ (from the VoC tree) | Measure | Spec limit | Why this limit |
|---|---|---|---|
| Poster states the paper's key information | Coverage: % of the 9 checklist items shown correctly | LSL 90% | A poster exists to carry the paper's key facts. Because the checklist has 9 items, one missing item already gives 88.9%, so **LSL 90% means every applicable item must be present**. We kept the charter limit and state this reading openly. 15 of 67 posters missed by exactly one item. |
| Poster does not misstate the paper | Hallucination: % of the poster's claims that the paper does not support | USL 5% | Charter: at most 1 unsupported claim in 20 (2 in a typical 40-claim poster). Above this, a reader is likely to meet an unsupported claim on every poster. |
| Poster can be presented with light editing | Quality: 1–5 rubric score | LSL 4.0 | On the rubric, 4 means "presentable with minor edits" and 3 means "usable draft, several issues". The point of automation is a poster that needs only minor edits. |
| The workflow runs without manual rescue | Workflow success: usable poster produced (0/1) | LSL 95% | Charter: at most 1 in 20 runs needs a re-run or manual fix. |
| Cost to the business | Generation cost (USD) and latency (s) | none (reported) | Decision inputs, not quality requirements |

### 2.3 Model: does the LLM change each outcome?

Following the course approach (Fraser, n.d., *Design of Experiments*; *Multivariate Regression*), we
built the model one step at a time and kept a step only if it significantly improved the fit. For poster
*i* from LLM *j* on paper *k*:

**M0, intercept only:** y_jk = μ + ε_jk

**M1, one-way ANOVA (LLM):**

$$y_{jk} = \mu + \tau_j + \varepsilon_{jk}, \qquad \varepsilon_{jk} \sim N(0, \sigma^2) \tag{1}$$

**M2, two-way ANOVA without interaction (RCBD; LLM + paper block):**

$$y_{jk} = \mu + \tau_j + \beta_k + \varepsilon_{jk}, \qquad \textstyle\sum_k \beta_k = 0 \tag{2}$$

**M3, linear mixed model (paper as a random block):**

$$y_{jk} = \mu + \tau_j + b_k + \varepsilon_{jk}, \qquad b_k \sim N(0, \sigma_b^2) \tag{3}$$

Here τ_j is the effect of LLM *j*. Claude Opus 5 is the reference level (τ_Claude = 0), so μ is
Claude's mean and each τ_j is that LLM's difference from Claude. β_k is the effect of paper *k*. Cost
and latency are modeled as log10(y), because the four LLMs differ by up to two orders of magnitude.

Each model is compared with the intercept-only model by the overall F statistic. R² = 1 − SSE/SST is the
share of the variance explained:

$$F = \frac{(SST - SSE)/p}{SSE/(n - p - 1)} \tag{4}$$

Adding the paper block (M1 → M2) is tested with the nested F test (Fraser, n.d., *Factorial Design*;
Montgomery, 2017, ch. 4):

$$F_{block} = \frac{(SSE_{M1} - SSE_{M2})/(df_{M1} - df_{M2})}{SSE_{M2}/df_{M2}} \tag{5}$$

The random-block alternative (M3 vs M1) is tested with a likelihood-ratio test on maximum-likelihood fits,
LR = 2(ℓ_M3 − ℓ_M1). Because σ_b² ≥ 0 lies on the boundary, p = ½ P(χ²₁ > LR) (Self & Liang, 1987).

**Selection rule.** Keep the paper block only if Equation 5 gives p < 0.05. The mixed model is reported
only to show whether treating papers as random changes any conclusion.

As checks, we tested the residuals for normality (Shapiro–Wilk) and repeated each LLM test with the
Kruskal–Wallis rank test, because quality is discrete and hallucination is mostly 0%. We also refit the
content models with the second judge (Gemini).

Workflow success is binary, so we compared LLMs with a χ² test of homogeneity (4 × 2 table). Each LLM's
rate has an exact Clopper–Pearson one-sided 95% bound (Clopper & Pearson, 1934). An LLM passes if its
lower bound is ≥ 95% and fails if its upper bound is < 95%.

### 2.4 Process capability (Ppk)

A capability index asks: *how many "3-sigma" distances fit between the process mean and the spec limit?*
Ppk = 1 means the limit sits 3 standard deviations from the mean, so about 0.13% of posters would fall
outside it if the scores were normal. Ppk < 1 means more fall outside, and Ppk < 0 means the mean itself
is on the wrong side of the limit. Our limits are one-sided, so we use the one-sided form (Fraser, n.d.,
*Indices and Confidence Intervals for SPC*; Montgomery, 2019, ch. 8):

$$P_{pk} = \frac{\bar{x} - LSL}{3\,s_{total}} \;\;\text{(coverage, quality)}, \qquad P_{pk} = \frac{USL - \bar{x}}{3\,s_{total}} \;\;\text{(hallucination)} \tag{6}$$

We report **Ppk** (overall standard deviation s_total) instead of **Cpk**, which uses the short-term
σ_short = MR̄ / d₂ from a control chart:

$$C_{pk} = \frac{|E_{limit} - \bar{x}|}{3\,\sigma_{short}}, \qquad \sigma_{short} = \overline{MR}/d_2,\; d_2 = 1.128 \tag{7}$$

The course text reserves Cp/Cpk for processes shown to be stable. With one pass of 12–23 posters per LLM
we have not established stability, so the performance index Ppk is the honest choice. The 95% interval
uses the normal approximation in the course text (Bissell, 1990):

$$SE(\hat P_{pk}) = \hat P_{pk}\sqrt{\frac{1}{2(n-1)} + \frac{1}{9 n \hat P_{pk}^2}}, \qquad \hat P_{pk} \pm 1.96\,SE \tag{8}$$

We use **1.0 as the minimum and 1.33 as the usual industrial target** (Montgomery, 2019). Ppk assumes
roughly normal scores. That is reasonable for coverage, rough for the 2/3/4 quality scale, and poor for
hallucination (mostly 0%), so **the pass/fail decision does not rest on Ppk**. The decision uses the 95%
bootstrap interval of each LLM's mean against the limit: pass if the whole interval is on the right side,
fail if it is on the wrong side, inconclusive otherwise (2,000 resamples, seed 5300; Efron & Tibshirani,
1993).

Finally, **yield** is the share of valid attempts whose poster meets all four requirements. We convert it
to a short-term process sigma with the usual 1.5σ shift, Z = Φ⁻¹(yield) + 1.5 (Montgomery, 2019).

### 2.5 Control charts

For the control plan we set baseline limits with an individuals and moving-range (I-MR) chart
(Fraser, n.d., *Statistical Process Control*):

$$UCL/LCL_{I} = \bar{x} \pm 3\,\frac{\overline{MR}}{d_2}, \qquad UCL_{MR} = D_4\,\overline{MR} = 3.267\,\overline{MR} \tag{9}$$

For workflow success per batch of n attempts we use a p-chart, with limits p̄ ± 3√(p̄(1 − p̄)/n).

---

## 3. Results

### 3.1 The LLM changes coverage, quality, cost and latency; no detected effect on hallucination (Table 1)

**Table 1. Model-building table.** Coefficients come from the selected model (estimate, SE). Reference
level = Claude Opus 5, so each LLM row is its difference from Claude. Cost and latency are on the log10
scale. * p < .05, ** p < .01, *** p < .001.

| | Coverage (%) | Quality (1-5) | Hallucination (% of claims) | log10 cost (USD) | log10 latency (s) |
|---|---|---|---|---|---|
| Intercept: Claude Opus 5 | 95.83*** (2.66) | 3.263*** (0.088) | 0.56 (0.69) | -0.341*** (0.021) | 2.289*** (0.034) |
| GPT-5.6 Sol | -3.56 (3.59) | -0.176 (0.119) | -0.01 (0.94) | -0.172*** (0.027) | -0.079 (0.046) |
| Llama 4 Maverick | -35.18*** (4.27) | -0.680*** (0.142) | +1.84 (1.11) | -1.897*** (0.033) | -0.352*** (0.055) |
| Qwen3-VL 235B | -8.97* (4.17) | -0.340* (0.139) | +0.71 (1.08) | -1.350*** (0.033) | -0.110 (0.055) |
| Selected model | M1 one-way ANOVA | M1 one-way ANOVA | M1 one-way ANOVA | M2 two-way ANOVA | M2 two-way ANOVA |
| N posters / papers | 67 / 25 | 67 / 25 | 66 / 25 | 67 / 25 | 67 / 25 |
| Selected: R² / adj. R² | 0.55 / 0.53 | 0.28 / 0.25 | 0.05 / 0.01 | 0.99 / 0.99 | 0.76 / 0.60 |
| Selected: F vs intercept-only (p) | F(3,63) = 25.97 (< 0.001) | F(3,63) = 8.16 (< 0.001) | F(3,62) = 1.20 (0.319) | F(27,39) = 222.87 (< 0.001) | F(27,39) = 4.61 (< 0.001) |
| Selected: residual SE | 11.58 | 0.385 | 3.01 | 0.084 | 0.139 |
| M1 + LLM: R² ; F vs M0 (p) | 0.55 ; F(3,63) = 25.97 (< 0.001) | 0.28 ; F(3,63) = 8.16 (< 0.001) | 0.05 ; F(3,62) = 1.20 (0.319) | 0.97 ; F(3,63) = 643.04 (< 0.001) | 0.41 ; F(3,63) = 14.49 (< 0.001) |
| M2 + paper block: nested F vs M1 (p) | F(24,39) = 1.52 (0.120) | F(24,39) = 0.96 (0.534) | F(24,38) = 0.68 (0.844) | F(24,39) = 6.36 (< 0.001) | F(24,39) = 2.41 (0.007) |
| M3 random paper: LR χ²(1) vs M1 (p) ; ICC | 3.25 (0.036) ; 0.20 | 0.01 (0.463) ; 0.01 | 0.00 (1.000) ; 0.00 | 30.78 (< 0.001) ; 0.67 | 8.31 (0.002) ; 0.36 |
| Log-likelihood M0 / M1 / M2 / M3 | -284.1 / -257.1 / -235.0 / -255.5 | -40.1 / -29.1 / -13.6 / -29.1 | -166.2 / -164.4 / -152.6 / -164.4 | -79.7 / 36.0 / 89.3 / 51.4 | 7.3 / 24.8 / 55.3 / 29.0 |

*How to read Table 1.* Moving down the sequence, adding the LLM to the intercept-only model (M0 → M1)
improves the fit for every outcome except hallucination. Adding the paper block (M1 → M2) helps only for
cost and latency. The papers differ in length, so a long paper costs more and takes longer for every LLM;
the block explains this (ICC 0.67 for cost). For the three content outcomes the paper block is not
significant (p = 0.12–0.84). Quality is the clearest case: once the block is added, the overall model is
no longer significantly better than the intercept-only model (F(27,39) = 1.74, p = 0.055; Table A1). The
block spends 24 degrees of freedom and explains little. So the **one-way ANOVA (Equation 1) is the final
model for content, and the two-way ANOVA (Equation 2) is the final model for cost and latency**. The mixed
model (M3) was tested as the next step and changes no conclusion. For coverage its LR test is borderline
(p = 0.036), but the LLM estimates move by less than 1 point (GPT −3.6 vs −3.8; Llama −35.2 vs −35.4).
The simpler ANOVA is therefore sufficient.

*What the coefficients say.*
- **Llama 4 Maverick** covers 35 points less key information than Claude and scores 0.68 lower on quality
  (both p < .001).
- **Qwen3-VL** covers 9 points less (p = .03) and scores 0.34 lower on quality (p = .02).
- **GPT-5.6 Sol** shows no significant difference from Claude on any content outcome. The 95% intervals
  are −10.7 to +3.6 points for coverage and −0.41 to +0.06 for quality. These intervals still allow a
  small loss, so "no detected difference" is not proof of equivalence.
- **Hallucination:** no LLM effect was detected (F(3,62) = 1.20, p = .319; Kruskal–Wallis p = .693). This is not evidence of equivalence.
- On cost, GPT is 33% cheaper per poster than Claude (10^−0.172 = 0.67; 95% CI 0.59–0.76). Qwen costs
  4.5% of Claude's cost and Llama 1.3%.
- Llama is 56% faster than Claude. GPT and Qwen are not significantly faster.

*Checks.* The Kruskal–Wallis test agrees with every ANOVA result, so the non-normal residuals of quality
and hallucination (Shapiro–Wilk p < .001) do not change any conclusion. The second judge agrees too:
Gemini gives the same pattern for coverage (F(3,62) = 18.1, p < .001), quality (F = 23.4, p < .001) and
hallucination (F = 2.4, p = .08).

### 3.2 Where the defects come from (Figure 4)

Workflow success differs by LLM (χ²(3) = 14.88, p = .002; Figure 4a). GPT-5.6 Sol is the most reliable at
23/25 (92%), but even 25 straight successes would leave the one-sided lower bound at 89%. At least 59
consecutive successes are needed to show 95%, so GPT's result is *inconclusive* rather than a pass. Claude
fails (19/23, upper bound 93.8%), and so do Llama (12/24) and Qwen (13/24). Nearly all of Llama's and
Qwen's failures are pipeline errors (`E_PIPELINE`, 23 of 26), where no poster is produced.

The Pareto chart (Figure 4b) counts every way an attempt misses a requirement, across the 96 valid
attempts. **Quality below 4.0 is the largest defect (60 of 130, 46%)**. Coverage below 90% adds 37 (75%
cumulative), and pipeline failures add 26 (95% cumulative). Hallucination (4) and text overflow (3) are
minor. The order matters for the Improve phase. Quality defects affect 74–100% of the posters from
*every* LLM, including the incumbent (Claude 14/19, GPT 21/23, Llama 12/12, Qwen 13/13), so they point
to the shared pipeline (template, Painter prompt, layout) rather than to the LLM. Pipeline failures, by contrast, are concentrated in the two open-weight
models.

The local v3 logs now explain all 26 pipeline failures: 13 duplicate figure selections,
11 references to nonexistent figures or tables, one invalid Painter JSON structure and one
Painter response exceeding the four-bullet limit. Thus 24 of 26 failures occur at figure-selection
validation. This identifies the failing contract; it does not establish why each model made the
selection error. Per-run errors are in `pipeline_failures.csv`, with counts in
`pipeline_failure_causes.csv`, regenerated by `analysis/diagnose_pipeline_failures.py`.

### 3.3 Content outcomes against the limits (Figure 5)

Figure 5 shows each poster (dots) and each LLM's mean with its 95% bootstrap interval (diamonds) against
the spec limit (dashed line).
- **Coverage (a):** Claude and GPT cluster at 89–100%. Llama spreads down to 33%.
- **Hallucination (b):** nearly every poster is at 0%. Only 4 of 66 exceed 5%, and three of these are
  Llama or Qwen.
- **Quality (c):** every LLM sits at 3 ("usable draft"). Only 7 of 67 posters reach 4: 5 from Claude and
  2 from GPT.

### 3.4 Gate decision and capability (Table 2)

**Table 2. Requirements, capability and cost per LLM** (primary judge GPT-4o; mean [95% bootstrap CI],
decision, Ppk [95% CI]).

| LLM | Workflow success ≥ 95% | Coverage ≥ 90% | Hallucination < 5% | Quality ≥ 4.0 | Yield: attempts meeting all four | Cost per usable poster | Decision |
|---|---|---|---|---|---|---|---|
| Claude Opus 5 | 19/23 = 83% (LB 65%) **Fail** | 95.8 [92.8, 98.8] **Pass**<br>Ppk 0.29 [0.11, 0.47] | 0.56 [0.09, 1.13] **Pass**<br>Ppk 1.23 [0.80, 1.66] | 3.26 [3.05, 3.47] **Fail**<br>Ppk -0.54 [-0.78, -0.31] | 4/23 = 17% [5, 39]; 0.56σ | $0.620 | **Reject** |
| GPT-5.6 Sol | 23/25 = 92% (LB 77%) **Inconclusive** | 92.3 [88.4, 95.7] **Inconclusive**<br>Ppk 0.08 [-0.06, 0.22] | 0.54 [0.00, 1.26] **Pass**<br>Ppk 0.97 [0.65, 1.30] | 3.09 [3.00, 3.22] **Fail**<br>Ppk -1.06 [-1.40, -0.72] | 0/24 = 0% [0, 14] | $0.340 | **Reject** |
| Llama 4 Maverick | 12/24 = 50% (LB 32%) **Fail** | 60.6 [50.9, 70.4] **Fail**<br>Ppk -0.54 [-0.83, -0.24] | 2.40 [0.00, 6.55] **Inconclusive**<br>Ppk 0.14 [-0.06, 0.34] | 2.58 [2.33, 2.83] **Fail**<br>Ppk -0.92 [-1.34, -0.49] | 0/24 = 0% [0, 14] | $0.011 | **Reject** |
| Qwen3-VL 235B | 13/24 = 54% (LB 36%) **Fail** | 86.9 [80.0, 93.2] **Inconclusive**<br>Ppk -0.08 [-0.26, 0.11] | 1.27 [0.25, 2.43] **Pass**<br>Ppk 0.59 [0.29, 0.89] | 2.92 [2.77, 3.00] **Fail**<br>Ppk -1.29 [-1.84, -0.75] | 0/24 = 0% [0, 14] | $0.035 | **Reject** |

Success differs by LLM: χ²(3) = 14.88, p = 0.002 (n = 96 valid trials, smallest expected count 6.9).

No LLM passes the gate, and the binding requirement is the same for all four: **quality**. Every quality
interval lies below 4.0, and every quality Ppk is negative, meaning the mean itself is on the wrong side
of the limit. Coverage capability is low even where the mean passes. Claude's Ppk of 0.29 means its
posters often fall one item short (6 of 19 below 90%). Mean hallucination passes for Claude, GPT and Qwen. Claude’s hallucination Ppk is 1.23 and GPT’s is
0.97; neither lower confidence bound establishes Ppk ≥ 1. These estimates rest on mostly-zero scores.
Taken together, only Claude produced any poster that met all four requirements (4 of 23 evaluable
attempts, a process sigma of about 0.6). The
other three LLMs produced none. The Gemini judge gives the same coverage and quality decisions for every LLM. It differs only on
hallucination: Llama passes and Qwen is inconclusive, the reverse of GPT-4o. All four LLMs are rejected
under both judges.

### 3.5 The measurement system: can we trust the judge? (Figure 6)

Before the judge's scores could be used as the measurement system, we checked them against blind human
scores. This is the measurement system analysis (MSA) step. The judge prompt was revised on P01–P03 and
then frozen, and P04–P05 were held out and scored by a human before any judge output existed (Figure 6).
On the unseen holdout, **GPT-4o met both quality targets**: weighted κ = 0.65 ≥ 0.60 and 100% of scores
within ±1 (target ≥ 90%). It matched the human's hallucination pass/fail call on 8 of 8 posters. Its
coverage ICC was 0.87. Gemini missed the quality and hallucination targets (κ = 0.45, 6/8), so it serves
only as a second check. Item-level coverage agreement fell short for both judges, which is a limitation.

### 3.6 Stability (Appendix Figure A2)

The I-MR chart of GPT-5.6 Sol coverage in run order shows no point outside the control limits
(x̄ = 92.3, σ_short = MR̄/1.128 = 8.06, LCL = 68.1; the UCL of 116 exceeds the 100% scale). Its Cpk from
σ_short (0.09) is close to its Ppk (0.08), which is what a stable process looks like. **GPT's coverage is
stable but not capable.** The process is predictable, but its mean sits only 2.3 points above the LSL.
Raising capability means moving the mean (making sure every checklist item reaches the poster), not
reducing special-cause variation.

---

## 4. Discussion and recommendation

1. **Keep Claude Opus 5 in production for now, and do not certify any replacement against the full gate.**
   No LLM meets the quality requirement, including the incumbent.
2. **Treat quality as a process problem, not a model problem.** Quality defects are the top Pareto bar and
   affect 74–100% of posters for every LLM. Changing the LLM will not fix them. The Improve phase should
   change the shared pipeline, guided by the defects the judge cites (missing conventional section
   headings, thin sections, unused space). Then rerun the gate.
3. **GPT-5.6 Sol is the replacement candidate to carry forward.** Relative to the incumbent, it showed no
   detected loss on any content CTQ, had the highest workflow success (92% vs 83%), and costs 45% less per
   usable poster ($0.34 vs $0.62). Its intervals still allow up to about 11 coverage points and 0.4 quality
   points of loss, so it needs the re-run, ideally with a predeclared non-inferiority margin.
4. **Llama 4 Maverick and Qwen3-VL are not viable yet**, despite costing 95–98% less. Half their attempts
   produce no poster, and their posters cover less key information. Fixing their pipeline failures is a
   prerequisite for any re-test.

## 5. Financial impact (inputs for the financial section)

Source: `financial_analysis/financial_impacts.R`, rerun 2026-12-03 on the v3 main papers (P06–P30). Its
outputs are in `financial_analysis/results_latex_v3/`. Prices are the gateway list prices of 2026-11-12,
including prompt-cache read/write rates. Every recomputed attempt cost matches the logged cost.

The 100 main attempts cost **$20.17** in generation (Claude $11.77, GPT $7.81, Qwen $0.45, Llama $0.13),
counting failed attempts and retries. The paired comparison resamples the 25 papers with replacement
(10,000 replicates, seed 5300), keeping all four LLMs' costs for a paper together. It gives the expected
saving per requested paper relative to Claude Opus 5 ($0.471 per paper):

| Switch from Claude to | Saving per requested paper (95% CI) | Cost reduction (95% CI) | Spend per successful poster | Break-even extra review time* |
|---|---|---|---|---|
| GPT-5.6 Sol (lead candidate) | $0.158 ($0.095–0.224) | 33.6% (23.7–42.1%) | $0.340 vs $0.620 | 13 s (8–19 s) |
| Qwen3-VL 235B | $0.453 ($0.378–0.529) | 96.2% (95.3–96.9%) | $0.035 | 38 s |
| Llama 4 Maverick | $0.466 ($0.388–0.543) | 98.9% (98.7–99.0%) | $0.011 | 39 s |

\*Extra human review per poster that would use up the API saving, at a $43.46/h wage proxy (BLS median
for technical writers, used for sensitivity only).

Counting the spend on failed attempts, a usable poster costs 45% less with GPT ($0.34 vs $0.62), or about
$280 saved per 1,000 usable posters. The saving is real but small in absolute terms. **Thirteen seconds of
extra human editing per requested paper would cancel the $0.158 saving per requested paper**, so the business case for a switch rests on GPT matching
Claude on quality and editing effort, not on token price. The open-weight LLMs save 96–99%, but half of
their attempts produce no poster and their posters cover less key information (Table 2). Their savings are
the value at stake if the Improve phase fixes their pipeline failures; they are not a saving available
today. These figures exclude judge costs, labor, credits and compute. They are expected averages for
similar papers at fixed prices, not an invoice forecast.

---

## 6. Implementation plan (template: GoLeanSixSigma via course site)

**Table 3. Implementation plan.** Responsible roles are listed; the team must assign named owners.

| # | Action item | Person responsible | Due date |
|---|---|---|---|
| 1 | Freeze the gate as v1.0: Paper2Poster commit + patch, prompt and config hashes, judge prompt `d68c41ba`, spec limits, `final_analysis.py`. Tag the repository. | Harness owner (name pending) | 2026-12-11 |
| 2 | Record the decision: keep Claude Opus 5; no replacement certified; GPT-5.6 Sol is the lead candidate. | Product owner / sponsor | 2026-12-11 |
| 3 | Log diagnosis completed on 2026-12-03: 24 figure-selection failures, one JSON-structure failure and one bullet-limit failure. Test one retry with error feedback at figure-selection validation; keep new runs separate from the frozen comparison. | Harness owner (name pending) | 2026-12-18 |
| 4 | Improve quality (the top Pareto defect) in the shared pipeline: conventional section headings, minimum section length, fill unused canvas. Verify on P01–P05 before the main papers. | Pipeline owner (name pending) | 2027-01-15 |
| 5 | Time one full validation run, including human review, to measure the charter's 4 h → 1 h goal. This has not been measured yet. | Analysis owner (name pending) | 2027-01-15 |
| 6 | Rerun the gate on Claude and GPT-5.6 Sol after step 4: 30 new papers, randomized run order, ≥ 59 attempts per LLM if the 95% success requirement must be demonstrable. | Harness owner (name pending) | 2027-02-05 |
| 7 | Recheck the judge on a new blind holdout (10% of posters) before the rerun counts. | QA owner (name pending) | 2027-02-05 |
| 8 | Go/no-go on switching to GPT-5.6 Sol (expected saving 45% per usable poster). Start the control plan (§7) on the deployed LLM. | Product owner / sponsor | 2027-02-12 |
| 9 | Write the SOP and runbook for any future LLM swap (one config change, then the gate). Train the team. | QA owner (name pending) | 2027-02-12 |

*Step-by-step description for the main text:*
- Steps 1–2 lock in what was learned, so later results stay comparable.
- Steps 3–4 attack the two largest Pareto bars that are within the team's control.
- Step 5 closes the gap in the charter's primary metric.
- Steps 6–7 re-verify with enough trials to actually pass the success requirement, using a judge checked
  on new data.
- Steps 8–9 turn the result into a decision and a repeatable procedure.

## 7. Control plan (template: GoLeanSixSigma monitoring plan map + monitoring and response plan)

**Figure 7** (`fig_monitoring_plan_map.png`) shows *who* measures *what* at each step:
1. The harness owner fixes the configuration (I1) and generates posters (P1 success, P2 cost).
2. The LLM judge scores every poster blind (O1–O3).
3. A human QA reviewer audits a random 10% and every near-limit poster (P3 judge–human agreement).
4. The product owner makes the gate decision and, after deployment, reviews the control charts each batch.

When any trigger point below is crossed, the dashed loop sends the process back to the harness owner, who
reacts and reruns the gate.

**Table A4. Monitoring and response plan.** Baseline limits come from the validation run. GPT-5.6 Sol
values are shown because it is the lead candidate; recompute them for whichever LLM is deployed.

| ID | Measure | I/P/O | Target | Data capture | Check frequency | Person responsible | Trigger point | Who responds | Reaction plan |
|---|---|---|---|---|---|---|---|---|---|
| I1 | Fixed configuration (P2P commit, patch, prompt, config and judge-prompt SHA-256) | I | Identical to the validated v1.0 hashes | `runs.csv` hash columns, checked automatically before each batch | Every batch | Harness owner | Any hash differs | Harness owner | Stop the batch; results are not comparable. Restore v1.0, or rerun the full gate. |
| I2 | LLM version / provider notice | I | Validated version in use | Provider deprecation notices; gateway model ID | Monthly | Product owner | Deprecation or version change announced | Harness owner | Rerun the full gate on the replacement before the retirement date. |
| P1 | Workflow success rate | P | ≥ 95% | p-chart per batch of 25 attempts; failure code per attempt | Every batch | Harness owner | Below the p-chart LCL (76% for GPT, p̄ = 0.92), or two batches in a row below 95% | Harness owner | Pareto the failure codes; fix the top cause; rerun the failed papers. |
| P2 | Cost per usable poster | P | ≤ validated baseline ($0.34 GPT) | `generation_cost` summed over attempts ÷ successes | Every batch | Product owner | Above the I-MR UCL on log cost, or a price-table change | Product owner | Update the price table and the financial analysis; check token growth. |
| P3 | Judge–human agreement | P | Quality κ ≥ 0.60, within ±1 ≥ 90%, hallucination pass/fail agreement ≥ 90% | Human scores on a random 10% plus all near-limit posters (coverage 80–100, quality 3.5–4.5) | Every batch (rolling last 20 audited) | QA owner | Any target missed on the rolling 20 | QA owner | Freeze the judge's scores; recalibrate on a new calibration set and validate on a new holdout. |
| O1 | Key-information coverage | O | ≥ 90% (all items) | Judge checklist per poster | Every poster; chart per batch | Harness owner | Poster below I-chart LCL (68%), or 8 in a row below the centerline (92%), or batch mean CI below 90 | QA owner | Human checks the missing items; if the pattern repeats, revise the Planner/Painter prompt and rerun. |
| O2 | Hallucination | O | < 5% of claims | Judge claim audit; flagged claims listed | Every poster | QA owner | Any poster ≥ 5%, or a failed claim audit | QA owner | Block the poster; a human verifies each flagged claim and corrects it before release. |
| O3 | Poster quality | O | ≥ 4.0 | Judge rubric score | Every poster; mean per batch | QA owner | Any poster < 4, or batch mean below 4.0 | QA owner | Route to human minor edit before release (today this is nearly every poster); feed the cited issues into Improve step 4. |

---

## 8. Limitations

1. **Blind key (verified).** The analysis machine used a copy of the private key that links poster codes to
   LLMs, rebuilt by matching each poster's paper and word count. A team member checked it against the original
   key from `src/blinder.py` on 2026-12-03: all 87 mappings match. The rebuilt dataset, report tables,
   figures and financial results reproduce exactly; one diagnostic model-sequence CSV differs only
   by floating-point roundoff below 10^-12 between machines. Blinding during judging was not affected.
2. **Pipeline failure mechanisms need a prospective fix.** All 26 v3 logs were inspected locally:
   13 duplicate figure selections, 11 nonexistent figure/table selections, one invalid Painter JSON
   structure and one excess-bullet response. These errors explain where generation stopped, but a
   proposed prompt/retry fix still needs a separately recorded validation run. The raw logs are
   Git-ignored; the per-run diagnosis and category counts are supplied with the analysis.
3. **Success requirement cannot be shown at this n.** With 25 trials even a perfect record gives a
   one-sided lower bound of 89%. At least 59 consecutive successes are needed.
4. **Survivor-only content measures.** Llama and Qwen have content scores for only 12–13 posters.
   Seven of the eight incomplete GPT-4o audits were repaired with 10-claim batches. P-TKBT/P10
   still has two unresolved claims after smaller-batch, individual and source-image checks, so
   hallucination has n = 66 of 67. Human adjudication is still needed for those two claims; the
   complete poster stays excluded from that measure until the audit is resolved.
5. **Discrete and skewed measures.** Coverage moves in 11-point steps, quality is in practice a 2/3/4
   scale, and hallucination is mostly 0%. The ANOVA results were confirmed with Kruskal–Wallis, and Ppk is
   descriptive for these measures.
6. **Judge validation is small.** The holdout had 8 posters from one human scorer, and item-level coverage
   agreement missed its target.
7. **Sequential papers and one generation per LLM per paper.** Model order within papers was randomized
   with seed 5300 (17 distinct orders across the 25 main papers), but papers were processed sequentially.
   There are no generation replicates, so the LLM × paper interaction cannot be separated from error.
8. **Charter metric not measured.** Validation hours (the 4 h → 1 h goal) were not timed.

## 9. References (methods only; add to the report's list)

- Bissell, A. F. (1990). How reliable is your capability index? *Journal of the Royal Statistical Society, Series C (Applied Statistics)*, 39(3), 331–340.
- Clopper, C. J., & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, 26(4), 404–413.
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.
- Fraser, T. (n.d.). *SIGMA: Quality and reliability engineering in R and Python* (chapters: Design of Experiments; Factorial Design and Interaction Effects; Multivariate Regression; Statistical Process Control; Indices and Confidence Intervals for Statistical Process Control). Cornell University. https://timothyfraser.com/sigma/
- GoLeanSixSigma. (n.d.). *Implementation plan* and *Monitoring plan / control plan* templates (as adapted for SYSEN 5300).
- Montgomery, D. C. (2017). *Design and analysis of experiments* (9th ed.). Wiley.
- Montgomery, D. C. (2019). *Introduction to statistical quality control* (8th ed.). Wiley.
- Self, S. G., & Liang, K.-Y. (1987). Asymptotic properties of maximum likelihood estimators and likelihood ratio tests under nonstandard conditions. *Journal of the American Statistical Association*, 82(398), 605–610.

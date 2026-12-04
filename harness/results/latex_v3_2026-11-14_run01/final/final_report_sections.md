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
| Equations, R², F, and "better than the intercept-only model" | Equations 1–9. Table 1 gives R² and the F test against the intercept-only model; adjusted R² is in Table A1 |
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
| Table 2 | (a) Mean decisions and Ppk; (b) poster conformance, yield and cost per poster | Analyze: the gate decision |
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
| Eight incomplete main GPT-4o audits | Seven repaired; P-TKBT/P10 has two unresolved claims in `claims_needing_human_review.csv`, **not yet adjudicated by a human**, so its hallucination score stays missing; hallucination n = 66 of 67 |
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
| The workflow runs without manual rescue | Workflow success: a poster is produced without error (0/1) | LSL 95% of attempts | Charter: at most 1 in 20 runs needs a re-run or manual fix. |
| Cost to the business | Generation cost (USD) and latency (s) | none (reported) | Decision inputs, not quality requirements |

**The coverage, hallucination and quality limits apply to every poster**, because each poster goes to a
reader on its own. We therefore report each requirement at three levels, from weakest to strongest:

1. **Mean decision:** is the LLM's *average* on the right side of the limit? This is necessary but not
   sufficient: an LLM can pass on average while many of its posters fail.
2. **Poster conformance:** what share of the LLM's posters meet the limit?
3. **End-to-end yield:** what share of *valid attempts* produced a poster that meets all four requirements?
   Failed runs count as defects here, so this is performance over all assigned papers, not only over the
   posters that were produced.

An LLM could be certified only if the mean decisions pass *and* yield is high. Here the mean decisions
already reject every LLM (§3.4), so the stricter levels are reported to show how far each LLM is from the goal.

### 2.3 Model: does the LLM change each outcome?

We ask one question per outcome: *do the four LLMs give different average results?* Following the course
(Fraser, n.d., *Design of Experiments*), we answer it with ANOVA. We start from the simplest model and add
one term at a time, keeping a term only if it clearly improves the fit.

| Step | Model | Equation |
|---|---|---|
| M0 | Overall average only | y = μ + ε |
| M1 | + which LLM made the poster (one-way ANOVA) | Equation 1 |
| M2 | + which paper it came from (two-way ANOVA) | Equation 2 |
| M3 | Paper as a random effect instead (mixed model) | Equation 3 |

$$y_{jk} = \mu + \tau_j + \varepsilon_{jk} \tag{1}$$

$$y_{jk} = \mu + \tau_j + \beta_k + \varepsilon_{jk} \tag{2}$$

$$y_{jk} = \mu + \tau_j + b_k + \varepsilon_{jk}, \qquad b_k \sim N(0, \sigma_b^2) \tag{3}$$

Here y_jk is the score of LLM *j* on paper *k*, τ_j is how far LLM *j* is from Claude (τ = 0 for
Claude), β_k (or b_k) is how much paper *k* raises or lowers every LLM's score, and ε is random error.
The intercept μ means something slightly different in each model:
- **M0:** μ is the overall average of all posters.
- **M1:** μ is Claude Opus 5's average, because Claude is the benchmark (reference level).
- **M2:** the paper effects are coded to sum to zero, so μ is Claude's average on an average paper.
- **M3:** the paper effects average zero, so μ is Claude's expected score on a typical paper.
 Cost and latency are analysed as log10 values,
because the LLMs' costs differ by about a factor of 100.

Three tests decide between the models:

- **Is the model better than the overall average alone?** The F test compares the variance the model
  explains with the variance left over. R² is the share explained.

$$R^2 = 1 - \frac{SSE}{SST}, \qquad F = \frac{(SST - SSE)/p}{SSE/(n - p - 1)} \tag{4}$$

- **Does adding the paper help (M1 → M2)?** This is the nested F test (Fraser, n.d., *Factorial Design*;
  Montgomery, 2017). It checks whether the drop in leftover error is larger than chance:

$$F = \frac{(SSE_{M1} - SSE_{M2}) / (df_{M1} - df_{M2})}{SSE_{M2} / df_{M2}} \tag{5}$$

- **Does a mixed model help (M1 → M3)?** This is the likelihood-ratio test, LR = 2(ℓ_M3 − ℓ_M1), where ℓ
  is the log-likelihood. Its p-value is halved because a variance cannot be negative (Self & Liang, 1987).

**Rule:** keep the paper term only if Equation 5 gives p < 0.05.

**Checks:** because quality takes only a few values and hallucination is mostly 0%, we repeated every test
with the Kruskal–Wallis rank test, which does not assume normal data. We also reran it with the second
judge (Gemini).

**Workflow success** is yes/no, so we compared LLMs with a χ² test. For each LLM we computed an exact
one-sided 95% bound on its success rate (Clopper & Pearson, 1934). It passes if the lower bound is at
least 95% and fails if the upper bound is below 95%.

### 2.4 Process capability (Ppk)

A capability index measures *how far the average is from the spec limit, in units of three standard
deviations* (Fraser, n.d., *Indices and Confidence Intervals for SPC*; Montgomery, 2019). Our limits are
one-sided, so:

$$P_{pk} = \frac{\bar{x} - LSL}{3s} \;\;\text{(coverage, quality)}, \qquad P_{pk} = \frac{USL - \bar{x}}{3s} \;\;\text{(hallucination)} \tag{6}$$

- **Ppk ≥ 1.33:** capable (the usual industry target).
- **Ppk = 1:** the limit is 3 standard deviations from the average. With normal data, about 0.13% of
  posters would miss it.
- **0 < Ppk < 1:** a noticeable share of posters miss the limit.
- **Ppk < 0:** the average itself misses the limit.

Cpk is the same formula, but it uses the short-term spread from a control chart instead of the overall
standard deviation s:

$$C_{pk} = \frac{\bar{x} - LSL}{3\,\sigma_{short}} \;\;\text{or}\;\; \frac{USL - \bar{x}}{3\,\sigma_{short}}, \qquad \sigma_{short} = \frac{\overline{MR}}{1.128} \tag{7}$$

The course uses Cpk only for processes already shown to be stable. We have one run per LLM, so we report
Ppk. Its 95% interval uses Bissell's normal approximation (Bissell, 1990), written so the standard error
stays positive when Ppk is zero or negative. It assumes roughly normal data:

$$SE = \sqrt{\frac{P_{pk}^2}{2(n-1)} + \frac{1}{9\,n}}, \qquad P_{pk} \pm 1.96\,SE \tag{8}$$

**Ppk does not decide pass or fail.** It assumes roughly normal data, which does not hold for
hallucination (mostly 0%). The mean decision (level 1 in §2.2) uses a 95% bootstrap interval of each
LLM's average:
- **Pass:** the whole interval is on the right side of the limit.
- **Fail:** the whole interval is on the wrong side.
- **Inconclusive:** otherwise.

The bootstrap used 2,000 resamples (Efron & Tibshirani, 1993).

**Yield** (level 3) is the share of valid attempts that meet all four requirements. A failed run counts as
a defect. A poster that fails any scored requirement is a defect even if another score is missing; a poster
would count as *unknown* (left out) only if it passed everything scored and a score was missing. That did
not happen, so every valid attempt is in the yield. Process sigma converts yield to the Six Sigma scale:
Z = Φ⁻¹(yield) + 1.5 (Montgomery, 2019).

### 2.5 Control charts

The control plan uses an individuals and moving-range (I-MR) chart (Fraser, n.d., *Statistical Process
Control*). A point outside these limits signals that something has changed:

$$\text{limits} = \bar{x} \pm 3\,\frac{\overline{MR}}{1.128}, \qquad \text{MR upper limit} = 3.267\,\overline{MR} \tag{9}$$

Workflow success per batch of n attempts uses a p-chart, with limits p̄ ± 3√(p̄(1 − p̄)/n).

---

## 3. Results

### 3.1 The LLM matters for coverage, quality, cost and latency; no difference found for hallucination (Table 1)

**Table 1. Model table.** The top rows show each LLM's difference from Claude (standard error in
brackets). Cost and latency are on the log10 scale. * p < .05, ** p < .01, *** p < .001.

| | Coverage (%) | Quality (1–5) | Hallucination (%) | log10 cost | log10 latency |
|---|---|---|---|---|---|
| Claude Opus 5 (intercept) | 95.83*** (2.66) | 3.263*** (0.088) | 0.56 (0.69) | −0.341*** (0.021) | 2.289*** (0.034) |
| GPT-5.6 Sol | −3.56 (3.59) | −0.176 (0.119) | −0.01 (0.94) | −0.172*** (0.027) | −0.079 (0.046) |
| Llama 4 Maverick | −35.18*** (4.27) | −0.680*** (0.142) | +1.84 (1.11) | −1.897*** (0.033) | −0.352*** (0.055) |
| Qwen3-VL 235B | −8.97* (4.17) | −0.340* (0.139) | +0.71 (1.08) | −1.350*** (0.033) | −0.110 (0.055) |
| **Final model** | one-way ANOVA | one-way ANOVA | one-way ANOVA | two-way ANOVA | two-way ANOVA |
| Posters | 67 | 67 | 66 | 67 | 67 |
| R² | 0.55 | 0.28 | 0.05 | 0.99 | 0.76 |
| F vs average only | 25.97, p < .001 | 8.16, p < .001 | 1.20, p = .32 | 222.87, p < .001 | 4.61, p < .001 |
| Add paper (nested F) | p = .12 | p = .53 | p = .84 | **p < .001** | **p = .007** |
| Mixed model (LR test) | p = .036 | p = .46 | p = 1.00 | p < .001 | p = .002 |
| Log-likelihood M0 / M1 / M2 / M3 | −284 / −257 / −235 / −256 | −40 / −29 / −14 / −29 | −166 / −164 / −153 / −164 | −80 / 36 / 89 / 51 | 7 / 25 / 55 / 29 |

*Which model we kept, and why.*
- Adding the LLM improves the fit for every outcome except hallucination.
- Adding the paper helps only for **cost and latency**: longer papers cost more and take longer for every
  LLM. For those two outcomes the two-way ANOVA is the final model.
- For the three content outcomes the paper adds nothing (p = .12–.84), so the simpler **one-way ANOVA** is
  the final model.
- The mixed model changes no conclusion. For coverage its test is borderline (p = .036), but the LLM
  estimates move by less than 1 point. We therefore do not need it.

*What the results say.*
- **Llama** covers 35 points less key information than Claude and scores 0.68 lower on quality (both
  p < .001).
- **Qwen** covers 9 points less (p = .03) and scores 0.34 lower on quality (p = .02).
- **GPT-5.6 Sol** is not significantly different from Claude on any content measure. Its 95% intervals
  (coverage −10.7 to +3.6 points, quality −0.41 to +0.06) still allow a small loss, so this is not proof
  that GPT is as good as Claude.
- **Hallucination:** no difference between LLMs was found (p = .32). That does not prove they are equal.
- **Cost**, relative to Claude:
  - GPT costs 33% less per poster (95% CI 24–41% less).
  - Qwen costs 4.5% of Claude's cost, and Llama 1.3%.
- **Speed:** Llama is about 56% faster than Claude. GPT and Qwen are not significantly faster.
- **Checks:** the Kruskal–Wallis test and the second judge (Gemini) give the same conclusions.

*Does dropping the paper block bias the content results?* The design is blocked, and content scores exist
only for posters that were produced, so the data are unbalanced: Llama and Qwen have scores on only 12–13
of the 25 papers. If those surviving papers were easier, comparing averages (M1) would flatter them. We
checked this two ways (`blocked_sensitivity.csv`):
- **Keeping the paper block (M2)** compares each LLM with Claude on the same papers. The LLM effect is
  unchanged: coverage F(3,39) = 26.6, quality F(3,39) = 8.7 (both p < .001), hallucination p = .67. The
  within-paper gaps are slightly *larger*: Llama −35.7 coverage points and −0.77 quality; Qwen −10.4 and
  −0.41 (p = .02 and .01); GPT −3.7 and −0.21 (p = .29 and .11).
- **Claude's and GPT's scores** on the papers Llama or Qwen completed are close to their scores on the papers
  those LLMs failed (coverage 91–96% in both groups). The surviving papers were not easier for coverage.

So the one-way ANOVA is the final model by the selection rule, and the blocked model confirms it.

### 3.2 Where the defects come from (Figure 4)

![Figure 4. (a) Workflow success with one-sided 95% lower bounds; (b) Pareto of requirement defects](figures/fig_success_pareto.png)

**Figure 4.** (a) Workflow success per LLM; error bars are one-sided 95% lower bounds and the dashed line is
the 95% target. (b) Pareto of requirement defects across the 96 valid attempts.

Workflow success differs by LLM (χ²(3) = 14.88, p = .002; Figure 4a).
- **GPT-5.6 Sol** succeeded most often (23/25, 92%). That is still *inconclusive* against the 95% target,
  because proving 95% needs at least 59 successes in a row; even 25/25 would only prove 89%.
- **Claude** (19/23), **Llama** (12/24) and **Qwen** (13/24) fail the target. Most of Llama's and Qwen's
  failures are pipeline errors that produce no poster (23 of the 26).

The run logs explain all 26 pipeline failures (`pipeline_failures.csv`):

| Cause | Failures |
|---|---|
| Picked the same figure twice | 13 |
| Picked a figure or table that does not exist | 11 |
| Invalid JSON from the Painter step | 1 |
| Too many bullets from the Painter step | 1 |

So 24 of the 26 failures happen when the LLM chooses figures. The logs show where the run stopped, not
why the LLM made the mistake.

Figure 4b is a Pareto chart of every way an attempt missed a requirement. It shows which defect a
process owner should address first:

| Defect | Count | Cumulative share |
|---|---|---|
| Quality below 4.0 | 60 | 46% |
| Coverage below 90% | 37 | 75% |
| Pipeline failure | 26 | 95% |
| Hallucination at or above 5% | 4 | |
| Text overflow | 3 | |

Quality defects hit 74–100% of every LLM's posters, including Claude's: Claude 14/19, GPT 21/23,
Llama 12/12, Qwen 13/13. This suggests a weakness in the shared poster pipeline. The LLM still matters:
quality differs significantly between LLMs (Table 1, p < .001), mainly because Llama and Qwen score lower.

### 3.3 Content outcomes against the limits (Figure 5)

![Figure 5. Coverage, hallucination and quality by LLM against the spec limits](figures/fig_content_vs_limits.png)

**Figure 5.** Each poster (dots), each LLM's average with its 95% interval (diamonds), and the spec limit
(dashed line).
- **Coverage:** Claude and GPT sit at 89–100%. Llama drops as low as 33%.
- **Hallucination:** almost every poster is at 0%. Only 4 of 66 are above 5%.
- **Quality:**
  - Most posters score 3 ("usable draft"), and Llama's average is 2.6.
  - Only 7 of 67 posters reach 4: 5 from Claude and 2 from GPT.

### 3.4 Gate decision and capability (Table 2)

**Table 2a. Mean decisions and capability.** Average [95% bootstrap interval], decision, and Ppk [95%
interval]. Primary judge: GPT-4o.

| LLM | Workflow success ≥ 95% | Mean coverage ≥ 90% | Mean hallucination < 5% | Mean quality ≥ 4.0 | Decision |
|---|---|---|---|---|---|
| Claude Opus 5 | 19/23 = 83% (LB 65%) **Fail** | 95.8 [92.8, 98.8] **Pass**; Ppk 0.29 [0.11, 0.47] | 0.56 [0.09, 1.13] **Pass**; Ppk 1.23 [0.80, 1.66] | 3.26 [3.05, 3.47] **Fail**; Ppk −0.54 [−0.78, −0.31] | **Reject** |
| GPT-5.6 Sol | 23/25 = 92% (LB 77%) **Inconclusive** | 92.3 [88.4, 95.7] **Inconclusive**; Ppk 0.08 [−0.06, 0.22] | 0.54 [0.00, 1.26] **Pass**; Ppk 0.97 [0.65, 1.30] | 3.09 [3.00, 3.22] **Fail**; Ppk −1.06 [−1.40, −0.72] | **Reject** |
| Llama 4 Maverick | 12/24 = 50% (LB 32%) **Fail** | 60.6 [50.9, 70.4] **Fail**; Ppk −0.54 [−0.83, −0.24] | 2.40 [0.00, 6.55] **Inconclusive**; Ppk 0.14 [−0.06, 0.34] | 2.58 [2.33, 2.83] **Fail**; Ppk −0.92 [−1.34, −0.49] | **Reject** |
| Qwen3-VL 235B | 13/24 = 54% (LB 36%) **Fail** | 86.9 [80.0, 93.2] **Inconclusive**; Ppk −0.08 [−0.26, 0.11] | 1.27 [0.25, 2.43] **Pass**; Ppk 0.59 [0.29, 0.89] | 2.92 [2.77, 3.00] **Fail**; Ppk −1.29 [−1.84, −0.75] | **Reject** |

**Table 2b. Poster conformance, yield and cost.** Conformance counts posters that were produced. Yield
counts all valid attempts, with failed runs as defects. Cost includes the spend on failed attempts.

| LLM | Posters with coverage ≥ 90% | Posters with hallucination < 5% | Posters with quality ≥ 4 | Yield: valid attempts meeting all four [95% CI] | Cost per successfully generated poster | Cost per poster meeting all four |
|---|---|---|---|---|---|---|
| Claude Opus 5 | 13/19 | 19/19 | 5/19 | 4/23 = 17% [5, 39]; 0.56σ | $0.620 | $2.94 |
| GPT-5.6 Sol | 12/23 | 21/22 | 2/23 | 0/25 = 0% [0, 14] | $0.340 | undefined (none) |
| Llama 4 Maverick | 0/12 | 10/12 | 0/12 | 0/24 = 0% [0, 14] | $0.011 | undefined (none) |
| Qwen3-VL 235B | 5/13 | 12/13 | 0/13 | 0/24 = 0% [0, 14] | $0.035 | undefined (none) |

- **No LLM passes, and quality is the reason for all four.** Every quality interval is below 4.0, and every
  quality Ppk is negative: the average itself misses the limit.
- **Coverage** passes on average for Claude, but its Ppk (0.29) is low, because 6 of its 19 posters miss
  one checklist item.
- **Hallucination** passes on average for Claude, GPT and Qwen. Claude's Ppk is 1.23 and GPT's is 0.97,
  but neither interval's lower end reaches 1, so capability is not shown. These scores are also mostly 0%.
- **Passing on average is not the same as conforming poster by poster.** Claude passes coverage on average,
  yet only 13 of its 19 posters reach 90%. Across all valid attempts (failed runs included), a poster with
  coverage ≥ 90% came from 13/23 Claude attempts (57%), 12/25 GPT (48%), 5/24 Qwen (21%) and 0/24 Llama.
- **Only Claude** made any poster that met all four requirements (4 of 23 valid attempts, 17%, about 0.6
  sigma). The other LLMs made none. GPT's yield counts all 25 attempts: its one poster without a
  hallucination score (P-TKBT) scored 3 on quality, so it fails regardless of that score.
- **Cost per poster meeting all four** is $2.94 for Claude and *undefined* for the others, because none of
  their posters qualified. The $0.62 and $0.34 figures are cost per *successfully generated* poster.
- **The Gemini judge** gives the same coverage and quality decisions. It differs only on hallucination
  (Llama passes and Qwen is inconclusive, the reverse of GPT-4o). All four LLMs are rejected under both
  judges.

### 3.5 Can we trust the judge? (Figure 6)

![Figure 6. Judge vs blind human quality scores, before and after calibration and on the unseen holdout](../report_figures/fig_judge_calibration_v3.png)

**Figure 6.** Judge quality scores against blind human scores. The diagonal is perfect agreement, and the
shaded band is within ±1.

This is our measurement system check. We revised the judge prompt on P01–P03 and then froze it. A human
scored P04–P05 blind before the judge saw them. On that unseen holdout, GPT-4o met all three quality and
hallucination targets; item-level coverage agreement missed its target:

| Check | Target | GPT-4o result |
|---|---|---|
| Quality agreement (weighted κ) | ≥ 0.60 | 0.65 |
| Quality scores within ±1 of the human | ≥ 90% | 100% |
| Hallucination pass/fail matches the human | ≥ 90% | 8/8 posters |
| Coverage agreement (ICC) | | 0.87 |

Gemini missed the quality and hallucination targets (κ = 0.45, 6/8 posters), so it is only a second check.
Neither judge met the item-by-item coverage target, so coverage scores are reliable as poster totals
(ICC 0.87) but less so for individual checklist items.

### 3.6 Is the process stable? (Appendix Figure A2)

![Figure A2. I-MR chart of GPT-5.6 Sol coverage in run order](figures/fig_imr_coverage.png)

**Figure A2 (appendix).** Individuals and moving-range chart of GPT-5.6 Sol coverage in run order.

The I-MR chart of GPT-5.6 Sol's coverage, in run order, has no point outside its control limits
(average 92.3, lower limit 68.1). Its Cpk (0.09) is almost the same as its Ppk (0.08), which is what a
stable process looks like. **GPT's coverage is stable but not capable.** It is predictable, but its average
is only 2.3 points above the limit. Improving it means raising the average (getting every checklist item
onto the poster), not removing unusual variation.

---

## 4. Discussion and recommendation

1. **Keep Claude Opus 5 in production for now, and do not certify any replacement against the full gate.**
   No LLM meets the quality requirement, including the incumbent.
2. **Quality needs a pipeline fix as well as the right LLM.** Quality defects are the top Pareto bar and
   affect 74–100% of posters for every LLM, which suggests a shared pipeline weakness. The LLM also
   matters (Table 1): Llama and Qwen score significantly lower. Switching among the tested LLMs cannot
   reach the 4.0 limit alone. The recommended next step for the process owner is to change the shared
   pipeline, guided by the defects the judge cites (missing conventional section headings, thin sections,
   unused space), and then rerun the gate.
3. **GPT-5.6 Sol is the replacement candidate to carry forward.** Relative to the incumbent, it showed no
   detected loss on any content CTQ, had the highest workflow success (92% vs 83%), and costs 45% less per
   successfully generated poster ($0.34 vs $0.62). None of its posters met all four requirements, so a
   cost per fully conforming poster cannot be computed for it yet. Its intervals still allow up to about 11 coverage points and 0.4 quality
   points of loss, so it needs the re-run, ideally with a predeclared non-inferiority margin.
4. **Llama 4 Maverick and Qwen3-VL are not viable yet**, despite costing 96–99% less. Half their attempts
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

![Figure A3. Generation cost per poster by LLM (log scale)](figures/fig_cost.png)

**Figure A3 (appendix).** Cost of each successfully generated poster (log scale). The label above each LLM is all spend, failed attempts included, divided by the posters generated.

\*Extra human review per poster that would use up the API saving, at a $43.46/h wage proxy (BLS median
for technical writers, used for sensitivity only).

The two cost comparisons answer different questions and are compatible. Per requested paper, GPT saves
$0.158 (33.6%). Per successfully generated poster, counting the spend on failed attempts, GPT costs 45%
less ($0.34 vs $0.62), because it also completes a larger share of its attempts. Neither is a cost per
*fully conforming* poster: only Claude produced any ($2.94 each), so that comparison is undefined for GPT.
The saving is real but small in absolute terms. **Thirteen seconds of
extra human editing per requested paper would cancel the $0.158 saving per requested paper**, so the business case for a switch rests on GPT matching
Claude on quality and editing effort, not on token price. The open-weight LLMs save 96–99%, but half of
their attempts produce no poster and their posters cover less key information (Table 2). Their savings are
the value at stake if the Improve phase fixes their pipeline failures; they are not a saving available
today. These figures exclude judge costs, labor, credits and compute. They are expected averages for
similar papers at fixed prices, not an invoice forecast. Because manual validation time was not measured
(§8), this is a **conditional API-cost comparison, not yet evidence that switching lowers total operating
cost**.

---

## 6. Implementation plan (template: GoLeanSixSigma via course site)

**Table 3. Implementation plan.** This is the recommended hand-off to the process owner: the project ends at
the gate decision, and the team does not carry out these steps itself. Responsible roles are listed; the
process owner assigns named people.

| # | Action item | Person responsible | Due date |
|---|---|---|---|
| 1 | Freeze the gate as v1.0: Paper2Poster commit + patch, prompt and config hashes, judge prompt `d68c41ba`, spec limits, `final_analysis.py`. Tag the repository. | Harness owner (name pending) | 2026-12-11 |
| 2 | Record the decision: keep Claude Opus 5; no replacement certified; GPT-5.6 Sol is the lead candidate. | Product owner / sponsor | 2026-12-11 |
| 3 | Log diagnosis completed on 2026-12-03: 24 figure-selection failures, one JSON-structure failure and one bullet-limit failure. Test one retry with error feedback at figure-selection validation; keep new runs separate from the frozen comparison. | Harness owner (name pending) | 2026-12-18 |
| 4 | Improve quality (the top Pareto defect) in the shared pipeline: conventional section headings, minimum section length, fill unused canvas. Verify on P01–P05 before the main papers. | Pipeline owner (name pending) | 2027-01-15 |
| 5 | Time one full validation run, including human review, to measure the charter's 4 h → 1 h goal. This has not been measured yet. | Analysis owner (name pending) | 2027-01-15 |
| 6 | Rerun the gate on Claude and GPT-5.6 Sol after step 4: 30 new papers, randomized run order, ≥ 59 attempts per LLM if the 95% success requirement must be demonstrable. | Harness owner (name pending) | 2027-02-05 |
| 7 | Recheck the judge on a new blind holdout (10% of posters) before the rerun counts. | QA owner (name pending) | 2027-02-05 |
| 8 | Go/no-go on switching to GPT-5.6 Sol (expected API saving 45% per successfully generated poster; confirm with measured review time). Start the control plan (§7) on the deployed LLM. | Product owner / sponsor | 2027-02-12 |
| 9 | Write the SOP and runbook for any future LLM swap (one config change, then the gate). Train the team. | QA owner (name pending) | 2027-02-12 |

*Step-by-step description for the main text:*
- Steps 1–2 lock in what was learned, so later results stay comparable.
- Steps 3–4 attack the two largest Pareto bars that are within the team's control.
- Step 5 closes the gap in the charter's primary metric.
- Steps 6–7 re-verify with enough trials to actually pass the success requirement, using a judge checked
  on new data.
- Steps 8–9 turn the result into a decision and a repeatable procedure.

## 7. Control plan (template: GoLeanSixSigma monitoring plan map + monitoring and response plan)

![Figure 7. Control plan: monitoring plan map](figures/fig_monitoring_plan_map.png)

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
| P2 | Cost per successfully generated poster | P | ≤ validated baseline ($0.34 GPT) | `generation_cost` summed over attempts ÷ successes | Every batch | Product owner | Above the I-MR UCL on log cost, or a price-table change | Product owner | Update the price table and the financial analysis; check token growth. |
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
4. **Content scores exist only for posters that were produced.** Llama and Qwen have content scores for only
   12–13 of 25 papers, so their content averages are *conditional on completing a poster*. Overall
   performance across all assigned papers is the yield (Table 2b), which counts failed runs as defects. The
   paper-blocked sensitivity model gives the same conclusions (§3.1), but a model that fails on harder
   papers could still look better than it is. Separately, P-TKBT/P10's hallucination audit is **not
   complete**: GPT-4o returned no verdict on two of its 56 claims, and no human has adjudicated them yet.
   The poster stays missing for the hallucination measure (n = 66 of 67) rather than being scored as 0%.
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

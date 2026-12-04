# Final report: methodology, results, conclusions and limitations (latex-v3, 30 papers)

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
| "ANOVA is enough; the linear mixed model looks overpowered" | The analysis model is the **two-way ANOVA** (LLM + paper block), which matches the blocked design. One-way ANOVA and the mixed model appear only in the model-building sequence (§2.3) |
| Model table: simplest model, then add one thing at a time | Table 1: M0 intercept only → M1 + LLM → M2 + paper block → M3 random paper |
| Benchmark model as the intercept | Claude Opus 5 (the incumbent frontier model) is the reference level |
| Report the likelihoods and the LR test | Table 1 gives the log-likelihood of M0–M3 and the LR statistic with its p-value for M3 vs M1 |
| Equations, R², F, and "better than the intercept-only model" | Equations 1–9. Table 1 gives R² and the F test against the intercept-only model; adjusted R² is in Table A1 |
| Capability index: equations, source, spec-limit rationale, plain explanation | §2.2 justifies the limits, §2.4 gives Equations 6–8, citing Fraser (n.d.), Montgomery (2019) and Bissell (1990) |

### 0.1 Exhibit plan (8 in the main text)

The implementation plan and control plan are not part of this report. We suggest putting the **charter and
research design form in the appendix**, because both are forms rather than evidence.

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

Appendix: A1 full model table (`model_table_full.md`), A2 I-MR baseline chart (`fig_imr_coverage.png`),
A3 cost per poster (`fig_cost.png`), the price table, the charter, the research design form and the code.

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
| Judge holdout validation | GPT-4o passed its predefined checks for quality only; coverage and hallucination results are provisional and the deviation is disclosed (§3.5) |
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
judge manifest. GPT-4o is the primary judge: on the holdout it passed the predefined quality checks, but not all the
coverage and hallucination checks (§3.5). Gemini 3.5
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
| Poster states the paper's key information | Coverage: % of the applicable checklist items shown correctly (9 items, or 8 when one does not apply) | LSL 90% | A poster exists to carry the paper's key facts. One missing item already gives 88.9% (or 87.5% with 8 items), so **LSL 90% means every applicable item must be present**. We kept the charter limit and state this reading openly. 16 of 67 posters missed by exactly one item. |
| Poster does not misstate the paper | Hallucination: % of the poster's claims that the paper does not support | Below 5% (exactly 5% fails) | Charter: fewer than 1 unsupported claim in 20. In a typical 40-claim poster at most 1 unsupported claim is allowed (2 of 40 is exactly 5% and fails). Above this, a reader is likely to meet an unsupported claim on every poster. |
| Poster can be presented with light editing | Quality: 1–5 rubric score | LSL 4.0 | On the rubric, 4 means "presentable with minor edits" and 3 means "usable draft, several issues". The point of automation is a poster that needs only minor edits. |
| The workflow runs without manual rescue | Workflow success: a poster is produced without error (0/1) | LSL 95% of attempts | Charter: at most 1 in 20 runs needs a re-run or manual fix. |
| Cost to the business | Generation cost (USD) and latency (s) | none (reported) | Decision inputs, not quality requirements |

**The coverage, hallucination and quality limits apply to every poster**, because each poster goes to a
reader on its own. We therefore report each requirement at three levels, from weakest to strongest:

1. **Mean decision:** is the LLM's *average* on the right side of the limit? An LLM can pass on average
   while many of its posters fail.
2. **Poster conformance:** what share of the LLM's posters meet the limit?
3. **End-to-end yield:** what share of *valid attempts* produced a poster that meets all four requirements?
   Failed runs count as defects, so this is performance over all assigned papers, not only over the
   posters that were produced.

The predefined acceptance gate (`spec/06_acceptance_gate.md`) uses level 1 and workflow success only: an
LLM is accepted if all four requirements pass, rejected if any fails, and otherwise not yet decided.
Neither the charter nor the gate sets a target for poster conformance or yield, and we do not add one
after seeing the data. Levels 2 and 3 are reported to show how far each LLM is from producing posters
that meet every requirement. Whether future gates should include a yield target is a decision for the
sponsor.

### 2.3 Model: does the LLM change each outcome?

We ask one question per outcome: *do the four LLMs give different average results?* Following the course
(Fraser, n.d., *Design of Experiments*), we answer it with ANOVA. We start from the simplest model and add
one term at a time, reporting how much each step improves the fit.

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

Cost and latency are analysed as log10 values, because the LLMs' costs differ by about a factor of 100.
All four models are fitted by maximum likelihood to the same posters, so their log-likelihoods can be
compared.

Three tests compare the models:

- **Is the model better than the overall average alone?** The F test compares the variance the model
  explains with the variance left over. R² is the share explained.

$$R^2 = 1 - \frac{SSE}{SST}, \qquad F = \frac{(SST - SSE)/p}{SSE/(n - p - 1)} \tag{4}$$

- **How much does adding the paper help (M1 → M2)?** This is the nested F test (Fraser, n.d., *Factorial
  Design*; Montgomery, 2017). It checks whether the drop in leftover error is larger than chance:

$$F = \frac{(SSE_{M1} - SSE_{M2}) / (df_{M1} - df_{M2})}{SSE_{M2} / df_{M2}} \tag{5}$$

- **Does a mixed model help (M1 → M3)?** This is the likelihood-ratio test, LR = 2(ℓ_M3 − ℓ_M1), where ℓ
  is the log-likelihood. Its p-value is halved because a variance cannot be negative (Self & Liang, 1987).

**Analysis model: M2, the two-way ANOVA, for every outcome.** Each paper was given to all four LLMs, so
the paper is a block of the design. In a blocked design the block stays in the model whatever its
significance, because it is part of how the data were collected (Montgomery, 2017, ch. 4). Keeping it
also compares each LLM with Claude on the same papers. That matters here because Llama and Qwen produced
posters for only about half the papers. The LLM effect is tested with its F given the paper. The nested F
(Equation 5) is reported to show how much the papers differ; it is not used to drop the block. The mixed
model (M3) is shown only to check whether treating the paper as random would change anything.

**Planned comparisons.** Each outcome has three planned comparisons with the benchmark (each LLM vs
Claude). Their p-values are Holm-adjusted (Holm, 1979). We do not adjust across the five outcomes,
because each answers a separate question.

**Checks.** Quality takes only a few values and hallucination is mostly 0%, so we also ran:
- Levene's test for equal variances (Levene, 1960).
- The one-way comparison with heteroscedasticity-robust (HC3) standard errors (MacKinnon & White, 1985).
- The Kruskal–Wallis rank test (Kruskal & Wallis, 1952), which drops the normality assumption but
  ignores the paper block, so it checks the distributional assumption only.
- The second judge (Gemini).

**Workflow success** is yes/no and paired by paper, so we compared the LLMs with Cochran's Q test, the
blocked test for a yes/no outcome (Cochran, 1950). It uses the 23 papers where all four attempts were
valid; the budget failures removed two papers. The χ² test, which treats the 96 attempts as independent,
is shown for comparison. For each LLM we computed an exact one-sided 95% bound on its success rate
(Clopper & Pearson, 1934). It passes if the lower bound is at least 95% and fails if the upper bound is
below 95%.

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

**Ppk does not decide pass or fail.** It assumes roughly normal data. Coverage and quality take only a few
values and hallucination is mostly 0%, so for these measures Ppk is descriptive only. The mean decision (level 1 in §2.2) uses a 95% bootstrap interval of each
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

### 2.5 Exploratory control chart

We use an individuals and moving-range (I-MR) chart (Fraser, n.d., *Statistical Process Control*) to look
for unusual posters in run order. A point outside these limits would signal a special cause:

$$\text{limits} = \bar{x} \pm 3\,\frac{\overline{MR}}{1.128}, \qquad \text{MR upper limit} = 3.267\,\overline{MR} \tag{9}$$

Here each point is a different paper, so the chart can flag an unusual poster but cannot show long-term
stability (§3.6).

---

## 3. Results

### 3.1 The LLM matters for coverage, quality, cost and latency; no difference found for hallucination (Table 1)

**Table 1. Model table.** The top rows are the analysis model M2 (two-way ANOVA): each LLM's difference
from Claude on the same papers (standard error in brackets). Cost and latency are on the log10 scale.
\* p < .05, \*\* p < .01, \*\*\* p < .001 (unadjusted; Holm-adjusted values in the text).

| | Coverage (%) | Quality (1–5) | Hallucination (%) | log10 cost | log10 latency |
|---|---|---|---|---|---|
| Claude Opus 5 (intercept) | 95.83*** (2.60) | 3.286*** (0.095) | 0.43 (0.79) | −0.341*** (0.021) | 2.289*** (0.034) |
| GPT-5.6 Sol | −3.69 (3.46) | −0.211 (0.127) | +0.46 (1.07) | −0.172*** (0.027) | −0.079 (0.046) |
| Llama 4 Maverick | −35.65*** (4.20) | −0.770*** (0.154) | +1.59 (1.28) | −1.897*** (0.033) | −0.352*** (0.055) |
| Qwen3-VL 235B | −10.41* (4.21) | −0.410* (0.154) | +0.75 (1.28) | −1.350*** (0.033) | −0.110 (0.055) |
| Posters / papers | 67 / 25 | 67 / 25 | 66 / 25 | 67 / 25 | 67 / 25 |
| M1 (+ LLM): R²; F vs M0 | 0.55; F(3,63) = 25.97, p < .001 | 0.28; 8.16, p < .001 | 0.05; 1.20, p = .32 | 0.97; 643.0, p < .001 | 0.41; 14.49, p < .001 |
| M2 (+ paper): R²; F vs M0 | 0.77; F(27,39) = 4.81, p < .001 | 0.55; 1.74, p = .055 | 0.34; 0.72, p = .82 | 0.99; 222.9, p < .001 | 0.76; 4.61, p < .001 |
| M2: paper block, nested F vs M1 | F(24,39) = 1.52, p = .12 | 0.96, p = .53 | 0.68, p = .84 | 6.36, p < .001 | 2.41, p = .007 |
| **M2: LLM effect given paper** | **F(3,39) = 26.57, p < .001** | **8.74, p < .001** | **F(3,38) = 0.52, p = .67** | **1503, p < .001** | **13.90, p < .001** |
| M3 vs M1: LR χ²(1), p | 3.25, p = .036 | 0.01, p = .46 | 0.00, p = 1.00 | 30.78, p < .001 | 8.31, p = .002 |
| Log-likelihood M0 / M1 / M2 / M3 | −284 / −257 / −235 / −256 | −40 / −29 / −14 / −29 | −166 / −164 / −153 / −164 | −80 / 36 / 89 / 51 | 7 / 25 / 55 / 29 |

*Reading Table 1.*
- Adding the LLM (M1) improves the fit for every outcome except hallucination.
- Adding the paper (M2) improves the fit significantly only for cost and latency. This is consistent with
  paper length: given the LLM, log cost rises with log input tokens, our proxy for paper length (slope
  0.74, p < .001), and so does log latency (slope 0.50, p < .001).
- For quality, M2's overall F against the intercept-only model is not significant (p = .055), because the
  24 paper terms explain little. The test that answers the question is the LLM effect given the paper,
  and it is significant (F(3,39) = 8.74, p < .001).
- The mixed model changes no conclusion. Its LR test is significant for cost and latency and borderline
  for coverage (p = .036), but the coverage estimates for each LLM move by less than 1 point.

*What the results say* (differences from Claude on the same papers):
- **Llama** covers 35.7 points less key information and scores 0.77 lower on quality (both p < .001).
- **Qwen** covers 10.4 points less (p = .018) and scores 0.41 lower on quality (p = .011). Both remain
  significant after Holm adjustment (p = .036 and .023).
- **GPT-5.6 Sol** is not significantly different from Claude on any content measure: coverage −3.7 points
  (95% CI −10.7 to +3.3), quality −0.21 (−0.47 to +0.05). This is not proof that GPT is as good. The
  intervals still allow a loss of up to about 11 coverage points or 0.5 quality points.
- **Hallucination:** no LLM effect was found (F(3,38) = 0.52, p = .67). That is not evidence that the LLMs
  are equal, and the hallucination measure did not pass its validation checks (§3.5).
- **Cost:** on the same paper, a completed GPT poster typically costs 33% less than Claude's (1 − 10^−0.172;
  95% CI 24–41% less). This is a ratio of geometric means from the log-scale model, not the same measure
  as the cost per requested paper (33.6% less) or total spend per generated poster (45% less) in §5. Qwen
  typically costs 4.5% of Claude's cost, and Llama 1.3%.
- **Speed:** Llama is about 56% faster than Claude. GPT and Qwen are not significantly faster.
- **Checks** (`robustness.csv`, `model_table_full.md`, `blocked_sensitivity.csv`):
  - Coverage variances differ between LLMs (Levene p = .04), because Llama's coverage spreads more. With
    HC3 errors the comparisons give the same conclusions (Qwen coverage p = .031).
  - The Kruskal–Wallis test agrees (p < .001 for coverage and quality, p = .69 for hallucination).
  - The Gemini judge finds the same LLM effects on coverage and quality (F = 17.5 and 19.9, both
    p < .001) and none on hallucination (p = .17).
  - Dropping the paper block (one-way ANOVA) gives the same conclusions, with slightly smaller gaps.

*Survivor bias.* Content scores exist only for posters that were produced, so Llama and Qwen are scored on
only 12–13 of the 25 papers. The within-paper comparison (M2) adjusts for systematic differences
between papers, which reduces the bias from each LLM having a different set of surviving papers. It
assumes paper effects are additive, and it cannot fully remove selection bias from generation failures: if an LLM fails exactly on the
papers it would have handled badly, its surviving posters overstate its ability. We checked the first
part directly. Claude's and GPT's coverage on the papers Llama or Qwen completed is close to their
coverage on the papers those LLMs failed (91–96% in both groups). Claude's quality is higher on the papers
Llama completed (3.50 vs 3.00, about 10 papers each), a hint that those papers were easier, which M2
accounts for. **The content averages for Llama and Qwen therefore describe the posters they produced, not
all assigned papers.** The overall measure is the yield (Table 2b).

### 3.2 Where the defects come from (Figure 4)

![Figure 4. (a) Workflow success with one-sided 95% lower bounds; (b) Pareto of requirement defects](figures/fig_success_pareto.png)

**Figure 4.** (a) Workflow success per LLM; error bars are one-sided 95% lower bounds and the dashed line is
the 95% target. (b) Pareto of requirement defects across the 96 valid attempts.

Workflow success differs by LLM (Cochran's Q(3) = 12.38, p = .006, on the 23 papers with all four attempts
valid; the χ² test that treats attempts as independent gives p = .002; Figure 4a).
- **GPT-5.6 Sol** succeeded most often (23/25, 92%). That is still *inconclusive* against the 95% target:
  with a one-sided 95% exact bound, showing 95% needs at least 59 successes with no failure, and even
  25/25 would only show 89%.
- **Claude** (19/23), **Llama** (12/24) and **Qwen** (13/24) fail the target. Most of Llama's and Qwen's
  failures are pipeline errors that produce no poster (23 of the 26).
- Counting the four budget failures as failures (Claude 19/25, Llama 12/25, Qwen 13/25) changes no decision.

The run logs show where all 26 pipeline failures stopped (`pipeline_failures.csv`):

| Failure mechanism | Failures |
|---|---|
| Picked the same figure twice | 13 |
| Picked a figure or table that does not exist | 11 |
| Invalid JSON from the Painter step | 1 |
| Too many bullets from the Painter step | 1 |

So 24 of the 26 failures happen at figure-selection validation. This is the observed failure
mechanism, not an established root cause: the study did not test why the LLMs chose wrong or duplicate
figures.

Figure 4b is a Pareto chart of every way an attempt missed a requirement:

| Defect | Occurrences | Cumulative share |
|---|---|---|
| Quality below 4.0 | 60 | 46% |
| Coverage below 90% | 37 | 75% |
| Pipeline failure (no poster) | 26 | 95% |
| Hallucination at or above 5% | 4 | 98% |
| Text overflow (run stopped, no poster) | 3 | 100% |

The counts are defect *occurrences* (130 in total). One poster can have several, so they are not the
number of defective posters: **92 of the 96 valid attempts had at least one defect.**

Quality defects hit 74–100% of every LLM's posters, including Claude's: Claude 14/19, GPT 21/23,
Llama 12/12, Qwen 13/13. All four LLMs use the same template, planning and layout steps, so this pattern
is consistent with a limitation of the shared pipeline. The study did not test a pipeline change, so this
is a hypothesis, not an established root cause. The LLM still matters: quality differs significantly
between LLMs (Table 1), mainly because Llama and Qwen score lower.

### 3.3 Content outcomes against the limits (Figure 5)

![Figure 5. Coverage, hallucination and quality by LLM against the spec limits](figures/fig_content_vs_limits.png)

**Figure 5.** Each poster (dots), each LLM's average with its 95% bootstrap interval (diamonds), and the
spec limit (dashed line).
- **Coverage:** Claude and GPT range from 78% to 100%; most of their posters are at 89–100%, with one
  Claude poster and five GPT posters at 78%. Llama ranges from 33% to 89%.
- **Hallucination:** almost every poster is at 0%. Only 4 of 66 are above 5%, and none is exactly 5%.
- **Quality:**
  - Most posters score 3 ("usable draft"), and Llama's average is 2.6.
  - Only 7 of 67 posters reach 4: 5 from Claude and 2 from GPT.

### 3.4 Gate decision and capability (Table 2)

**Table 2a. Mean decisions and capability.** Average [95% bootstrap interval], decision, and Ppk [95%
interval]. Primary judge: GPT-4o. The coverage and hallucination decisions are provisional, because those
judge measures did not pass all their validation checks (§3.5).

| LLM | Workflow success ≥ 95% | Mean coverage ≥ 90% | Mean hallucination < 5% | Mean quality ≥ 4.0 | Decision |
|---|---|---|---|---|---|
| Claude Opus 5 | 19/23 = 83% (LB 65%) **Fail** | 95.8 [92.8, 98.8] **Pass**; Ppk 0.29 [0.11, 0.47] | 0.56 [0.09, 1.13] **Pass**; Ppk 1.23 [0.80, 1.66] | 3.26 [3.05, 3.47] **Fail**; Ppk −0.54 [−0.78, −0.31] | **Reject** |
| GPT-5.6 Sol | 23/25 = 92% (LB 77%) **Inconclusive** | 92.3 [88.4, 95.7] **Inconclusive**; Ppk 0.08 [−0.06, 0.22] | 0.54 [0.00, 1.26] **Pass**; Ppk 0.97 [0.65, 1.30] | 3.09 [3.00, 3.22] **Fail**; Ppk −1.06 [−1.40, −0.72] | **Reject** |
| Llama 4 Maverick | 12/24 = 50% (LB 32%) **Fail** | 60.6 [50.9, 70.4] **Fail**; Ppk −0.54 [−0.83, −0.24] | 2.40 [0.00, 6.55] **Inconclusive**; Ppk 0.14 [−0.06, 0.34] | 2.58 [2.33, 2.83] **Fail**; Ppk −0.92 [−1.34, −0.49] | **Reject** |
| Qwen3-VL 235B | 13/24 = 54% (LB 36%) **Fail** | 86.9 [80.0, 93.2] **Inconclusive**; Ppk −0.08 [−0.26, 0.11] | 1.27 [0.25, 2.43] **Pass**; Ppk 0.59 [0.29, 0.89] | 2.92 [2.77, 3.00] **Fail**; Ppk −1.29 [−1.84, −0.75] | **Reject** |

**Table 2b. Poster conformance, yield and cost.** Conformance counts posters that were produced, as
classified by the primary judge (coverage and hallucination provisional, §3.5). Yield counts all valid
attempts, with failed runs as defects. Cost includes the spend on failed attempts.

| LLM | Posters with coverage ≥ 90% | Posters with hallucination < 5% | Posters with quality ≥ 4 | Yield: valid attempts meeting all four [95% CI] | Cost per successfully generated poster | Cost per poster meeting all four |
|---|---|---|---|---|---|---|
| Claude Opus 5 | 13/19 | 19/19 | 5/19 | 4/23 = 17% [5, 39]; 0.56σ | $0.620 | $2.94 |
| GPT-5.6 Sol | 12/23 | 21/22 | 2/23 | 0/25 = 0% [0, 14] | $0.340 | undefined (none) |
| Llama 4 Maverick | 0/12 | 10/12 | 0/12 | 0/24 = 0% [0, 14] | $0.011 | undefined (none) |
| Qwen3-VL 235B | 5/13 | 12/13 | 0/13 | 0/24 = 0% [0, 14] | $0.035 | undefined (none) |

- **No LLM passes, and quality is the reason for all four.** Every quality interval is below 4.0, and every
  quality Ppk is negative: the average itself misses the limit. This decision rests on the quality score,
  the one judge measure that passed its validation.
- **Coverage** passes on average for Claude, but its Ppk (0.29) is low: 6 of its 19 posters fall below 90%
  (five miss one item and one misses two).
- **Hallucination** passes on average for Claude, GPT and Qwen. Ppk means little for a measure that is
  mostly 0%, so we do not interpret it.
- **Passing on average is not the same as conforming poster by poster.** Claude passes coverage on average,
  yet only 13 of its 19 posters reach 90%. Across all valid attempts (failed runs included), a poster with
  coverage ≥ 90% came from 13/23 Claude attempts (57%), 12/25 GPT (48%), 5/24 Qwen (21%) and 0/24 Llama.
- **Only Claude** made any poster classified as meeting all four requirements under the current judge
  (4 of 23 valid attempts, 17%, about 0.6 sigma). The other LLMs made none. These are judge
  classifications, not independently verified conformance: the coverage and hallucination parts were not
  fully validated (§3.5).
- **The missing hallucination score cannot change any decision.** GPT-4o rated 54 of P-TKBT's 56 claims
  supported and gave no verdict on 2, so its hallucination is between 0% and 3.6% whatever the verdicts:
  below the 5% limit either way. The poster also scored 3 on quality, so it fails regardless; GPT's yield
  therefore counts all 25 attempts. The estimates would move a little: rerunning the analysis at both
  extremes gives GPT a hallucination mean of 0.52–0.68% (Ppk 0.89–1.00) and an LLM effect p of .65–.66,
  so no decision or significance result changes.
- **Cost per poster meeting all four** is $2.94 for Claude and *undefined* for the others, because none of
  their posters qualified. The $0.62 and $0.34 figures are cost per *successfully generated* poster.
- **The Gemini judge** gives the same coverage and quality decisions. It differs only on hallucination
  (Llama passes and Qwen is inconclusive, the reverse of GPT-4o). All four LLMs are rejected under both
  judges.

### 3.5 Can we trust the judge? (Figure 6)

![Figure 6. Judge vs blind human quality scores, before and after calibration and on the unseen holdout](../report_figures/fig_judge_calibration_v3.png)

**Figure 6.** Judge quality scores against blind human scores. The diagonal is perfect agreement, and the
shaded band is within ±1. "Meets targets" in a panel refers only to the two quality targets (weighted
κ ≥ 0.60, within ±1 ≥ 90%); the coverage and hallucination checks are in the table below.

This is our measurement system analysis. We revised the judge prompt on P01–P03 and then froze it. A
human scored the eight P04–P05 posters blind before the judge saw them. The thresholds were committed to the
experiment configuration on 2026-10-31, before the holdout was scored (`judge_validation`; Landis & Koch, 1977; Koo & Li, 2016).
GPT-4o's results on this unseen holdout:

| Check | Predefined target | GPT-4o | Met? |
|---|---|---|---|
| Quality: weighted κ | ≥ 0.60 | 0.65 | Yes |
| Quality: within ±1 of the human | ≥ 90% | 100% | Yes |
| Quality: failing posters detected | ≥ 80% | 6/6 | Yes |
| Coverage: ICC of poster coverage % | ≥ 0.75 | 0.87 | Yes |
| Coverage: mean item κ | ≥ 0.60 | 0.32 (raw item agreement 92%) | No |
| Coverage: failing posters detected | ≥ 80% | 2/4 | No |
| Hallucination: ICC | ≥ 0.60 | 0.22 | No |
| Hallucination: failing posters detected | ≥ 80% | Not testable: no holdout poster failed | — |
| Evidence quotes found in the source | ≥ 90% | 99% | Yes |

Agreement within ±1 can hide opposite decisions: a human 3 and a judge 4 are within ±1 but fall on
opposite sides of the 4.0 limit. We therefore also report agreement on the pass/fail decision itself:

| Decision on the 8 holdout posters | Agree | Judge passes, human fails | Judge fails, human passes |
|---|---|---|---|
| Quality ≥ 4.0 | 7 | 0 | 1 |
| Coverage ≥ 90% | 6 | 2 | 0 |

What this means for the results:
- **Quality: validated, within the limits of eight posters.** In the one disagreement the judge was
  stricter than the human (human 4, judge 3). On average, though, the judge scored 0.12 points *above*
  the human, so there is no sign that it pushed quality averages down. Every LLM's quality average is 0.7
  to 1.4 points below the limit, far more than this error.
- **Coverage: usable for comparing LLMs, provisional for pass/fail.** The ICC meets its target and the
  average bias is zero, so poster totals can be compared across LLMs. But the judge gave 100% to 2 of the
  4 posters the human scored one item short, which is exactly the decision boundary. Coverage conformance
  in Table 2b may therefore be overstated, and Claude's coverage Pass is provisional.
- **Hallucination: not validated.** The holdout had no failing poster, so the judge's ability to catch one
  was never tested, and its ICC was 0.22. All hallucination results are provisional.
- **Protocol deviation.** The judge protocol (`spec/08_llm_judge.md` §5) says a judge that still fails
  after one prompt revision should not be used. GPT-4o was nevertheless used for all three measures. We
  disclose this as a deviation. The Reject decision for all four LLMs does not depend on it, because it
  rests on quality and, for Claude, Llama and Qwen, on workflow success.
- **Small sample.** Eight posters and one human scorer: the agreement statistics are imprecise, and
  human–human agreement, the ceiling for any judge, was not measured.

Gemini missed the quality targets (weighted κ 0.45, within ±1 88%) and the item-level coverage targets
(item κ 0.08, detection 3/4), so it is used only as a second check.

### 3.6 Is the process stable? (Appendix Figure A2)

![Figure A2. I-MR chart of GPT-5.6 Sol coverage in run order](figures/fig_imr_coverage.png)

**Figure A2 (appendix).** Individuals and moving-range chart of GPT-5.6 Sol coverage in run order.

No point of GPT-5.6 Sol's coverage falls outside the I-MR limits (centre 92.3, lower limit 68.1). This
means no unusual poster was detected. It does **not** show that the process is stable over time:
- Each point is a different paper, so the chart mostly shows differences between papers, not changes in
  the generation process.
- Coverage takes only a few values (78, 89 or 100) and cannot exceed 100%, so the upper limit (116%) has
  no meaning.
- There are only 23 points and no repeated generations of the same paper.

Cpk (0.09) is close to Ppk (0.08), which says only that the short-term and overall spread are similar.
What the chart does show is that **GPT's coverage, as measured by the current judge, is not capable**: its
average is only 2.3 points above the limit, and 11 of its 23 posters fall below it. The judge was not
validated at the coverage limit, but on the holdout its errors were false passes (§3.5), so true
capability is unlikely to be better. The chart is kept in the appendix as an
exploratory check.

---

## 4. Conclusion and recommendations

**Conclusion.** None of the four LLMs meets the full requirement set, including the incumbent Claude Opus
5. Quality is the requirement every LLM misses, and that decision rests on the validated quality measure.
The LLM choice still matters: Llama and Qwen cover less key information, score lower on quality and fail
to produce a poster on about half their attempts. GPT-5.6 Sol showed no detected loss against Claude on
any content measure, at about a third lower API cost per requested paper, but the study is too small to
show it is as good. The project has therefore established a measured baseline and a working replacement
gate. It has not achieved the charter's business goal: no replacement was certified, and the
validation-time target (4 h → 1 h) was not measured.

**Recommendations,** in order of priority:

1. **Keep Claude Opus 5 in production for now, and certify no replacement.** No LLM meets the quality
   requirement, including the incumbent.
2. **Re-validate the judge for coverage and hallucination before the next gate.** These measures did not
   pass their holdout checks, and any future certification depends on them. The new holdout should
   include posters that fail each limit and at least two human scorers, and should report pass/fail
   agreement at the spec limits. This needs little effort and unblocks every later decision.
3. **Fix figure selection, then re-test.** 24 of the 26 pipeline failures happen at figure-selection
   validation, mostly for Llama and Qwen. Checking the selection before it is used, or retrying with the
   error message, targets this mechanism directly. Its effect is untested and must be shown in a separately
   recorded run.
4. **Test pipeline changes for quality.** Quality is the largest defect for every LLM. The changes the judge
   points to (conventional section headings, minimum section length, using empty space) are hypotheses.
   They should be tried on the calibration papers first, then confirmed in a gate run.
5. **Carry GPT-5.6 Sol forward as the replacement candidate, and size its re-test in advance.** It showed
   no detected loss on any content measure, had the highest workflow success (92% vs 83%), and costs 45%
   less per successfully generated poster ($0.34 vs $0.62). None of its posters met all four
   requirements, so its cost per fully conforming poster cannot be computed yet. For the re-test:
   - **Workflow success:** showing 95% with a one-sided 95% exact bound needs at least 59 successes with no
     failure. To have an 80% chance of showing it, about 124 attempts are needed if the true success rate is
     99%, and about 290 if it is 98%. If GPT's true rate is near its observed 92%, the chance of showing
     95% is at most 5% (the test's error rate) and shrinks as the sample grows; at 59 attempts it is 0.7%.
     So recommendation 3 comes first.
   - **Content (non-inferiority):** the team must first agree a margin and an assumed true difference.
     With this study's within-paper SDs (10.6 coverage points, 0.39 quality points), one-sided α = .05,
     80% power and both LLMs on every paper:

     | Margin | Assumed true difference (GPT vs Claude) | Papers needed |
     |---|---|---|
     | 5 coverage points | 0 (equally good) | about 56 |
     | 5 coverage points | 2 points worse | about 154 |
     | 0.25 quality points | 0 (equally good) | about 30 |
     | 0.25 quality points | 0.1 points worse | about 83 |

     Extra attempts are needed on top of these to cover generation failures.

6. **Measure human review time before any switch.** About 13 seconds of extra editing per requested paper
   would cancel GPT's API saving, and the charter's validation-time target was never measured.
7. **Do not pursue Llama 4 Maverick or Qwen3-VL until their pipeline failures are fixed**, despite costing
   96–99% less. Half their attempts produce no poster, and their posters cover less key information.

## 5. Financial impact (inputs for the financial section)

Source: `financial_analysis/financial_impacts.R`, rerun 2026-12-03 on the v3 main papers (P06–P30). Its
outputs are in `financial_analysis/results_latex_v3/`. Prices are the gateway list prices of 2026-11-12,
including prompt-cache read/write rates. Every recomputed attempt cost matches the logged cost.

The 100 main attempts cost **$20.17** in generation (Claude $11.77, GPT $7.81, Qwen $0.45, Llama $0.13;
the rounded subtotals sum to $20.16), counting failed attempts and retries. The paired comparison resamples the 25 papers with replacement
(10,000 replicates, seed 5300), keeping all four LLMs' costs for a paper together. It gives the expected
saving per requested paper relative to Claude Opus 5 ($0.471 per paper):

| Switch from Claude to | Saving per requested paper (95% CI) | Cost reduction (95% CI) | Spend per successfully generated poster | Break-even extra review time* |
|---|---|---|---|---|
| GPT-5.6 Sol (lead candidate) | $0.158 ($0.095–0.224) | 33.6% (23.7–42.1%) | $0.340 vs $0.620 | 13 s (8–19 s) |
| Qwen3-VL 235B | $0.453 ($0.378–0.529) | 96.2% (95.3–96.9%) | $0.035 | 38 s |
| Llama 4 Maverick | $0.466 ($0.388–0.543) | 98.9% (98.7–99.0%) | $0.011 | 39 s |

![Figure A3. Generation cost per poster by LLM (log scale)](figures/fig_cost.png)

**Figure A3 (appendix).** Cost of each successfully generated poster (log scale). The label above each LLM is all spend, failed attempts included, divided by the posters generated.

\*Extra human review per requested paper that would use up the API saving, at a $43.46/h wage proxy (BLS median
for technical writers, used for sensitivity only).

There are four cost measures, from narrowest to broadest:

| Measure | Claude Opus 5 | GPT-5.6 Sol | What it shows |
|---|---|---|---|
| API cost per requested paper | $0.471 | $0.312 | GPT saves $0.158 (33.6%) |
| API cost per successfully generated poster | $0.620 | $0.340 | 45% less; also reflects GPT's higher success rate |
| API cost per poster meeting all four requirements | $2.94 | Undefined (no qualifying poster) | Cannot be compared |
| Total operating cost (API plus human review and editing) | Not measured | Not measured | Unknown |

The first two are compatible: GPT is cheaper per attempt *and* completes more of its attempts, so its
advantage per generated poster is larger. Only the first two are demonstrated, and only for API cost.
**Thirteen seconds of extra human editing per requested paper would cancel the $0.158 saving**, so the
business case for a switch rests on GPT matching Claude on quality and editing effort, not on token price.

The budget failures make this saving conservative. Claude's budget-failed attempt on P26 cost nothing, and
the P25 attempt and its retry together cost $0.27, which lowers Claude's average cost per paper. Leaving
out the two affected papers raises the saving to $0.183 per paper (36.5%).

The open-weight LLMs save 96–99%, but half of their attempts produce no poster and their posters cover
less key information (Table 2). Their savings are the value at stake if their pipeline failures are
fixed; they are not available today. These figures exclude judge costs, labor, credits and compute. They
are expected averages for similar papers at fixed prices, not an invoice forecast. Because manual
validation time was not measured (§6), this is a **conditional API-cost comparison, not evidence that
switching lowers total operating cost**, and the charter's business-value target has not been shown.

---

## 6. Limitations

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
   one-sided lower bound of 89%. At least 59 successes with no failure are needed, and a realistic
   validation that allows occasional failures needs far more (§4, recommendation 5).
4. **Content scores exist only for posters that were produced.** Llama and Qwen have content scores for only
   12–13 of 25 papers, so their content averages are *conditional on completing a poster*. Overall
   performance across all assigned papers is the yield (Table 2b), which counts failed runs as defects. The
   paper-blocked sensitivity model gives the same conclusions (§3.1), but a model that fails on harder
   papers could still look better than it is. Separately, P-TKBT/P10's hallucination audit is **not
   complete**: GPT-4o returned no verdict on two of its 56 claims, and no human has adjudicated them yet.
   The poster stays missing for the hallucination measure (n = 66 of 67) rather than being scored as 0%.
   With 54 claims supported, its score lies between 0% and 3.6% either way, so no result depends on it.
5. **Discrete and skewed measures.** Coverage moves in 11-point steps, quality is in practice a 2/3/4
   scale, and hallucination is mostly 0%. Coverage variances also differ between LLMs. The ANOVA
   conclusions were checked with Kruskal–Wallis and heteroscedasticity-robust errors, and Ppk is
   descriptive for these measures.
6. **The judge is validated for quality only.** On the 8-poster holdout scored by one human, GPT-4o passed
   the predefined quality checks but missed the item-level coverage, coverage-detection and hallucination
   targets. The holdout had no failing hallucination poster. Coverage pass/fail and all hallucination
   results are provisional, and using GPT-4o for them deviates from the judge protocol (§3.5).
7. **Sequential papers and one generation per LLM per paper.** Model order within papers was randomized
   with seed 5300 (17 distinct orders across the 25 main papers), but papers were processed sequentially.
   There are no generation replicates, so the LLM × paper interaction cannot be separated from error.
8. **Charter metric not measured.** Validation hours (the 4 h → 1 h goal) were not timed, so the project's
   business value is not demonstrated.
9. **The control chart cannot show stability.** Each point is a different paper, coverage is discrete and
   capped at 100%, and there are 23 points (§3.6).
10. **No yield target.** The charter and gate set none, so poster conformance and yield are descriptive.

## 7. References (methods only; add to the report's list)

- Bissell, A. F. (1990). How reliable is your capability index? *Journal of the Royal Statistical Society, Series C (Applied Statistics)*, 39(3), 331–340.
- Cochran, W. G. (1950). The comparison of percentages in matched samples. *Biometrika*, 37(3/4), 256–266.
- Clopper, C. J., & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, 26(4), 404–413.
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall.
- Fraser, T. (n.d.). *SIGMA: Quality and reliability engineering in R and Python* (chapters: Design of Experiments; Factorial Design and Interaction Effects; Multivariate Regression; Statistical Process Control; Indices and Confidence Intervals for Statistical Process Control). Cornell University. https://timothyfraser.com/sigma/
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
- Koo, T. K., & Li, M. Y. (2016). A guideline of selecting and reporting intraclass correlation coefficients for reliability research. *Journal of Chiropractic Medicine*, 15(2), 155–163.
- Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. *Journal of the American Statistical Association*, 47(260), 583–621.
- Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 33(1), 159–174.
- Levene, H. (1960). Robust tests for equality of variances. In I. Olkin (Ed.), *Contributions to probability and statistics* (pp. 278–292). Stanford University Press.
- MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, 29(3), 305–325.
- Montgomery, D. C. (2017). *Design and analysis of experiments* (9th ed.). Wiley.
- Montgomery, D. C. (2019). *Introduction to statistical quality control* (8th ed.). Wiley.
- Self, S. G., & Liang, K.-Y. (1987). Asymptotic properties of maximum likelihood estimators and likelihood ratio tests under nonstandard conditions. *Journal of the American Statistical Association*, 82(398), 605–610.

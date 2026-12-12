| | Coverage (%) | Quality (1-5) | Hallucination (% of claims) | log10 cost (USD) | log10 latency (s) |
|---|---|---|---|---|---|
| Intercept: Claude Opus 5 | 95.83*** (2.60) | 3.286*** (0.095) | 0.43 (0.78) | -0.341*** (0.021) | 2.289*** (0.034) |
| GPT-5.6 Sol | -3.69 (3.46) | -0.211 (0.127) | +0.45 (1.04) | -0.172*** (0.027) | -0.079 (0.046) |
| Llama 4 Maverick | -35.65*** (4.20) | -0.770*** (0.154) | +1.59 (1.26) | -1.897*** (0.033) | -0.352*** (0.055) |
| Qwen3-VL 235B | -10.41* (4.21) | -0.410* (0.154) | +0.75 (1.26) | -1.350*** (0.033) | -0.110 (0.055) |
| Paper block in selected model | yes | yes | yes | yes | yes |
| Analysis model | M2 two-way ANOVA | M2 two-way ANOVA | M2 two-way ANOVA | M2 two-way ANOVA | M2 two-way ANOVA |
| N posters / papers | 67 / 25 | 67 / 25 | 67 / 25 | 67 / 25 | 67 / 25 |
| M2: R² / adj. R² | 0.77 / 0.61 | 0.55 / 0.23 | 0.34 / -0.12 | 0.99 / 0.99 | 0.76 / 0.60 |
| M2: F vs intercept-only (p) | F(27,39) = 4.81 (< 0.001) | F(27,39) = 1.74 (0.055) | F(27,39) = 0.74 (0.793) | F(27,39) = 222.87 (< 0.001) | F(27,39) = 4.61 (< 0.001) |
| M2: F for LLM given paper (p) | F(3,39) = 26.57 (< 0.001) | F(3,39) = 8.74 (< 0.001) | F(3,39) = 0.54 (0.659) | F(3,39) = 1503.26 (< 0.001) | F(3,39) = 13.90 (< 0.001) |
| Holm-adjusted p, each LLM vs Claude | 0.293 / < 0.001 / 0.036 | 0.105 / < 0.001 / 0.023 | 1.000 / 0.650 / 1.000 | < 0.001 / < 0.001 / < 0.001 | 0.109 / < 0.001 / 0.109 |
| M2: residual SE | 10.58 | 0.388 | 3.18 | 0.084 | 0.139 |
| M0 intercept only: log-lik / AIC | -284.1 / 570.1 | -40.1 / 82.2 | -168.3 / 338.6 | -79.7 / 161.4 | 7.3 / -12.5 |
| M1 + LLM (one-way ANOVA): R² / adj. R² | 0.55 / 0.53 | 0.28 / 0.25 | 0.06 / 0.01 | 0.97 / 0.97 | 0.41 / 0.38 |
| M1: F vs M0 (p) | F(3,63) = 25.97 (< 0.001) | F(3,63) = 8.16 (< 0.001) | F(3,63) = 1.24 (0.302) | F(3,63) = 643.04 (< 0.001) | F(3,63) = 14.49 (< 0.001) |
| M1: log-lik / AIC | -257.1 / 522.2 | -29.1 / 66.2 | -166.4 / 340.7 | 36.0 / -64.1 | 24.8 / -41.7 |
| M2 + paper (two-way ANOVA): R² / adj. R² | 0.77 / 0.61 | 0.55 / 0.23 | 0.34 / -0.12 | 0.99 / 0.99 | 0.76 / 0.60 |
| M2: F vs M0 (p) | F(27,39) = 4.81 (< 0.001) | F(27,39) = 1.74 (0.055) | F(27,39) = 0.74 (0.793) | F(27,39) = 222.87 (< 0.001) | F(27,39) = 4.61 (< 0.001) |
| M2 vs M1: nested F for paper block (p) | F(24,39) = 1.52 (0.120) | F(24,39) = 0.96 (0.534) | F(24,39) = 0.69 (0.827) | F(24,39) = 6.36 (< 0.001) | F(24,39) = 2.41 (0.007) |
| M2: log-lik / AIC | -235.0 / 525.9 | -13.6 / 83.1 | -154.4 / 364.9 | 89.3 / -122.7 | 55.3 / -54.6 |
| M3 LLM + random paper (LMM, ML): log-lik / AIC | -255.5 / 522.9 | -29.1 / 70.2 | -166.4 / 344.7 | 51.4 / -90.8 | 29.0 / -46.0 |
| M3 vs M1: LR χ²(1) (p) | 3.25 (0.036) | 0.01 (0.463) | 0.00 (1.000) | 30.78 (< 0.001) | 8.31 (0.002) |
| M3: ICC (share of variance between papers) | 0.20 | 0.01 | 0.00 | 0.67 | 0.36 |
| Shapiro–Wilk p, M2 residuals | 0.227 | 0.341 | < 0.001 | 0.329 | < 0.001 |
| Kruskal–Wallis p (nonparametric check of LLM effect) | < 0.001 | < 0.001 | 0.660 | < 0.001 | < 0.001 |
| Robustness, Gemini judge: same model, F for LLM (p) | F(3,38) = 17.45 (< 0.001) | F(3,38) = 19.85 (< 0.001) | F(3,38) = 1.76 (0.171) | — | — |

Coefficients from the analysis model M2 (two-way ANOVA, paper block sum-coded) (estimate, SE in parentheses); reference level = Claude Opus 5, so each LLM row is its difference from Claude. Cost and latency on log10 scale. * p < .05, ** p < .01, *** p < .001.

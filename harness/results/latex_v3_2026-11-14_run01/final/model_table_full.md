| | Coverage (%) | Quality (1-5) | Hallucination (% of claims) | log10 cost (USD) | log10 latency (s) |
|---|---|---|---|---|---|
| Intercept: Claude Opus 5 | 95.83*** (2.66) | 3.263*** (0.088) | 0.39 (0.75) | -0.341*** (0.021) | 2.289*** (0.034) |
| GPT-5.6 Sol | -3.56 (3.59) | -0.176 (0.119) | -0.01 (1.03) | -0.172*** (0.027) | -0.079 (0.046) |
| Llama 4 Maverick | -35.18*** (4.27) | -0.680*** (0.142) | +2.00 (1.16) | -1.897*** (0.033) | -0.352*** (0.055) |
| Qwen3-VL 235B | -8.97* (4.17) | -0.340* (0.139) | +0.75 (1.19) | -1.350*** (0.033) | -0.110 (0.055) |
| Paper block in selected model | no | no | no | yes | yes |
| Selected model | M1 one-way ANOVA | M1 one-way ANOVA | M1 one-way ANOVA | M2 two-way ANOVA | M2 two-way ANOVA |
| N posters / papers | 67 / 25 | 67 / 25 | 59 / 25 | 67 / 25 | 67 / 25 |
| Selected: R² / adj. R² | 0.55 / 0.53 | 0.28 / 0.25 | 0.07 / 0.01 | 0.99 / 0.99 | 0.76 / 0.60 |
| Selected: F vs intercept-only (p) | F(3,63) = 25.97 (< 0.001) | F(3,63) = 8.16 (< 0.001) | F(3,55) = 1.29 (0.287) | F(27,39) = 222.87 (< 0.001) | F(27,39) = 4.61 (< 0.001) |
| Selected: residual SE | 11.58 | 0.385 | 3.09 | 0.084 | 0.139 |
| M0 intercept only: log-lik / AIC | -284.1 / 570.1 | -40.1 / 82.2 | -150.1 / 302.3 | -79.7 / 161.4 | 7.3 / -12.5 |
| M1 + LLM (one-way ANOVA): R² / adj. R² | 0.55 / 0.53 | 0.28 / 0.25 | 0.07 / 0.01 | 0.97 / 0.97 | 0.41 / 0.38 |
| M1: F vs M0 (p) | F(3,63) = 25.97 (< 0.001) | F(3,63) = 8.16 (< 0.001) | F(3,55) = 1.29 (0.287) | F(3,63) = 643.04 (< 0.001) | F(3,63) = 14.49 (< 0.001) |
| M1: log-lik / AIC | -257.1 / 522.2 | -29.1 / 66.2 | -148.1 / 304.2 | 36.0 / -64.1 | 24.8 / -41.7 |
| M2 + paper (two-way ANOVA): R² / adj. R² | 0.77 / 0.61 | 0.55 / 0.23 | 0.36 / -0.20 | 0.99 / 0.99 | 0.76 / 0.60 |
| M2: F vs M0 (p) | F(27,39) = 4.81 (< 0.001) | F(27,39) = 1.74 (0.055) | F(27,31) = 0.64 (0.877) | F(27,39) = 222.87 (< 0.001) | F(27,39) = 4.61 (< 0.001) |
| M2 vs M1: nested F for paper block (p) | F(24,39) = 1.52 (0.120) | F(24,39) = 0.96 (0.534) | F(24,31) = 0.59 (0.907) | F(24,39) = 6.36 (< 0.001) | F(24,39) = 2.41 (0.007) |
| M2: F for LLM given paper (p) | F(3,39) = 26.57 (< 0.001) | F(3,39) = 8.74 (< 0.001) | F(3,31) = 0.61 (0.616) | F(3,39) = 1503.26 (< 0.001) | F(3,39) = 13.90 (< 0.001) |
| M2: log-lik / AIC | -235.0 / 525.9 | -13.6 / 83.1 | -137.0 / 330.0 | 89.3 / -122.7 | 55.3 / -54.6 |
| M3 LLM + random paper (LMM, ML): log-lik / AIC | -255.5 / 522.9 | -29.1 / 70.2 | -148.1 / 308.3 | 51.4 / -90.8 | 29.0 / -46.0 |
| M3 vs M1: LR χ²(1) (p) | 3.25 (0.036) | 0.01 (0.463) | 0.00 (1.000) | 30.78 (< 0.001) | 8.31 (0.002) |
| M3: ICC (share of variance between papers) | 0.20 | 0.01 | 0.00 | 0.67 | 0.36 |
| Shapiro–Wilk p, selected-model residuals | 0.117 | < 0.001 | < 0.001 | 0.329 | < 0.001 |
| Kruskal–Wallis p (nonparametric check of LLM effect) | < 0.001 | < 0.001 | 0.688 | < 0.001 | < 0.001 |
| Robustness, Gemini judge: same model, F for LLM (p) | F(3,62) = 18.14 (< 0.001) | F(3,62) = 23.44 (< 0.001) | F(3,62) = 2.38 (0.079) | — | — |

Coefficients from the selected model (estimate, SE in parentheses); reference level = Claude Opus 5, so each LLM row is its difference from Claude. Cost and latency on log10 scale. * p < .05, ** p < .01, *** p < .001.

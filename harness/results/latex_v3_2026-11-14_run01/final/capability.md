| LLM | Workflow success ≥ 95% | Mean coverage ≥ 90% | Mean hallucination < 5% | Mean quality ≥ 4.0 | Decision |
|---|---|---|---|---|---|
| Claude Opus 5 | 19/23 = 83% (LB 65%) **Fail** | 95.8 [92.8, 98.8] **Pass**<br>Ppk 0.29 [0.11, 0.47] | 0.56 [0.09, 1.13] **Pass**<br>Ppk 1.23 [0.80, 1.66] | 3.26 [3.05, 3.47] **Fail**<br>Ppk -0.54 [-0.78, -0.31] | **Reject** |
| GPT-5.6 Sol | 23/25 = 92% (LB 77%) **Inconclusive** | 92.3 [88.4, 95.7] **Inconclusive**<br>Ppk 0.08 [-0.06, 0.22] | 0.54 [0.00, 1.26] **Pass**<br>Ppk 0.97 [0.65, 1.30] | 3.09 [3.00, 3.22] **Fail**<br>Ppk -1.06 [-1.40, -0.72] | **Reject** |
| Llama 4 Maverick | 12/24 = 50% (LB 32%) **Fail** | 60.6 [50.9, 70.4] **Fail**<br>Ppk -0.54 [-0.83, -0.24] | 2.40 [0.00, 6.55] **Inconclusive**<br>Ppk 0.14 [-0.06, 0.34] | 2.58 [2.33, 2.83] **Fail**<br>Ppk -0.92 [-1.34, -0.49] | **Reject** |
| Qwen3-VL 235B | 13/24 = 54% (LB 36%) **Fail** | 86.9 [80.0, 93.2] **Inconclusive**<br>Ppk -0.08 [-0.26, 0.11] | 1.27 [0.25, 2.43] **Pass**<br>Ppk 0.59 [0.29, 0.89] | 2.92 [2.77, 3.00] **Fail**<br>Ppk -1.29 [-1.84, -0.75] | **Reject** |

| LLM | Posters with coverage ≥ 90% | Posters with hallucination < 5% | Posters with quality ≥ 4 | Yield: valid attempts meeting all four [95% CI] | Cost per successfully generated poster | Cost per poster meeting all four |
|---|---|---|---|---|---|---|
| Claude Opus 5 | 13/19 | 19/19 | 5/19 | 4/23 = 17% [5, 39]; 0.56σ | $0.620 | $2.94 |
| GPT-5.6 Sol | 12/23 | 21/22 | 2/23 | 0/25 = 0% [0, 14] | $0.340 | undefined (none) |
| Llama 4 Maverick | 0/12 | 10/12 | 0/12 | 0/24 = 0% [0, 14] | $0.011 | undefined (none) |
| Qwen3-VL 235B | 5/13 | 12/13 | 0/13 | 0/24 = 0% [0, 14] | $0.035 | undefined (none) |

Success differs by LLM: Cochran's Q(3) = 12.38, p = 0.006 (23 papers with all four attempts valid). For comparison, χ²(3) = 14.88, p = 0.002 (n = 96 valid trials, treated as independent).

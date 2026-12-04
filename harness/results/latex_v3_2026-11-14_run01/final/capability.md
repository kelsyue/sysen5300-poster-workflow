| LLM | Workflow success ≥ 95% | Coverage ≥ 90% | Hallucination < 5% | Quality ≥ 4.0 | Yield: attempts meeting all four | Cost per usable poster | Decision |
|---|---|---|---|---|---|---|---|
| Claude Opus 5 | 19/23 = 83% (LB 65%) **Fail** | 95.8 [92.8, 98.8] **Pass**<br>Ppk 0.29 [0.11, 0.47] | 0.39 [0.00, 0.88] **Pass**<br>Ppk 1.63 [1.05, 2.22] | 3.26 [3.05, 3.47] **Fail**<br>Ppk -0.54 [-0.78, -0.31] | 4/21 = 19% [5, 42]; 0.62σ | $0.620 | **Reject** |
| GPT-5.6 Sol | 23/25 = 92% (LB 77%) **Inconclusive** | 92.3 [88.4, 95.7] **Inconclusive**<br>Ppk 0.08 [-0.06, 0.22] | 0.38 [0.00, 0.97] **Pass**<br>Ppk 1.17 [0.76, 1.58] | 3.09 [3.00, 3.22] **Fail**<br>Ppk -1.06 [-1.40, -0.72] | 0/21 = 0% [0, 16] | $0.340 | **Reject** |
| Llama 4 Maverick | 12/24 = 50% (LB 32%) **Fail** | 60.6 [50.9, 70.4] **Fail**<br>Ppk -0.54 [-0.83, -0.24] | 2.40 [0.00, 6.55] **Inconclusive**<br>Ppk 0.14 [-0.06, 0.34] | 2.58 [2.33, 2.83] **Fail**<br>Ppk -0.92 [-1.34, -0.49] | 0/24 = 0% [0, 14] | $0.011 | **Reject** |
| Qwen3-VL 235B | 13/24 = 54% (LB 36%) **Fail** | 86.9 [79.9, 93.2] **Inconclusive**<br>Ppk -0.08 [-0.26, 0.11] | 1.15 [0.00, 2.56] **Pass**<br>Ppk 0.61 [0.28, 0.94] | 2.92 [2.77, 3.00] **Fail**<br>Ppk -1.29 [-1.84, -0.75] | 0/22 = 0% [0, 15] | $0.035 | **Reject** |

Success differs by LLM: χ²(3) = 14.88, p = 0.002 (n = 96 valid trials, smallest expected count 6.9).

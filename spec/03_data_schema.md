# 03 — Data Schema

## 1. Codebook (from "Your Dataset 2")

| Variable | Role | Unit | Definition |
|---|---|---|---|
| `llm_model` | Predictor | model ID | Model used to generate the poster |
| `prompt` | Control | text (stored as hash) | Prompt used to generate the poster |
| `input_paper_id` | Control / block | paper ID | Research paper used to generate the poster |
| `run_id` | Identifier | integer | Unique per attempt, even for repeated model–paper pairs |
| `key_information_coverage` | Outcome | % | Share of checklist items correctly represented in the poster |
| `hallucination_rate` | Outcome | % of claims | Share of the poster's atomic claims that the paper does not support (unsupported or contradicted) |
| `latency` | Outcome | seconds | Prompt submission → completed poster; summed over the first attempt and any recovery attempts |
| `generation_cost` | Outcome | USD | Token usage × model pricing for one poster, summed over all its attempts |
| `workflow_success` | Outcome | 0/1 | Whether the used run produced a usable poster (the run the poster came from: the first attempt if it succeeded, otherwise its checkpoint recovery; a failed first attempt replaced by a recovery is not counted against the model) |
| `poster_quality_score` | Outcome | 1–5 | Holistic rating of layout, readability, and how well content represents the paper |
| `token_usage` | Outcome | integer | Tokens consumed during generation, summed over all attempts (recovery rows hold only new usage) |

## 2. Tables

### 2.1 `runs` — one row per attempt (written by Runner)

| Column | Type | Required | Notes |
|---|---|---|---|
| `run_id` | int | yes | Unique, sequential |
| `run_order` | int | yes | Position within the model's batch (1–30), for control charts |
| `batch_id` | int | yes | `ceil(run_order / 5)`, for the p-chart |
| `llm_model` | str | yes | Gateway ID |
| `input_paper_id` | str | yes | |
| `attempt` | int | yes | 1…`attempts_per_pair` for this (model, paper) pair |
| `prompt_sha256` | str | yes | SHA-256 over Paper2Poster's `utils/prompt_templates/*.yaml` and `config/poster.yaml` at the pinned commit |
| `p2p_commit` | str | yes | |
| `p2p_patch_sha256` | str | no | SHA-256 of the applied Paper2Poster patch (OI-17); empty if none |
| `config_sha256` | str | yes | Hash of the `fixed` section of the experiment config (candidates excluded, so adding a model keeps it stable) |
| `vision_model` | str | yes | Vision (critic) model; equals `llm_model` when `vision_model: same_as_candidate` (OI-1) |
| `temperature` | float | yes | `fixed.generation.temperature` (0), sent on every candidate call by the generation-params patch (OI-17) |
| `seed` | int | no | `fixed.generation.seed`: seeds upstream's section selection when a summary has more than 9 sections. Not sent to the model |
| `started_at` / `finished_at` | ISO-8601 UTC | yes | |
| `latency` | float (s) | yes | Processing time of the attempt: every try of the preparation process plus the local LaTeX build, excluding back-off waits between tries. Retries reuse completed stages, so the final try alone would understate it |
| `input_tokens` / `output_tokens` | int | yes* | Text-model tokens summed over the steps in Paper2Poster `detail_log.json` (not `log.json`, see `02_architecture.md` §4.3). *Null if no log was written |
| `cached_tokens` | int | no | v2: not reported (empty). v3: prompt tokens read from the prompt cache (included in `input_tokens`) |
| `cache_write_tokens` | int | no | v3: prompt tokens written to the prompt cache (included in `input_tokens`) |
| `vision_input_tokens` / `vision_output_tokens` | int | yes* | Vision-model tokens, kept separate from the text-model tokens |
| `token_usage` | int | yes* | `input_tokens + output_tokens` (+ vision tokens, zero in the LaTeX workflow), over every candidate call of every try |
| `generation_cost` | float (USD) | yes* | Candidate tokens × `prices.yaml` (the gateway's own price list, fetched by `scripts/fetch_prices.py`; `price_table_as_of` records its date); cached and cache-written prompt tokens use the cache prices; null if a price is missing |
| `gateway_cost` | float (USD) | no | v3: cost the gateway reported for the attempt's calls (`x-litellm-response-cost`); should equal `generation_cost` |
| `vision_cost` | float (USD) | no | Vision tokens × `prices.yaml` |
| `price_table_as_of` | date | yes | |
| `retries` | int | yes | Transport retries used |
| `workflow_success` | 0/1 | yes | Per `02_architecture.md` §5. Set by the Runner from the automatic checks; the team check can set it to 0 |
| `failure_reason` | str | if failed | One code from §5 of architecture |
| `visual_check` | str | if success | Empty = team check pending; `pass`, or the failure code (`E_TRUNCATED`, `E_OVERFLOW`, `E_NO_FIGURES`) (OI-7) |
| `poster_path` | str | if success | |
| `poster_word_count` | int | if success | Words of extracted poster text |

### 2.2 `blind_key` — private (written by Blinder)

| Column | Type | Notes |
|---|---|---|
| `poster_code` | str | Random, e.g. `P-7K3Q`; no model info encoded |
| `run_id` | int | |
| `llm_model` | str | |

### 2.3 `human_scores` — one row per (poster, evaluator)

| Column | Type | Notes |
|---|---|---|
| `poster_code` | str | |
| `evaluator_id` | str | e.g. `E01`; never the evaluator's name |
| `input_paper_id` | str | |
| `presentation_position` | int | Order in which the evaluator saw it |
| `chk_problem` … `chk_limitation` | 0/1 | One column per checklist item (§3); 1 = accurate, 0 = wrong/missing |
| `n_claims_total` | int | Optional. Total factual claims; collect on the pilot set only, to check the claim density behind the SR-2 limit |
| `n_claims_unsupported` | int | Claims flagged as unsupported or contradicting the paper |
| `flagged_claims` | text/JSON | Each flagged claim logged individually |
| `quality_score` | int 1–5 | Holistic rubric score |
| `minutes_spent` | float | Self-reported, feeds SR-5 |
| `submitted_at` | ISO-8601 | |

### 2.4 `judge_scores` — one row per (poster, judge, repeat)

Same scoring fields as `human_scores`, with `judge_model` instead of `evaluator_id`, plus `judge_repeat` (for test–retest), `judge_prompt_sha256` (rubric version), `parse_ok` (0/1) and `failed_tasks`, the per-measure detail (`coverage_pct`, `n_claims_contradicted`, `halluc_per1k`, `quality_layout` / `_readability` / `_fidelity`), `evidence_found_rate`, `paper_truncated`, `used_reference_sheet`, `latency_s`, `tokens_in` / `tokens_out` and `judged_at`. Raw responses are stored in `judge_raw/` rather than in the CSV. Exact columns: `OUT_COLUMNS` in `evaluation/judge/judge.py`.

### 2.5 `review_queue`

`poster_code`, `reason` (`JUDGE_DISAGREE`, `NEAR_LIMIT`, `PARSE_FAIL`, `RANDOM_AUDIT`), `measure`, `values`, `resolved_by`, `resolved_score`, `resolved_at`.

### 2.6 `effort_log`

`llm_model`, `task` (`setup`, `generation_monitoring`, `human_review`, `analysis`, `decision`), `person_id`, `start`, `end`, `minutes`.

## 3. Key-information checklist

As listed in the codebook (9 items; the text says "8-item" — **[TBD — OI-2]**):

| Column | Item |
|---|---|
| `chk_problem` | Research problem / background |
| `chk_method` | Method / approach |
| `chk_data` | Dataset or sample |
| `chk_setup` | Experimental setup |
| `chk_primary_result` | Primary quantitative result |
| `chk_secondary_result` | Secondary result |
| `chk_baseline` | Baseline / comparison |
| `chk_conclusion` | Main conclusion |
| `chk_limitation` | Limitation / implication |

If an item does not apply to a paper (e.g., no baseline), the evaluator marks it `NA` and it is excluded from that paper's denominator. **[TBD — OI-2]**

## 4. Derived fields (per attempt, in the analysis dataset)

```
coverage_e      = 100 × sum(chk_*) / count(non-NA chk_*)        # per evaluator
key_information_coverage = mean(coverage_e across evaluators)

halluc_pct_e    = 100 × n_claims_unsupported / n_claims_total          # per evaluator; NA if no claims
hallucination_rate = mean(halluc_pct_e across evaluators)               # judges: same formula from their counts

poster_quality_score = mean(quality_score across evaluators)
```

For failed attempts all three content outcomes are `NA`, never 0.

## 5. Validation rules (enforced on ingest)

- **DR-1** `run_id` unique; every `poster_code` maps to exactly one `run_id`.
- **DR-2** `workflow_success = 0` ⇒ `failure_reason` not null and no human/judge rows exist for that run.
- **DR-3** Checklist cells ∈ {0, 1, NA}; `quality_score` ∈ {1,2,3,4,5}.
- **DR-4** `n_claims_unsupported ≤ n_claims_total`.
- **DR-5** Every successful poster has ≥ 1 human score before analysis; target ≥ 2. Report the count per paper.
- **DR-6** Prompt hash, config hash, and Paper2Poster commit are identical across all runs in an experiment; ingest fails otherwise.
- **DR-7** Each (model, paper) pair has at least one attempt; 120 attempts expected.

# Code walkthrough — learn MCPilot in ~3 evenings

Read in this order. Each step says what to look for; the exercises at the end make it stick.

## Evening 1 — the contract and the scorer (the product)

1. `MCPILOT_BUILD_PLAN.md` §4–§5 — the task, request contract, repo layout. Note the hard lock rule.
2. `src/mcpilot/schema.py` — `Tool` / `ToolCall` / `EvalRecord`. Find the validator that forces `reason` to be present iff abstaining.
3. `src/mcpilot/parse.py` — strict vs lenient parsing. Why does only strict parsing feed headline metrics?
4. `src/mcpilot/score.py` — the heart. Trace one record through `_contract_valid` → `compare_arguments` → `summarize`. Find: why invalid output zeroes tool accuracy too; how optional arguments are default-canonicalized; where bootstrap CIs come from.
5. `tests/test_schema_parse.py`, `tests/test_score.py` — read the tests as the spec. Run them: `make test`.
6. `evals/run.py` — how a report is produced and how the v1/v2 hash check works.

**Exercise 1 (30 min):** re-score by hand. Take the first 3 predictions in `evals/results/sft-v1-validation.jsonl`, look up their gold records in `data/processed/val.jsonl`, and predict each metric row before running `evals/run.py`. Check yourself against `evals/results/sft-v1-validation.json`.

## Evening 2 — data and training (the model)

1. `scripts/make_tools.py` → `data/tools/seen.json` — what a tool schema looks like here.
2. `scripts/generate_data.py` — templates, value pools, candidate sampling; then `scripts/validate_data.py` — dedupe, 13-gram decontamination, quota selection, hash lock. Read the known-bug notes in `AI_AGENT_HANDOFF.md` §6 (mock date-field matching).
3. `src/mcpilot/prompts.py` + `scripts/train_sft.py` — the exact prompt the model trains on, response-only loss, QLoRA config, smoke-before-full discipline.
4. `scripts/error_analysis.py` + `docs/error_analysis.md` and `docs/error_analysis_v2.md` — how failures become (or don't become) a v2 training round.
5. `scripts/make_v2.py` + `data/tools/tools_sources.md` + `data/processed/v2_review_sheet.csv` — the realistic draft set and your review job.

**Exercise 2 (45 min):** change one scorer rule and watch what moves. E.g., in `score.py` make exact-call also require all *optional* arguments to match, re-run `make test` (see what breaks), re-score `sft-v1-validation` predictions to a scratch report, and compare exact-call/composite before/after. Revert the change. Write down which metric you think is fairer and why.

## Evening 3 — serving and shipping (the demo)

1. `scripts/merge_and_export.py` → `scripts/quantize.sh` → `scripts/serve_llamacpp.sh` — adapter → FP16 → GGUF Q4/Q5 → llama-server (note the Vulkan1 device pin and port 18080).
2. `app/main.py` — validation, rate limiting, no-execution proxy; skim `app/static/index.html` and `scripts/demo_cli.py` (the same flow in a terminal).
3. `evals/predict_llamacpp.py`, `scripts/benchmark.py` — where Q4/Q5 latency numbers come from.
4. `RESULTS.md` → `docs/model_card.md` → `docs/FAQ.md` — how measured results are presented honestly.
5. Skim `AI_AGENT_HANDOFF.md` §6–§11 for the full build story and traps.

**Exercise 3 (45 min):** add one new tool end-to-end. Add a tool to `data/tools/seen.json` (or a scratch copy), write one eval record for it by hand in a scratch JSONL (12 candidates, gold call, fixed `reference_at`), generate a dummy prediction file, score it with `evals/run.py`-style logic via `score_predictions`, and confirm your hand-computed metrics match. That is the whole loop in miniature.

## After the walkthrough

- Fill `data/processed/v2_review_sheet.csv` (`my_verdict`, `my_notes` for all 150 rows) — that un-drafts v2.
- Rotate the tokens per `docs/SECURITY_TODO.md`.
- Record the demo per `docs/DEMO.md`.

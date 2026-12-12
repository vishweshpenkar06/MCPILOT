# MCPilot

A fine-tuned small language model for single-turn MCP tool routing, with a locked execution-based evaluation harness and cheap local GGUF serving.

Given a user request and 12 candidate tools, MCPilot returns one strict JSON tool call or abstains. The project is fully local: QLoRA training on an RTX 3050 4 GB, GGUF Q4/Q5 export, and a local FastAPI + llama.cpp demo. The full specification is in [MCPILOT_BUILD_PLAN.md](MCPILOT_BUILD_PLAN.md).

## Current measured status

Repository, harness, dataset, training, export, benchmark, and demo code are implemented. The only saved model-quality numbers so far are dummy-predictor harness checks:

| Run | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| dummy-seed | 50 | 0.1600 | 0.1600 | 1.0000 |
| dummy-validation | 500 | 0.2000 | 0.2000 | 1.0000 |

Do not replace these with fine-tuning, quantization, frontier-API, or latency claims until the corresponding prediction files and reports exist.

## Dataset

- Train: 2,000 records (1,700 seen-tool calls + 300 no-tool).
- Validation: 500 records (400 seen + 100 no-tool).
- Locked test: 500 records (350 seen + 75 no-tool + 75 unseen-tool).
- Locked test SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`.
- Data card: [data/processed/data_card.md](data/processed/data_card.md).

## Quick checks

```bash
uv sync --extra dev
make lint
make test
uv run --no-sync python evals/run.py --split validation --dummy --report evals/results/dummy-validation.json
```

GPU verification:

```bash
uv sync --extra dev --extra gpu
make gpu-check
```

Optional training stack (large download; install only for Phase 4):

```bash
uv sync --extra dev --extra train
uv run --no-sync python scripts/train_sft.py --smoke
```

## Evaluation

```bash
uv run --no-sync python evals/predict_hf.py --split validation --model Qwen/Qwen2.5-1.5B-Instruct --load-4bit --out evals/results/base-validation.jsonl
uv run --no-sync python evals/run.py --split validation --pred evals/results/base-validation.jsonl --report evals/results/base-validation.json
uv run --no-sync python scripts/final_report.py
```

The locked test split must not be used for prompt, checkpoint, or quantization selection. It is scored once at the final benchmark.

## Local demo

Build llama.cpp with Vulkan, export and quantize the merged model, then serve locally:

```bash
bash scripts/quantize.sh merged
bash scripts/serve_llamacpp.sh
uv sync --extra dev --extra demo
uv run --no-sync uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The demo validates input, rate-limits requests, and never executes tools.

## Repository map

- `src/mcpilot/` — contracts, parsers, scorer, mock execution, prompts, data utilities, rewards.
- `data/tools/` — 48 seen and 10 unseen MCP-style tool schemas.
- `data/processed/` — train/validation splits, data card, decontamination report.
- `evals/` — seed and locked test sets, predictors, scorer CLI, saved reports.
- `scripts/` — data generation/validation, training, merge/export, quantization, serving, benchmarks, final report.
- `app/` — local FastAPI proxy and one static page.
- `docs/` — model card, interview notes, and blog draft.

## Limitations

- Current dataset records are deterministic template-generated synthetic examples, not Gemini-generated records.
- Human review of 100 training examples and all 500 test examples is still required before a publication-grade release claim.
- No fine-tuned accuracy, quantization-loss, frontier-gap, or latency number is claimed until measured reports exist.
- Single-turn routing only; no real MCP execution, multi-turn state, auth, database, or telemetry.

# MCPilot

A fine-tuned small language model for single-turn MCP tool routing, with a locked execution-based evaluation harness and cheap local GGUF serving.

Given a user request and 12 candidate tools, MCPilot returns one strict JSON tool call or abstains. The project is fully local: QLoRA training on an RTX 3050 4 GB, GGUF Q4/Q5 export, and a local FastAPI + llama.cpp demo. The full specification is in [MCPILOT_BUILD_PLAN.md](MCPILOT_BUILD_PLAN.md).

## Headline results (locked test, n=500)

| Model | Tool accuracy | Exact call | Contract valid | p95 latency |
|---|---:|---:|---:|---:|
| Base Qwen2.5-1.5B, 4-bit | 0.046 | 0.044 | 0.046 | 1.587s |
| Base + Outlines constraints | 0.236 | 0.200 | 0.274 | 5.254s |
| Free frontier (`meta/muse-ember-1.1:free`) | 0.758 | 0.734 | 0.758 | 4.731s |
| SFT adapter (QLoRA) | 1.000 | 0.970 | 1.000 | 2.498s |
| Merged FP16 | 1.000 | 0.964 | 1.000 | 1.188s |
| GGUF Q5_K_M (demo variant) | 1.000 | 0.964 | 1.000 | 0.631s |
| GGUF Q4_K_M | 0.998 | 0.950 | 0.998 | 0.711s |

Local latencies are per-record prediction-file latencies on the RTX 3050 at concurrency 1. Full validation/test tables and CIs are in `RESULTS.md` and `evals/results/`.

## Dataset

- Train: 2,000 records (1,700 seen-tool calls + 300 no-tool).
- Validation: 500 records (400 seen + 100 no-tool).
- Locked test: 500 records (350 seen + 75 no-tool + 75 unseen-tool).
- Locked test SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`.
- Data card: [data/processed/data_card.md](data/processed/data_card.md).

## Artifacts

- Model: https://huggingface.co/VIshwesh2006/mcpilot-qwen2.5-1.5b-qlora (adapter, merged FP16, GGUF Q4_K_M/Q5_K_M)
- Dataset: https://huggingface.co/datasets/VIshwesh2006/mcpilot-dataset
- **Continuing this project?** Read [AI_AGENT_HANDOFF.md](AI_AGENT_HANDOFF.md) first — complete build record, decisions, results, commands, and next steps for the next agent.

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
- Record-by-record sign-off of all 500 locked test cases is complete (`docs/review.md`): 344 pass, 147 pass-with-note, 9 questionable event end/start records documented as a known limitation.
- The frontier baseline is a free OpenRouter model (`meta/muse-ember-1.1:free`), not a paid Gemini run; a partial paid Gemini attempt exhausted $0.11 of credits and was discarded.
- Results are on templated synthetic data and should not be read as real-world MCP performance.
- Single-turn routing only; no real MCP execution, multi-turn state, auth, database, or telemetry.

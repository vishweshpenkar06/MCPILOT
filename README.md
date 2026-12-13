# MCPilot

A fine-tuned small language model for single-turn MCP tool routing, with a locked execution-based evaluation harness and cheap local GGUF serving.

Given a user request and 12 candidate tools, MCPilot returns one strict JSON tool call — or abstains when no tool fits. It was fine-tuned locally (QLoRA on an RTX 3050 4 GB), quantized to GGUF, and serves from llama.cpp behind a minimal FastAPI demo. Every headline number below comes from saved predictions scored by script (`evals/results/`); nothing is hand-entered.

![MCPilot local demo routing a docs search](assets/demo.png)

## What this is

In plain English: MCPilot is a small, fine-tuned language model (1.5B parameters) whose only job is to read a user request plus a list of 12 available tools, pick the right tool, fill in its arguments as strict JSON — or say "none of these fit." It is **not** an MCP server: it never executes tools, touches the filesystem, or calls APIs itself. Think of it as the routing layer an MCP client would put in front of its real MCP servers.

## Headline results — locked test (n=500)

350 seen-tool calls, 75 no-tool requests, 75 calls to 10 held-out unseen tools. Hash-locked before any model run (`40747aac…e7`, full hash under [Dataset](#dataset)).

| Model | Tool accuracy | Exact call | Contract valid | Argument F1 | p95 latency |
|---|---:|---:|---:|---:|---:|
| Base Qwen2.5-1.5B-Instruct (4-bit) | 0.046 | 0.044 | 0.046 | 0.113 | 1.587s |
| Base + Outlines constrained JSON | 0.236 | 0.200 | 0.274 | 0.313 | 5.254s |
| Free frontier — `meta/muse-ember-1.1:free` via OpenRouter | 0.758 | 0.734 | 0.758 | 0.810 | 4.731s |
| **QLoRA adapter (this project)** | **1.000** | **0.970** | **1.000** | 0.951 | 2.498s |
| Merged FP16 | 1.000 | 0.964 | 1.000 | 0.946 | 1.188s |
| GGUF Q5_K_M — frozen demo variant | 1.000 | 0.964 | 1.000 | 0.941 | 0.631s |
| GGUF Q4_K_M | 0.998 | 0.950 | 0.998 | 0.933 | 0.711s |

Quantization loss vs merged FP16 on this eval: **Q5_K_M = 0.0 points** (tool and exact), Q4_K_M = −0.2 / −1.4 points. Latencies are per-record prediction-file latencies at concurrency 1 on the RTX 3050 (frontier row is network latency). Local serving has no per-call API fee.

Validation (n=500, used for all selection decisions) tracks the test closely: base exact 0.048 → constrained 0.268 → frontier 0.764 → SFT 0.990 → Q5 0.988 → Q4 0.978. Full tables with bootstrap CIs and per-slice breakdowns: [RESULTS.md](RESULTS.md) and `evals/results/`.

## Generalization gap — v1 (templated) vs v2 (realistic draft)

v2 is a 150-case **DRAFT** set (`evals/testset.v2.jsonl`, pending owner review in `data/processed/v2_review_sheet.csv`) built on real MCP server schemas (filesystem, git, fetch, time, memory) with typos, vague and multi-clause phrasing, missing-information abstentions, and no placeholder values. Scores drop, honestly:

| Model | v1 exact | v2 exact | Gap |
|---|---:|---:|---:|
| Base | 0.044 | 0.053 | +0.009 |
| Merged FP16 | 0.964 | 0.747 | −0.217 |
| GGUF Q5_K_M | 0.964 | 0.767 | −0.197 |
| QLoRA adapter | 0.970 | 0.800 | −0.170 |

The fine-tune still beats the base by ~0.75 exact points on realistic phrasing, but roughly 0.17–0.22 points of the v1 score was template familiarity. Details: [RESULTS.md](RESULTS.md), [error analysis v2](docs/error_analysis_v2.md). Do not quote v1 numbers without this caveat.

## How it works

```text
tools (48 seen + 10 unseen) ──► synthetic data ──► train 2,000 / val 500 / locked test 500
                                                              │
Qwen2.5-1.5B-Instruct ──QLoRA (Unsloth+TRL)──► adapter ──► merged FP16 ──► GGUF Q4/Q5 ──► llama.cpp ──► FastAPI demo
                                                              │
                    eval harness (strict parse → contract → execution scoring + bootstrap CIs) ◄──┘
```

Training/serving share one prompt renderer (`src/mcpilot/prompts.py`): system contract + compact JSON schemas for the 12 candidates + user request; the model must reply with a single JSON object, no markdown. Reported metrics: JSON validity, contract validity (candidate membership + argument-schema validity), tool accuracy, exact call (correct tool + all required arguments), argument micro-F1, abstention recall / false-abstention rate, deterministic mock execution success, and a composite used only for checkpoint selection.

## Dataset

- **Train:** 2,000 (1,700 seen-tool calls + 300 no-tool), 30–100 examples per seen tool.
- **Validation:** 500 (400 seen + 100 no-tool) — used for baselines, checkpoint/quantization selection, error analysis.
- **Locked test:** 500 (350 seen + 75 no-tool + 75 unseen-tool), SHA-256 `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`. Never edited after locking; `evals/run.py --split test` verifies the hash.
- **Generation:** deterministic offline templates (`scripts/generate_data.py`, seed 42) with schema validation, mock-execution filtering, exact dedupe, and 13-gram decontamination against train. Details and biases: [data card](data/processed/data_card.md).
- **Sign-off:** all 500 test records received a record-by-record review pass (agent-performed in the build session, not an independent human review) — 344 pass, 147 pass-with-note, 9 questionable event end/start records documented as a known limitation ([docs/review.md](docs/review.md), verdicts in `data/processed/human_review.jsonl`).

## Artifacts

- **Model:** https://huggingface.co/VIshwesh2006/mcpilot-qwen2.5-1.5b-qlora — LoRA adapter (`adapter/`), merged FP16 (`merged-fp16/`), GGUF Q4_K_M + Q5_K_M (`gguf/`), model card.
- **Dataset:** https://huggingface.co/datasets/VIshwesh2006/mcpilot-dataset — splits, tool corpus, locked test + hash, data card, review verdicts.
- Local-only (gitignored): `.venv/`, `adapters/`, `merged/`, `models/`, `data/raw/`, `.env`.

## Quick checks

```bash
uv sync --extra dev     # lean CPU deps (CI installs exactly this)
make lint               # ruff check + format check
make test               # 14 tests: schema/parse/scorer/mock/prompts/rewards
uv run --no-sync python evals/run.py --split validation --dummy --report evals/results/dummy-validation.json
```

GPU verification (needs the torch-only extra):

```bash
uv sync --extra dev --extra gpu
make gpu-check          # expects CUDA available, RTX 3050, ~4 GiB VRAM
```

## Reproduce from scratch

Full ML extras are a multi-GB download (`--all-extras`); install them only when you reach the training/serving steps. Requires Python 3.12 via uv (never the system Python).

```bash
# 1. Data (deterministic, offline)
uv run --no-sync python scripts/make_tools.py      # 48 seen + 10 unseen schemas
uv run --no-sync python scripts/make_seed.py       # 50 seed eval cases
uv run --no-sync python scripts/generate_data.py --seed 42
uv run --no-sync python scripts/validate_data.py --require-exact   # locks evals/testset.v1.jsonl

# 2. Baselines on validation (locked test stays untouched)
uv run --no-sync python evals/predict_hf.py --split validation --model Qwen/Qwen2.5-1.5B-Instruct --load-4bit --out evals/results/base-validation.jsonl
uv run --no-sync python evals/predict_hf.py --split validation --model Qwen/Qwen2.5-1.5B-Instruct --load-4bit --constrain --out evals/results/constrained-validation.jsonl
uv run --no-sync python evals/predict_openrouter.py --split validation --model meta/muse-ember-1.1:free --max-tokens 512 --out evals/results/frontier-validation.jsonl   # needs OPENROUTER_API_KEY in .env
uv run --no-sync python evals/run.py --split validation --pred evals/results/base-validation.jsonl --report evals/results/base-validation.json

# 3. Train (smoke test first — always)
uv sync --all-extras
uv run --no-sync python scripts/train_sft.py --smoke --max-seq-length 1024 --output-dir adapters/sft-smoke
uv run --no-sync python scripts/train_sft.py --max-seq-length 1024 --epochs 2 --output-dir adapters/sft-v1
uv run --no-sync python evals/predict_hf.py --split validation --model Qwen/Qwen2.5-1.5B-Instruct --adapter adapters/sft-v1 --load-4bit --out evals/results/sft-v1-validation.jsonl
uv run --no-sync python scripts/error_analysis.py --pred evals/results/sft-v1-validation.jsonl --out docs/error_analysis.md

# 4. Merge, quantize, serve (prebuilt llama.cpp b13171 Vulkan; see AI_AGENT_HANDOFF.md §7)
uv run --no-sync python scripts/merge_and_export.py --adapter adapters/sft-v1 --out merged
LLAMA_BIN_DIR=/tmp/opencode/llama-cpp/llama-b13171 CONVERT_SCRIPT=/tmp/opencode/llama.cpp-src/convert_hf_to_gguf.py PYTHON_BIN=$PWD/.venv/bin/python bash scripts/quantize.sh merged
LLAMA_SERVER_BIN=/tmp/opencode/llama-cpp/llama-b13171/llama-server MODEL_PATH=models/mcpilot-q5_k_m.gguf PORT=18080 bash scripts/serve_llamacpp.sh
uv run --no-sync python evals/predict_llamacpp.py --split validation --base-url http://127.0.0.1:18080 --model mcpilot-q5_k_m --out evals/results/q5-validation.jsonl

# 5. Local demo (separate terminal; 8000 is the app, 18080 is llama.cpp — 8080 was occupied here)
LLAMA_BASE_URL=http://127.0.0.1:18080 LLAMA_MODEL=mcpilot-q5_k_m uv run --no-sync uvicorn app.main:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000 — validates input, rate-limits, never executes tools

# 6. Final locked benchmark + summary (run once per frozen variant; do not retune afterwards)
uv run --no-sync python evals/run.py --split test --pred <predictions.jsonl> --report <report.json>
uv run --no-sync python scripts/benchmark.py --url http://127.0.0.1:18080 --n 50 --concurrency 1
uv run --no-sync python scripts/final_report.py
```

<!-- 60-second terminal demo recording lands here as assets/demo.gif (see docs/DEMO.md) -->
![60-second terminal demo](assets/demo.gif)

## Repository map

- `src/mcpilot/` — contracts, strict/lenient parsers, scorer (CIs + slices), mock executor, prompts, data utils, rewards, IO.
- `data/tools/` — 48 seen + 10 unseen tool schemas. `data/processed/` — splits, data card, decontamination report, review verdicts.
- `evals/` — seed + locked tests, HF/Gemini/OpenRouter/llama.cpp predictors, scorer CLI, all saved predictions/reports/charts.
- `scripts/` — tools/seed/data generation & validation, sign-off review, training, merge, quantize/serve, error analysis, benchmark, final report, HF upload.
- `app/` — FastAPI proxy (`/predict`, `/health`) + one static page (`assets/demo.png` is its screenshot).
- `docs/` — [model card](docs/model_card.md), [error analysis](docs/error_analysis.md), [review/sign-off record](docs/review.md), [interview notes](docs/interview_notes.md), [blog draft](docs/blog.md).
- `tests/` — parser/scorer/mock/prompt/reward tests. `.github/workflows/ci.yml` — CPU-only CI.

## Key decisions

- **Fully local (Path B):** 2,000-example QLoRA on the 4 GB RTX 3050 instead of a cloud T4; 1.5B fit, so the 0.5B fallback was never used.
- **Q5_K_M frozen as demo variant** from validation (Q5 exact 0.988 vs Q4 0.978); both were then scored once on the locked test.
- **Frontier baseline** is a free OpenRouter model, not a paid Gemini run (a partial paid attempt exhausted $0.11 of credits and was discarded — see [RESULTS.md](RESULTS.md)).
- **No public Space demo:** HF Docker Spaces now require a paid plan, so the demo is local-only by design. GRPO and vLLM were scoped out of the MVP.
- **Original spec:** [MCPILOT_BUILD_PLAN.md](MCPILOT_BUILD_PLAN.md) — with deviations documented in [AI_AGENT_HANDOFF.md](AI_AGENT_HANDOFF.md), which is the complete build record for the next agent/developer.

## Limitations

- Dataset records are deterministic template-generated synthetic examples — **v1 scores are not real-world accuracy** (the realistic v2 draft shows a 0.17–0.22 exact-call generalization gap; see above).
- 9 locked-test records have event end/start defects (documented in `docs/review.md`); the file was kept unchanged to preserve the lock. That sign-off was an agent-performed record-by-record pass in the build session, not an independent human review.
- The frontier baseline is a free-tier model whose empty reasoning outputs count as invalid; treat its score as a lower-bound reference, not a paid-frontier comparison.
- Single-turn routing only: no real MCP execution, multi-turn state, auth, database, or telemetry. The demo never executes tools.

## License

Code: MIT ([LICENSE](LICENSE)). Base model Qwen2.5-1.5B-Instruct: Apache-2.0. Dataset/model artifacts on Hugging Face: Apache-2.0 (see their cards).

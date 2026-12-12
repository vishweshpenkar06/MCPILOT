# MCPilot — Full Build Plan

**A fine-tuned small language model for MCP tool calling, with a locked eval harness and cheap self-hosted serving.**

> Resume story this project buys you:
> "Fine-tuned Qwen2.5-1.5B with QLoRA for MCP tool calling, improved exact tool-call accuracy from XX% to XX% on a locked 500-case eval, then quantized it to 4-bit GGUF, measured the quality loss, and served it on a 4 GB RTX 3050 laptop at XX tokens/s."

This is the one project your resume is missing. You already have proof that you can build full-stack AI products, RAG systems, agents, and eval harnesses. You do **not** yet have proof that you can work at the model layer: build a dataset, fine-tune, design rewards, evaluate rigorously, quantize, serve, and measure cost/latency/quality tradeoffs. That is exactly what this project adds.

**Read this rule before every phase:** ship the MVP in 3 weeks. Do not add features. Every number on the resume must come from a logged eval run in this repo.

---

## 0. TL;DR

| | |
|---|---|
| **Project name** | MCPilot |
| **Task** | Given a user request and 12 candidate MCP tools, output the correct tool call as strict JSON, or abstain when no tool fits |
| **Base model** | `Qwen/Qwen2.5-1.5B-Instruct` (Apache-2.0; full training on a free T4, smoke tests on your 4 GB RTX 3050) |
| **Training** | QLoRA via Unsloth + TRL. Full runs on Colab/Kaggle T4 (16 GB); local 3050 only for short-context smoke tests. Optional GRPO on cloud only |
| **Eval** | Locked 500-case set, execution-based scoring, bootstrap confidence intervals, slice analysis |
| **Serving** | GGUF Q4_K_M via llama.cpp. Local RTX 3050 (Vulkan/CUDA) for the fast demo; HF CPU Space for the always-on slow demo. vLLM only on a rented 16 GB GPU |
| **Demo** | FastAPI + one static page. Fast path: local RTX 3050. Public path: HF Docker Space (CPU, slower) |
| **Budget** | $0–30 total (free Colab/Kaggle + optional rented GPU + data-generation API credits) |
| **Timeline** | 3 weeks MVP at 15–20 h/week; 4–6 weeks for the GRPO + blog version. Add ~1 week if you force everything local |
| **Your hardware** | ASUS TUF F15: i7-12700H (20 threads), 16 GB RAM, RTX 3050 Laptop 4 GB, 742 GB free, Nobara 44, NVIDIA 595 / CUDA 13.2, system Python 3.14 (do not use it) |
| **Hard rule** | Freeze `evals/testset.v1.jsonl` before the first training run and never edit it again |

---

## 0.1 Hardware reality check — your laptop

Detected on your machine:

| Component | Reality |
|---|---|
| GPU | NVIDIA RTX 3050 Laptop, **4,096 MiB VRAM**, driver 595.104.02, CUDA 13.2 |
| CPU | Intel i7-12700H, 20 threads |
| RAM | 16 GB total; 11 GB was already in use when checked |
| Disk | 742 GB free on `/home`; no space constraint |
| OS | Nobara Linux 44 (KDE Plasma 6.7.5, Wayland) |
| Python | System Python 3.14.8; too new for much of the ML stack |
| CUDA toolkit | `nvcc` not installed; PyTorch wheels bundle the runtime |
| Containers | Docker and Podman installed |

What this means:

- **Full QLoRA training of the 1.5B model belongs on a cloud T4 (Colab/Kaggle).** 4 GB VRAM is enough for inference and possibly a very short-context smoke run, not for 4,000 examples at 2,048 tokens.
- **The local 3050 is excellent for the fast demo and quantized inference.** llama.cpp with Vulkan or CUDA runs Qwen2.5-1.5B Q4 comfortably.
- **GRPO and vLLM do not belong on this laptop.** GRPO needs multiple sampled completions per prompt; vLLM needs more KV-cache headroom. Use a rented 16 GB GPU or skip them.
- **Data generation belongs on an API**, not on the laptop. A 1.5B local model generating 6,500–8,000 candidate examples would be slow and lower quality.
- **Close apps before any local GPU run.** 11 GB of RAM was already used at idle; training and model merging need headroom. Check `free -h` before starting.
- **Never use system Python 3.14.** Create a `uv` environment with Python 3.12.

| Task | Run on | Why |
|---|---|---|
| Eval harness, data validation | Laptop CPU | Lightweight, no GPU needed |
| Data generation | Frontier API | Quality and speed; 6.5–8k candidates cost a few dollars |
| QLoRA smoke test (50–200 examples) | Local 3050, max_seq 768–1,024 | Catches bugs before spending cloud time |
| Full QLoRA training (4k examples) | Colab/Kaggle T4 16 GB | 2,048-token sequences and batch size need headroom |
| Merge + GGUF conversion | Laptop CPU/RAM | 16 GB is enough if you close apps |
| Q4/Q5 inference benchmark | Local RTX 3050 via llama.cpp Vulkan | Honest consumer-GPU numbers |
| Fast demo | Local RTX 3050 | A few seconds per request |
| Public demo | HF CPU Space | Always on but slow; disclose latency |
| vLLM throughput | Rented T4/A10G | Optional; not viable in 4 GB |
| GRPO | Colab/Kaggle T4 | Optional and timeboxed; skip if it OOMs |

**Two paths:**

- **Path A (recommended):** cloud-assisted. Train on a free T4, run everything else locally. Fastest and highest quality.
- **Path B (fully local):** reduce scope to 2,000 training examples, max_seq 768–1,024, 1–2 epochs, and Qwen2.5-0.5B if the 1.5B OOMs. Expect 4–10 hours of local training and a lower ceiling. Use this only if you cannot use Colab/Kaggle.

---

## 1. What you will have at the end

- [ ] Public GitHub repo named `mcpilot` with a README whose first screen has: one-line pitch, headline results table, demo GIF, and architecture diagram.
- [ ] A locked 500-case eval set plus a reproducible harness (`make eval`).
- [ ] LoRA adapter, merged 16-bit model, and Q4_K_M GGUF on Hugging Face.
- [ ] A public HF Space demo (CPU, slower) and a local RTX 3050 demo (fast), both running the 4-bit model.
- [ ] An eval report with base vs constrained base vs frontier API vs fine-tuned vs quantized, including hardware-labeled p50/p95 latency and cost per 1,000 calls (cloud-equivalent or clearly labeled local hardware).
- [ ] Model card and dataset card.
- [ ] Three resume bullets with real numbers and three interview stories.
- [ ] Optional: blog post + LinkedIn post explaining the tradeoffs.

**Out of scope for v1:** multi-turn conversations, hundreds of tools, real production MCP integration, multilingual data, RLHF, a polished frontend, user accounts, telemetry. Those are v2 upgrades (Section 21).

---

## 2. Why this task, and why it is not a toy

Real MCP clients and agent frameworks have to choose from dozens of tools. Big models do this well but cost money and add latency. A small, fine-tuned router that picks a tool from a candidate set is a real production pattern: cheaper, faster, self-hostable, and easy to evaluate because the output is structured.

The task is hard enough to be interesting:
- Tool names and descriptions can be similar; the model must discriminate.
- Arguments must satisfy JSON Schema, not just look plausible.
- The model must abstain when no tool fits instead of hallucinating.
- It must generalize to tools it never saw during training.
- It must survive quantization.

The task is small enough to finish:
- Single-turn.
- 12 candidate tools per request.
- One JSON object out.
- Rule-based evaluation. No LLM judge required for the headline metric.

---

## 3. Stack decisions

| Layer | Choice | Why |
|---|---|---|
| Base model | Qwen2.5-1.5B-Instruct | Strong JSON/instruction following at 1.5B, Apache-2.0, Unsloth support. Full training on a 16 GB T4; Q4 inference fits your 4 GB 3050. Stretch: Qwen2.5-3B or Qwen3-1.7B non-thinking only if cloud and stable |
| Training | Unsloth + TRL `SFTTrainer` + PEFT | About 2x faster and roughly half the VRAM vs vanilla QLoRA. Local 3050 is for smoke tests; full runs on a T4 |
| Data validation | Pydantic v2 + `jsonschema` | One source of truth for the response contract and tool schemas |
| Tracking | Weights & Biases free tier, CSV fallback | Every run must be reproducible and comparable |
| Baselines | HF transformers, llama.cpp grammar-constrained decoding, one frontier API | Proves the fine-tune adds value over prompting and structure alone |
| Serving | llama.cpp (GGUF) on the RTX 3050 via Vulkan/CUDA, and on HF CPU; vLLM only on a rented 16 GB GPU | llama.cpp is the only stack that fits 4 GB comfortably and is easy to build on Nobara. vLLM is optional |
| Demo | FastAPI + static HTML/JS; local RTX 3050 and HF Docker Space (CPU) | No Next.js overhead for a one-input demo; two latency profiles |
| CI | GitHub Actions: ruff + pytest only | Do not try to run a GPU model in CI |
| Package manager | `uv` with a managed Python 3.12 | System Python 3.14 is too new for PyTorch/Unsloth wheels; use a pinned venv |
| Local GPU | RTX 3050 Laptop 4 GB (CUDA 13.2 driver) | Smoke tests, Q4 inference, fast local demo. Not enough for 2k-context QLoRA or vLLM |

**Critical serving constraint:** the public demo is CPU-only and free; the local demo is on a 4 GB laptop GPU. Q4_K_M of a 1.5B model is about 1.0–1.2 GB and fits both. On the HF Space's 2 vCPUs, a 12-tool prompt can take 15–60 seconds; that is expected. On the RTX 3050, the same call should be a few seconds. Measure both and label both. If the public demo feels too slow, shorten the demo tool list to 6–8 tools and cap output at 128 tokens; keep the eval at 12 tools.

---

## 4. Architecture

```text
                        +---------------------------+
                        |  Frontier teacher model   |
                        |  (generate queries only)  |
                        +-------------+-------------+
                                      |
                                      v
+----------------+        +----------------------+        +------------------+
| Tool corpus    | -----> | Data generation +     | -----> | train / val /    |
| 48 seen tools  |        | validation pipeline   |        | locked test      |
| 10 unseen tools|        | (schema, dedupe,      |        | (JSONL + SHA256) |
+----------------+        |  decontamination)     |        +---------+--------+
                                      |                          |
                                      v                          v
                           +----------------------+     +----------------------+
                           | QLoRA SFT (Unsloth)  |     | Eval harness         |
                           | optional GRPO        |     | (execution + slices) |
                           +----------+-----------+     +----------+-----------+
                                      |                          |
                                      v                          |
                           +----------------------+              |
                           | Merge -> GGUF Q4/Q5  |              |
                           | llama.cpp (Vulkan)   |              |
                           +----------+-----------+              |
                                      |                          |
                                      v                          v
                           +-----------------------------------------------+
                           | FastAPI demo + HF Space + benchmark report    |
                           +-----------------------------------------------+
```

> **Hardware split:** QLoRA SFT and optional GRPO run on a Colab/Kaggle T4 (16 GB). The laptop handles the data pipeline, eval harness, GGUF conversion, and the fast local demo. The HF Space handles the public slow demo. Do not blur those lines in the README.

### Request contract

Input to the model:

```json
{
  "tools": [
    {
      "name": "search_docs",
      "description": "Search repository documentation and return matching passages.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "query": {"type": "string", "description": "Natural-language search query"},
          "repo": {"type": "string", "description": "Repository in owner/name form"},
          "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5}
        },
        "required": ["query", "repo"]
      }
    }
  ],
  "query": "Find the docs about rate limiting in acme/api, give me the top 3 results."
}
```

Gold output:

```json
{"tool": "search_docs", "arguments": {"query": "rate limiting", "repo": "acme/api", "limit": 3}}
```

Abstention output:

```json
{"tool": null, "arguments": {}, "reason": "No available tool can send an email."}
```

Rules:
- One JSON object, no markdown fences, no prose outside the object.
- `tool` must be one of the candidate tool names or `null`.
- `arguments` must validate against that tool's `inputSchema`.
- Abstain when no candidate tool can satisfy the request.
- 12 candidate tools per request (the gold tool plus 11 distractors). This keeps prompts small and simulates real MCP routing, where a retrieval layer shortlists tools.

---

## 5. Repository layout

```text
mcpilot/
├── README.md                     # pitch, results table, demo GIF, architecture
├── LICENSE                       # MIT for your code
├── pyproject.toml                # uv project, pinned deps
├── Makefile                      # data, train, eval, quantize, bench
├── ENV.md                        # GPU type, package versions, seeds, run dates
├── RESULTS.md                    # every eval run, append-only, with timestamps
├── data/
│   ├── tools/
│   │   ├── seen.json             # 48 tools used in training
│   │   └── unseen.json           # 10 tools used only in the unseen test slice
│   ├── raw/                      # teacher-model candidates, never edited
│   ├── processed/
│   │   ├── train.jsonl
│   │   ├── val.jsonl
│   │   └── data_card.md
│   └── evals/                    # generation scripts for the test set
├── evals/
│   ├── testset.v1.jsonl          # LOCKED. Record SHA256 in ENV.md
│   ├── testset.v1.sha256
│   ├── run.py                    # scores predictions against the locked set
│   ├── predict_hf.py             # HF model / adapter predictions
│   ├── predict_openai.py         # frontier API predictions
│   ├── predict_llamacpp.py       # quantized predictions
│   ├── mock_mcp.py               # deterministic mock tools for execution scoring
│   └── results/                  # predictions + JSON reports + charts
├── src/mcpilot/
│   ├── schema.py                 # ToolCall, Tool, eval record models
│   ├── prompts.py                # chat template + tool rendering
│   ├── parse.py                  # strict parser + lenient demo parser
│   ├── score.py                  # metrics, argument matching, bootstrap CI
│   ├── data.py                   # generation, validation, dedupe, split
│   └── reward.py                 # GRPO reward functions (v2)
├── scripts/
│   ├── generate_data.py
│   ├── validate_data.py
│   ├── train_sft.py
│   ├── train_grpo.py             # optional
│   ├── merge_and_export.py
│   ├── quantize.sh
│   ├── serve_llamacpp.sh
│   └── benchmark.py
├── app/
│   ├── main.py                   # FastAPI proxy to llama-server
│   ├── static/index.html
│   └── Dockerfile                # HF Space target
├── notebooks/
│   ├── 01_sft_colab.ipynb        # training runs on Colab/Kaggle
│   └── 02_eval_analysis.ipynb   # slices, confusion matrix, charts
└── .github/workflows/ci.yml
```

Use `uv init --package mcpilot`, then `uv add` dependencies. Commit the lockfile.

---

## 6. Phase 0 — Setup (Day 1)

**Goal:** a green repo and reproducible environment before any model work.

Steps:
- [ ] Create GitHub repo `mcpilot` (public from day one; an empty repo with a plan is fine).
- [ ] `uv init --package`, then pin **Python 3.12** with `uv python install 3.12` and `uv venv --python 3.12`. Add `.python-version` containing `3.12` and set `requires-python = ">=3.12,<3.13"` in `pyproject.toml`. Do not use the system Python 3.14.8; the ML wheels are not ready for it.
- [ ] Add `torch`, `transformers`, `trl`, `peft`, `datasets`, `accelerate`, `bitsandbytes`, `jsonschema`, `pydantic`, `numpy`, `httpx`, `fastapi`, `uvicorn`, `pytest`, `ruff`.
- [ ] Install the PyTorch CUDA wheel recommended by pytorch.org / Unsloth for your driver (595.x / CUDA 13.2). Prefer a CUDA 12.x wheel if Unsloth or bitsandbytes has not caught up with CUDA 13. Do not install a CUDA toolkit just for PyTorch; the pip wheels bundle the runtime.
- [ ] Add dev-only `unsloth` to the local environment. It can install on your 3050, but use it only for smoke tests. Install the same stack fresh in the Colab/Kaggle notebook for full training.
- [ ] Verify the GPU before anything else:
  ```bash
  uv run python -c "import torch; print(torch.__version__, torch.version.cuda); print(torch.cuda.is_available(), torch.cuda.get_device_name(0)); print(torch.cuda.get_device_properties(0).total_memory / 1024**3, 'GiB')"
  ```
  Expect `True`, `NVIDIA GeForce RTX 3050 Laptop GPU`, and about 4 GiB.
- [ ] Install llama.cpp at Phase 7, not now. Build it with the Vulkan backend (no CUDA toolkit needed) or CUDA if you install the toolkit. Fedora/Nobara packages: `sudo dnf install cmake gcc-c++ make git vulkan-loader-devel vulkan-tools glslc`.
- [ ] Before any local GPU session: `free -h` and `nvidia-smi`. Close the browser and IDE if RAM is tight; 16 GB is enough only when apps are closed.
- [ ] Split dependencies in `pyproject.toml`: core/eval deps stay lean, and `torch`/`unsloth`/training stack go in a `train` extra. CI should not download multi-GB CUDA wheels.
- [ ] Add `ruff` config and a `Makefile` with `lint`, `test`, `eval` targets.
- [ ] Add GitHub Actions: install core + dev only, then `ruff check` and `pytest`. No GPU and no CUDA wheels on the runner.
- [ ] Create accounts: Hugging Face, W&B. Log W&B runs from the first training run.
- [ ] Create `ENV.md` with GPU type and VRAM, driver version (595.104.02 / CUDA 13.2), Python version (3.12), package versions, seeds, llama.cpp commit, and dates. Update it for every training run.
- [ ] Write `RESULTS.md` with an empty table: run ID, model, data, hardware, tool acc, exact match, JSON validity, abstention, p95, cost, notes.

**Acceptance:**
- `make test` passes locally.
- CI is green on push.
- `RESULTS.md` and `ENV.md` exist.
- The GPU check passes: `torch.cuda.is_available()` is `True` and the device has about 4 GiB.
- Python inside the venv is 3.12, not 3.14.
- The repo README says "Work in progress" and links this plan.

**Vibe prompt:** "Scaffold this repo exactly as specified. Use uv with a managed Python 3.12, ruff, pytest, and a Makefile. Add a GPU verification script for the RTX 3050 and a CI workflow. Do not add application code yet."

---

## 7. Phase 1 — Eval harness before data (Days 2–4)

**Goal:** a scoring system that can evaluate any model, including a dummy one, before you spend time training. Evaluation first is the single most important habit in this project.

### 7.1 Write the contract

Implement in `src/mcpilot/schema.py`:
- `Tool` with `name`, `description`, `inputSchema` (MCP naming).
- `ToolCall` with `tool: str | null`, `arguments: dict`, `reason: str | null`.
- `EvalRecord` with `id`, `partition` (`train`/`validation`/`test`), `case_type` (`seen`/`unseen`/`no_tool`), `query`, `tools`, `gold` (a `ToolCall`), and optional `tags`.

Implement strict parsing in `parse.py`:
- `parse_strict(raw)` uses `json.loads` only. This is what JSON-validity metrics use.
- `parse_lenient(raw)` strips code fences and finds the first `{...}` for the demo UI. Never use it for headline metrics.

### 7.2 Write 50 seed test cases by hand

Create `evals/testset.v0.jsonl` with 50 examples:
- 35 seen-tool calls across 5 domains.
- 8 no-tool requests.
- 7 calls using tools you will later hold out (unseen).

Hand-write these deliberately. They are the seed for the 500-case set. Do not generate them with the same prompts you will use for training data.

### 7.3 Build the scorer

Metrics in `score.py`:
- **JSON validity:** raw output parses and satisfies the response schema.
- Invalid or unparseable outputs score 0 on every call metric; they never count as a correct abstention.
- **Tool accuracy:** predicted tool equals gold tool (`null` counts).
- **Argument micro-F1:** per-field comparison. Exact for strings/enums/booleans; integers must match exactly; floats pass when `abs(pred - gold) <= max(1e-6, 0.01 * abs(gold))`; free text is normalized to lowercase/whitespace. Report strict and lenient versions if you add semantic matching.
- **Exact call match:** correct tool plus all required arguments correctly matched.
- **Abstention recall:** fraction of `no_tool` cases predicted `null`.
- **False abstention rate:** fraction of valid cases predicted `null`.
- **Execution success:** send the predicted call to the mock MCP server; success means schema-valid and the mock returns `{"ok": true}`.
- **Composite score:** define once, for example `0.5 * tool_accuracy + 0.2 * exact_call + 0.2 * argument_f1 + 0.1 * abstention_recall`. Use it only for model selection, never as a headline resume number.

Add bootstrap 95% confidence intervals over examples (1,000 resamples) for tool accuracy and exact match. Report `n` for every slice.

### 7.4 Build the mock MCP server

`evals/mock_mcp.py` exposes `call_tool(name, arguments)` with 12 realistic tools and generic handlers for the rest:
- Validate arguments with `jsonschema`.
- Add a few semantic rules: dates must be ISO and in the future; `repo` must match a fixture list; `limit` within range.
- Return deterministic `{"ok": true, "data": ...}` or an error with a reason.
- Never execute shell commands, network requests, or file writes. It is a mock.

### 7.5 Test the harness

Write pytest cases:
- Valid calls score 1.
- Invalid JSON scores 0 and does not crash.
- Hallucinated tool names fail.
- Missing required argument fails.
- Correct abstention passes; false abstention is penalized.
- Numeric tolerance works.
- Bootstrap CI is stable for a fixed seed.
- The locked test file checksum matches.

**Acceptance:**
- [ ] A dummy predictor that always returns `{"tool": null, "arguments": {}, "reason": "test"}` produces a complete report.
- [ ] All harness tests pass.
- [ ] `make eval PRED=path` works and writes JSON + Markdown.
- [ ] Seed `testset.v0.jsonl` hash is computed and stored; the locked v1 hash is added in Phase 2.

**Vibe prompt:** "Implement schema.py, parse.py, score.py, and mock_mcp.py with tests first. Do not build any model code. Use the 50 seed cases in evals/testset.v0.jsonl. Make the report deterministic and include per-slice metrics."

### Concepts to understand before moving on
- Why strict JSON parsing is the primary metric, and why a lenient parser is only a UX convenience.
- Why abstention must be evaluated separately: a model that never abstains can look good on tool accuracy while being unusable.
- Why bootstrap CIs matter with 500 examples: a 2-point difference may be noise.

---

## 8. Phase 2 — Dataset construction (Days 4–8)

**Goal:** 4,000 train, 500 validation, and a locked 500-case test set, all schema-valid, deduplicated, balanced, and decontaminated.

### 8.1 Tool corpus

Create 48 training tools across 6 domains:
1. Repository/docs (10): search, read file, list issues, get issue, create issue, close issue, list PRs, get PR, open pull request, comment.
2. Calendar/email (8): list events, create event, cancel event, find free slot, draft email, send email (mock), search contacts, get contact.
3. Weather/maps (7): current weather, forecast, air quality, geocode, route, travel time, places search.
4. Database/analytics (7): run read-only query, list tables, describe table, aggregate metric, compare periods, filter metric, export CSV.
5. Restaurant/ops (8): check table status, create reservation, cancel reservation, take order, split bill, mark item unavailable, update menu, close shift.
6. Payments/files (8): create invoice, refund, payment status, upload file, list files, delete file, archive file, convert currency.

Create 10 held-out tools (unseen in training): e.g. `translate_text`, `summarize_pdf`, `create_poll`, `book_flight`, `ship_parcel`, `rotate_secret`, `provision_database`, `schedule_post`, `transcribe_audio`, `run_background_check`. Only the test set uses them.

Rules for tool definitions:
- Realistic descriptions, 1–3 sentences.
- JSON Schema with required fields, enums, ranges, and defaults.
- Some pairs must be confusable: `search_docs` vs `search_files`, `create_event` vs `find_free_slot`, `refund` vs `create_invoice`.
- Keep every schema small. No tool should need more than 6 parameters.

### 8.2 Candidate set sampler

For each example, sample 12 tools:
- The gold tool.
- 6–8 same-domain distractors, including at least 2 confusable ones.
- 3–5 tools from other domains. Choose counts that sum to 11 distractors total: 8+3, 7+4, or 6+5.
- Sort tool names deterministically for v1. Later, test order shuffling as an upgrade.
- For `no_tool` examples: 12 tools where no tool can satisfy the request, verified by a human.

### 8.3 Generation strategy

Do not scrape the web. Generate synthetic queries with a current frontier model, then validate them mechanically.
- Teacher: a current cheap frontier model. Record the exact model ID and date. Check the provider's terms for using outputs to train models; use a paid tier if required.
- Per tool: 120–150 candidate examples, half simple, half argument-heavy.
- No-tool: 600 candidates, each paired with a candidate set that provably cannot satisfy the request.
- Unseen tools: 150 test candidates generated separately.

Generation prompt shape:

```text
You are generating data for a tool-calling router.

Given this MCP tool schema:
{tool_json}

Write one realistic user request that requires this tool, and the correct call.
Vary tone, length, formality, and explicitness. Include implicit requests
(e.g. "I need a table for four tomorrow at 8" for create_reservation).
Do not mention the tool name unless a real user would.
Output JSON only:
{"query": "...", "arguments": {...}}
```

Add explicit adversarial categories:
- **Implicit intent:** the user never names the tool.
- **Argument extraction:** relative dates ("next Friday"), numbers, enums, units.
- **Confusable tools:** two tools could fit; the description disambiguates.
- **Missing information:** required argument absent; the model should still produce the best valid call or mark ambiguity in v2. For v1, avoid generating underspecified queries unless the gold marks abstention.
- **No tool fits:** requests for capabilities outside the candidate set.
- **Irrelevant distractor pressure:** the candidate set includes a tempting but wrong similar tool.

### 8.4 Validation pipeline

Every candidate must pass:
1. Response schema validation.
2. Tool name is in the candidate set (or `null` for no-tool).
3. Arguments validate against the tool's `inputSchema`.
4. For tool calls, mock execution returns success; for `null`, no execution is attempted.
5. Dedupe: normalized exact match plus embedding cosine similarity above 0.95 (reuse ONNX MiniLM if you want; otherwise a small sentence-transformers model).
6. Decontamination: no test query may share a 13-gram with any training query; additionally reject near-duplicates by embedding similarity above 0.90.
7. Balance check: no tool has fewer than 40 or more than 150 training examples.
8. Human spot-check: 100 random training examples and all 500 test examples for data-quality errors only, not model tuning. Yes, all test examples. At 8 seconds each, that is about 80 minutes. It is worth it.

Store rejected candidates with reasons in `data/raw/rejects.jsonl`. Report rejection rates.

### 8.5 Splits and freeze

- Train: 4,000.
- Validation: 500, generated separately: 400 seen-tool calls and 100 no-tool examples. Used for model selection. Held-out tools stay test-only.
- Test: 500, locked: 350 seen-tool calls, 75 no-tool, 75 unseen-tool calls.
- Write `evals/testset.v1.jsonl`, compute SHA256, commit both files. Add a CI test that recomputes the hash and fails if it changes.
- Before any model run, inspect test examples only for schema/execution data quality; do not use their content to change prompts or training. After that review, never use the test set for training, prompt selection, or manual iteration. Error analysis uses validation predictions.

**Acceptance:**
- [ ] 100% of accepted examples pass schema and mock execution.
- [ ] Test set is 500 examples, balanced, and hash-locked.
- [ ] Data card documents generation model, dates, filters, rejection rates, and known biases.
- [ ] Decontamination report exists and is clean.
- [ ] `RESULTS.md` notes dataset versions.

**Vibe prompt:** "Build the data pipeline per the plan. Generate a small pilot of 200 examples first, validate everything, and show me rejection reasons and samples before generating the full set. Do not create the locked test set until I approve the pilot."

### Concepts to understand
- Why synthetic data needs mechanical validation, not just "it looks good."
- What data leakage is and why the test set must be generated separately.
- Why you hold out entire tools, not just examples: it tests generalization, not memorization.
- Why class balance matters for abstention metrics.

---

## 9. Phase 3 — Baselines (Days 8–9)

**Goal:** honest "before" numbers on the validation set, without touching the locked test set.

Run these baselines on validation and store raw predictions and metadata. Save the final base-model test predictions only once, in Phase 8, after every prompt and model choice is frozen:
1. **Base model, zero-shot:** Qwen2.5-1.5B-Instruct with the same system prompt, no fine-tuning.
2. **Base model + constrained JSON:** use llama.cpp GBNF or Outlines to force the response schema. This isolates "structure" from "content."
3. **Frontier API baseline:** one current cheap model (Gemini Flash / GPT-4o-mini class). Record exact model ID, date, temperature, and per-1M-token prices.
4. Optional: Qwen2.5-3B zero-shot on cloud only. It will not fit comfortably on the 4 GB 3050.

**Hardware note:** an FP16 1.5B model plus a 12-tool prompt is tight in 4 GB. Run the HF baseline on a Colab/Kaggle T4, or load the base model in 4-bit / as a Q4 GGUF locally. If you use a different runtime for one baseline, record it; do not compare an FP16 cloud baseline with a Q4 local baseline and call the difference a modeling win.

For each baseline, record:
- Raw predictions JSONL.
- Usage tokens, wall-clock latency, p50/p95, and hardware.
- Scores and per-slice scores.
- Date and model version.

Expected pattern (not a promise): the base 1.5B model will produce valid-ish JSON often but pick the wrong tool or invent arguments; constrained decoding improves JSON validity but not tool accuracy; the frontier model should be strong. This gives the fine-tune something real to beat.

**Acceptance:**
- [ ] Three baselines scored on validation; locked test set is still untouched.
- [ ] `RESULTS.md` table v0 committed.
- [ ] Predictions and reports are reproducible from scripts.

**Vibe prompt:** "Add prediction scripts for HF, constrained decoding, and one frontier API. Run the HF baseline on Colab/Kaggle or load it in 4-bit locally; record the hardware for every run. Evaluate each on validation, save raw outputs, and produce a comparison table. Do not touch the locked test set."

---

## 10. Phase 4 — QLoRA SFT v1 (Days 9–12)

**Goal:** a fine-tuned adapter that clearly beats the base model on tool accuracy and exact call match, without regressing abstention.

### 10.0 Where to train

- **Full run (recommended):** Colab free T4 or Kaggle T4/P100 (16 GB). 4,000 examples at 2,048 tokens fit; expect roughly 2–4 hours depending on the session.
- **Local smoke run:** RTX 3050 4 GB, 50–200 examples, `max_seq_length=768–1,024`, batch 1, gradient accumulation 16. This is a bug-catcher, not a training strategy.
- **Local full run (only if you cannot use cloud):** cut to 2,000 training examples, max_seq 768–1,024, 1–2 epochs, LoRA rank 8–16, batch 1. Monitor `nvidia-smi` every few minutes. Expect 4–10 hours. If it OOMs at 768, switch the local dry run to Qwen2.5-0.5B and keep 1.5B for cloud.
- Before any local run: close the browser and IDE, run `free -h`, and plug in the laptop. The 3050 is a 4 GB laptop GPU; thermals and shared RAM are real constraints.

### 10.1 Training format

Render each example with the Qwen2.5 chat template:
- System: role definition, response contract, and compact JSON tool schemas.
- User: the request.
- Assistant: compact gold JSON, no markdown.

Use response-only loss so the model is trained on the answer, not on reproducing the tool schemas. In Unsloth, use `train_on_responses_only` with the Qwen chat markers (`<|im_start|>user\n` and `<|im_start|>assistant\n`). Verify the template with a printed sample before training; wrong markers are a common silent failure.

Prompt skeleton:

```text
You are a tool-calling router. Choose exactly one tool from the available tools,
or abstain if none can satisfy the user's request. Respond with a single JSON
object only, no markdown:
{"tool": "<name>" | null, "arguments": {...}, "reason": "<only when abstaining>"}

Available tools:
<compact JSON array of 12 tool objects>

User request:
<query>
```

### 10.2 Hyperparameters (starting point)

| Parameter | Value |
|---|---|
| Load | 4-bit NF4, float16 compute on T4/3050; use bfloat16 only if the stack confirms support |
| LoRA rank | 16 (cloud); 8–16 (local 4 GB) |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | all linear layers (`q,k,v,o,gate,up,down`) |
| Max sequence length | 2,048 (cloud T4); 768–1,024 (local 4 GB) |
| Per-device batch | 1–2 (cloud); 1 (local) |
| Gradient accumulation | 8–16 |
| Gradient checkpointing | On (both; essential on 4 GB) |
| Learning rate | 2e-4, cosine schedule, 10 warmup steps |
| Epochs | 2–3 (cloud); 1–2 (local fallback) |
| Optimizer | `adamw_8bit` |
| Seed | 42, and record it |
| Evaluation | Every epoch on validation, select by composite score |

### 10.3 Run order

1. **Smoke run on the 3050:** 50 examples, 1 epoch, 10 steps, max_seq 1,024, batch 1. Confirm loss decreases, outputs parse, the adapter saves, and peak VRAM stays under about 3.8 GB. Do not skip this.
2. **Full run on a cloud T4:** 4,000 examples, max_seq 2,048. Check VRAM and step time before leaving it unattended.
3. **Checkpoint every 100 steps to Google Drive** (Colab disconnects). Save the adapter, tokenizer, optimizer state, and a JSON of hyperparameters. On Kaggle, save to `/kaggle/working` and download at the end.
4. **Eval each epoch** on validation. Save predictions, not just loss.
5. **Pick the best checkpoint** by composite score, not by training loss.
6. **Merge** the adapter into a 16-bit model in a separate Colab session, or locally with the browser and IDE closed. Evaluate the merged model on validation; it must match the adapter's scores within noise. If it does not, the merge or chat template is wrong.

### 10.4 Failure modes to check

- **Loss decreases but validation tool accuracy does not:** the model is learning format, not discrimination. Add confusable-tool examples and argument-heavy examples.
- **JSON validity drops:** inspect outputs. Usually the chat template, response-only masking, or truncated sequences caused it.
- **Predicts `null` too often:** check abstention balance and whether no-tool examples dominate the loss.
- **Memorizes tool descriptions:** check performance on unseen tools; if it collapses, the model is relying on names/descriptions, not reasoning. Add name randomization to training as an upgrade, not v1.
- **Overfits after epoch 2:** use the epoch-1 or epoch-2 checkpoint, reduce epochs, or add dropout. Do not add data blindly.
- **CUDA OOM on the 3050:** reduce max_seq to 768, batch to 1, LoRA rank to 8, confirm gradient checkpointing is on, and close other GPU apps. If it still OOMs, stop fighting it: smoke-test with 0.5B locally and train 1.5B on the cloud.
- **Training slows down over time:** check `nvidia-smi` for temperature and clocks. The laptop may be throttling. Use performance mode, a hard surface, and shorter runs.

**Acceptance:**
- [ ] Adapter beats base on tool accuracy and exact call match on validation.
- [ ] JSON validity is at least as good as the constrained baseline.
- [ ] Abstention recall does not collapse.
- [ ] Merged model matches adapter scores.
- [ ] Adapter uploaded to HF (can be private until the end).
- [ ] W&B run link and `ENV.md` record exist, including whether the run was cloud or local, max_seq, and peak VRAM.

**Vibe prompt:** "Write the Unsloth QLoRA training script for Qwen2.5-1.5B-Instruct using response-only loss. Run the 50-example smoke test on the local RTX 3050 with max_seq 1,024 and print one rendered prompt and one generated sample. Run the full training on Colab/Kaggle T4 with max_seq 2,048. Evaluate each epoch on validation and log to W&B. Do not touch the test set."

### Concepts to understand
- LoRA: low-rank adapters added to linear layers; only a small number of parameters are trained.
- QLoRA: the base model is loaded in 4-bit and the adapters are trained in higher precision. It saves VRAM, not quality, if done correctly.
- Why 4 GB is enough for inference but not full training: activations and gradients scale with sequence length and batch, not just parameter count.
- Merging: adding the adapter weights into the base model to produce a standalone model. You must verify the merge with an eval.
- Response-only loss: training only on the assistant answer prevents wasting capacity on copying long tool schemas.
- Chat templates: token-level formatting is part of the model's interface. A mismatch silently degrades everything.

---

## 11. Phase 5 — Error analysis and v2 (Days 12–15)

**Goal:** improve the model by fixing the top failure modes, not by guessing.

Steps:
1. Run the best model on the validation set and save predictions.
2. Build a confusion matrix for tool names. Identify the top 5 confusions.
3. Manually label 50 failures into a taxonomy:
   - Wrong tool, similar description.
   - Right tool, wrong argument value.
   - Right tool, missing required argument.
   - Invalid JSON or schema violation.
   - Hallucinated tool name.
   - False abstention.
   - Failure to abstain when no tool fits.
   - Prompt-following failure (prose, markdown, multiple objects).
4. Slice validation metrics by domain, number of arguments, gold-tool position, query length, seen vs no-tool, and confusable-tool pairs. Unseen-tool metrics are reported only from the final locked test.
5. Fix at most two failure modes per iteration:
   - Add 300–500 targeted training examples.
   - Add confusable pairs.
   - Add argument-extraction examples (relative dates, units, enums).
   - Adjust the system prompt only if the failure is format-related.
6. Retrain from the same base with the same hyperparameters, changing one variable at a time.
7. Cap at two iterations. Diminishing returns are real.

**Acceptance:**
- [ ] Error analysis document with 50 labeled failures and slice table.
- [ ] v2 improves the composite score on validation by a meaningful margin (use bootstrap CIs; if the CI includes zero, call it neutral).
- [ ] `RESULTS.md` records v1 and v2 side by side.
- [ ] Test set is still untouched.

**Vibe prompt:** "Analyze validation predictions: confusion matrix, slice metrics, and 50 failure examples with a proposed taxonomy. Do not retrain yet. Recommend the two highest-impact data fixes with estimated example counts."

---

## 12. Phase 6 — Optional GRPO (Days 15–18, timeboxed to 3 days)

Do this only if SFT is stable and you have time. If it fails, keep SFT and write about what you tried. A failed, well-documented experiment is still interview material; a half-finished one is not.

**Goal:** improve tool choice and argument validity with rule-based rewards, no human preference data.

**Hardware:** do not attempt this on the 4 GB RTX 3050. GRPO holds the model plus multiple sampled completions. Use a Colab/Kaggle T4 (16 GB) or skip it. If cloud is unavailable, keep SFT and write a short note about why GRPO was out of scope. A negative result is fine; an OOM crash loop is not.

Reward design (example weights, tune once):
- +1.0: output is valid JSON and matches the response schema.
- +2.0: tool name is correct.
- +0 to +2.0: argument score, proportional to matched fields.
- +1.5: correct abstention on a no-tool prompt.
- -2.0: hallucinated tool name not in the candidate set.
- -1.0: invalid JSON.
- -1.5: false abstention on a valid prompt.
- Penalize empty or excessively long outputs.

Training setup:
- Prompts: 2,000 training queries with gold calls stored as metadata.
- Group size: 8 on a 16 GB T4 if it fits; otherwise 4. Never on the 4 GB 3050.
- Temperature: 0.8–0.9 for sampling.
- Max completion: 128–192 tokens to control memory.
- One epoch, LoRA only.
- Start from the SFT adapter, not the base model.
- Evaluate on validation every N steps; stop if reward rises but tool accuracy falls (reward hacking).

Fallbacks if GRPO runs out of memory or time:
- **DPO/ORPO:** build preference pairs from best-of-N samples using the rule-based scorer, then train DPO.
- **Rejection-sampling SFT:** keep only samples that pass all rules, add them to the SFT data, and retrain for one epoch.
- **Constrained decoding at inference:** force JSON structure. This is not fine-tuning, but it improves reliability.

**Acceptance:**
- [ ] Reward functions have unit tests.
- [ ] No reward hacking: inspect 30 sampled outputs.
- [ ] Validation metrics improve or stay neutral; otherwise document the negative result and keep SFT.
- [ ] Trained on a cloud T4, not the laptop.
- [ ] Test set remains untouched.

**Vibe prompt:** "Implement the reward functions and unit tests first. Then a minimal GRPO run from the SFT adapter on 2,000 prompts on Colab/Kaggle, never the 4 GB laptop. Print sample completions and rewards before the full run. Timebox to 3 days; if OOM, fall back to rejection-sampling SFT and document it."

### Concepts to understand
- GRPO samples multiple completions per prompt and rewards them relative to each other; no value model is needed.
- Rule-based rewards are only as good as the rules; the model will find loopholes.
- KL regularization keeps the model near the SFT policy; without it, outputs can degrade.

---

## 13. Phase 7 — Quantize and serve (Days 15–19)

**Goal:** a public demo and a credible serving benchmark.

### 13.1 Export

1. Merge the LoRA adapter into the base model (`merge_and_unload`) and save in 16-bit.
2. Verify the merged model on validation again.
3. Build llama.cpp on Nobara. Vulkan is the easiest path because you do not have `nvcc` installed:
   ```bash
   sudo dnf install cmake gcc-c++ make git vulkan-loader-devel vulkan-tools glslc
   git clone https://github.com/ggerganov/llama.cpp
   cd llama.cpp
   cmake -B build -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release
   cmake --build build -j
   ```
   If you prefer CUDA and have installed the CUDA toolkit, use `-DGGML_CUDA=ON` instead. Do not install the full toolkit just for conversion; conversion is CPU-only.
4. Convert and quantize on the laptop (CPU/RAM; close apps, 16 GB is enough). Use a separate Python 3.12 environment for llama.cpp so you do not fight the project's ML dependencies:
   ```bash
   uv venv .venv-llamacpp --python 3.12
   source .venv-llamacpp/bin/activate
   uv pip install -r requirements.txt
   python convert_hf_to_gguf.py ../merged --outfile mcpilot-f16.gguf --outtype f16
   ./build/bin/llama-quantize mcpilot-f16.gguf mcpilot-q4_k_m.gguf Q4_K_M
   ./build/bin/llama-quantize mcpilot-f16.gguf mcpilot-q5_k_m.gguf Q5_K_M
   ```
   Do not use the system Python 3.14 for conversion. Unsloth can also export GGUF directly (`save_pretrained_gguf`), but the manual path is easier to debug and version.
5. Upload the adapter, merged model, and GGUF files to Hugging Face. Use clear names and a model card.

### 13.2 Evaluate every quantization

Compare Q4_K_M and Q5_K_M quality on validation with the same prompt and decoding settings, then freeze which variant the demo will ship. Do not use locked-test results to choose the variant. In Phase 8, evaluate both variants on the locked test set for the final table.

Quality is a property of the weights; latency is a property of the hardware. Benchmark latency separately on the RTX 3050 (Vulkan/CUDA) and on CPU.

| Variant | Test tool acc | Test exact match | Test JSON validity | p95 c1 on RTX 3050 | p95 c1 on CPU | Size |
|---|---|---|---|---|---|---|
| Merged 16-bit (cloud T4) | | | | n/a | n/a | |
| Q5_K_M (3050 / CPU) | | | | | | |
| Q4_K_M (3050 / CPU) | | | | | | |

If Q4 quality drops materially on validation, ship Q5 in the demo and say so. Honesty is the point. Do not put a CPU latency number in the same column as a GPU number, and do not retune after seeing the test scores.

### 13.3 Serve

- **Fast local demo (RTX 3050, Vulkan or CUDA):**
  ```bash
  ./build/bin/llama-server --list-devices
  ./build/bin/llama-server -m mcpilot-q4_k_m.gguf --host 127.0.0.1 --port 8080 \
    --device Vulkan1 -c 2048 -np 1 -ngl 99 --jinja
  ```
  `-ngl 99` offloads layers to the GPU. On a hybrid laptop, `--list-devices` may show the Intel iGPU as `Vulkan0` and the RTX 3050 as `Vulkan1`; pass the NVIDIA device name from that list explicitly, or llama.cpp may run on the iGPU and feel broken. With 4 GB, use `-c 2048` and `-np 1`; a 4k context plus parallel slots can push you into OOM. The exact flags depend on the llama.cpp version; check `llama-server --help`.
- **Public demo:** deploy to a Hugging Face Docker Space (CPU). Set `MODEL_PATH` and download the GGUF at startup or bake it into the image if size permits. Run `llama-server` as a background process in the container (or use `llama-cpp-python`) behind the same FastAPI `/predict` contract as the local demo; do not maintain two different inference paths. Free Spaces have 2 vCPUs and sleep; a 12-tool prompt can take 15–60 seconds. Display the latency, add a queue/rate limit, and make the "CPU demo, not a latency benchmark" note obvious.
- Build a small FastAPI proxy in `app/main.py`:
  - `POST /predict` takes `{query, tools}` and forwards a rendered prompt.
  - Validate the response with Pydantic.
  - Enforce input size limits, a max of 12 tools, and a request timeout.
  - Add a simple in-memory rate limit for the public demo.
  - Do not expose arbitrary tool execution.
- Build one static page: a query box, a tool-set selector, and the predicted JSON. Show the raw latency. Keep it deliberately small.
- **Optional vLLM benchmark:** only on a rented T4/A10G. It will not fit comfortably in 4 GB with a useful context. If you skip it, do not claim vLLM experience.

**Acceptance:**
- [ ] Q4 and Q5 compared on validation; demo variant frozen before the Phase 8 locked-test run.
- [ ] Local RTX 3050 and HF CPU latencies are both measured and labeled with hardware.
- [ ] Public demo works from a phone.
- [ ] README has a GIF of the demo.
- [ ] Demo has timeouts, size limits, and a rate limit.
- [ ] No API keys or secrets in the repo or the Space.
- [ ] `MODEL_LICENSE` and attribution are correct.

**Vibe prompt:** "Build llama.cpp with Vulkan on Nobara, export and quantize the model, compare Q4/Q5 on validation, and freeze the demo variant. Do not touch the locked test set; Phase 8 will score both variants. Benchmark latency on the RTX 3050 and on CPU separately. Build the FastAPI demo with strict input validation and rate limiting. Keep the UI to one page. Do not add auth or a database."

---

## 14. Phase 8 — Final benchmark (Days 19–21)

**Goal:** one table and one chart that tell the whole story.

Before this phase, freeze the model, prompt, quantization choice, and decoding settings. Run each frozen variant once on the locked test set; do not retune after seeing the results.

Run the final locked evaluation for:
1. Base model, zero-shot.
2. Base model + constrained decoding.
3. Frontier API (date-stamped).
4. SFT model, 16-bit.
5. SFT model, Q5_K_M.
6. SFT model, Q4_K_M.
7. SFT + GRPO, if it helped.

Report:
- JSON validity.
- Tool accuracy with 95% bootstrap CI.
- Exact call match.
- Argument micro-F1.
- Abstention recall and false abstention rate.
- Execution success.
- p50/p95 latency: concurrency 1 for API, RTX 3050, and HF CPU; concurrency 8 for a rented T4/vLLM. If you test concurrency 8 on the 3050 with `-np 1`, label it queued throughput, not parallel GPU slots.
- Cost per 1,000 calls, or an explicit statement that local hardware has no per-call fee.

### Cost methodology

- **API:** use the provider's returned token counts, multiply by the date-stamped per-token price, and include retry overhead. Record the exact model ID and date.
- **Self-hosted cloud GPU:** `GPU $/hour ÷ measured calls/hour` at a stated utilization (use concurrency 8, not idle). Include the serving stack, not training cost. State assumptions explicitly.
- **Your RTX 3050 laptop:** this is not a cloud cost model. Report tokens/s, p95 latency, and "no per-call API fee"; do not invent a $/1,000 number from laptop hardware unless you amortize the laptop cost and state that assumption. If you want a cloud-equivalent cost, rent a T4 for 1–2 hours and measure there.
- **HF CPU Space:** report latency and throughput only; it is a demo, not a production cost model.
- **Do not mix hardware.** Every latency and cost row must name the hardware it was measured on.

Example: if a rented T4 costs $0.35/hour and the server handles 3,600 calls/hour at concurrency 8, the compute cost is about $0.10 per 1,000 calls, before overhead. Use your measured numbers, not this example.

### Charts

- Bar chart: tool accuracy by model with CI error bars.
- Tradeoff scatter: cloud-equivalent cost per 1,000 calls vs tool accuracy for API and cloud-served models. Show the local 3050 separately in the latency/throughput chart; "no per-call fee" is not a comparable cloud cost.
- Quality vs quantization level.
- Latency by hardware (RTX 3050 vs CPU vs rented T4), clearly separated. Keep charts simple; use matplotlib.

**Acceptance:**
- [ ] Every number in the README is generated by a script from raw predictions.
- [ ] Reports include `n`, date, model versions, prompt hash, decoding settings, and hardware.
- [ ] Cost assumptions are explicit.
- [ ] `RESULTS.md` is complete and consistent.

**Vibe prompt:** "Generate the final comparison table and three charts from the saved prediction files. Do not re-run or edit numbers by hand. Add the exact commands and metadata to the report."

---

## 15. Phase 9 — Publish and polish (Days 21–24)

**README first screen:**
- One-line pitch.
- Headline table (base vs SFT vs quantized vs frontier) with accuracy, latency, cost.
- Demo GIF.
- Architecture diagram.
- "Why this exists" in 3 sentences.
- Reproduce in 4 commands.
- Limitations.
- Hardware disclosure: training on a cloud T4; serving numbers separately for the RTX 3050 laptop and the HF CPU Space.

**Model card:**
- Base model and license.
- Training data: synthetic, teacher model, filters, sizes, known biases.
- Intended use: single-turn tool routing over a shortlist of 12 tools.
- Out-of-scope: general chat, multi-turn, untrusted tool descriptions, high-stakes decisions.
- Eval table with slices.
- Quantization results.
- Limitations and failure modes.

**Dataset card:**
- Generation method, teacher model, prompts, filters, rejection rates.
- Human review process.
- Licensing and terms-of-service notes.
- No PII; synthetic only.

**Extras:**
- Blog post: "What I learned fine-tuning a 1.5B model for MCP tool calling." Include the failure analysis, not just the win.
- LinkedIn post with the cost/quality chart and a link to the demo.
- Pin the repo and the demo on GitHub.
- Add a `CITATION.cff` if you want.
- Add a short `docs/interview_notes.md` with the three stories below.

**Acceptance:**
- [ ] A stranger can clone, install, and run the eval from the README.
- [ ] The demo link works.
- [ ] The model and dataset cards are accurate.
- [ ] No secrets, no PII, no unlicensed data.
- [ ] CI is green.

---

## 16. Phase 10 — Resume and interview packaging

### 16.1 Resume bullets (fill with measured numbers only)

Put MCPilot at the top of Projects once it ships:

- "Fine-tuned Qwen2.5-1.5B with QLoRA for MCP tool calling, improving exact tool-call accuracy from XX% to XX% on a locked 500-case eval that includes 10 held-out tools."
- "Built an execution-based eval harness (JSON-Schema validity, argument F1, abstention recall, bootstrap CIs) and benchmarked the model against frontier APIs with date-stamped cost/latency."
- **If you measured on a rented cloud GPU:** "Cut cost per 1,000 calls from $X (API) to $Y (self-hosted T4) by quantizing to 4-bit GGUF, with less than X points of quality loss and p95 latency of XX ms."
- **If you measured on the laptop:** "Served a 4-bit GGUF on a 4 GB RTX 3050 laptop at XX tokens/s with p95 latency of XX ms, eliminating per-call API fees; measured an XX-point quantization quality drop."

Update the summary with: "fine-tunes and serves small open models for tool calling."

Update skills with: PyTorch, Hugging Face Transformers/TRL/PEFT, QLoRA, quantization (GGUF/AWQ), llama.cpp. Add vLLM only if you actually ran the GPU benchmark. Only add what you actually used and can defend.

### 16.2 Three interview stories

1. **Evaluation rigor:** why you locked the test set, why you used execution-based scoring, why bootstrap CIs changed how you interpreted a 2-point gain.
2. **A failure you fixed:** the top confusion pair, what data you added, and what happened to the slice metrics.
3. **A tradeoff you measured:** quantization quality loss vs cost/latency, and why you shipped Q4 or Q5 in the demo.

### 16.3 Likely questions

- Why fine-tune instead of prompting? Answer with the base vs frontier vs fine-tuned table.
- Why QLoRA instead of full fine-tuning? VRAM, cost, speed, and the small dataset.
- How did you prevent leakage? Separate generation, decontamination, hash-locked test set, no test tuning.
- Why 1.5B? Fits the free cloud training GPU and a 4 GB laptop GPU for serving; the task is narrow. What would you change with a 7B model?
- How do you know the eval is valid? Contract, mock execution, human review, CIs, slices, baselines.
- What did quantization cost? The measured table, not a guess.
- How would you serve 1M calls/day? vLLM batching, prefix caching of tool schemas, autoscaling, fallback to a frontier API on low confidence.
- What would you do with 10x compute? Bigger base, GRPO, more adversarial data, tool retrieval over hundreds of tools.

---

## 17. Vibe-coding playbook

You are going to build this with an agent. These rules keep the agent from producing a plausible-looking project with fake numbers.

1. **One phase per session.** Do not ask for the whole project in one prompt. End each session with the acceptance checklist.
2. **Freeze the test set.** Put the SHA256 in `ENV.md` and a CI check. If the agent proposes editing it, refuse.
3. **Tests before code** for deterministic pieces: schema, parser, scorer, rewards, data validation. These are cheap and catch most silent bugs.
4. **Smoke run before full run.** 50 examples, 10 steps, one batch, on the local 3050 with max_seq 1,024. Print one rendered prompt and one decoded output. Most training bugs are visible here.
5. **Pin versions.** Record Python, CUDA, torch, transformers, trl, peft, unsloth, llama.cpp commit, and seeds in `ENV.md`. APIs for TRL/GRPO and llama.cpp move fast; always check the installed version's signature with `inspect.signature` or the local docs.
6. **No invented numbers.** Every metric must be copied from `evals/results/*.json` or W&B. Put run IDs in `RESULTS.md`.
7. **Commit at every green checkpoint.** Tag training runs (`sft-v1`, `sft-v2`, `grpo-v1`). Keep predictions and reports in the repo (they are small).
8. **Human-review the data.** The agent can generate 6,500–8,000 candidate examples in minutes; it cannot judge whether they are realistic. Review 100 training examples and all 500 test examples.
9. **Timebox experiments.** GRPO gets 3 days, on cloud only. If it is not working, keep SFT, document the attempt, and move on.
10. **Never paste secrets.** Use environment variables and `.env.example`. Revoke any key that touches a notebook, a log, or a screenshot.
11. **Do not let the agent "improve" the eval to make numbers better.** The eval is the product. Changing it is a research decision, not a refactor.
12. **Keep the demo boring.** One endpoint, one page, strict limits. No auth, no database, no user uploads.
13. **Respect the 4 GB card.** If a local run OOMs twice, move the job to cloud or reduce scope. Do not spend a day shaving 100 tokens off the context window to pretend a laptop is a training server.

### Agent prompt template

```text
We are building MCPilot. Read MCPILOT_BUILD_PLAN.md and follow Phase N only.

Constraints:
- Do not edit evals/testset.v1.jsonl or its hash.
- Do not invent metrics; use the existing harness and save raw predictions.
- Make the smallest change that satisfies the acceptance criteria.
- Write tests for deterministic code first.
- Run the smoke test before any full run and show me the output.
- Stop after the acceptance checklist and summarize what changed.
```

### Per-session checklist

- [ ] Did I run the tests?
- [ ] Did I run the smoke experiment?
- [ ] Did I check free RAM and GPU temperature before the run?
- [ ] Are the raw predictions saved?
- [ ] Is `RESULTS.md` updated, including the hardware?
- [ ] Did the test hash stay the same?
- [ ] Did I commit with a clear message?
- [ ] Can I explain the change in one sentence?

---

## 18. Risk register

| Risk | Likelihood | Mitigation |
|---|---|---|
| Colab disconnects mid-training | High | Checkpoint every 100 steps to Drive; use Kaggle 30h/week as a backup; keep runs short |
| CUDA OOM on T4 or the 4 GB 3050 | High | Cloud: batch 1, grad accum, max seq 2,048, 4-bit base. Local: max seq 768–1,024, batch 1, LoRA r=8, gradient checkpointing; if still OOM, cloud or 0.5B |
| 4 GB VRAM not enough for local full training | High | Treat local as smoke-only; train 1.5B on a T4. Do not burn a week shaving context |
| System Python 3.14 breaks ML wheels | High | uv-managed Python 3.12; never use system Python |
| 16 GB RAM pressure (11 GB already used) | High | Close browser/IDE; check `free -h`; merge on Colab if needed |
| Laptop thermal throttling | Medium | Plugged in, performance mode, hard surface, monitor `nvidia-smi`; shorter runs |
| CUDA 13.2 driver vs PyTorch/Unsloth wheel mismatch | Medium | Use the wheel recommended by Unsloth/PyTorch; prefer cu12x if cu13 wheels are not supported; pin versions |
| Public CPU demo feels broken (slow) | High | Disclose latency, queue/rate limit, 6–8 demo tools, cap output; use the local 3050 for live demos |
| Generated data is unrealistic or duplicates | High | Mechanical validation, dedupe, human review, rejection log; generate a pilot first |
| Test set contamination | Medium | Separate generation prompts, 13-gram check, embedding near-duplicate check, hash lock |
| Fine-tune overfits | Medium | Eval each epoch, early stop, 2 epochs, dropout; do not chase training loss |
| Merge/template bugs | Medium | Print a rendered prompt; compare merged vs adapter scores; assert tokenization |
| Quantized model degrades | Medium | Evaluate Q4 and Q5; ship the one that holds up; report the loss |
| Frontier API changes price/model | High | Date-stamp everything; store exact model ID and price source |
| GRPO reward hacking | Medium | Inspect samples, unit-test rewards, compare tool accuracy, KL regularization, timebox |
| Demo abuse or cost | Low | Self-hosted model, rate limit, input caps, no arbitrary execution |
| Scope creep | High | Out-of-scope list in Section 1; ship the MVP first |
| Agent invents numbers | Medium | Single source of truth in `eval/results`; reject any number without a run ID |

---

## 19. Hardware, time, and cost

### Your machine (detected)

| Component | Value |
|---|---|
| Laptop | ASUS TUF Gaming F15 FX507ZC4 |
| CPU | Intel Core i7-12700H, 20 threads |
| RAM | 16 GB (15.2 GiB usable); 11 GB was in use when checked |
| GPU | NVIDIA RTX 3050 Laptop, 4,096 MiB VRAM |
| Driver / CUDA | 595.104.02 / CUDA 13.2 |
| Disk | 742 GB free on `/home` |
| OS | Nobara Linux 44, KDE Plasma 6.7.5, Wayland |
| Python | System 3.14.8 (do not use); create 3.12 with uv |
| CUDA toolkit | Not installed (`nvcc` absent); use PyTorch wheels and llama.cpp Vulkan |
| Containers | Docker and Podman installed |

### What runs where

| Task | Where | Notes |
|---|---|---|
| Eval harness, data validation | Laptop CPU | No GPU required |
| Data generation (6.5–8k candidates) | Frontier API | $5–15; check terms |
| QLoRA smoke test | RTX 3050, max_seq 768–1,024 | 50–200 examples; catch bugs |
| Full QLoRA SFT | Colab/Kaggle T4 16 GB | 4k examples, max_seq 2,048 |
| GRPO | Colab/Kaggle T4 or skip | Not viable in 4 GB |
| Merge + GGUF conversion | Laptop CPU/RAM | Close apps; 16 GB is enough |
| Q4/Q5 inference | RTX 3050 via llama.cpp Vulkan/CUDA | Fast local demo; `-ngl 99 -c 2048 -np 1` |
| Public demo | HF CPU Space | Always on, but 15–60s per request |
| vLLM throughput | Rented T4/A10G only | Optional; do not claim it if skipped |

### Cost

| Item | Free path | Paid fallback |
|---|---|---|
| Training | Colab free T4 (sessions ~2–4h) or Kaggle T4/P100 30h/week | RunPod/Vast T4 or A10G, $0.20–0.60/h for a few hours |
| Data generation | Free tiers if terms allow | Paid API, roughly $5–15 for 6.5–8k short candidates |
| Tracking | W&B free | CSV |
| Model hosting | HF free | HF PRO if needed |
| Demo | Local 3050 + HF CPU Space | Small GPU Space or VPS |
| Domain | None | None |

Total realistic spend: **$0–30**.

### Time

- Week 1: setup, harness, tool corpus, pilot data, baselines.
- Week 2: full data, cloud SFT v1, eval, error analysis, SFT v2.
- Week 3: quantize, serve on the 3050, demo, final benchmark, README, resume bullets.
- Weeks 4–6: GRPO (cloud, optional), blog, polish, applications.
- Fully local fallback: add about a week and reduce scope to 2,000 examples, 768–1,024 tokens, 1.5B or 0.5B.

If you only have one week: build the harness, 1,000 examples, one cloud SFT run, Q4 export, and a local 3050 demo. A smaller, honest project beats an unfinished ambitious one.

---

## 20. Success targets (targets, not promises)

| Metric | Target |
|---|---|
| JSON validity | ≥ 99% |
| Tool accuracy, seen tools | ≥ 90% |
| Tool accuracy, unseen tools | ≥ 80% |
| Exact call match | ≥ 75% |
| Abstention recall | ≥ 90% |
| False abstention rate | ≤ 5% |
| Improvement over base tool accuracy | ≥ 15 points |
| Frontier gap on seen tools | Within 5 points at < 10% of cloud-equivalent cost, or a clearly explained tradeoff |
| Quantization quality loss | ≤ 2 points at Q4_K_M |
| p95 latency, 16-bit on a rented T4 | < 1 s for ~100 output tokens (measure) |
| p95 latency, Q4 on the RTX 3050 | < 3 s for ~100 output tokens (measure) |
| HF CPU Space latency | Report it; 15–60 s is acceptable for a free demo, but label it |
| Local smoke test | 50 examples, 10 steps, no OOM in 4 GB |

If a target is not met, report the real number and explain why. That is more impressive than a fake target.

---

## 21. Later upgrades (v2 and v3)

### Model quality
| Upgrade | Effort | Why it is impressive |
|---|---|---|
| Qwen2.5-3B or Qwen3-1.7B base | S | Shows you can trade quality for serving cost |
| DPO/ORPO on best-of-N pairs | M | Preference optimization without human labels |
| Distill from a frontier teacher | M | Real distillation loop: teacher labels, student trains, eval |
| Reasoning traces before the JSON | M | Tests whether a short rationale improves tool choice; measure latency cost |
| Multi-turn tool use with state | L | Moves from routing to agentic behavior; much harder eval |
| Parallel/multiple tool calls | M | Real assistants often need more than one call |
| Tool retrieval over 100s of tools | M | Two-stage system: retriever shortlists, model routes; measure end-to-end |
| Name/description randomization | S | Tests whether the model reasons or memorizes |
| Adapter merging / model soup | M | Cheap ensemble of SFT and GRPO adapters |

### Data
| Upgrade | Effort | Why it is impressive |
|---|---|---|
| Real user queries from RepoPrism logs (with consent) | M | Distribution shift from synthetic to real |
| Active learning on low-confidence failures | M | Label only what the model gets wrong |
| Multilingual queries (Hindi/Marathi/English) | M | Local relevance; measure per-language slices |
| Adversarial prompt injection in tool descriptions | M | Security-aware tool routing |
| Ambiguous requests requiring clarification | M | Better abstention/asking behavior |
| Public dataset release | M | Citation and visibility |

### Evaluation
| Upgrade | Effort | Why it is impressive |
|---|---|---|
| Expand to 1,000–2,000 locked cases | M | Tighter confidence intervals |
| Human agreement study on argument scoring | M | Shows the metric is trustworthy |
| Calibration and confidence-based fallback | M | Route low-confidence calls to a frontier API |
| Position-bias and order-robustness tests | S | Catches a common hidden failure |
| Cost-aware evaluation (quality per dollar) | S | The metric that actually matters in production |
| Public benchmark subset (BFCL-style) | L | External validity; do not overclaim |

### Serving and infra
| Upgrade | Effort | Why it is impressive |
|---|---|---|
| vLLM with continuous batching + prefix caching of tool schemas | M | Real throughput and latency gains |
| AWQ/GPTQ + vLLM comparison vs GGUF | M | Quantization stack tradeoffs |
| Speculative decoding with a tiny draft model | L | Advanced inference optimization |
| Kubernetes autoscaling + canary | L | Production deployment story |
| Prometheus/Grafana metrics and a cost dashboard | M | Operability, ties to your RepoPrism experience |
| On-device demo (WebGPU/ExecuTorch/llama.cpp WASM) | L | Local-first story, ties to DineSense |
| Shadow mode vs frontier API | M | Safe production rollout with real traffic |

### Product and career
| Upgrade | Effort | Why it is impressive |
|---|---|---|
| Integrate as the router inside RepoPrism's MCP server | M | Ties two projects together into one system story |
| Human-in-the-loop approval for risky tools | M | Safety and product judgment |
| Feedback loop from accepted/rejected calls | L | Active improvement in production |
| Blog post + conference/meetup talk | S | Communication signal |
| arXiv workshop paper | L | Research signal, only if the eval is solid |

Pick at most two upgrades after the MVP. Depth beats another half-finished feature.

---

## 22. Final acceptance checklist

- [ ] Locked test set hash unchanged since Phase 2.
- [ ] A fresh clone can run `make eval` and reproduce the headline table from saved predictions.
- [ ] README headline numbers match the eval reports exactly.
- [ ] Model card states limitations and synthetic-data provenance.
- [ ] Quantization quality loss is measured, not assumed.
- [ ] Cost per 1,000 calls is computed from measured throughput and date-stamped prices, or explicitly replaced with "no per-call fee" for local serving.
- [ ] Every latency number names its hardware (RTX 3050 / HF CPU / rented T4).
- [ ] Demo is public, rate-limited, and has no secrets.
- [ ] Resume bullets contain only measured numbers.
- [ ] You can explain every design choice in Section 16.3 without notes.
- [ ] Repo is pinned on GitHub and linked from your resume.

---

## Appendix A — Commands

```bash
# Setup (do not use system Python 3.14)
uv python install 3.12
uv venv --python 3.12
uv sync
uv run python -c "import torch; print(torch.__version__, torch.version.cuda); print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
make lint
make test

# Data pilot, then full generation
uv run python scripts/generate_data.py --pilot 200
uv run python scripts/validate_data.py --input data/raw/pilot.jsonl
uv run python scripts/generate_data.py --full
uv run python scripts/validate_data.py --input data/raw/candidates.jsonl --out data/processed

# Lock the test set (once)
shasum -a 256 evals/testset.v1.jsonl | tee evals/testset.v1.sha256

# Baselines on validation (run HF on Colab/Kaggle or load in 4-bit locally)
uv run python evals/predict_hf.py --split validation --model Qwen/Qwen2.5-1.5B-Instruct --out evals/results/base-val.jsonl
uv run python evals/run.py --split validation --pred evals/results/base-val.jsonl --report evals/results/base-val.json

# Train (full run: Colab/Kaggle T4; smoke: local RTX 3050 with max_seq 1024)
# See notebooks/01_sft_colab.ipynb. 50-example smoke first, then full run.

# Evaluate adapter/merged/quantized
uv run python evals/predict_hf.py --model ./merged --out evals/results/sft16.jsonl
uv run python evals/run.py --pred evals/results/sft16.jsonl --report evals/results/sft16.json

# Build llama.cpp on Nobara with Vulkan (no nvcc required)
sudo dnf install cmake gcc-c++ make git vulkan-loader-devel vulkan-tools glslc
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
cmake -B build -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build -j

# Export and quantize (in the llama.cpp checkout; close apps first)
uv venv .venv-llamacpp --python 3.12
source .venv-llamacpp/bin/activate
uv pip install -r requirements.txt
python convert_hf_to_gguf.py ../merged --outfile mcpilot-f16.gguf --outtype f16
./build/bin/llama-quantize mcpilot-f16.gguf mcpilot-q4_k_m.gguf Q4_K_M
./build/bin/llama-quantize mcpilot-f16.gguf mcpilot-q5_k_m.gguf Q5_K_M

# Fast local demo on the RTX 3050 (4 GB: one slot, 2k context)
./build/bin/llama-server --list-devices   # pick the RTX 3050, not the Intel iGPU
./build/bin/llama-server -m mcpilot-q4_k_m.gguf --host 127.0.0.1 --port 8080 \
  --device Vulkan1 -c 2048 -np 1 -ngl 99 --jinja
uv run python scripts/benchmark.py --url http://localhost:8080 --concurrency 1 --n 200
# Optional concurrency 8: with -np 1 this is queued throughput, not parallel GPU slots.

# If you skip the optional vLLM benchmark, do not list vLLM on the resume.
```

## Appendix B — Data record format

```json
{
  "id": "seen-000123",
  "partition": "test",
  "case_type": "seen",
  "query": "Pull up the last three issues labeled bug in acme/api.",
  "tools": [
    {"name": "search_docs", "description": "...", "inputSchema": {"type": "object"}},
    {"name": "list_issues", "description": "...", "inputSchema": {"type": "object"}}
  ],
  "gold": {
    "tool": "list_issues",
    "arguments": {"repo": "acme/api", "label": "bug", "limit": 3}
  },
  "tags": ["argument-heavy", "repo-domain"]
}
```

For no-tool examples, `gold.tool` is `null` and `gold.reason` is required.

## Appendix C — Resume bullet template

Use only after the final benchmark. Replace every `XX` with a number copied from `RESULTS.md`.

```text
MCPilot: Fine-Tuned Small Model for MCP Tool Calling | Python, PyTorch, Unsloth, TRL, llama.cpp, GGUF
• Fine-tuned Qwen2.5-1.5B with QLoRA for MCP tool calling, lifting exact tool-call accuracy from XX% to XX%
  on a locked 500-case eval that includes 10 held-out tools.
• Built an execution-based eval harness (JSON-Schema validity, argument F1, abstention recall, bootstrap CIs)
  and benchmarked the model against frontier APIs with date-stamped cost and latency.
```

Pick one third bullet based on where you measured serving:

```text
• Cloud-measured: Cut cost per 1,000 calls from $X (API) to $Y (self-hosted T4) by quantizing to 4-bit
  GGUF, with a measured XX-point quality drop and p95 latency of XX ms.

• Local-measured: Served a 4-bit GGUF on a 4 GB RTX 3050 laptop at XX tokens/s with p95 latency of XX ms,
  eliminating per-call API fees; measured an XX-point quantization quality drop.
```

Add `vLLM` to the tech stack line only if you actually ran the optional GPU benchmark.

Do not put this on the resume until the repo, demo, and eval report are public.

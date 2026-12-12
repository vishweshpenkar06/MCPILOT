# Results

Every row references saved predictions and a generated JSON report. Latencies are per-record generation latency at concurrency 1 from the prediction files, labeled by hardware.

| Run ID | Model | Data | Hardware | Tool accuracy | Exact match | Contract valid | Abstention recall | p95 latency | Cost | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| base-validation | Qwen2.5-1.5B-Instruct, 4-bit HF | validation (n=500) | RTX 3050 | 0.050 | 0.048 | 0.050 | 0.000 | 1.719s | $0 local | `evals/results/base-validation.json` |
| constrained-validation | Base + Outlines JSON schema | validation (n=500) | RTX 3050 | 0.286 | 0.268 | 0.320 | 0.840 | 5.128s | $0 local | `evals/results/constrained-validation.json` |
| frontier-validation | `meta/muse-ember-1.1:free` via OpenRouter | validation (n=500) | OpenRouter free tier | 0.776 | 0.764 | 0.776 | 0.670 | 5.647s | $0 free tier | `evals/results/frontier-validation.json`; empty reasoning outputs counted invalid |
| sft-v1-validation | QLoRA adapter, 4-bit HF | validation (n=500) | RTX 3050 | 1.000 | 0.990 | 1.000 | 1.000 | 2.563s | $0 local | `evals/results/sft-v1-validation.json` |
| q4-validation | SFT GGUF Q4_K_M via llama.cpp | validation (n=500) | RTX 3050 Vulkan | 0.992 | 0.978 | 0.994 | 1.000 | 0.727s | $0 local | `evals/results/q4-validation.json` |
| q5-validation | SFT GGUF Q5_K_M via llama.cpp | validation (n=500) | RTX 3050 Vulkan | 0.998 | 0.988 | 0.998 | 1.000 | 0.766s | $0 local | `evals/results/q5-validation.json` |
| base-test | Qwen2.5-1.5B-Instruct, 4-bit HF | locked test (n=500) | RTX 3050 | 0.046 | 0.044 | 0.046 | 0.000 | 1.587s | $0 local | `evals/results/base-test.json` |
| constrained-test | Base + Outlines JSON schema | locked test (n=500) | RTX 3050 | 0.236 | 0.200 | 0.274 | 0.840 | 5.254s | $0 local | `evals/results/constrained-test.json` |
| frontier-test | `meta/muse-ember-1.1:free` via OpenRouter | locked test (n=500) | OpenRouter free tier | 0.758 | 0.734 | 0.758 | 0.573 | 4.731s | $0 free tier | `evals/results/frontier-test.json` |
| sft-v1-test | QLoRA adapter, 4-bit HF | locked test (n=500) | RTX 3050 | 1.000 | 0.970 | 1.000 | 1.000 | 2.498s | $0 local | `evals/results/sft-v1-test.json` |
| merged16-test | Merged FP16 model | locked test (n=500) | RTX 3050 | 1.000 | 0.964 | 1.000 | 1.000 | 1.188s | $0 local | `evals/results/merged16-test.json` |
| q4-test | SFT GGUF Q4_K_M via llama.cpp | locked test (n=500) | RTX 3050 Vulkan | 0.998 | 0.950 | 0.998 | 1.000 | 0.711s | $0 local | `evals/results/q4-test.json`; 941M file |
| q5-test | SFT GGUF Q5_K_M via llama.cpp | locked test (n=500) | RTX 3050 Vulkan | 1.000 | 0.964 | 1.000 | 1.000 | 0.631s | $0 local | `evals/results/q5-test.json`; 1.1G file; frozen demo variant |

## Cost notes

Local runs have no per-call API fee. A discarded partial paid-Gemini OpenRouter attempt consumed $0.11213325 of credits before hitting 402; complete frontier runs use the free model above at $0 within the free tier. Dummy harness checks are superseded by the rows above and remain in `evals/results/dummy-*.json`.

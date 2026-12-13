# MCPilot FAQ

Short, accurate answers grounded in this repo. Numbers are from `RESULTS.md` / `evals/results/*.json`.

**1. What is MCPilot, in one sentence?**
A QLoRA-fine-tuned Qwen2.5-1.5B that, given a request and 12 candidate MCP tools, emits one strict JSON tool call or abstains. It is a router, not an MCP server — tools are never executed.

**2. Why fine-tune a 1.5B model instead of prompting a big one?**
On the locked synthetic test, the prompted base model scored exact-call 0.044 and Outlines-constrained prompting 0.200, while the fine-tuned adapter scored 0.970. The fine-tune mainly teaches the exact contract (no prose `reason` on calls, correct abstention format) plus tool discrimination. A free frontier model scored 0.734 exact on the same test.

**3. Why QLoRA instead of full fine-tuning?**
4 GB VRAM. The 1.5B base in 4-bit NF4 plus rank-16 adapters trained at ~2.7GB peak with Unsloth; full fine-tuning would not fit locally. Trainable params were 18.5M of 1.56B.

**4. What exactly is "exact call accuracy"?**
Correct tool **and** every required argument matches gold (strict scorer in `src/mcpilot/score.py`). Optional arguments affect argument F1, not exact-call. Invalid JSON/contract scores zero on everything.

**5. Why lock the test set with SHA-256?**
So nobody (including me, later) can quietly tune prompts, checkpoints, or quantization on the final metric. `evals/run.py --split test` refuses to score if the hash changed (v1: `40747aac…e7`).

**6. How was leakage prevented?**
Separate generation per split, exact dedupe, 13-gram decontamination of validation/test against train, 10 whole tools held out of training, and model selection on validation only. The v2 set was additionally decontaminated against train **and** v1.

**7. What did quantization cost?**
On the locked test vs merged FP16 (exact 0.964): Q5_K_M exact 0.964 (−0.0 pts, 1.1GB, p95 0.631s); Q4_K_M exact 0.950 (−1.4 pts, 941MB, p95 0.711s). Q5 was frozen from validation before the test run.

**8. Why is the synthetic data a weakness?**
v1 training/test queries are template-generated with pooled values, so the model mostly learns template→tool mapping. On the realistic v2 draft (real MCP schemas, typos, vague/multi-clause phrasing), exact-call drops from 0.970 to 0.800 for the adapter and 0.964→0.767 for Q5 — the generalization gap section in `RESULTS.md`. Real-world accuracy will be lower still.

**9. What did v2 show?**
Base 0.053 → SFT adapter 0.800 → merged FP16 0.747 → Q5 0.767 exact-call (n=150, DRAFT pending owner review sheet). Fine-tuning still helps enormously (+0.75 over base), but unseen real-tool schemas and messy phrasing cost ~0.17–0.22 exact points vs v1. Failure breakdown: `docs/error_analysis_v2.md`.

**10. How does abstention work, and how well?**
Gold `tool: null` with a reason when no candidate fits or required info is missing. Locked v1: abstention recall 1.000 for SFT/Q5. On v2 (which includes missing-info abstentions): adapter 0.833, Q5 0.944.

**11. Why keep a mock MCP executor instead of real servers?**
Determinism and safety: schema validation + a few semantic rules (repo format, ISO future dates vs the record's fixed reference time), no shell/network/file side effects. Execution success therefore means "schema-valid call the mock accepts," not real-world success.

**12. What stack, and why?**
uv + Python 3.12 (system 3.14 breaks ML wheels), Pydantic v2 + jsonschema (one contract source), Unsloth+TRL for QLoRA, llama.cpp GGUF (Vulkan) because it's the only serving stack comfortable in 4GB, FastAPI only as a validating proxy. No database/auth/telemetry — deliberately boring demo.

**13. Can it run with hundreds of tools?**
Not directly — the router assumes a 12-tool shortlist (like a retrieval stage would produce). Scaling needs a retriever plus order-robustness training; that's a listed v2 upgrade, not a current claim.

**14. What would you do with 10× compute or data?**
Human-written/API-generated queries with verified arguments (the v2 direction), a bigger base only after data quality, calibration + frontier fallback for low-confidence calls, and a private held-out set written by someone other than the model builder.

**15. What's the most honest one-line summary of results?**
"On locked synthetic data the fine-tune is near-perfect; on a realistic draft set it keeps ~0.80 exact-call — the gap is the finding."

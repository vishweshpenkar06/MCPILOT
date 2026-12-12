# Interview notes

These notes are prompts for stories backed by artifacts in the repository. Replace bracketed items only with measured results from saved reports.

## 1. Evaluation rigor

- Why the test set is locked with SHA-256 before model selection.
- Why strict JSON parsing is the primary validity metric and lenient parsing is demo-only.
- Why bootstrap CIs matter at n=500: a small point difference can be noise.
- Artifacts: `evals/testset.v1.sha256`, `evals/results/*.json`, `RESULTS.md`.

## 2. A failure fixed

- Validation error analysis found only 5 exact-call failures, all right-tool/wrong-optional-argument cases (unmentioned event end times and attendees).
- No SFT v2 was trained because the remaining errors were label noise from optional arguments not present in the query, not a learnable routing failure.
- Artifacts: `docs/error_analysis.md`, `evals/results/sft-v1-validation.json`.

## 3. A measured tradeoff

- Locked test: merged FP16 exact 0.964; Q5_K_M exact 0.964 (0.0-point change, 1.1G); Q4_K_M exact 0.950 (-1.4 points, 941M).
- Validation froze Q5 as the demo variant (exact 0.988 vs Q4 0.978).
- Prediction-file p95 latency on RTX 3050: Q5 0.631s, Q4 0.711s, merged FP16 1.188s.

## Likely questions

- Why fine-tune instead of prompting? Answer from base vs constrained vs fine-tuned validation/test tables.
- Why QLoRA? VRAM, cost, dataset size, and adapter merge verification.
- How was leakage prevented? Separate generation, pairwise decontamination, hash lock, no test tuning.
- Why 1.5B? It fits the local 4 GB serving constraint while remaining strong at JSON following.
- What did quantization cost? Use measured Q4/Q5 reports, not assumptions.
- How would you serve more traffic? Batching, prefix caching, autoscaling, and a frontier fallback for low-confidence calls.

# Interview notes

These notes are prompts for stories backed by artifacts in the repository. Replace bracketed items only with measured results from saved reports.

## 1. Evaluation rigor

- Why the test set is locked with SHA-256 before model selection.
- Why strict JSON parsing is the primary validity metric and lenient parsing is demo-only.
- Why bootstrap CIs matter at n=500: a small point difference can be noise.
- Artifacts: `evals/testset.v1.sha256`, `evals/results/*.json`, `RESULTS.md`.

## 2. A failure fixed

- Pick the top confusion pair from validation predictions.
- Name the missing training pattern: confusable tools, argument extraction, relative dates, or abstention balance.
- Show the slice before/after and whether the bootstrap CI excludes zero.
- Artifacts: error-analysis notes, validation reports, `RESULTS.md`.

## 3. A measured tradeoff

- Compare merged precision, Q5_K_M, and Q4_K_M on validation.
- State measured quality loss, file size, RTX 3050 latency, and why the shipped variant was chosen.
- Artifacts: `scripts/quantize.sh`, `scripts/benchmark.py`, final evaluation reports.

## Likely questions

- Why fine-tune instead of prompting? Answer from base vs constrained vs fine-tuned validation/test tables.
- Why QLoRA? VRAM, cost, dataset size, and adapter merge verification.
- How was leakage prevented? Separate generation, pairwise decontamination, hash lock, no test tuning.
- Why 1.5B? It fits the local 4 GB serving constraint while remaining strong at JSON following.
- What did quantization cost? Use measured Q4/Q5 reports, not assumptions.
- How would you serve more traffic? Batching, prefix caching, autoscaling, and a frontier fallback for low-confidence calls.

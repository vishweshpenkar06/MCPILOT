# Results

Every row must reference saved predictions or logged experiment output. Do not enter invented numbers.

| Run ID | Model | Data | Hardware | Tool accuracy | Exact match | JSON validity | Abstention recall | p95 latency | Cost | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| dummy-seed | Always-abstain dummy predictor | `evals/testset.v0.jsonl` (n=50) | Local CPU | 0.1600 | 0.1600 | 1.0000 | 1.0000 | n/a | $0 local | Harness smoke check; report: `evals/results/dummy-seed.json` |
| dummy-validation | Always-abstain dummy predictor | `data/processed/val.jsonl` (n=500) | Local CPU | 0.2000 | 0.2000 | 1.0000 | 1.0000 | n/a | $0 local | Harness smoke check; report: `evals/results/dummy-validation.json` |

No base-model, constrained-decoding, frontier-API, fine-tuned, quantized, or hosted-latency result is recorded yet.

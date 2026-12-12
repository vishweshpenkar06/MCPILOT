# What I learned building a locked eval for MCP tool calling

MCPilot started from a simple observation: a small routing model is only believable if the evaluation is harder to game than the model. The project therefore builds the harness before the dataset, freezes the test set with SHA-256, and treats every headline number as a generated artifact rather than a hand-entered claim.

The core contract is strict. For every request, the model sees 12 candidate tools and must return one JSON object. Invalid JSON is not a near miss; it scores zero. Correct abstention is measured separately from false abstention because a router that always says no can look deceptively safe.

The dataset work is mostly mechanical: schema validation, deterministic mock execution, deduplication, 13-gram decontamination, and exact split quotas. That boring pipeline is the point. Synthetic examples are cheap to generate and expensive to trust.

The remaining engineering question is the usual serving tradeoff: how much quality survives 4-bit quantization on a 4 GB laptop GPU, and what latency does that buy compared with an API model? MCPilot is organized to answer that question from saved predictions, not vibes.

## Measured harness checks

These are dummy-predictor checks proving the harness runs end to end; they are not model-quality results:

| Run | n | Tool accuracy | Exact call |
|---|---:|---:|---:|
| dummy-seed | 50 | 0.1600 | 0.1600 |
| dummy-validation | 500 | 0.2000 | 0.2000 |

Model, quantization, and latency conclusions belong here only after the corresponding prediction files and reports are generated.

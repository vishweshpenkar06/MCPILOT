# What I learned building a locked eval for MCP tool calling

MCPilot started from a simple observation: a small routing model is only believable if the evaluation is harder to game than the model. The project therefore builds the harness before the dataset, freezes the test set with SHA-256, and treats every headline number as a generated artifact rather than a hand-entered claim.

The core contract is strict. For every request, the model sees 12 candidate tools and must return one JSON object. Invalid JSON is not a near miss; it scores zero. Correct abstention is measured separately from false abstention because a router that always says no can look deceptively safe.

The dataset work is mostly mechanical: schema validation, deterministic mock execution, deduplication, 13-gram decontamination, and exact split quotas. That boring pipeline is the point. Synthetic examples are cheap to generate and expensive to trust.

The remaining engineering question is the usual serving tradeoff: how much quality survives 4-bit quantization on a 4 GB laptop GPU, and what latency does that buy compared with an API model? MCPilot is organized to answer that question from saved predictions, not vibes.

## Measured results

Locked test (n=500), RTX 3050 unless noted:

| Model | Tool accuracy | Exact call |
|---|---:|---:|
| Base Qwen2.5-1.5B | 0.046 | 0.044 |
| Base + Outlines | 0.236 | 0.200 |
| Free frontier (OpenRouter) | 0.758 | 0.734 |
| QLoRA adapter | 1.000 | 0.970 |
| Merged FP16 | 1.000 | 0.964 |
| GGUF Q5_K_M | 1.000 | 0.964 |
| GGUF Q4_K_M | 0.998 | 0.950 |

Error analysis on validation found only five exact-call failures for the SFT model, all right-tool/wrong-optional-argument cases (mostly unmentioned event end times), so no second training iteration was justified.

The honest caveat: this is templated synthetic data. The generation pipeline, dedupe, decontamination, and hash lock are the reusable engineering; the near-perfect scores are not evidence of real-world MCP performance.

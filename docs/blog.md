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

## What a realistic draft set showed (v2, preliminary)

I then built a 150-case draft set on **real MCP server schemas** (filesystem, git, fetch, time, memory from the official MCP servers repo) with typos, vague and multi-clause phrasing, missing-information abstentions, and coherent event windows. It is still agent-authored and explicitly marked DRAFT pending my own hand review of every record — but the direction is clear:

| Model | v1 exact | v2 exact |
|---|---:|---:|
| Base | 0.044 | 0.053 |
| QLoRA adapter | 0.970 | 0.800 |
| Merged FP16 | 0.964 | 0.747 |
| GGUF Q5_K_M | 0.964 | 0.767 |

Roughly 0.17–0.22 exact-call points of the v1 score was template familiarity. The fine-tune still beats the base by ~0.75 points on messy phrasing, which is the part I'd defend in an interview; the gap is the part I'd not hide. Failure details: `docs/error_analysis_v2.md`.

## What I'd do next

1. Hand-review the v2 sheet, fix gold errors, and only then freeze v2 as the benchmark that counts.
2. Generate training data the hard way — human-written or API-generated queries with verified arguments, coherent dates, no placeholders — and retrain, measuring against v2.
3. Add calibration: abstain or fall back to a frontier model when confidence is low, instead of forcing a call.
4. Only then consider bigger bases, GRPO, or vLLM serving — after the data stops being the bottleneck.


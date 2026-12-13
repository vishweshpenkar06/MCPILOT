# Resume pack

## Resume bullets (measured numbers only)

- Fine-tuned Qwen2.5-1.5B with QLoRA on 2,000 synthetic MCP tool-routing examples, lifting exact tool-call accuracy from 4.4% (base) to 97.0% on a locked 500-case synthetic eval (80.0% on a realistic 150-case draft set with real MCP schemas); served the GGUF Q5_K_M model locally at p95 0.63s on a 4 GB RTX 3050.
- Built an execution-based evaluation harness (strict JSON contract, JSON-Schema argument validation, deterministic mock execution, abstention metrics, bootstrap 95% CIs) with a SHA-256-locked test set and decontamination, and benchmarked base, constrained-decoding, and free-frontier models on identical prompts.
- Quantized the fine-tune to GGUF Q4_K_M/Q5_K_M via llama.cpp, measuring quantization cost on the locked test (Q5: −0.0 exact-call points vs FP16 at 1.1GB; Q4: −1.4 points at 941MB) and freezing the demo variant from validation results.

## Two-sentence project summary

MCPilot fine-tunes a 1.5B model to route a user request to the correct tool out of a 12-tool shortlist (or abstain), then serves it locally as a 4–5-bit GGUF model. It ships with a hash-locked execution-based eval, a realistic draft v2 set built on real MCP server schemas, and public model/dataset artifacts on Hugging Face.

## 30-second pitch

"I built MCPilot, a small model that picks the right MCP tool for a request and answers in strict JSON — or abstains. I fine-tuned Qwen2.5-1.5B with QLoRA on 2,000 synthetic routing examples and evaluated it on a locked 500-case test: exact-call accuracy went from 4% for the base model to 97%. Then I quantized it to GGUF and measured the cost honestly — Q5 loses nothing measurable on that test and runs at about 0.6 seconds p95 on my laptop GPU. I also built a realistic draft test set using real MCP server schemas, where accuracy drops to 80%, which is the more honest number."

## 2-minute pitch

"Most agent stacks rent a frontier model just to choose which tool to call. MCPilot asks whether a 1.5B model, fine-tuned for exactly that routing job, can do it locally for free. The pipeline is: synthetic tool-routing data with schema validation and mock-execution filtering, a hash-locked 500-case test set that nobody tunes on, QLoRA fine-tuning with response-only loss, then merge, GGUF quantization, and llama.cpp serving behind a small FastAPI demo. On the locked synthetic test the fine-tune reaches 97% exact-call versus 4% for the base model and 73% for a free frontier model, and Q5 quantization costs nothing measurable. The catch, which I measured instead of hiding, is generalization: on a second, realistic draft set — real filesystem/git/fetch/time/memory MCP schemas, typos, vague and multi-clause requests — exact-call drops to 80% for the adapter and 77% for the quantized model. Error analysis shows the remaining failures are mostly argument details on unseen tools. So the project demonstrates the full model-layer workflow — data, training, eval rigor, quantization, serving, cost/latency tradeoffs — with both the strong synthetic result and its limits documented in the repo. Next steps would be human-reviewed realistic training data, not a bigger model."

## One-line link-ready description (outreach)

"MCPilot — a QLoRA-fine-tuned 1.5B MCP tool router with a locked execution eval (exact-call 0.97 synthetic / 0.80 realistic-draft) and GGUF serving on a 4GB GPU: https://github.com/vishweshpenkar06/MCPILOT"

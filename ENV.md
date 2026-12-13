# Environment

Recorded: 2026-11-25

## Machine

- OS: Nobara Linux 44, kernel 7.2.11-200.nobara.fc44.x86_64
- CPU: Intel Core i7-12700H, 20 threads
- RAM: 15 GiB usable; 5.9 GiB available at setup time
- GPU: NVIDIA GeForce RTX 3050 Laptop GPU, 4096 MiB
- Driver: 595.104.02, CUDA 13.2
- Disk: 716 GB available on `/home` at setup time
- Containers: Docker and Podman available

## Software

- Python: 3.12.16, uv-managed
- uv: 0.13.6
- PyTorch: 2.10.0+cu128
- CUDA wheel: cu128; `torch.version.cuda` reports 12.8
- Transformers: 5.17.0
- TRL: 1.15.0
- PEFT: 0.22.0
- Unsloth: 2026.11.12
- bitsandbytes: 0.50.2
- Outlines: 1.3.3
- llama.cpp: prebuilt b13171 (Vulkan), commit 88405c1a; convert script from the same tag

Verified with `make gpu-check`: CUDA available, RTX 3050 Laptop GPU, 3.68 GiB reported by PyTorch.

## Experiment defaults

- Base model: `Qwen/Qwen2.5-1.5B-Instruct`
- Fallback model: `Qwen/Qwen2.5-0.5B-Instruct`
- Seed: 42
- Training path: fully local, RTX 3050 4 GB
- Training rows: 2,000
- Maximum sequence length: 768–1,024
- Teacher for future regeneration: Gemini free tier, default `gemini-3.5-flash-lite`
- Current dataset generator: deterministic offline templates, seed 42
- Frontier baseline: `meta/muse-ember-1.1:free` via OpenRouter (complete runs); discarded partial paid Gemini attempt used $0.11213325 credits
- Training run: `adapters/sft-v1`, 2 epochs, lr 2e-4, LoRA r16/alpha32, max_seq 1024, batch 1 x accum 16, seed 42, train loss 0.04104
- Demo variant frozen from validation: GGUF Q5_K_M
- Locked test SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- v2 draft test: 150 records, `authored_by: agent`, SHA-256 `0d29a87573f0732a33cdd184f844b68c2d988e9f7c53f8bd48deaae8aa83c28e` — DRAFT pending owner review (`data/processed/v2_review_sheet.csv`); scores preliminary
- Hugging Face model: `VIshwesh2006/mcpilot-qwen2.5-1.5b-qlora`
- Hugging Face dataset: `VIshwesh2006/mcpilot-dataset`

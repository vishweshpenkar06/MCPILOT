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
- Transformers, TRL, PEFT, Unsloth, bitsandbytes: declared in the optional `train` extra; install only for Phase 4
- llama.cpp commit: pending; record the exact commit when built in Phase 7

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
- Locked test SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`

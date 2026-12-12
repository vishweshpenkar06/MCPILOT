from __future__ import annotations

import argparse
import importlib.metadata
import platform
import sys


def package_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the MCPilot Python and GPU environment.")
    parser.add_argument("--require-gpu", action="store_true")
    args = parser.parse_args()

    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")
    print(f"uv-managed Python: {sys.prefix}")
    for name in ("torch", "transformers", "trl", "peft", "unsloth", "bitsandbytes"):
        print(f"{name}: {package_version(name)}")

    try:
        import torch
    except ImportError as exc:
        raise SystemExit("PyTorch is missing. Run: uv sync --extra train") from exc

    print(f"torch.version.cuda: {torch.version.cuda}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is not available to PyTorch.")

    properties = torch.cuda.get_device_properties(0)
    memory_gib = properties.total_memory / 1024**3
    print(f"GPU: {properties.name}")
    print(f"VRAM: {memory_gib:.2f} GiB")

    if args.require_gpu and not 3.5 <= memory_gib <= 4.5:
        raise SystemExit(f"Expected about 4 GiB VRAM, found {memory_gib:.2f} GiB.")


if __name__ == "__main__":
    main()

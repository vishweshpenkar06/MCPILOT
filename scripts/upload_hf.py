from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_REPO = "VIshwesh2006/mcpilot-qwen2.5-1.5b-qlora"
DATASET_REPO = "VIshwesh2006/mcpilot-dataset"


def load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def with_header(body: str, license_name: str) -> str:
    return f"---\nlicense: {license_name}\n---\n\n{body}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Upload MCPilot model and dataset artifacts to Hugging Face."
    )
    parser.add_argument("--model-repo", default=MODEL_REPO)
    parser.add_argument("--dataset-repo", default=DATASET_REPO)
    parser.add_argument("--skip-model", action="store_true")
    parser.add_argument("--skip-dataset", action="store_true")
    args = parser.parse_args()

    load_env_file()
    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not token:
        raise SystemExit("HF_TOKEN is not set in the environment or local .env file.")

    from huggingface_hub import HfApi

    api = HfApi(token=token)

    if not args.skip_dataset:
        api.create_repo(
            repo_id=args.dataset_repo, repo_type="dataset", private=False, exist_ok=True
        )
        api.upload_folder(
            folder_path=str(ROOT / "data" / "processed"),
            repo_id=args.dataset_repo,
            repo_type="dataset",
            path_in_repo="processed",
        )
        api.upload_folder(
            folder_path=str(ROOT / "data" / "tools"),
            repo_id=args.dataset_repo,
            repo_type="dataset",
            path_in_repo="tools",
        )
        for source, target in (
            (ROOT / "evals" / "testset.v1.jsonl", "evals/testset.v1.jsonl"),
            (ROOT / "evals" / "testset.v1.sha256", "evals/testset.v1.sha256"),
        ):
            api.upload_file(
                path_or_fileobj=str(source),
                path_in_repo=target,
                repo_id=args.dataset_repo,
                repo_type="dataset",
            )
        card = (ROOT / "data" / "processed" / "data_card.md").read_text(encoding="utf-8")
        api.upload_file(
            path_or_fileobj=with_header(card, "apache-2.0").encode("utf-8"),
            path_in_repo="README.md",
            repo_id=args.dataset_repo,
            repo_type="dataset",
        )
        print(f"Dataset uploaded to https://huggingface.co/datasets/{args.dataset_repo}")

    if not args.skip_model:
        api.create_repo(repo_id=args.model_repo, repo_type="model", private=False, exist_ok=True)
        api.upload_folder(
            folder_path=str(ROOT / "merged"),
            repo_id=args.model_repo,
            repo_type="model",
            path_in_repo="merged-fp16",
        )
        adapter_files = [
            "adapter_config.json",
            "adapter_model.safetensors",
            "chat_template.jinja",
            "tokenizer_config.json",
            "tokenizer.json",
            "training_metadata.json",
        ]
        for name in adapter_files:
            source = ROOT / "adapters" / "sft-v1" / name
            if source.exists():
                api.upload_file(
                    path_or_fileobj=str(source),
                    path_in_repo=f"adapter/{name}",
                    repo_id=args.model_repo,
                    repo_type="model",
                )
        for name in ("mcpilot-q4_k_m.gguf", "mcpilot-q5_k_m.gguf"):
            source = ROOT / "models" / name
            api.upload_file(
                path_or_fileobj=str(source),
                path_in_repo=f"gguf/{name}",
                repo_id=args.model_repo,
                repo_type="model",
            )
        card = (ROOT / "docs" / "model_card.md").read_text(encoding="utf-8")
        api.upload_file(
            path_or_fileobj=with_header(card, "apache-2.0").encode("utf-8"),
            path_in_repo="README.md",
            repo_id=args.model_repo,
            repo_type="model",
        )
        print(f"Model uploaded to https://huggingface.co/{args.model_repo}")


if __name__ == "__main__":
    main()

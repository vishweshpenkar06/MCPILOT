from __future__ import annotations

import argparse
import time
from pathlib import Path

from mcpilot.io import load_predictions, load_records, write_predictions
from mcpilot.prompts import render_messages
from mcpilot.schema import ToolCall

ROOT = Path(__file__).resolve().parents[1]
SPLIT_PATHS = {
    "train": ROOT / "data" / "processed" / "train.jsonl",
    "validation": ROOT / "data" / "processed" / "val.jsonl",
    "seed": ROOT / "evals" / "testset.v0.jsonl",
    "test": ROOT / "evals" / "testset.v1.jsonl",
    "v2": ROOT / "evals" / "testset.v2.jsonl",
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate predictions with a Hugging Face model or adapter."
    )
    parser.add_argument("--split", choices=sorted(SPLIT_PATHS), default="validation")
    parser.add_argument("--model", required=True)
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true", help="Skip IDs already present in --out.")
    parser.add_argument("--load-4bit", action="store_true")
    parser.add_argument(
        "--constrain", action="store_true", help="Use Outlines JSON-schema constrained decoding."
    )
    args = parser.parse_args()

    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise SystemExit(
            "Install the train extra first: uv sync --extra dev --extra train"
        ) from exc

    load_kwargs: dict[str, object] = {"device_map": "auto"}
    if args.load_4bit:
        from transformers import BitsAndBytesConfig

        load_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
        )
    else:
        load_kwargs["torch_dtype"] = torch.float16

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if args.adapter is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, str(args.adapter))

    records = load_records(SPLIT_PATHS[args.split])
    if args.limit:
        records = records[: args.limit]

    outline_model = None
    if args.constrain:
        import outlines

        outline_model = outlines.from_transformers(model, tokenizer)

    rows = []
    done: set[str] = set()
    if args.resume and args.out.exists():
        done = set(load_predictions(args.out))
        rows = [
            {"id": record_id, "raw": raw, "model": args.model, "split": args.split}
            for record_id, raw in load_predictions(args.out).items()
        ]
    for record in records:
        if record.id in done:
            continue
        messages = render_messages(record.query, record.tools)
        started = time.perf_counter()
        if outline_model is not None:
            prompt = tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            raw = outline_model(prompt, output_type=ToolCall, max_new_tokens=128)
        else:
            inputs = tokenizer.apply_chat_template(
                messages,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=True,
                return_tensors="pt",
            ).to(model.device)
            with torch.no_grad():
                generated = model.generate(
                    **inputs,
                    max_new_tokens=128,
                    do_sample=False,
                    temperature=None,
                    top_p=None,
                    top_k=None,
                )
            raw = tokenizer.decode(
                generated[0][inputs["input_ids"].shape[-1] :], skip_special_tokens=True
            )
        latency = time.perf_counter() - started
        rows.append(
            {
                "id": record.id,
                "raw": raw.strip(),
                "model": args.model,
                "adapter": str(args.adapter) if args.adapter else None,
                "latency_seconds": latency,
                "split": args.split,
            }
        )
        write_predictions(args.out, rows)
    print(f"Wrote {len(rows)} predictions to {args.out}")


if __name__ == "__main__":
    main()

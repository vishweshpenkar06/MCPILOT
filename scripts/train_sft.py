from __future__ import annotations

import argparse
import json
from pathlib import Path

from mcpilot.io import load_records
from mcpilot.prompts import render_messages


def main() -> None:
    parser = argparse.ArgumentParser(description="Train MCPilot with local QLoRA SFT.")
    parser.add_argument("--data", type=Path, default=Path("data/processed/train.jsonl"))
    parser.add_argument("--base-model", default="Qwen/Qwen2.5-1.5B-Instruct")
    parser.add_argument("--output-dir", type=Path, default=Path("adapters/sft-v1"))
    parser.add_argument("--max-seq-length", type=int, default=1024)
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--lora-rank", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--per-device-batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=16)
    parser.add_argument(
        "--smoke", action="store_true", help="Train on 50 examples for at most 10 steps."
    )
    args = parser.parse_args()

    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig
        from transformers import BitsAndBytesConfig
        from trl import SFTConfig, SFTTrainer
        from unsloth import FastLanguageModel
    except ImportError as exc:
        raise SystemExit(
            "Install the train extra first: uv sync --extra dev --extra train"
        ) from exc

    records = load_records(args.data)
    if args.smoke:
        records = records[:50]

    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
    )
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=True,
        quantization_config=quantization,
        dtype=torch.float16,
    )
    model.config.use_cache = False
    model = FastLanguageModel.get_peft_model(
        model,
        r=args.lora_rank,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
        use_gradient_checkpointing="unsloth",
        random_state=42,
    )

    rows = []
    for record in records:
        prompt = tokenizer.apply_chat_template(
            render_messages(record.query, record.tools),
            tokenize=False,
            add_generation_prompt=True,
        )
        completion = json.dumps(
            record.gold.model_dump(mode="json"), separators=(",", ":"), sort_keys=True
        )
        rows.append({"prompt": prompt, "completion": completion})
    dataset = Dataset.from_list(rows)

    config = SFTConfig(
        output_dir=str(args.output_dir),
        per_device_train_batch_size=args.per_device_batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        num_train_epochs=1 if args.smoke else args.epochs,
        max_steps=10 if args.smoke else -1,
        learning_rate=args.learning_rate,
        lr_scheduler_type="cosine",
        warmup_steps=10,
        logging_steps=1 if args.smoke else 10,
        save_strategy="steps",
        save_steps=100,
        save_total_limit=3,
        bf16=False,
        fp16=True,
        gradient_checkpointing=True,
        optim="adamw_8bit",
        seed=42,
        completion_only_loss=True,
        max_length=args.max_seq_length,
        report_to=[],
    )
    trainer = SFTTrainer(
        model=model,
        args=config,
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=LoraConfig(
            r=args.lora_rank,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=[
                "q_proj",
                "k_proj",
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj",
            ],
        ),
    )
    print(rows[0]["prompt"][:1000])
    print(rows[0]["completion"])
    trainer.train()
    trainer.save_model(str(args.output_dir))
    tokenizer.save_pretrained(str(args.output_dir))
    metadata = {
        "base_model": args.base_model,
        "data": str(args.data),
        "records": len(records),
        "smoke": args.smoke,
        "max_seq_length": args.max_seq_length,
        "epochs": args.epochs,
        "learning_rate": args.learning_rate,
        "lora_rank": args.lora_rank,
        "lora_alpha": args.lora_alpha,
        "per_device_batch_size": args.per_device_batch_size,
        "gradient_accumulation_steps": args.gradient_accumulation_steps,
        "seed": 42,
    }
    (args.output_dir / "training_metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"Saved adapter to {args.output_dir}")


if __name__ == "__main__":
    main()

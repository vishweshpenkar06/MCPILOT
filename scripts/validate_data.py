from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from mcpilot.data import (
    balance_report,
    find_duplicates,
    find_ngram_overlaps,
    normalize_query,
    sha256_file,
    validate_record,
    word_ngrams,
)
from mcpilot.schema import EvalRecord

ROOT = Path(__file__).resolve().parents[1]


def load_records(path: Path) -> list[EvalRecord]:
    records: list[EvalRecord] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            records.append(EvalRecord.model_validate(json.loads(line)))
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(f"{path}:{line_number}: {exc}") from exc
    return records


def write_jsonl(path: Path, records: list[EvalRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in sorted(records, key=lambda item: item.id):
            handle.write(
                json.dumps(record.model_dump(mode="json", by_alias=True), sort_keys=True) + "\n"
            )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate MCPilot records and write locked splits."
    )
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "raw" / "candidates.jsonl")
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "processed")
    parser.add_argument("--require-exact", action="store_true")
    args = parser.parse_args()

    records = load_records(args.input)
    rejects: list[dict[str, Any]] = []
    accepted: list[EvalRecord] = []

    seen_queries: set[str] = set()
    train_grams: set[tuple[str, ...]] = set()
    for record in records:
        try:
            validate_record(record)
        except ValueError as exc:
            rejects.append({"id": record.id, "reason": str(exc)})
            continue
        normalized = normalize_query(record.query)
        if normalized in seen_queries:
            rejects.append({"id": record.id, "reason": "exact duplicate query"})
            continue
        grams = word_ngrams(record.query)
        if record.partition in {"validation", "test"} and grams & train_grams:
            rejects.append({"id": record.id, "reason": "13-gram overlap with train"})
            continue
        seen_queries.add(normalized)
        accepted.append(record)
        if record.partition == "train":
            train_grams.update(grams)

    expected_counts = {
        ("train", "seen"): 1700,
        ("train", "no_tool"): 300,
        ("validation", "seen"): 400,
        ("validation", "no_tool"): 100,
        ("test", "seen"): 350,
        ("test", "no_tool"): 75,
        ("test", "unseen"): 75,
    }
    selected: list[EvalRecord] = []
    for (partition, case_type), count in expected_counts.items():
        group = sorted(
            [
                record
                for record in accepted
                if record.partition == partition and record.case_type == case_type
            ],
            key=lambda item: item.id,
        )
        selected.extend(group[:count])
    prefixes = {"train": "train", "validation": "val", "test": "test"}
    for partition, prefix in prefixes.items():
        group = sorted(
            [record for record in selected if record.partition == partition],
            key=lambda item: (item.case_type, item.id),
        )
        for index, record in enumerate(group, start=1):
            record.id = f"{prefix}-{index:06d}"
    accepted = selected

    by_partition = {
        partition: sorted(
            [record for record in accepted if record.partition == partition],
            key=lambda item: item.id,
        )
        for partition in ("train", "validation", "test")
    }
    args.out.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.out / "train.jsonl", by_partition["train"])
    write_jsonl(args.out / "val.jsonl", by_partition["validation"])
    test_path = ROOT / "evals" / "testset.v1.jsonl"
    write_jsonl(test_path, by_partition["test"])
    test_hash = sha256_file(test_path)
    (ROOT / "evals" / "testset.v1.sha256").write_text(
        f"{test_hash}  testset.v1.jsonl\n", encoding="utf-8"
    )

    counts = Counter((record.partition, record.case_type) for record in accepted)
    report = {
        "input_records": len(records),
        "accepted_records": len(accepted),
        "rejected_records": len(rejects),
        "rejection_reasons": dict(Counter(item["reason"] for item in rejects)),
        "counts": {
            f"{partition}/{case_type}": count
            for (partition, case_type), count in sorted(counts.items())
        },
        "duplicate_queries": find_duplicates(accepted),
        "ngram_overlaps": find_ngram_overlaps(accepted),
        "train_tool_balance": balance_report(by_partition["train"]),
        "testset_sha256": test_hash,
    }
    (args.out / "decontamination_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (args.out / "rejects.jsonl").write_text(
        "".join(json.dumps(item, sort_keys=True) + "\n" for item in rejects),
        encoding="utf-8",
    )
    print(f"Accepted {len(accepted)} of {len(records)} records; rejected {len(rejects)}.")
    print(
        f"Train={len(by_partition['train'])} validation={len(by_partition['validation'])} "
        f"test={len(by_partition['test'])}"
    )
    print(f"Test SHA-256: {test_hash}")

    if args.require_exact:
        expected = {
            ("train", "seen"): 1700,
            ("train", "no_tool"): 300,
            ("validation", "seen"): 400,
            ("validation", "no_tool"): 100,
            ("test", "seen"): 350,
            ("test", "no_tool"): 75,
            ("test", "unseen"): 75,
        }
        actual = dict(counts)
        if actual != expected:
            raise SystemExit(f"Exact split counts not met. Expected {expected}, got {actual}")


if __name__ == "__main__":
    main()

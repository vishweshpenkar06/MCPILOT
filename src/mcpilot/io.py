from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcpilot.schema import EvalRecord


def load_records(path: str | Path) -> list[EvalRecord]:
    records: list[EvalRecord] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(EvalRecord.model_validate(json.loads(line)))
    return records


def load_predictions(path: str | Path) -> dict[str, str]:
    predictions: dict[str, str] = {}
    for line_number, line in enumerate(
        Path(path).read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict) or "id" not in item:
            raise ValueError(f"{path}:{line_number}: prediction must be an object with id")
        raw = next(
            (
                item[key]
                for key in ("raw", "prediction", "output", "response")
                if isinstance(item.get(key), str)
            ),
            None,
        )
        if not isinstance(raw, str):
            raise ValueError(f"{path}:{line_number}: prediction raw output must be a string")
        if item["id"] in predictions:
            raise ValueError(f"{path}:{line_number}: duplicate prediction id {item['id']}")
        predictions[str(item["id"])] = raw
    return predictions


def write_predictions(path: str | Path, rows: list[dict[str, Any]]) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

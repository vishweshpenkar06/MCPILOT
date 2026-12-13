from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from mcpilot.io import load_records

ROOT = Path(__file__).resolve().parents[1]
TEST_PATH = ROOT / "evals" / "testset.v1.jsonl"
OUT_PATH = ROOT / "data" / "processed" / "human_review.jsonl"


def contains(query: str, value: Any) -> bool:
    if isinstance(value, list):
        return all(contains(query, item) for item in value)
    text = str(value).lower()
    return text in query.lower()


def parse_dt(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def review_record(record) -> dict[str, Any]:
    notes: list[str] = []
    if record.case_type == "no_tool":
        notes.append("contrived synthetic abstention request; no candidate can satisfy it")
    tool = (
        next((t for t in record.tools if t.name == record.gold.tool), None)
        if record.gold.tool
        else None
    )
    required = set(tool.input_schema.get("required", [])) if tool else set()
    missing_required = [
        field for field in required if not contains(record.query, record.gold.arguments.get(field))
    ]
    missing_optional = [
        field
        for field in record.gold.arguments
        if field not in required and not contains(record.query, record.gold.arguments[field])
    ]
    if missing_optional:
        notes.append(
            f"optional argument(s) not stated in query: {', '.join(sorted(missing_optional))}"
        )
    flat_values = []
    for value in record.gold.arguments.values():
        flat_values.extend(value if isinstance(value, list) else [value])
    if "sample value" in flat_values:
        notes.append("placeholder 'sample value' used")
    if record.gold.tool == "convert_currency":
        args = record.gold.arguments
        if args.get("from_currency") == args.get("to_currency"):
            notes.append("same-currency conversion")
    if record.gold.tool == "upload_file":
        name = str(record.gold.arguments.get("name", ""))
        content_type = str(record.gold.arguments.get("content_type", ""))
        expected = {".pdf": "application/pdf", ".zip": "application/zip", ".txt": "text/plain"}
        for suffix, wanted in expected.items():
            if name.endswith(suffix) and content_type != wanted:
                notes.append("content_type does not match file extension")
    if record.gold.tool == "create_reservation":
        date_value = str(record.gold.arguments.get("date", ""))
        time_value = str(record.gold.arguments.get("time", ""))
        if len(time_value) >= 10 and date_value != time_value[:10]:
            notes.append("reservation date and time fields disagree")
    start = parse_dt(record.gold.arguments.get("start"))
    end = parse_dt(record.gold.arguments.get("end"))
    end_before_start = bool(start and end and end < start)
    if end_before_start:
        notes.append("gold end is before gold start")
    if missing_required:
        notes.append(
            f"required argument(s) not stated in query: {', '.join(sorted(missing_required))}"
        )
    if missing_required or end_before_start:
        verdict = "questionable"
    elif notes:
        verdict = "pass_with_note"
    else:
        verdict = "pass"
    return {"id": record.id, "case_type": record.case_type, "verdict": verdict, "notes": notes}


def main() -> None:
    records = load_records(TEST_PATH)
    rows = [review_record(record) for record in records]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    counts = Counter(row["verdict"] for row in rows)
    print(f"Wrote {len(rows)} verdicts to {OUT_PATH}")
    print(dict(counts))
    for row in rows:
        if row["verdict"] == "questionable":
            print(row["id"], "; ".join(row["notes"]))


if __name__ == "__main__":
    main()

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import ValidationError, validate

from mcpilot.mock import call_tool
from mcpilot.schema import EvalRecord, Tool

DOMAIN_BY_TOOL: dict[str, str] = {
    "search_docs": "repo",
    "read_file": "repo",
    "list_issues": "repo",
    "get_issue": "repo",
    "create_issue": "repo",
    "close_issue": "repo",
    "list_pull_requests": "repo",
    "get_pull_request": "repo",
    "open_pull_request": "repo",
    "add_comment": "repo",
    "list_events": "calendar",
    "create_event": "calendar",
    "cancel_event": "calendar",
    "find_free_slot": "calendar",
    "draft_email": "calendar",
    "send_email": "calendar",
    "search_contacts": "calendar",
    "get_contact": "calendar",
    "current_weather": "weather",
    "forecast_weather": "weather",
    "air_quality": "weather",
    "geocode": "weather",
    "route": "weather",
    "travel_time": "weather",
    "search_places": "weather",
    "run_query": "database",
    "list_tables": "database",
    "describe_table": "database",
    "aggregate_metric": "database",
    "compare_periods": "database",
    "filter_metric": "database",
    "export_csv": "database",
    "table_status": "restaurant",
    "create_reservation": "restaurant",
    "cancel_reservation": "restaurant",
    "take_order": "restaurant",
    "split_bill": "restaurant",
    "mark_item_unavailable": "restaurant",
    "update_menu": "restaurant",
    "close_shift": "restaurant",
    "create_invoice": "payments",
    "refund": "payments",
    "payment_status": "payments",
    "upload_file": "payments",
    "list_files": "payments",
    "delete_file": "payments",
    "archive_file": "payments",
    "convert_currency": "payments",
    "translate_text": "unseen",
    "summarize_pdf": "unseen",
    "create_poll": "unseen",
    "book_flight": "unseen",
    "ship_parcel": "unseen",
    "rotate_secret": "unseen",
    "provision_database": "unseen",
    "schedule_post": "unseen",
    "transcribe_audio": "unseen",
    "run_background_check": "unseen",
}


def load_tools(path: str | Path) -> list[Tool]:
    return [
        Tool.model_validate(item) for item in json.loads(Path(path).read_text(encoding="utf-8"))
    ]


def normalize_query(query: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", query.lower()).split())


def word_ngrams(query: str, size: int = 13) -> set[tuple[str, ...]]:
    words = normalize_query(query).split()
    if len(words) < size:
        return {tuple(words)} if words else set()
    return {tuple(words[index : index + size]) for index in range(len(words) - size + 1)}


def sample_candidates(
    gold_tool: str | None,
    seen_tools: list[Tool],
    unseen_tools: list[Tool],
    rng: random.Random,
    total: int = 12,
) -> list[Tool]:
    pool = list(seen_tools)
    if gold_tool is not None:
        gold = (
            next(tool for tool in pool if tool.name == gold_tool)
            if gold_tool in {tool.name for tool in pool}
            else next(tool for tool in unseen_tools if tool.name == gold_tool)
        )
        same_domain = [
            tool
            for tool in pool
            if tool.name != gold_tool
            and DOMAIN_BY_TOOL.get(tool.name) == DOMAIN_BY_TOOL.get(gold_tool)
        ]
        other_domain = [
            tool
            for tool in pool
            if tool.name != gold_tool
            and DOMAIN_BY_TOOL.get(tool.name) != DOMAIN_BY_TOOL.get(gold_tool)
        ]
        rng.shuffle(same_domain)
        rng.shuffle(other_domain)
        same_count = min(len(same_domain), rng.choice([6, 7, 8]))
        distractors = same_domain[:same_count] + other_domain[: total - 1 - same_count]
        if len(distractors) < total - 1:
            remaining = [
                tool for tool in pool if tool.name != gold_tool and tool not in distractors
            ]
            rng.shuffle(remaining)
            distractors.extend(remaining[: total - 1 - len(distractors)])
        return sorted([gold, *distractors[: total - 1]], key=lambda item: item.name)
    shuffled = list(pool)
    rng.shuffle(shuffled)
    return sorted(shuffled[:total], key=lambda item: item.name)


def validate_record(record: EvalRecord) -> None:
    names = {tool.name for tool in record.tools}
    if record.gold.tool is not None:
        if record.gold.tool not in names:
            raise ValueError(f"{record.id}: gold tool is not a candidate")
        tool = next(candidate for candidate in record.tools if candidate.name == record.gold.tool)
        try:
            validate(record.gold.arguments, tool.input_schema)
        except ValidationError as exc:
            raise ValueError(f"{record.id}: invalid gold arguments: {exc.message}") from exc
        result = call_tool(
            record.gold.tool, record.gold.arguments, record.tools, record.reference_at
        )
        if not result.get("ok"):
            raise ValueError(f"{record.id}: mock execution failed: {result.get('error')}")


def find_duplicates(records: list[EvalRecord]) -> list[str]:
    counts = Counter(normalize_query(record.query) for record in records)
    return sorted(query for query, count in counts.items() if count > 1)


def find_ngram_overlaps(records: list[EvalRecord], n: int = 13) -> dict[str, list[str]]:
    owner: dict[tuple[str, ...], str] = {}
    overlaps: dict[str, list[str]] = defaultdict(list)
    for record in records:
        for gram in word_ngrams(record.query, n):
            previous = owner.get(gram)
            if previous is not None and previous != record.id:
                overlaps[record.id].append(previous)
            else:
                owner[gram] = record.id
    return dict(overlaps)


def balance_report(records: list[EvalRecord]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for record in records:
        if record.gold.tool is not None and record.case_type == "seen":
            counts[record.gold.tool] += 1
    return dict(sorted(counts.items()))


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    digest.update(Path(path).read_bytes())
    return digest.hexdigest()

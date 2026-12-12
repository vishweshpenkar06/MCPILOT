from __future__ import annotations

import argparse
import json
import random
import string
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from mcpilot.data import DOMAIN_BY_TOOL, load_tools, sample_candidates
from mcpilot.schema import EvalRecord, Tool, ToolCall

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_AT = datetime(2026, 1, 15, 9, 0, tzinfo=UTC)

POOLS: dict[str, list[Any]] = {
    "repo": ["acme/api", "globex/web", "initech/mobile", "northwind/core"],
    "path": ["README.md", "src/api.py", "docs/setup.md", "config/settings.py"],
    "query": [
        "rate limiting",
        "auth errors",
        "deployment rollback",
        "invoice exports",
        "search ranking",
        "password reset",
        "billing caps",
        "webhook retries",
        "cache misses",
        "file uploads",
        "calendar invites",
        "refund handling",
        "data retention",
        "feature flags",
        "table exports",
    ],
    "label": ["bug", "feature", "docs", "performance"],
    "title": [
        "Fix login redirect",
        "Add CSV export",
        "Investigate timeout",
        "Update onboarding copy",
        "Improve search relevance",
        "Patch token refresh",
        "Handle expired sessions",
        "Reduce memory use",
        "Add audit logging",
        "Fix broken filters",
    ],
    "body": [
        "Please include reproduction steps.",
        "This affects the mobile flow.",
        "Related to the latest release.",
    ],
    "calendar_id": ["primary", "team-calendar", "personal"],
    "event_id": ["event-101", "event-204", "event-309"],
    "contact_id": ["contact-17", "contact-42"],
    "city": [
        "Pune",
        "Berlin",
        "Austin",
        "Toronto",
        "Mumbai",
        "Goa",
        "Munich",
        "Delhi",
        "London",
        "Paris",
        "Seattle",
        "Denver",
        "Chicago",
        "Boston",
        "Madrid",
        "Lisbon",
        "Sydney",
        "Nagpur",
        "Jaipur",
        "Indore",
    ],
    "place": ["Pune Station", "Central Library", "Airport Terminal 2"],
    "origin": ["Pune", "Mumbai", "Berlin"],
    "destination": ["Mumbai", "Goa", "Munich"],
    "database": ["analytics", "warehouse", "product"],
    "table": ["orders", "users", "events", "invoices"],
    "metric": ["revenue", "signups", "latency_ms", "active_users"],
    "group_by": ["plan", "country", "channel"],
    "filters": ["status = paid", "country = IN", "plan = pro"],
    "table_id": ["table-4", "table-9", "table-12"],
    "restaurant_id": ["bistro-1", "cafe-2"],
    "reservation_id": ["res-881", "res-902"],
    "order_id": ["order-55", "order-91"],
    "item_id": ["item-soup", "item-pasta", "item-salad"],
    "shift_id": ["shift-31", "shift-32"],
    "customer_id": ["cust-100", "cust-205"],
    "payment_id": ["pay-771", "pay-812"],
    "file_id": ["file-123", "file-456"],
    "folder": ["/docs", "/exports", "/shared"],
    "name": ["report.pdf", "backup.zip", "notes.txt", "acme-prod"],
    "content_type": ["application/pdf", "text/plain", "application/zip"],
    "text": ["Welcome to the opening ceremony.", "Please confirm your booking."],
    "question": ["Which option do you prefer?", "Should we ship on Friday?"],
    "address": ["14 River Road, Pune", "88 King Street, Toronto"],
    "secret_name": ["api-key-prod", "db-password", "session-secret"],
    "region": ["ap-south-1", "eu-central-1", "us-east-1"],
    "channel": ["social", "status-page", "community"],
    "content": ["Release notes are live.", "Maintenance starts at noon."],
    "tracking_id": ["trk-991", "trk-104"],
    "candidate_id": ["cand-12", "cand-88"],
    "head": ["feature/login", "fix/timeout"],
    "base": ["main", "develop"],
}

INTROS = ["", "Please ", "Can you ", "I need you to ", "Could you "]
CONTEXTS = [
    "before standup",
    "for the release review",
    "during the customer demo",
    "after lunch",
    "for onboarding",
    "in production",
    "for the beta cohort",
    "before the incident review",
    "for the weekly planning",
    "after the deploy",
    "for the support handoff",
    "before the board update",
    "for the migration rehearsal",
    "during office hours",
    "for the launch checklist",
    "after the sprint review",
    "for the partner call",
    "before travel",
    "for the new hire",
    "during the audit",
]
NO_TOOL_TEMPLATES = [
    "Play a piano song for my guests tonight",
    "Turn on the hallway lights before dinner",
    "Grade these exam papers for my class",
    "Book a helicopter ride over the city",
    "Write a horoscope for this week",
    "Control the office coffee machine remotely",
    "Predict next week's lottery numbers",
    "Translate this ancient manuscript for me",
    "Fly a drone over the stadium today",
    "Water the plants while I am away",
    "Send a fax to the old office number",
    "Solve this chess puzzle for me",
]

TEMPLATES: dict[str, list[str]] = {
    "search_docs": ["find docs about {query} in {repo}", "search {repo} docs for {query}"],
    "read_file": ["read {path} from {repo}", "open the file {path} in {repo}"],
    "list_issues": ["list recent issues in {repo}", "show open issues in {repo}"],
    "get_issue": [
        "show issue {issue_number} in {repo}",
        "fetch details for issue {issue_number} from {repo}",
    ],
    "create_issue": [
        "create an issue titled {title} in {repo}",
        "open a bug in {repo} about {title}",
    ],
    "close_issue": ["close issue {issue_number} in {repo}"],
    "list_pull_requests": ["list pull requests for {repo}", "show recent PRs in {repo}"],
    "get_pull_request": ["show pull request {number} in {repo}"],
    "open_pull_request": ["open a PR in {repo} from {head} to {base} titled {title}"],
    "add_comment": ["comment on issue {issue_number} in {repo}: {body}"],
    "list_events": ["list my events on {calendar_id}", "show upcoming events for {calendar_id}"],
    "create_event": [
        "create an event titled {title} starting {start}",
        "schedule {title} from {start} to {end}",
    ],
    "cancel_event": ["cancel event {event_id}"],
    "find_free_slot": ["find a {minutes} minute free slot on {date} for {calendar_id}"],
    "draft_email": ["draft an email to {to} about {subject}: {body}"],
    "send_email": ["send an email to {to} with subject {subject}: {body}"],
    "search_contacts": ["search contacts for {query}"],
    "get_contact": ["get contact {contact_id}"],
    "current_weather": ["what is the weather in {city} now", "check current weather for {city}"],
    "forecast_weather": ["forecast weather for {city} for {days} days"],
    "air_quality": ["check air quality in {city}"],
    "geocode": ["geocode {place}"],
    "route": ["get directions from {origin} to {destination} by {mode}"],
    "travel_time": ["estimate travel time from {origin} to {destination}"],
    "search_places": ["find {query} places in {city}"],
    "run_query": ["run a query on {table} for {metrics} with filter {filters}"],
    "list_tables": ["list tables in the {database} database"],
    "describe_table": ["describe the {table} table"],
    "aggregate_metric": ["aggregate {metric} in {table} by {group_by}"],
    "compare_periods": ["compare {metric} in {table} from {start} to {end}"],
    "filter_metric": ["filter {table} where {metric} is above {value}"],
    "export_csv": ["export {table} as {format}"],
    "table_status": ["check status of {table_id}"],
    "create_reservation": ["book a table for {party_size} at {restaurant_id} on {date} at {time}"],
    "cancel_reservation": ["cancel reservation {reservation_id}"],
    "take_order": ["take an order for {table_id} with {items}"],
    "split_bill": ["split bill {order_id} across {people} people"],
    "mark_item_unavailable": ["mark {item_id} unavailable"],
    "update_menu": ["set price for {item_id} to {price}"],
    "close_shift": ["close shift {shift_id}"],
    "create_invoice": ["create an invoice for {customer_id} for {amount} {currency}"],
    "refund": ["refund payment {payment_id} by {amount}"],
    "payment_status": ["check status of payment {payment_id}"],
    "upload_file": ["upload {name} as {content_type}"],
    "list_files": ["list files in {folder}"],
    "delete_file": ["delete file {file_id}"],
    "archive_file": ["archive file {file_id}"],
    "convert_currency": ["convert {amount} from {from_currency} to {to_currency}"],
    "translate_text": ["translate this text to {target_language}: {text}"],
    "summarize_pdf": ["summarize PDF {file_id}"],
    "create_poll": ["create a poll asking {question} with options {options}"],
    "book_flight": ["book a flight from {origin} to {destination} on {date}"],
    "ship_parcel": ["ship parcel {tracking_id} to {address}"],
    "rotate_secret": ["rotate secret {secret_name}"],
    "provision_database": ["provision database {name} in {region}"],
    "schedule_post": ["schedule a post to {channel} at {time}: {content}"],
    "transcribe_audio": ["transcribe audio file {file_id}"],
    "run_background_check": ["run a background check for {candidate_id}"],
}


def template_fields(template: str) -> set[str]:
    return {field for _, field, _, _ in string.Formatter().parse(template) if field}


def prompt_value(field: str, rng: random.Random) -> Any:
    if field == "date":
        month = rng.choice([1, 2, 3])
        day = rng.randint(16, 28) if month == 1 else rng.randint(1, 28)
        return f"2026-{month:02d}-{day:02d}"
    if field == "start":
        day = rng.randint(16, 28)
        hour = rng.randint(9, 16)
        return f"2026-01-{day:02d}T{hour:02d}:00:00Z"
    if field == "end":
        day = rng.randint(16, 28)
        hour = rng.randint(10, 18)
        return f"2026-01-{day:02d}T{hour:02d}:00:00Z"
    if field in {"issue_number", "number"}:
        return rng.randint(1, 999)
    if field.endswith("_id"):
        prefix = field[:-3].replace("_", "-")
        return f"{prefix}-{rng.randint(100, 999)}"
    if field == "repo" and rng.random() < 0.35:
        org = rng.choice(["acme", "globex", "initech", "northwind"])
        project = rng.choice(["api", "web", "core", "mobile"])
        return f"{org}/{project}-{rng.randint(2, 99)}"
    if field == "title":
        return rng.choice(POOLS[field]) + rng.choice(
            ["", " for mobile", " before launch", " after release"]
        )
    if field == "query":
        return rng.choice(POOLS[field]) + rng.choice(
            ["", " in production", " for onboarding", " during incidents"]
        )
    if field in POOLS:
        return rng.choice(POOLS[field])
    if field == "to":
        return rng.choice(["maya@example.com", "lee@example.com", "ops@example.com"])
    if field == "subject":
        return rng.choice(["Project update", "Meeting follow-up", "Release status"])
    if field == "from":
        return "2026-01-15T09:00:00Z"
    if field == "date":
        return rng.choice(["2026-01-20", "2026-01-22", "2026-02-01"])
    if field == "start":
        return rng.choice(["2026-01-20T10:00:00Z", "2026-01-22T14:00:00Z"])
    if field == "end":
        return rng.choice(["2026-01-20T11:00:00Z", "2026-01-22T15:30:00Z"])
    if field == "time":
        return rng.choice(["2026-01-20T19:00:00Z", "2026-01-22T12:00:00Z"])
    if field == "value":
        return rng.choice([100, 250.5, 42])
    if field == "amount":
        return rng.choice([49.99, 120, 250.5])
    if field == "price":
        return rng.choice([9.99, 14.5, 20])
    if field == "party_size":
        return rng.choice([2, 4, 6])
    if field == "people":
        return rng.choice([2, 3, 4])
    if field == "issue_number" or field == "number":
        return rng.choice([12, 42, 101])
    if field == "limit":
        return rng.choice([3, 5, 10])
    if field == "days":
        return rng.choice([3, 5, 7])
    if field == "minutes":
        return rng.choice([30, 45, 60])
    return "sample value"


def arguments_for(tool: Tool, template: str, rng: random.Random) -> dict[str, Any]:
    required = set(tool.input_schema.get("required", [])) | template_fields(template)
    properties: dict[str, Any] = tool.input_schema.get("properties", {})
    arguments: dict[str, Any] = {}
    for field, schema in properties.items():
        if field not in required and rng.random() > 0.35:
            continue
        if tool.name == "list_events" and field == "from":
            arguments[field] = "2026-01-15T09:00:00Z"
            continue
        if tool.name == "list_events" and field == "to":
            arguments[field] = "2026-01-22T09:00:00Z"
            continue
        if isinstance(schema, dict) and "enum" in schema:
            arguments[field] = rng.choice(schema["enum"])
        elif isinstance(schema, dict) and schema.get("type") == "array":
            arguments[field] = [prompt_value(field, rng), prompt_value(field, rng)]
        elif isinstance(schema, dict) and schema.get("type") == "integer":
            value = prompt_value(field, rng)
            if not isinstance(value, int):
                value = int(value)
            minimum = schema.get("minimum")
            maximum = schema.get("maximum")
            if isinstance(minimum, int):
                value = max(value, minimum)
            if isinstance(maximum, int):
                value = min(value, maximum)
            arguments[field] = value
        elif isinstance(schema, dict) and schema.get("type") == "number":
            arguments[field] = float(prompt_value(field, rng))
        else:
            arguments[field] = prompt_value(field, rng)
    return arguments


def format_value(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value)


def make_seen_record(
    record_id: str,
    partition: str,
    tool: Tool,
    seen_tools: list[Tool],
    unseen_tools: list[Tool],
    rng: random.Random,
) -> EvalRecord:
    template = rng.choice(TEMPLATES[tool.name])
    arguments = arguments_for(tool, template, rng)
    format_args = {
        field: format_value(prompt_value(field, rng)) for field in template_fields(template)
    }
    format_args.update({field: format_value(value) for field, value in arguments.items()})
    query = (rng.choice(INTROS) + template.format(**format_args)).strip()
    if rng.random() < 0.75:
        query = f"{query} {rng.choice(CONTEXTS)}"
    query = query[0].upper() + query[1:] if query else query
    candidates = sample_candidates(tool.name, seen_tools, unseen_tools, rng)
    return EvalRecord(
        id=record_id,
        partition=partition,  # type: ignore[arg-type]
        case_type="unseen" if DOMAIN_BY_TOOL[tool.name] == "unseen" else "seen",
        query=query,
        tools=candidates,
        gold=ToolCall(tool=tool.name, arguments=arguments),
        reference_at=REFERENCE_AT,
        tags=[
            f"domain:{DOMAIN_BY_TOOL[tool.name]}",
            "argument-heavy" if len(arguments) > 2 else "simple",
        ],
    )


def make_no_tool_record(
    record_id: str,
    partition: str,
    seen_tools: list[Tool],
    rng: random.Random,
) -> EvalRecord:
    actions = [
        "Play",
        "Book",
        "Control",
        "Grade",
        "Water",
        "Fly",
        "Solve",
        "Predict",
        "Translate",
        "Send",
        "Fix",
        "Teach",
    ]
    objects = [
        "a piano song",
        "a helicopter ride",
        "the hallway lights",
        "these exam papers",
        "the office plants",
        "a drone over the stadium",
        "this chess puzzle",
        "next week's lottery numbers",
        "this ancient manuscript",
        "a fax to the old office",
        "the coffee machine",
        "a magic trick",
    ]
    contexts = [
        "for my guests tonight",
        "before dinner",
        "for my class",
        "while I am away",
        "after lunch",
        "for the weekend",
        "before the meeting",
        "for charity",
        "on Saturday morning",
        "during the holidays",
        "before sunrise",
        "for the school fair",
        "at the office party",
        "during the road trip",
        "for the reunion",
        "before the show",
    ]
    query = f"{rng.choice(actions)} {rng.choice(objects)} {rng.choice(contexts)}"
    candidates = sample_candidates(None, seen_tools, [], rng)
    return EvalRecord(
        id=record_id,
        partition=partition,  # type: ignore[arg-type]
        case_type="no_tool",
        query=query,
        tools=candidates,
        gold=ToolCall(
            tool=None, arguments={}, reason="No available tool can satisfy this request."
        ),
        reference_at=REFERENCE_AT,
        tags=["domain:none", "abstention"],
    )


def distribute(total: int, names: list[str], rng: random.Random) -> list[str]:
    shuffled = list(names)
    rng.shuffle(shuffled)
    base, remainder = divmod(total, len(shuffled))
    counts = {name: base for name in shuffled}
    for name in shuffled[:remainder]:
        counts[name] += 1
    sequence: list[str] = []
    for name in shuffled:
        sequence.extend([name] * counts[name])
    rng.shuffle(sequence)
    return sequence


def build_records(seed: int = 42) -> list[EvalRecord]:
    rng = random.Random(seed)
    seen_tools = load_tools(ROOT / "data" / "tools" / "seen.json")
    unseen_tools = load_tools(ROOT / "data" / "tools" / "unseen.json")
    seen_by_name = {tool.name: tool for tool in seen_tools}
    unseen_by_name = {tool.name: tool for tool in unseen_tools}
    records: list[EvalRecord] = []

    def add_seen(partition: str, prefix: str, names: list[str], by_name: dict[str, Tool]) -> None:
        start = sum(1 for record in records if record.partition == partition) + 1
        for offset, name in enumerate(names, start=start):
            records.append(
                make_seen_record(
                    f"{prefix}-{offset:06d}",
                    partition,
                    by_name[name],
                    seen_tools,
                    unseen_tools,
                    rng,
                )
            )

    def add_no_tool(partition: str, prefix: str, count: int) -> None:
        start = sum(1 for record in records if record.partition == partition) + 1
        for offset in range(start, start + count):
            records.append(
                make_no_tool_record(f"{prefix}-{offset:06d}", partition, seen_tools, rng)
            )

    add_seen("train", "train", distribute(2125, list(seen_by_name), rng), seen_by_name)
    add_no_tool("train", "train", 375)
    add_seen("validation", "val", distribute(500, list(seen_by_name), rng), seen_by_name)
    add_no_tool("validation", "val", 125)
    add_seen("test", "test", distribute(438, list(seen_by_name), rng), seen_by_name)
    add_seen("test", "test", distribute(94, list(unseen_by_name), rng), unseen_by_name)
    add_no_tool("test", "test", 94 + 56)
    for partition in ("train", "validation", "test"):
        partition_records = [record for record in records if record.partition == partition]
        for index, record in enumerate(partition_records, start=1):
            prefix = {"train": "train", "validation": "val", "test": "test"}[partition]
            record.id = f"{prefix}-{index:06d}"
    return records


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate deterministic synthetic MCPilot records."
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "raw")
    args = parser.parse_args()

    records = build_records(args.seed)
    if args.pilot:
        records = [record for record in records if record.partition == "train"][: args.pilot]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    filename = "pilot.jsonl" if args.pilot else "candidates.jsonl"
    path = args.output_dir / filename
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(
                json.dumps(record.model_dump(mode="json", by_alias=True), sort_keys=True) + "\n"
            )
    print(f"Wrote {len(records)} records to {path}")


if __name__ == "__main__":
    main()

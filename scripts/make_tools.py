from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
STRING = {"type": "string"}
NUMBER = {"type": "number"}


def integer(
    minimum: int | None = None, maximum: int | None = None, default: int | None = None
) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": "integer"}
    if minimum is not None:
        schema["minimum"] = minimum
    if maximum is not None:
        schema["maximum"] = maximum
    if default is not None:
        schema["default"] = default
    return schema


def enum(values: list[str]) -> dict[str, Any]:
    return {"type": "string", "enum": values}


def string_array() -> dict[str, Any]:
    return {"type": "array", "items": STRING}


def tool(
    name: str, description: str, properties: dict[str, Any], required: list[str]
) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        },
    }


SEEN = [
    tool(
        "search_docs",
        "Search repository documentation and return matching passages.",
        {"query": STRING, "repo": STRING, "limit": integer(1, 20, 5)},
        ["query", "repo"],
    ),
    tool(
        "read_file",
        "Read a text file from a repository.",
        {"repo": STRING, "path": STRING},
        ["repo", "path"],
    ),
    tool(
        "list_issues",
        "List issues in a repository, optionally filtered by label.",
        {"repo": STRING, "label": STRING, "limit": integer(1, 50, 10)},
        ["repo"],
    ),
    tool(
        "get_issue",
        "Get details for one repository issue.",
        {"repo": STRING, "issue_number": integer(1)},
        ["repo", "issue_number"],
    ),
    tool(
        "create_issue",
        "Create a new issue in a repository.",
        {"repo": STRING, "title": STRING, "body": STRING},
        ["repo", "title"],
    ),
    tool(
        "close_issue",
        "Close a repository issue.",
        {"repo": STRING, "issue_number": integer(1)},
        ["repo", "issue_number"],
    ),
    tool(
        "list_pull_requests",
        "List pull requests in a repository.",
        {"repo": STRING, "state": enum(["open", "closed", "all"]), "limit": integer(1, 50, 10)},
        ["repo"],
    ),
    tool(
        "get_pull_request",
        "Get details for one pull request.",
        {"repo": STRING, "number": integer(1)},
        ["repo", "number"],
    ),
    tool(
        "open_pull_request",
        "Open a pull request from one branch into another.",
        {"repo": STRING, "title": STRING, "head": STRING, "base": STRING},
        ["repo", "title", "head", "base"],
    ),
    tool(
        "add_comment",
        "Add a comment to an issue or pull request.",
        {"repo": STRING, "issue_number": integer(1), "body": STRING},
        ["repo", "issue_number", "body"],
    ),
    tool(
        "list_events",
        "List calendar events in a time range.",
        {"calendar_id": STRING, "from": STRING, "to": STRING},
        ["calendar_id"],
    ),
    tool(
        "create_event",
        "Create a calendar event with attendees.",
        {"title": STRING, "start": STRING, "end": STRING, "attendees": string_array()},
        ["title", "start", "end"],
    ),
    tool("cancel_event", "Cancel a calendar event.", {"event_id": STRING}, ["event_id"]),
    tool(
        "find_free_slot",
        "Find the next free calendar slot.",
        {"calendar_id": STRING, "date": STRING, "minutes": integer(5, 480, 30)},
        ["calendar_id", "date"],
    ),
    tool(
        "draft_email",
        "Draft an email without sending it.",
        {"to": STRING, "subject": STRING, "body": STRING},
        ["to", "subject", "body"],
    ),
    tool(
        "send_email",
        "Send an email to one recipient.",
        {"to": STRING, "subject": STRING, "body": STRING},
        ["to", "subject", "body"],
    ),
    tool("search_contacts", "Search contacts by name or company.", {"query": STRING}, ["query"]),
    tool("get_contact", "Get details for one contact.", {"contact_id": STRING}, ["contact_id"]),
    tool("current_weather", "Get current weather for a city.", {"city": STRING}, ["city"]),
    tool(
        "forecast_weather",
        "Get a weather forecast for a city.",
        {"city": STRING, "days": integer(1, 14, 3)},
        ["city"],
    ),
    tool("air_quality", "Get current air quality for a city.", {"city": STRING}, ["city"]),
    tool(
        "geocode", "Convert a place name to geographic coordinates.", {"place": STRING}, ["place"]
    ),
    tool(
        "route",
        "Get directions between two places.",
        {
            "origin": STRING,
            "destination": STRING,
            "mode": enum(["driving", "transit", "walking", "cycling"]),
        },
        ["origin", "destination"],
    ),
    tool(
        "travel_time",
        "Estimate travel time between two places.",
        {"origin": STRING, "destination": STRING},
        ["origin", "destination"],
    ),
    tool(
        "search_places",
        "Search for places near a city.",
        {"query": STRING, "city": STRING},
        ["query", "city"],
    ),
    tool(
        "run_query",
        "Run a read-only analytics query.",
        {"table": STRING, "metrics": string_array(), "filters": STRING},
        ["table", "metrics"],
    ),
    tool("list_tables", "List tables in a database.", {"database": STRING}, ["database"]),
    tool("describe_table", "Describe the columns of a table.", {"table": STRING}, ["table"]),
    tool(
        "aggregate_metric",
        "Aggregate a metric by a dimension.",
        {"table": STRING, "metric": STRING, "group_by": STRING},
        ["table", "metric"],
    ),
    tool(
        "compare_periods",
        "Compare a metric between two periods.",
        {"table": STRING, "metric": STRING, "start": STRING, "end": STRING},
        ["table", "metric", "start", "end"],
    ),
    tool(
        "filter_metric",
        "Filter rows by a metric threshold.",
        {"table": STRING, "metric": STRING, "value": NUMBER},
        ["table", "metric", "value"],
    ),
    tool(
        "export_csv",
        "Export table data as a file.",
        {"table": STRING, "format": enum(["csv", "json"]), "limit": integer(1, 10000, 100)},
        ["table"],
    ),
    tool(
        "table_status",
        "Check the status of a restaurant table.",
        {"table_id": STRING},
        ["table_id"],
    ),
    tool(
        "create_reservation",
        "Create a restaurant reservation.",
        {"restaurant_id": STRING, "date": STRING, "time": STRING, "party_size": integer(1, 20)},
        ["restaurant_id", "date", "time", "party_size"],
    ),
    tool(
        "cancel_reservation",
        "Cancel a restaurant reservation.",
        {"reservation_id": STRING},
        ["reservation_id"],
    ),
    tool(
        "take_order",
        "Take a food order for a table.",
        {"table_id": STRING, "items": string_array()},
        ["table_id", "items"],
    ),
    tool(
        "split_bill",
        "Split a bill across people.",
        {"order_id": STRING, "people": integer(2, 20)},
        ["order_id", "people"],
    ),
    tool(
        "mark_item_unavailable", "Mark a menu item unavailable.", {"item_id": STRING}, ["item_id"]
    ),
    tool(
        "update_menu",
        "Update a menu item price.",
        {"item_id": STRING, "price": NUMBER},
        ["item_id", "price"],
    ),
    tool("close_shift", "Close a restaurant shift.", {"shift_id": STRING}, ["shift_id"]),
    tool(
        "create_invoice",
        "Create an invoice for a customer.",
        {"customer_id": STRING, "amount": NUMBER, "currency": enum(["USD", "EUR", "INR", "GBP"])},
        ["customer_id", "amount", "currency"],
    ),
    tool("refund", "Refund a payment.", {"payment_id": STRING, "amount": NUMBER}, ["payment_id"]),
    tool(
        "payment_status", "Check the status of a payment.", {"payment_id": STRING}, ["payment_id"]
    ),
    tool(
        "upload_file",
        "Upload a file by name and content type.",
        {"name": STRING, "content_type": STRING},
        ["name", "content_type"],
    ),
    tool("list_files", "List files in a folder.", {"folder": STRING}, ["folder"]),
    tool("delete_file", "Delete a file.", {"file_id": STRING}, ["file_id"]),
    tool("archive_file", "Archive a file.", {"file_id": STRING}, ["file_id"]),
    tool(
        "convert_currency",
        "Convert an amount between currencies.",
        {
            "amount": NUMBER,
            "from_currency": enum(["USD", "EUR", "INR", "GBP"]),
            "to_currency": enum(["USD", "EUR", "INR", "GBP"]),
        },
        ["amount", "from_currency", "to_currency"],
    ),
]

UNSEEN = [
    tool(
        "translate_text",
        "Translate text into a target language.",
        {"text": STRING, "target_language": STRING},
        ["text", "target_language"],
    ),
    tool("summarize_pdf", "Summarize a PDF file.", {"file_id": STRING}, ["file_id"]),
    tool(
        "create_poll",
        "Create a poll with options.",
        {"question": STRING, "options": string_array()},
        ["question", "options"],
    ),
    tool(
        "book_flight",
        "Book a flight between cities.",
        {"origin": STRING, "destination": STRING, "date": STRING},
        ["origin", "destination", "date"],
    ),
    tool(
        "ship_parcel",
        "Schedule a parcel shipment.",
        {"tracking_id": STRING, "address": STRING},
        ["tracking_id", "address"],
    ),
    tool("rotate_secret", "Rotate a named secret.", {"secret_name": STRING}, ["secret_name"]),
    tool(
        "provision_database",
        "Provision a database in a region.",
        {"name": STRING, "region": STRING},
        ["name", "region"],
    ),
    tool(
        "schedule_post",
        "Schedule a social media post.",
        {"channel": STRING, "content": STRING, "time": STRING},
        ["channel", "content", "time"],
    ),
    tool("transcribe_audio", "Transcribe an audio file.", {"file_id": STRING}, ["file_id"]),
    tool(
        "run_background_check",
        "Run a background check for a candidate.",
        {"candidate_id": STRING},
        ["candidate_id"],
    ),
]


def main() -> None:
    output = ROOT / "data" / "tools"
    output.mkdir(parents=True, exist_ok=True)
    (output / "seen.json").write_text(
        json.dumps(SEEN, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output / "unseen.json").write_text(
        json.dumps(UNSEEN, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(SEEN)} seen tools and {len(UNSEEN)} unseen tools.")


if __name__ == "__main__":
    main()

from __future__ import annotations

import csv
import hashlib
import json
import random
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from jsonschema import ValidationError, validate

from mcpilot.data import DOMAIN_BY_TOOL, load_tools, normalize_query, validate_record, word_ngrams
from mcpilot.schema import EvalRecord, Tool, ToolCall

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_AT = datetime(2026, 1, 15, 9, 0, tzinfo=UTC)
S = {"type": "string"}


def tool(name: str, desc: str, props: dict[str, Any], required: list[str]) -> Tool:
    return Tool(
        name=name,
        description=desc,
        inputSchema={
            "type": "object",
            "properties": props,
            "required": required,
            "additionalProperties": False,
        },
    )


REAL_TOOLS = [
    tool(
        "read_file",
        "Read the complete contents of a file from the filesystem.",
        {"path": S},
        ["path"],
    ),
    tool(
        "write_file",
        "Create a new file or overwrite an existing file with content.",
        {"path": S, "content": S},
        ["path", "content"],
    ),
    tool(
        "list_directory",
        "List the contents of a directory with file and folder items.",
        {"path": S},
        ["path"],
    ),
    tool(
        "search_files",
        "Recursively search for files matching a glob pattern.",
        {"path": S, "pattern": S},
        ["path", "pattern"],
    ),
    tool("get_file_info", "Retrieve metadata about a file or directory.", {"path": S}, ["path"]),
    tool(
        "git_status",
        "Shows the working tree status of a Git repository.",
        {"repo_path": S},
        ["repo_path"],
    ),
    tool(
        "git_diff_unstaged",
        "Show changes in the working tree not yet staged.",
        {"repo_path": S, "context_lines": {"type": "integer", "minimum": 0, "default": 3}},
        ["repo_path"],
    ),
    tool(
        "git_log",
        "Show recent commit history for a Git repository.",
        {"repo_path": S, "max_count": {"type": "integer", "minimum": 1, "default": 10}},
        ["repo_path"],
    ),
    tool(
        "git_create_branch",
        "Create a new branch in a Git repository.",
        {"repo_path": S, "branch_name": S, "base_branch": S},
        ["repo_path", "branch_name"],
    ),
    tool(
        "git_show",
        "Show details and diff of a specific commit or revision.",
        {"repo_path": S, "revision": S},
        ["repo_path", "revision"],
    ),
    tool(
        "fetch",
        "Fetch a URL from the internet and convert it to markdown.",
        {
            "url": S,
            "max_length": {"type": "integer", "minimum": 1, "default": 5000},
            "raw": {"type": "boolean", "default": False},
        },
        ["url"],
    ),
    tool(
        "get_current_time",
        "Get the current time in a specific timezone.",
        {"timezone": S},
        ["timezone"],
    ),
    tool(
        "convert_time",
        "Convert a time between timezones.",
        {"source_timezone": S, "time": S, "target_timezone": S},
        ["source_timezone", "time", "target_timezone"],
    ),
    tool(
        "search_nodes", "Search the knowledge graph nodes by query text.", {"query": S}, ["query"]
    ),
]

REAL_DOMAIN = {
    "read_file": "repo",
    "write_file": "repo",
    "list_directory": "repo",
    "search_files": "repo",
    "get_file_info": "repo",
    "git_status": "repo",
    "git_diff_unstaged": "repo",
    "git_log": "repo",
    "git_create_branch": "repo",
    "git_show": "repo",
    "fetch": "repo",
    "get_current_time": "calendar",
    "convert_time": "calendar",
    "search_nodes": "repo",
}

SOURCES = {
    "read_file": "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts",
    "write_file": "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts",
    "list_directory": "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts",
    "search_files": "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts",
    "get_file_info": "https://github.com/modelcontextprotocol/servers/blob/main/src/filesystem/server.ts",
    "git_status": "https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py",
    "git_diff_unstaged": "https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py",
    "git_log": "https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py",
    "git_create_branch": "https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py",
    "git_show": "https://github.com/modelcontextprotocol/servers/blob/main/src/git/src/mcp_server_git/server.py",
    "fetch": "https://github.com/modelcontextprotocol/servers/blob/main/src/fetch/src/mcp_server_fetch/server.py",
    "get_current_time": "https://github.com/modelcontextprotocol/servers/blob/main/src/time/src/mcp_server_time/server.py",
    "convert_time": "https://github.com/modelcontextprotocol/servers/blob/main/src/time/src/mcp_server_time/server.py",
    "search_nodes": "https://github.com/modelcontextprotocol/servers/blob/main/src/memory/index.ts",
}


def E(
    tool_name: str, style: str, query: str, arguments: dict[str, Any]
) -> tuple[str, str, str, dict[str, Any]]:
    return (tool_name, style, query, arguments)


def N(style: str, query: str, reason: str) -> tuple[str, str, str, dict[str, Any]]:
    return ("", style, query, {"reason": reason})


ENTRIES: list[tuple[str, str, str, dict[str, Any]]] = [
    E(
        "read_file",
        "typo",
        "plese read /home/dev/acme-api/README.md",
        {"path": "/home/dev/acme-api/README.md"},
    ),
    E(
        "read_file",
        "vague-polite",
        "Could you open /home/dev/acme-api/config/settings.py?",
        {"path": "/home/dev/acme-api/config/settings.py"},
    ),
    E(
        "read_file",
        "multi-clause",
        "First check /home/dev/acme-api/package.json, then tell me the version",
        {"path": "/home/dev/acme-api/package.json"},
    ),
    E(
        "read_file",
        "terse",
        "read /home/dev/acme-api/src/index.ts",
        {"path": "/home/dev/acme-api/src/index.ts"},
    ),
    E(
        "read_file",
        "rude",
        "just read /home/dev/acme-api/CHANGELOG.md already",
        {"path": "/home/dev/acme-api/CHANGELOG.md"},
    ),
    E(
        "read_file",
        "polite",
        "Please show me what's in /home/dev/acme-api/docs/setup.md",
        {"path": "/home/dev/acme-api/docs/setup.md"},
    ),
    E(
        "read_file",
        "typo",
        "can u pull up /home/dev/acme-api/.env.example",
        {"path": "/home/dev/acme-api/.env.example"},
    ),
    E(
        "write_file",
        "direct",
        "Write a file at /home/dev/acme-api/notes.txt containing: deploy on Friday",
        {"path": "/home/dev/acme-api/notes.txt", "content": "deploy on Friday"},
    ),
    E(
        "write_file",
        "multi-clause",
        "Create /home/dev/acme-api/demo.txt with the text 'hello from the demo' inside it",
        {"path": "/home/dev/acme-api/demo.txt", "content": "hello from the demo"},
    ),
    E(
        "write_file",
        "polite",
        "Could you save 'standup moved to 10am' into /home/dev/acme-api/standup.txt?",
        {"path": "/home/dev/acme-api/standup.txt", "content": "standup moved to 10am"},
    ),
    E(
        "write_file",
        "typo",
        "wrtie 'draft agenda' to /home/dev/acme-api/agenda.txt pls",
        {"path": "/home/dev/acme-api/agenda.txt", "content": "draft agenda"},
    ),
    E(
        "write_file",
        "vague",
        "Create a fresh README at /home/dev/acme-api/README-new.md saying 'Project setup guide'",
        {"path": "/home/dev/acme-api/README-new.md", "content": "Project setup guide"},
    ),
    E(
        "write_file",
        "terse",
        "write 'ok' to /home/dev/acme-api/status.txt",
        {"path": "/home/dev/acme-api/status.txt", "content": "ok"},
    ),
    E(
        "list_directory",
        "direct",
        "List what's in /home/dev/acme-api/src",
        {"path": "/home/dev/acme-api/src"},
    ),
    E(
        "list_directory",
        "vague-polite",
        "Can you peek inside the /home/dev/acme-api/docs folder for me?",
        {"path": "/home/dev/acme-api/docs"},
    ),
    E("list_directory", "terse", "ls /home/dev/acme-api", {"path": "/home/dev/acme-api"}),
    E(
        "list_directory",
        "typo",
        "show me the files in /home/dev/acme-api/testz",
        {"path": "/home/dev/acme-api/testz"},
    ),
    E(
        "list_directory",
        "multi-clause",
        "Tell me what's under /home/dev/acme-api and then we'll look deeper",
        {"path": "/home/dev/acme-api"},
    ),
    E(
        "list_directory",
        "rude",
        "list /home/dev/acme-api/scripts NOW",
        {"path": "/home/dev/acme-api/scripts"},
    ),
    E(
        "search_files",
        "direct",
        "Search /home/dev/acme-api for files matching *.test.ts",
        {"path": "/home/dev/acme-api", "pattern": "*.test.ts"},
    ),
    E(
        "search_files",
        "vague-polite",
        "Are there any files called *auth* anywhere under /home/dev/acme-api?",
        {"path": "/home/dev/acme-api", "pattern": "*auth*"},
    ),
    E(
        "search_files",
        "typo",
        "find all .log files in /home/dev/acme-api/logs pleasee",
        {"path": "/home/dev/acme-api/logs", "pattern": "*.log"},
    ),
    E(
        "search_files",
        "multi-clause",
        "In /home/dev/acme-api, find every *.py file so I can review them",
        {"path": "/home/dev/acme-api", "pattern": "*.py"},
    ),
    E(
        "search_files",
        "terse",
        "glob **/*.json in /home/dev/acme-api",
        {"path": "/home/dev/acme-api", "pattern": "**/*.json"},
    ),
    E(
        "search_files",
        "polite",
        "Could you hunt down any README* files inside /home/dev/acme-api?",
        {"path": "/home/dev/acme-api", "pattern": "README*"},
    ),
    E(
        "get_file_info",
        "direct",
        "Get info on /home/dev/acme-api/package-lock.json",
        {"path": "/home/dev/acme-api/package-lock.json"},
    ),
    E(
        "get_file_info",
        "vague-polite",
        "How big is /home/dev/acme-api/dist/bundle.js, roughly?",
        {"path": "/home/dev/acme-api/dist/bundle.js"},
    ),
    E(
        "get_file_info",
        "typo",
        "check the metadat for /home/dev/acme-api/src/index.ts",
        {"path": "/home/dev/acme-api/src/index.ts"},
    ),
    E(
        "get_file_info",
        "multi-clause",
        "Stat /home/dev/acme-api/config/settings.py and tell me when it changed",
        {"path": "/home/dev/acme-api/config/settings.py"},
    ),
    E(
        "get_file_info",
        "terse",
        "details on /home/dev/acme-api/data.db",
        {"path": "/home/dev/acme-api/data.db"},
    ),
    E(
        "get_file_info",
        "polite",
        "Please inspect /home/dev/acme-api/LICENSE for me",
        {"path": "/home/dev/acme-api/LICENSE"},
    ),
    E(
        "git_status",
        "direct",
        "What's the git status of /home/dev/acme-api?",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_status",
        "terse",
        "git status in /home/dev/payments-service",
        {"repo_path": "/home/dev/payments-service"},
    ),
    E(
        "git_status",
        "multi-clause",
        "Before we commit anything, check whether /home/dev/acme-api has a clean tree",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_status",
        "vague-polite",
        "Are there uncommitted changes sitting in /home/dev/acme-api right now?",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_status",
        "typo",
        "git statsu for /home/dev/mobile-app pls",
        {"repo_path": "/home/dev/mobile-app"},
    ),
    E(
        "git_status",
        "polite",
        "Could you run a status check on the repo at /home/dev/payments-service?",
        {"repo_path": "/home/dev/payments-service"},
    ),
    E(
        "git_diff_unstaged",
        "direct",
        "Show unstaged changes in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_diff_unstaged",
        "multi-clause",
        "Show unstaged worktree changes in /home/dev/acme-api (not staged)",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_diff_unstaged",
        "terse",
        "diff (unstaged) /home/dev/payments-service",
        {"repo_path": "/home/dev/payments-service"},
    ),
    E(
        "git_diff_unstaged",
        "vague-polite",
        "What have I changed in /home/dev/mobile-app but not staged yet?",
        {"repo_path": "/home/dev/mobile-app"},
    ),
    E(
        "git_diff_unstaged",
        "polite",
        "Please show the unstaged diff for /home/dev/acme-api with a bit more context",
        {"repo_path": "/home/dev/acme-api", "context_lines": 5},
    ),
    E(
        "git_diff_unstaged",
        "typo",
        "git diff uns staged in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_log",
        "direct",
        "Show the last 5 commits in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api", "max_count": 5},
    ),
    E(
        "git_log",
        "terse",
        "git log -20 /home/dev/payments-service",
        {"repo_path": "/home/dev/payments-service", "max_count": 20},
    ),
    E(
        "git_log",
        "multi-clause",
        "Give me recent history for /home/dev/mobile-app, just the newest 10",
        {"repo_path": "/home/dev/mobile-app", "max_count": 10},
    ),
    E(
        "git_log",
        "vague-polite",
        "What have we committed lately in /home/dev/acme-api?",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_log",
        "polite",
        "Could you pull the commit log for /home/dev/payments-service (latest 3)?",
        {"repo_path": "/home/dev/payments-service", "max_count": 3},
    ),
    E(
        "git_log",
        "typo",
        "git lst commits in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_create_branch",
        "direct",
        "Create branch feature/search-filters in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api", "branch_name": "feature/search-filters"},
    ),
    E(
        "git_create_branch",
        "multi-clause",
        "Branch off main in /home/dev/payments-service and call it fix/refund-timeout",
        {
            "repo_path": "/home/dev/payments-service",
            "branch_name": "fix/refund-timeout",
            "base_branch": "main",
        },
    ),
    E(
        "git_create_branch",
        "terse",
        "new branch hotfix/login-crash in /home/dev/mobile-app from develop",
        {
            "repo_path": "/home/dev/mobile-app",
            "branch_name": "hotfix/login-crash",
            "base_branch": "develop",
        },
    ),
    E(
        "git_create_branch",
        "polite",
        "Please create a branch named experiment/new-cache in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api", "branch_name": "experiment/new-cache"},
    ),
    E(
        "git_create_branch",
        "typo",
        "crate branh release/2.4 in /home/dev/payments-service",
        {"repo_path": "/home/dev/payments-service", "branch_name": "release/2.4"},
    ),
    E(
        "git_create_branch",
        "vague-polite",
        "Branch off main in /home/dev/mobile-app named feature/onboarding-v2",
        {
            "repo_path": "/home/dev/mobile-app",
            "branch_name": "feature/onboarding-v2",
            "base_branch": "main",
        },
    ),
    E(
        "git_show",
        "direct",
        "Show commit a1b2c3d in /home/dev/acme-api",
        {"repo_path": "/home/dev/acme-api", "revision": "a1b2c3d"},
    ),
    E(
        "git_show",
        "multi-clause",
        "I need the diff for HEAD~2 in /home/dev/payments-service, not just the message",
        {"repo_path": "/home/dev/payments-service", "revision": "HEAD~2"},
    ),
    E(
        "git_show",
        "terse",
        "git show HEAD /home/dev/mobile-app",
        {"repo_path": "/home/dev/mobile-app", "revision": "HEAD"},
    ),
    E(
        "git_show",
        "polite",
        "Could you display what changed in commit deadbeef in /home/dev/acme-api?",
        {"repo_path": "/home/dev/acme-api", "revision": "deadbeef"},
    ),
    E(
        "git_show",
        "vague-polite",
        "What exactly did the latest commit in /home/dev/payments-service change?",
        {"repo_path": "/home/dev/payments-service", "revision": "HEAD"},
    ),
    E(
        "git_show",
        "typo",
        "show teh commit 1234abc in /home/dev/mobile-app",
        {"repo_path": "/home/dev/mobile-app", "revision": "1234abc"},
    ),
    E(
        "fetch",
        "direct",
        "Fetch https://docs.python.org/3/library/json.html and give me the content",
        {"url": "https://docs.python.org/3/library/json.html"},
    ),
    E(
        "fetch",
        "multi-clause",
        "Grab https://example.com/pricing and summarise the plans — just fetch the page first",
        {"url": "https://example.com/pricing"},
    ),
    E(
        "fetch",
        "terse",
        "fetch https://en.wikipedia.org/wiki/HTTP",
        {"url": "https://en.wikipedia.org/wiki/HTTP"},
    ),
    E(
        "fetch",
        "polite",
        "Could you retrieve https://developer.mozilla.org/en-US/docs/Web/HTTP for me?",
        {"url": "https://developer.mozilla.org/en-US/docs/Web/HTTP"},
    ),
    E(
        "fetch",
        "typo",
        "pull up https://fastapi.tiangolo.com/ tutorials page",
        {"url": "https://fastapi.tiangolo.com/"},
    ),
    E(
        "fetch",
        "vague-polite",
        "Can you grab the page at https://www.rfc-editor.org/rfc/rfc9110 and bring back the text?",
        {"url": "https://www.rfc-editor.org/rfc/rfc9110"},
    ),
    E(
        "fetch",
        "raw-html",
        "Get the raw HTML of https://example.com (no simplification)",
        {"url": "https://example.com", "raw": True},
    ),
    E(
        "fetch",
        "long-page",
        "Fetch https://docs.python.org/3/library/asyncio.html but only the first 8000 characters",
        {"url": "https://docs.python.org/3/library/asyncio.html", "max_length": 8000},
    ),
    E(
        "fetch",
        "rude",
        "fetch https://news.ycombinator.com right now",
        {"url": "https://news.ycombinator.com"},
    ),
    E(
        "fetch",
        "multi-clause",
        "Open https://httpbin.org/json and show me what's returned",
        {"url": "https://httpbin.org/json"},
    ),
    E(
        "get_current_time",
        "direct",
        "What time is it in Asia/Kolkata right now?",
        {"timezone": "Asia/Kolkata"},
    ),
    E(
        "get_current_time",
        "terse",
        "current time America/New_York",
        {"timezone": "America/New_York"},
    ),
    E(
        "get_current_time",
        "multi-clause",
        "Before I book the call, tell me the current time in Europe/London",
        {"timezone": "Europe/London"},
    ),
    E(
        "get_current_time",
        "polite",
        "Could you check the time in Australia/Sydney for me?",
        {"timezone": "Australia/Sydney"},
    ),
    E(
        "get_current_time",
        "vague-polite",
        "Is it morning yet in Pacific/Auckland?",
        {"timezone": "Pacific/Auckland"},
    ),
    E("get_current_time", "typo", "wat time is it in Asia/Tokyo rn", {"timezone": "Asia/Tokyo"}),
    E(
        "convert_time",
        "direct",
        "Convert 14:30 Asia/Kolkata to Europe/London",
        {"source_timezone": "Asia/Kolkata", "time": "14:30", "target_timezone": "Europe/London"},
    ),
    E(
        "convert_time",
        "multi-clause",
        "My meeting is 09:00 in America/New_York — what is that in Asia/Kolkata?",
        {"source_timezone": "America/New_York", "time": "09:00", "target_timezone": "Asia/Kolkata"},
    ),
    E(
        "convert_time",
        "terse",
        "18:45 Europe/Paris -> America/New_York convert pls",
        {"source_timezone": "Europe/Paris", "time": "18:45", "target_timezone": "America/New_York"},
    ),
    E(
        "convert_time",
        "polite",
        "Could you turn 08:15 in UTC into Australia/Sydney time?",
        {"source_timezone": "UTC", "time": "08:15", "target_timezone": "Australia/Sydney"},
    ),
    E(
        "convert_time",
        "vague-polite",
        "If it's 22:00 in Asia/Tokyo, what time is it in America/Los_Angeles?",
        {
            "source_timezone": "Asia/Tokyo",
            "time": "22:00",
            "target_timezone": "America/Los_Angeles",
        },
    ),
    E(
        "convert_time",
        "typo",
        "convert 7:05 from Africa/Cairo to Asia/Dubai",
        {"source_timezone": "Africa/Cairo", "time": "07:05", "target_timezone": "Asia/Dubai"},
    ),
    E(
        "search_nodes",
        "direct",
        "Search my memory graph for 'payment retries'",
        {"query": "payment retries"},
    ),
    E(
        "search_nodes",
        "vague-polite",
        "Do I have anything noted about the onboarding flow in memory?",
        {"query": "onboarding flow"},
    ),
    E(
        "search_nodes",
        "terse",
        "search_nodes: deployment checklist",
        {"query": "deployment checklist"},
    ),
    E(
        "search_nodes",
        "multi-clause",
        "Look through my notes for anything mentioning 'cache invalidation', then we'll expand",
        {"query": "cache invalidation"},
    ),
    E(
        "search_nodes",
        "polite",
        "Please search the knowledge graph for 'release process'",
        {"query": "release process"},
    ),
    E("search_nodes", "typo", "find ndoes about API keys in my memory", {"query": "API keys"}),
    E(
        "search_docs",
        "typo",
        "plese find the docs about rate limiting in acme/api, top 3",
        {"query": "rate limiting", "repo": "acme/api", "limit": 3},
    ),
    E(
        "search_docs",
        "multi-clause",
        "Search acme/api docs for 'token refresh', top 5 please",
        {"query": "token refresh", "repo": "acme/api", "limit": 5},
    ),
    E(
        "create_issue",
        "vague-polite",
        "Can you open an issue in acme/api titled 'Login page flashes white on load'?",
        {"repo": "acme/api", "title": "Login page flashes white on load"},
    ),
    E(
        "create_issue",
        "multi-clause",
        "File a bug in globex/web titled 'Export button exports CSV twice'",
        {
            "repo": "globex/web",
            "title": "Export button exports CSV twice",
            "body": "users click once",
        },
    ),
    E(
        "create_event",
        "coherent-window",
        "Schedule 'Design review' 2026-01-20T10:00:00Z to 2026-01-20T11:00:00Z",
        {
            "title": "Design review",
            "start": "2026-01-20T10:00:00Z",
            "end": "2026-01-20T11:00:00Z",
            "attendees": ["maya@example.com"],
        },
    ),
    E(
        "create_event",
        "typo-window",
        "scedule Dentist from 2026-02-02T09:00:00Z to 2026-02-02T09:30:00Z plz",
        {"title": "Dentist", "start": "2026-02-02T09:00:00Z", "end": "2026-02-02T09:30:00Z"},
    ),
    E(
        "send_email",
        "multi-clause",
        "Send lee@example.com subject 'Deploy window' body 'Deploy starts at 8pm'",
        {
            "to": "lee@example.com",
            "subject": "Deploy window",
            "body": "Deploy starts at 8pm, please ack",
        },
    ),
    E(
        "draft_email",
        "polite",
        "Draft a mail to ops@example.com subject 'Incident report' body 'attached is the timeline'",
        {"to": "ops@example.com", "subject": "Incident report", "body": "attached is the timeline"},
    ),
    E("current_weather", "terse", "weather in Berlin now?", {"city": "Berlin"}),
    E(
        "current_weather",
        "vague-polite",
        "What's it like outside in Pune at the moment?",
        {"city": "Pune"},
    ),
    E(
        "forecast_weather",
        "multi-clause",
        "Planning the trip — forecast for Goa for 5 days please",
        {"city": "Goa", "days": 5},
    ),
    E(
        "run_query",
        "multi-clause",
        "Run query on events for signups filtered by country = IN",
        {"table": "events", "metrics": ["signups"], "filters": "country = IN"},
    ),
    E(
        "aggregate_metric",
        "direct",
        "Aggregate revenue in orders by plan",
        {"table": "orders", "metric": "revenue", "group_by": "plan"},
    ),
    E(
        "create_invoice",
        "polite",
        "Please invoice customer-77 for 899.50 USD",
        {"customer_id": "customer-77", "amount": 899.5, "currency": "USD"},
    ),
    E("refund", "terse", "refund pay-991 by 25.00", {"payment_id": "pay-991", "amount": 25.0}),
    E(
        "create_reservation",
        "coherent",
        "Book a table for 4 at bistro-1 on 2026-01-24 at 19:00",
        {"restaurant_id": "bistro-1", "date": "2026-01-24", "time": "19:00", "party_size": 4},
    ),
    E(
        "list_issues",
        "typo",
        "list the open bugz in acme/api",
        {"repo": "acme/api", "label": "bug"},
    ),
    E(
        "get_pull_request",
        "direct",
        "Show PR #482 in globex/web",
        {"repo": "globex/web", "number": 482},
    ),
    E(
        "open_pull_request",
        "multi-clause",
        "Open a PR in acme/api from feature/search to main titled 'Add search filters'",
        {
            "repo": "acme/api",
            "title": "Add search filters",
            "head": "feature/search",
            "base": "main",
        },
    ),
    E(
        "route",
        "vague-polite",
        "How do I get from Pune to Mumbai by train... sorry, by transit?",
        {"origin": "Pune", "destination": "Mumbai", "mode": "transit"},
    ),
    E(
        "travel_time",
        "terse",
        "drive time Berlin → Munich?",
        {"origin": "Berlin", "destination": "Munich"},
    ),
    E(
        "search_places",
        "polite",
        "Find coffee shops near Pune",
        {"query": "coffee shops", "city": "Pune"},
    ),
    E(
        "convert_currency",
        "direct",
        "Convert 250 from USD to INR",
        {"amount": 250, "from_currency": "USD", "to_currency": "INR"},
    ),
    E(
        "take_order",
        "real-items",
        "Take an order for table-12: one tomato soup and a club sandwich",
        {"table_id": "table-12", "items": ["tomato soup", "club sandwich"]},
    ),
    E(
        "split_bill",
        "direct",
        "Split order-88 across 3 people",
        {"order_id": "order-88", "people": 3},
    ),
    E(
        "list_events",
        "coherent-range",
        "Show my primary calendar events from 2026-01-20T00:00:00Z to 2026-01-27T00:00:00Z",
        {"calendar_id": "primary", "from": "2026-01-20T00:00:00Z", "to": "2026-01-27T00:00:00Z"},
    ),
    E(
        "find_free_slot",
        "coherent",
        "Find a 45 minute gap on 2026-01-23 in calendar-9",
        {"calendar_id": "calendar-9", "date": "2026-01-23", "minutes": 45},
    ),
    E(
        "read_file",
        "seen-tool-typo",
        "open README.md in acme/api",
        {"repo": "acme/api", "path": "README.md"},
    ),
    E(
        "search_contacts",
        "vague",
        "Who is maya@ in my contacts? search for maya",
        {"query": "maya"},
    ),
    E(
        "export_csv",
        "direct",
        "Export the users table as CSV, max 500 rows",
        {"table": "users", "format": "csv", "limit": 500},
    ),
    E(
        "compare_periods",
        "coherent",
        "Compare revenue in orders between 2026-02-01T00:00:00Z and 2026-02-28T00:00:00Z",
        {
            "table": "orders",
            "metric": "revenue",
            "start": "2026-02-01T00:00:00Z",
            "end": "2026-02-28T00:00:00Z",
        },
    ),
    E(
        "read_file",
        "multi-clause",
        "Open /home/dev/acme-api/docs/api.md and skim the auth section",
        {"path": "/home/dev/acme-api/docs/api.md"},
    ),
    E(
        "read_file",
        "rude",
        "read /home/dev/payments-service/src/refund.py now",
        {"path": "/home/dev/payments-service/src/refund.py"},
    ),
    E(
        "list_directory",
        "polite",
        "Could you show me what's inside /home/dev/payments-service?",
        {"path": "/home/dev/payments-service"},
    ),
    E(
        "git_status",
        "rude",
        "check /home/dev/acme-api git status, hurry",
        {"repo_path": "/home/dev/acme-api"},
    ),
    E(
        "git_log",
        "rude",
        "show me the last 15 commits in /home/dev/mobile-app",
        {"repo_path": "/home/dev/mobile-app", "max_count": 15},
    ),
    E(
        "git_show",
        "multi-clause",
        "Inspect commit 9f8e7d6 in /home/dev/acme-api — I need its full diff",
        {"repo_path": "/home/dev/acme-api", "revision": "9f8e7d6"},
    ),
    E(
        "fetch",
        "vague-polite",
        "Can you pull https://www.python.org/about/gettingstarted/ for me?",
        {"url": "https://www.python.org/about/gettingstarted/"},
    ),
    E(
        "convert_time",
        "rude",
        "convert 23:10 Pacific/Auckland to Asia/Kolkata, quick",
        {"source_timezone": "Pacific/Auckland", "time": "23:10", "target_timezone": "Asia/Kolkata"},
    ),
    E(
        "search_docs",
        "coherent",
        "Find the billing docs in globex/web — search for 'invoice retries', top 4",
        {"repo": "globex/web", "query": "invoice retries", "limit": 4},
    ),
    E(
        "create_event",
        "coherent-window",
        "Add 'Sprint retro' to my calendar from 2026-03-03T15:00:00Z to 2026-03-03T16:00:00Z",
        {"title": "Sprint retro", "start": "2026-03-03T15:00:00Z", "end": "2026-03-03T16:00:00Z"},
    ),
    E(
        "current_weather",
        "multi-clause",
        "Before I leave, check the current weather in Munich",
        {"city": "Munich"},
    ),
    E(
        "run_query",
        "direct",
        "Run a read-only query on the invoices table for revenue where country = IN",
        {"table": "invoices", "metrics": ["revenue"], "filters": "country = IN"},
    ),
    N(
        "missing-info",
        "Book a table for tomorrow evening",
        "Missing required information: restaurant, exact date/time, and party size.",
    ),
    N(
        "missing-info",
        "Send an email to my manager about the delay",
        "Missing required information: recipient address, subject, and body.",
    ),
    N(
        "missing-info",
        "What's the weather like there right now?",
        "Missing required information: city.",
    ),
    N(
        "missing-info",
        "Create an event tomorrow",
        "Missing required information: title, start, and end.",
    ),
    N(
        "missing-info",
        "Please refund that payment",
        "Missing required information: payment_id and amount.",
    ),
    N(
        "missing-info",
        "Search the docs for auth errors",
        "Missing required information: repository.",
    ),
    N(
        "missing-info",
        "Convert 100 dollars for me",
        "Missing required information: from_currency and to_currency.",
    ),
    N("missing-info", "Read that file for me", "Missing required information: path."),
    N("no-tool-fit", "Play some jazz music while I work", "No available tool can play music."),
    N("no-tool-fit", "Order a pizza to the office", "No available tool can order food delivery."),
    N(
        "no-tool-fit",
        "Turn off the kitchen lights",
        "No available tool controls smart-home devices.",
    ),
    N("no-tool-fit", "Grade these 40 exam papers", "No available tool grades exams."),
    N("no-tool-fit", "Dub this film into French", "No available tool can dub film audio."),
    N(
        "no-tool-fit",
        "Book a train ticket to Goa for Friday",
        "No available tool books train tickets.",
    ),
    N("no-tool-fit", "Write a poem about autumn leaves", "No available tool writes poetry."),
    N("no-tool-fit", "Post this photo to my Instagram", "No available tool posts to social media."),
    N(
        "no-tool-fit",
        "Fix the leaking tap in the kitchen",
        "No available tool performs physical repairs.",
    ),
    N("no-tool-fit", "Tell me a joke about programmers", "No available tool tells jokes."),
]


def candidates_for(
    gold_tool: Tool | None,
    pool: list[Tool],
    domain_of: dict[str, str],
    rng: random.Random,
) -> list[Tool]:
    if gold_tool is None:
        shuffled = list(pool)
        rng.shuffle(shuffled)
        selected = []
        seen_names = set()
        for item in shuffled:
            if item.name not in seen_names:
                selected.append(item)
                seen_names.add(item.name)
            if len(selected) == 12:
                break
        return sorted(selected, key=lambda item: item.name)
    gold = gold_tool
    gold_name = gold.name
    gold_domain = domain_of.get(gold_name, DOMAIN_BY_TOOL.get(gold_name, "misc"))
    same = [
        item
        for item in pool
        if item.name != gold_name
        and domain_of.get(item.name, DOMAIN_BY_TOOL.get(item.name, "misc")) == gold_domain
    ]
    other = [
        item
        for item in pool
        if item.name != gold_name
        and domain_of.get(item.name, DOMAIN_BY_TOOL.get(item.name, "misc")) != gold_domain
    ]
    rng.shuffle(same)
    rng.shuffle(other)
    selected = [gold]
    seen_names = {gold_name}
    for item in [*same, *other]:
        if item.name not in seen_names:
            selected.append(item)
            seen_names.add(item.name)
        if len(selected) == 12:
            break
    return sorted(selected, key=lambda item: item.name)


def main() -> None:
    rng = random.Random(7)
    seen_tools = load_tools(ROOT / "data" / "tools" / "seen.json")
    unseen_tools = load_tools(ROOT / "data" / "tools" / "unseen.json")
    pool = [*seen_tools, *unseen_tools, *REAL_TOOLS]
    domain_of = {**DOMAIN_BY_TOOL, **REAL_DOMAIN}

    def load_queries(path: Path) -> list[str]:
        return [
            json.loads(line)["query"]
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    reference_queries = load_queries(ROOT / "data" / "processed" / "train.jsonl") + load_queries(
        ROOT / "evals" / "testset.v1.jsonl"
    )
    reference_grams: set[tuple[str, ...]] = set()
    for query in reference_queries:
        reference_grams.update(word_ngrams(query))
    reference_normalized = {normalize_query(query) for query in reference_queries}

    records: list[EvalRecord] = []
    for index, (tool_name, style, query, payload) in enumerate(ENTRIES, start=1):
        if normalize_query(query) in reference_normalized:
            raise ValueError(f"v2-{index:06d}: exact duplicate of train/v1 query")
        overlap = word_ngrams(query) & reference_grams
        if overlap:
            raise ValueError(
                f"v2-{index:06d}: 13-gram overlap with train/v1: {sorted(overlap)[:1]}"
            )
        if tool_name:
            gold = ToolCall(tool=tool_name, arguments=payload)
            gold_tool = None
            for candidate in pool:
                if candidate.name != tool_name:
                    continue
                try:
                    validate(payload, candidate.input_schema)
                except ValidationError:
                    continue
                gold_tool = candidate
                break
            if gold_tool is None:
                raise ValueError(f"v2-{index:06d}: no tool named {tool_name} accepts {payload}")
            case_type = "seen" if any(gold_tool is item for item in seen_tools) else "unseen"
            domain = domain_of.get(tool_name, "misc")
        else:
            gold_tool = None
            gold = ToolCall(tool=None, arguments={}, reason=str(payload["reason"]))
            case_type = "no_tool"
            domain = "none"
        record = EvalRecord(
            id=f"v2-{index:06d}",
            partition="test",
            case_type=case_type,  # type: ignore[arg-type]
            query=query,
            tools=candidates_for(gold_tool, pool, domain_of, rng),
            gold=gold,
            reference_at=REFERENCE_AT,
            tags=[f"domain:{domain}", f"style:{style}", "v2"],
            authored_by="agent",
        )
        validate_record(record)
        records.append(record)

    out_path = ROOT / "evals" / "testset.v2.jsonl"
    with out_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(
                json.dumps(record.model_dump(mode="json", by_alias=True), sort_keys=True) + "\n"
            )
    digest = hashlib.sha256(out_path.read_bytes()).hexdigest()
    (ROOT / "evals" / "testset.v2.sha256").write_text(
        f"{digest}  testset.v2.jsonl\n", encoding="utf-8"
    )

    sources_path = ROOT / "data" / "tools" / "tools_sources.md"
    lines = [
        "# Tool schema sources (v2)",
        "",
        "Real MCP server tool schemas below were transcribed and adapted to this",
        "repo's `Tool` format (name/description/inputSchema) from the cited upstream",
        "source files (fetched 2026-12-12). Field names, required fields, types, and",
        "defaults match the upstream tool definitions; descriptions are shortened.",
        "The remaining tools in this repo (48 seen + 10 unseen `*_test` corpus) are",
        "synthetic schemas authored in `scripts/make_tools.py`.",
        "",
        "| Tool | Upstream source |",
        "|---|---|",
    ]
    for name in sorted(SOURCES):
        lines.append(f"| `{name}` | {SOURCES[name]} |")
    lines.append("")
    sources_path.write_text("\n".join(lines), encoding="utf-8")

    sheet_path = ROOT / "data" / "processed" / "v2_review_sheet.csv"
    with sheet_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "query", "gold_tool", "gold_args", "my_verdict", "my_notes"])
        for record in records:
            writer.writerow(
                [
                    record.id,
                    record.query,
                    record.gold.tool or "",
                    json.dumps(record.gold.arguments, sort_keys=True),
                    "",
                    "",
                ]
            )
    print(f"Wrote {len(records)} DRAFT v2 records to {out_path} (sha256 {digest})")
    print("Status: DRAFT - pending human review (fill data/processed/v2_review_sheet.csv)")


if __name__ == "__main__":
    main()

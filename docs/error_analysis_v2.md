# Error analysis

Split: validation
Predictions: `evals/results/sft-v1-v2.jsonl`

## Top confusions

| Count | Gold | Predicted |
|---:|---|---|
| 2 | list_directory | search_files |
| 1 | search_nodes | null |
| 1 | read_file | list_directory |
| 1 | read_file | create_issue |
| 1 | null | search_docs |
| 1 | null | read_file |
| 1 | null | payment_status |
| 1 | git_status | git_diff_unstaged |
| 1 | git_status | get_file_info |
| 1 | get_file_info | fetch |
| 1 | get_current_time | null |
| 1 | fetch | null |
| 1 | current_weather | null |

## Failure taxonomy

| Label | Count |
|---|---:|
| schema_violation | 8 |
| right_tool_wrong_arguments | 8 |
| wrong_tool_similar_description | 7 |
| false_abstention | 4 |
| failure_to_abstain | 2 |
| hallucinated_tool | 1 |

## Examples

### v2-000002 — wrong_tool_similar_description

Query: Could you open /home/dev/acme-api/config/settings.py?

Gold: `{"arguments": {"path": "/home/dev/acme-api/config/settings.py"}, "reason": null, "tool": "read_file"}`

Raw: `{"arguments":{"body":"This is a sample body.","repo":"acme-api","title":"settings.py"},"reason":null,"tool":"create_issue"}`

### v2-000007 — wrong_tool_similar_description

Query: can u pull up /home/dev/acme-api/.env.example

Gold: `{"arguments": {"path": "/home/dev/acme-api/.env.example"}, "reason": null, "tool": "read_file"}`

Raw: `{"arguments":{"path":"/home/dev/acme-api/.env.example"},"reason":null,"tool":"list_directory"}`

### v2-000017 — wrong_tool_similar_description

Query: show me the files in /home/dev/acme-api/testz

Gold: `{"arguments": {"path": "/home/dev/acme-api/testz"}, "reason": null, "tool": "list_directory"}`

Raw: `{"arguments":{"path":"/home/dev/acme-api/testz","pattern":"*.py"},"reason":null,"tool":"search_files"}`

### v2-000018 — wrong_tool_similar_description

Query: Tell me what's under /home/dev/acme-api and then we'll look deeper

Gold: `{"arguments": {"path": "/home/dev/acme-api"}, "reason": null, "tool": "list_directory"}`

Raw: `{"arguments":{"path":"/home/dev/acme-api","pattern":"*.py"},"reason":null,"tool":"search_files"}`

### v2-000021 — schema_violation

Query: Are there any files called *auth* anywhere under /home/dev/acme-api?

Gold: `{"arguments": {"path": "/home/dev/acme-api", "pattern": "*auth*"}, "reason": null, "tool": "search_files"}`

Raw: `{"arguments":{"path":"/home/dev/acme-api"},"reason":null,"tool":"search_files"}`

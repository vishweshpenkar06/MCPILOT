# Error analysis

Split: validation
Predictions: `evals/results/sft-v1-validation.jsonl`

## Top confusions

| Count | Gold | Predicted |
|---:|---|---|

## Failure taxonomy

| Label | Count |
|---|---:|
| right_tool_wrong_arguments | 5 |

## Examples

### val-000163 — right_tool_wrong_arguments

Query: Could you open a bug in initech/mobile about Investigate timeout before launch after the deploy

Gold: `{"arguments": {"repo": "initech/mobile", "title": "Investigate timeout before launch"}, "reason": null, "tool": "create_issue"}`

Raw: `{"arguments":{"body":"Please include reproduction steps.","repo":"initech/mobile","title":"Investigate timeout before launch after the deploy"},"reason":null,"tool":"create_issue"}`

### val-000322 — right_tool_wrong_arguments

Query: Could you create an event titled Handle expired sessions for mobile starting 2026-01-19T13:00:00Z during the customer demo

Gold: `{"arguments": {"end": "2026-01-25T12:00:00Z", "start": "2026-01-19T13:00:00Z", "title": "Handle expired sessions for mobile"}, "reason": null, "tool": "create_event"}`

Raw: `{"arguments":{"attendees":["sample value","sample value"],"end":"2026-01-21T17:00:00Z","start":"2026-01-19T13:00:00Z","title":"Handle expired sessions for mobile"},"reason":null,"tool":"create_event"}`

### val-000365 — right_tool_wrong_arguments

Query: Please create an event titled Add audit logging after release starting 2026-01-24T13:00:00Z after the sprint review

Gold: `{"arguments": {"end": "2026-01-23T15:00:00Z", "start": "2026-01-24T13:00:00Z", "title": "Add audit logging after release"}, "reason": null, "tool": "create_event"}`

Raw: `{"arguments":{"attendees":["sample value","sample value"],"end":"2026-01-27T12:00:00Z","start":"2026-01-24T13:00:00Z","title":"Add audit logging after release"},"reason":null,"tool":"create_event"}`

### val-000391 — right_tool_wrong_arguments

Query: Create an event titled Investigate timeout for mobile starting 2026-01-23T15:00:00Z before the incident review

Gold: `{"arguments": {"end": "2026-01-20T17:00:00Z", "start": "2026-01-23T15:00:00Z", "title": "Investigate timeout for mobile"}, "reason": null, "tool": "create_event"}`

Raw: `{"arguments":{"attendees":["sample value","sample value"],"end":"2026-01-27T12:00:00Z","start":"2026-01-23T15:00:00Z","title":"Investigate timeout for mobile"},"reason":null,"tool":"create_event"}`

### val-000408 — right_tool_wrong_arguments

Query: Could you create an event titled Reduce memory use for mobile starting 2026-01-16T16:00:00Z before standup

Gold: `{"arguments": {"end": "2026-01-24T11:00:00Z", "start": "2026-01-16T16:00:00Z", "title": "Reduce memory use for mobile"}, "reason": null, "tool": "create_event"}`

Raw: `{"arguments":{"attendees":["sample value","sample value"],"end":"2026-01-17T19:00:00Z","start":"2026-01-16T16:00:00Z","title":"Reduce memory use for mobile"},"reason":null,"tool":"create_event"}`

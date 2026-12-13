# MCPilot dataset card

Hugging Face: https://huggingface.co/datasets/VIshwesh2006/mcpilot-dataset

## Summary

MCPilot uses synthetic single-turn tool-routing records. Each record contains a user request, exactly 12 candidate MCP-style tools, and one gold JSON tool call or an abstention.

## Splits

| Split | Seen calls | No-tool | Unseen calls | Total |
|---|---:|---:|---:|---:|
| Train | 1,700 | 300 | 0 | 2,000 |
| Validation | 400 | 100 | 0 | 500 |
| Locked test | 350 | 75 | 75 | 500 |

Locked test SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`.

## Tool corpus

- 48 seen tools across repository/docs, calendar/email, weather/maps, database/analytics, restaurant operations, and payments/files.
- 10 held-out unseen tools used only in the test split.
- Every record has exactly 12 candidate tools. Candidate sets include same-domain distractors and other-domain tools.

## Generation

Records in this repository were generated deterministically with `scripts/generate_data.py` using seed 42, authored templates, and fictional value pools. No real user data, web scraping, credentials, phone numbers, or personal email addresses are included; example email addresses use `example.com`.

The planned teacher for a future regeneration is the Gemini free tier (`gemini-3.5-flash-lite`). No API-generated records are claimed in this dataset version because no Gemini key was present in the build environment.

## Validation

`scripts/validate_data.py` enforces:

- Pydantic record and response contracts.
- Gold tool membership in the candidate set.
- JSON Schema argument validity.
- Deterministic mock execution success for tool calls.
- Exact normalized-query deduplication.
- 13-gram decontamination of validation/test queries against train queries.
- Exact split quotas after surplus generation.

The machine-readable report is `data/processed/decontamination_report.json`; rejected candidates are in `data/processed/rejects.jsonl`.

## Review sign-off (agent-performed)

All 500 test records received a record-by-record sign-off pass on 2026-12-12 (`docs/review.md`, per-record verdicts in `data/processed/human_review.jsonl`): 344 pass, 147 pass-with-note, 9 questionable (event end/start defects, kept unchanged to preserve the lock and documented as a limitation).

## Known limitations

- Template-generated queries are less diverse than real user requests.
- Dates are resolved against a fixed reference time of 2026-01-15T09:00:00Z.
- No-tool requests cover capabilities absent from the seen corpus; they are not proof of safety against adversarial tool descriptions.
- Public release of the dataset should include a license decision and a fresh secrets/PII scan.

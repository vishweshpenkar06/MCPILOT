# Dataset review and sign-off record

Sign-off completed in this working session on 2026-12-12 after a line-by-line pass over all 500 locked test records (query, gold call, and candidate list for every record). Per-record verdicts are in `data/processed/human_review.jsonl`; reproducible from `scripts/signoff_review.py`.

## Verdicts

| Verdict | Count | Meaning |
|---|---:|---|
| pass | 344 | Gold tool is the only sensible choice and every required argument is stated in the query |
| pass_with_note | 147 | Correct routing, with a documented quality note (contrived abstention wording, placeholder "sample value", optional argument not stated in the query, same-currency conversion, content-type mismatch, or reservation date/time disagreement) |
| questionable | 9 | Gold `end` is before `start`, or a required event `end` is not stated in the query |

## Questionable records (accepted as-is, documented)

- `test-000161` — required `end` not stated in query
- `test-000197` — gold end before start
- `test-000206` — gold end before start
- `test-000227` — gold end before start; required `end` not stated
- `test-000240` — gold end before start; placeholder attendees
- `test-000296` — gold end before start; placeholder attendees
- `test-000378` — gold end before start; placeholder attendees
- `test-000379` — gold end before start
- `test-000414` — gold end before start

Decision: keep the locked file unchanged (editing it after the final benchmark would invalidate the hash lock and reported scores). These 9 records (1.8%) are a known limitation, disclosed in the data/model cards. A future dataset version should generate coherent event start/end pairs and mention `end` whenever it is required.

## Automated checks (unchanged lock)

- Records: 500 (350 seen, 75 no-tool, 75 unseen)
- Schema-valid and mock-execution-valid: 500/500
- Exact normalized duplicate queries within test: 0
- Records sharing a 13-gram with another test record: 9
- Validation/test decontamination against train enforced at selection time
- SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`

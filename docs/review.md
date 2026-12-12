# Dataset review record

Automated review performed by the build agent on 2026-12-12. This is not a substitute for human sign-off.

## Locked test set checks (`evals/testset.v1.jsonl`)

- Records: 500 (350 seen, 75 no-tool, 75 unseen)
- Schema-valid and mock-execution-valid: 500/500
- Exactly 12 candidate tools per record: 500/500 (enforced by `EvalRecord`)
- Exact normalized duplicate queries within test: 0
- Records sharing a 13-gram with another test record: 9 (template similarity within the test split; validation/test were decontaminated against train)
- SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`

## Split checks (`scripts/validate_data.py --require-exact`)

- Train 2,000 (1,700 seen + 300 no-tool), validation 500 (400 + 100), test 500.
- Surplus candidates generated: 3,807; accepted into final quotas: 3,000; rejected during validation: 216 in the final run report (`data/processed/decontamination_report.json`).
- Validation/test 13-gram overlap against train: rejected during selection.

## Remaining human step

A human should still read all 500 test queries for semantic correctness (right tool, right arguments, true abstentions) before presenting scores as publication-grade. Automated checks cannot judge whether a templated query genuinely requires its gold tool.

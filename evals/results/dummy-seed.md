# Evaluation report

- Split: seed
- Records: 50
- Dataset SHA-256: `515f06a09bb3193467747ec4147073f6da65b82dd9aa5b7570fe5462732469ce`
- Prediction SHA-256: `933b8d4cfc25fe55e2f8ccc26d5bb984e5eccb6e58abe19a16e7d3882a4adbe3`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 1.0000 |
| Tool accuracy | 0.1600 |
| Tool accuracy 95% CI | [0.0600, 0.2800] |
| Exact call match | 0.1600 |
| Exact call 95% CI | [0.0600, 0.2800] |
| Argument micro-F1 | 0.1495 |
| Abstention recall | 1.0000 |
| False abstention rate | 1.0000 |
| Execution success | 0.1600 |
| Composite score | 0.2419 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 35 | 0.0000 | 0.0000 | 1.0000 |
| unseen | 7 | 0.0000 | 0.0000 | 1.0000 |
| no_tool | 8 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 8 | 0.0000 | 0.0000 | 1.0000 |
| domain:database | 7 | 0.0000 | 0.0000 | 1.0000 |
| domain:none | 8 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 10 | 0.0000 | 0.0000 | 1.0000 |
| domain:restaurant | 3 | 0.0000 | 0.0000 | 1.0000 |
| domain:unseen | 7 | 0.0000 | 0.0000 | 1.0000 |
| domain:weather | 7 | 0.0000 | 0.0000 | 1.0000 |

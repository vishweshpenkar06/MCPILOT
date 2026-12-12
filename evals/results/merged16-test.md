# Evaluation report

- Split: test
- Records: 500
- Dataset SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- Prediction SHA-256: `2880ebf7dadba467abd1a842cb8d5662de045a0c87c7619218e1dbe3add36773`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 1.0000 |
| Tool accuracy | 1.0000 |
| Tool accuracy 95% CI | [1.0000, 1.0000] |
| Exact call match | 0.9640 |
| Exact call 95% CI | [0.9480, 0.9800] |
| Argument micro-F1 | 0.9458 |
| Abstention recall | 1.0000 |
| False abstention rate | 0.0000 |
| Execution success | 1.0000 |
| Composite score | 0.9820 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 350 | 1.0000 | 0.9829 | 1.0000 |
| unseen | 75 | 1.0000 | 0.8400 | 1.0000 |
| no_tool | 75 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 43 | 1.0000 | 0.9070 | 1.0000 |
| domain:database | 48 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 75 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 65 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 80 | 1.0000 | 0.9750 | 1.0000 |
| domain:restaurant | 63 | 1.0000 | 1.0000 | 1.0000 |
| domain:unseen | 75 | 1.0000 | 0.8400 | 1.0000 |
| domain:weather | 51 | 1.0000 | 1.0000 | 1.0000 |

# Evaluation report

- Split: test
- Records: 500
- Dataset SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- Prediction SHA-256: `43ae6786d410295737af92b7b85f8f9ff9d0ff40a719c29f94460dc903b60b58`

| Metric | Value |
|---|---:|
| JSON valid | 0.5900 |
| Contract valid | 0.0460 |
| Tool accuracy | 0.0460 |
| Tool accuracy 95% CI | [0.0280, 0.0660] |
| Exact call match | 0.0440 |
| Exact call 95% CI | [0.0260, 0.0620] |
| Argument micro-F1 | 0.1133 |
| Abstention recall | 0.0000 |
| False abstention rate | 0.0000 |
| Execution success | 0.0440 |
| Composite score | 0.0545 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 350 | 0.0657 | 0.0629 | 0.0657 |
| unseen | 75 | 0.0000 | 0.0000 | 0.0000 |
| no_tool | 75 | 0.0000 | 0.0000 | 0.0000 |
| domain:calendar | 43 | 0.0000 | 0.0000 | 0.0000 |
| domain:database | 48 | 0.1458 | 0.1458 | 0.1458 |
| domain:none | 75 | 0.0000 | 0.0000 | 0.0000 |
| domain:payments | 65 | 0.0000 | 0.0000 | 0.0000 |
| domain:repo | 80 | 0.0750 | 0.0750 | 0.0750 |
| domain:restaurant | 63 | 0.0952 | 0.0794 | 0.0952 |
| domain:unseen | 75 | 0.0000 | 0.0000 | 0.0000 |
| domain:weather | 51 | 0.0784 | 0.0784 | 0.0784 |

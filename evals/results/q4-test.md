# Evaluation report

- Split: test
- Records: 500
- Dataset SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- Prediction SHA-256: `ff03cf4a2ac6595444c7f7a843856a73e7612138f2f6484a8c2e23b16f04ad4a`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.9980 |
| Tool accuracy | 0.9980 |
| Tool accuracy 95% CI | [0.9940, 1.0000] |
| Exact call match | 0.9500 |
| Exact call 95% CI | [0.9300, 0.9680] |
| Argument micro-F1 | 0.9328 |
| Abstention recall | 1.0000 |
| False abstention rate | 0.0000 |
| Execution success | 0.9980 |
| Composite score | 0.9756 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 350 | 0.9971 | 0.9829 | 0.9971 |
| unseen | 75 | 1.0000 | 0.7467 | 1.0000 |
| no_tool | 75 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 43 | 1.0000 | 0.9302 | 1.0000 |
| domain:database | 48 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 75 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 65 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 80 | 0.9875 | 0.9625 | 0.9875 |
| domain:restaurant | 63 | 1.0000 | 1.0000 | 1.0000 |
| domain:unseen | 75 | 1.0000 | 0.7467 | 1.0000 |
| domain:weather | 51 | 1.0000 | 1.0000 | 1.0000 |

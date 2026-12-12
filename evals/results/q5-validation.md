# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `aaba6cf68a43644f5bb64b7637e1f4b1b9986ef21cee2061d857122b443731e5`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.9980 |
| Tool accuracy | 0.9980 |
| Tool accuracy 95% CI | [0.9940, 1.0000] |
| Exact call match | 0.9880 |
| Exact call 95% CI | [0.9760, 0.9960] |
| Argument micro-F1 | 0.9515 |
| Abstention recall | 1.0000 |
| False abstention rate | 0.0000 |
| Execution success | 0.9980 |
| Composite score | 0.9869 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.9975 | 0.9850 | 0.9975 |
| no_tool | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 56 | 0.9821 | 0.9107 | 0.9821 |
| domain:database | 52 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 70 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 92 | 1.0000 | 0.9891 | 1.0000 |
| domain:restaurant | 76 | 1.0000 | 1.0000 | 1.0000 |
| domain:weather | 54 | 1.0000 | 1.0000 | 1.0000 |

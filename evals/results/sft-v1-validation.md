# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `1d31a837f06d8688ec10175af5191e04dc568e8d12b1f54321bb77bf4b0e6004`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 1.0000 |
| Tool accuracy | 1.0000 |
| Tool accuracy 95% CI | [1.0000, 1.0000] |
| Exact call match | 0.9900 |
| Exact call 95% CI | [0.9800, 0.9980] |
| Argument micro-F1 | 0.9564 |
| Abstention recall | 1.0000 |
| False abstention rate | 0.0000 |
| Execution success | 1.0000 |
| Composite score | 0.9893 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 1.0000 | 0.9875 | 1.0000 |
| no_tool | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 56 | 1.0000 | 0.9286 | 1.0000 |
| domain:database | 52 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 70 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 92 | 1.0000 | 0.9891 | 1.0000 |
| domain:restaurant | 76 | 1.0000 | 1.0000 | 1.0000 |
| domain:weather | 54 | 1.0000 | 1.0000 | 1.0000 |

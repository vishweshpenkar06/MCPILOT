# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `32d9c02ce8945e6f4ba6746e46a63821810d97e9406593e4299f717ea0a10dea`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 1.0000 |
| Tool accuracy | 0.2000 |
| Tool accuracy 95% CI | [0.1660, 0.2360] |
| Exact call match | 0.2000 |
| Exact call 95% CI | [0.1660, 0.2360] |
| Argument micro-F1 | 0.1976 |
| Abstention recall | 1.0000 |
| False abstention rate | 1.0000 |
| Execution success | 0.2000 |
| Composite score | 0.2795 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.0000 | 0.0000 | 1.0000 |
| no_tool | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 56 | 0.0000 | 0.0000 | 1.0000 |
| domain:database | 52 | 0.0000 | 0.0000 | 1.0000 |
| domain:none | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 70 | 0.0000 | 0.0000 | 1.0000 |
| domain:repo | 92 | 0.0000 | 0.0000 | 1.0000 |
| domain:restaurant | 76 | 0.0000 | 0.0000 | 1.0000 |
| domain:weather | 54 | 0.0000 | 0.0000 | 1.0000 |

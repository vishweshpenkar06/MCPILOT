# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `fe8a3270761653eab715d316144de6aa57c6db86aa29923d79765bef1b81615e`

| Metric | Value |
|---|---:|
| JSON valid | 0.5640 |
| Contract valid | 0.0500 |
| Tool accuracy | 0.0500 |
| Tool accuracy 95% CI | [0.0320, 0.0700] |
| Exact call match | 0.0480 |
| Exact call 95% CI | [0.0300, 0.0660] |
| Argument micro-F1 | 0.1360 |
| Abstention recall | 0.0000 |
| False abstention rate | 0.0000 |
| Execution success | 0.0500 |
| Composite score | 0.0618 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.0625 | 0.0600 | 0.0625 |
| no_tool | 100 | 0.0000 | 0.0000 | 0.0000 |
| domain:calendar | 56 | 0.0357 | 0.0357 | 0.0357 |
| domain:database | 52 | 0.1731 | 0.1731 | 0.1731 |
| domain:none | 100 | 0.0000 | 0.0000 | 0.0000 |
| domain:payments | 70 | 0.0000 | 0.0000 | 0.0000 |
| domain:repo | 92 | 0.0543 | 0.0543 | 0.0543 |
| domain:restaurant | 76 | 0.1053 | 0.0921 | 0.1053 |
| domain:weather | 54 | 0.0185 | 0.0185 | 0.0185 |

# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `02b3912ca1b3730cd8ecb18fabc9354f941a3ac7c937b4dfcd438a76f01a7f21`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.3200 |
| Tool accuracy | 0.2860 |
| Tool accuracy 95% CI | [0.2440, 0.3280] |
| Exact call match | 0.2680 |
| Exact call 95% CI | [0.2280, 0.3080] |
| Argument micro-F1 | 0.4053 |
| Abstention recall | 0.8400 |
| False abstention rate | 0.0350 |
| Execution success | 0.2880 |
| Composite score | 0.3617 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.1475 | 0.1250 | 0.1850 |
| no_tool | 100 | 0.8400 | 0.8400 | 0.8600 |
| domain:calendar | 56 | 0.0714 | 0.0714 | 0.0714 |
| domain:database | 52 | 0.3654 | 0.3269 | 0.3654 |
| domain:none | 100 | 0.8400 | 0.8400 | 0.8600 |
| domain:payments | 70 | 0.0000 | 0.0000 | 0.0714 |
| domain:repo | 92 | 0.0978 | 0.0870 | 0.1739 |
| domain:restaurant | 76 | 0.2895 | 0.2237 | 0.3026 |
| domain:weather | 54 | 0.0926 | 0.0741 | 0.1296 |

# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `bda4cb0fd7b72fda388b1186a747f6f6ba9e2ade7600544a7d70d7d87e63ac37`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.9940 |
| Tool accuracy | 0.9920 |
| Tool accuracy 95% CI | [0.9820, 0.9980] |
| Exact call match | 0.9780 |
| Exact call 95% CI | [0.9640, 0.9900] |
| Argument micro-F1 | 0.9468 |
| Abstention recall | 1.0000 |
| False abstention rate | 0.0000 |
| Execution success | 0.9940 |
| Composite score | 0.9810 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.9900 | 0.9725 | 0.9925 |
| no_tool | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:calendar | 56 | 0.9643 | 0.8929 | 0.9643 |
| domain:database | 52 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 100 | 1.0000 | 1.0000 | 1.0000 |
| domain:payments | 70 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 92 | 0.9891 | 0.9674 | 0.9891 |
| domain:restaurant | 76 | 0.9868 | 0.9868 | 1.0000 |
| domain:weather | 54 | 1.0000 | 0.9815 | 1.0000 |

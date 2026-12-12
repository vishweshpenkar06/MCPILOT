# Evaluation report

- Split: validation
- Records: 500
- Dataset SHA-256: `ec2fea4f7e704511f8d13196526b6d43c58af7a52b45c438d216a77b591255e1`
- Prediction SHA-256: `b4f839980c3ed01aa79a2ebdf39654bb1a2397d1b77a91efeaca81b88eb57ed3`

| Metric | Value |
|---|---:|
| JSON valid | 0.7760 |
| Contract valid | 0.7760 |
| Tool accuracy | 0.7760 |
| Tool accuracy 95% CI | [0.7360, 0.8120] |
| Exact call match | 0.7640 |
| Exact call 95% CI | [0.7260, 0.8000] |
| Argument micro-F1 | 0.8287 |
| Abstention recall | 0.6700 |
| False abstention rate | 0.0000 |
| Execution success | 0.7760 |
| Composite score | 0.7735 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 400 | 0.8025 | 0.7875 | 0.8025 |
| no_tool | 100 | 0.6700 | 0.6700 | 0.6700 |
| domain:calendar | 56 | 0.6964 | 0.6964 | 0.6964 |
| domain:database | 52 | 0.5577 | 0.5577 | 0.5577 |
| domain:none | 100 | 0.6700 | 0.6700 | 0.6700 |
| domain:payments | 70 | 0.9857 | 0.9857 | 0.9857 |
| domain:repo | 92 | 0.8587 | 0.8043 | 0.8587 |
| domain:restaurant | 76 | 0.8026 | 0.7895 | 0.8026 |
| domain:weather | 54 | 0.8148 | 0.8148 | 0.8148 |

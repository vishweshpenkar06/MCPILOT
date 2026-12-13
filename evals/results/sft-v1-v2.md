# Evaluation report

- Split: v2
- Records: 150
- Dataset SHA-256: `0d29a87573f0732a33cdd184f844b68c2d988e9f7c53f8bd48deaae8aa83c28e`
- Prediction SHA-256: `a37c30e1d3b970b570e11601ee11963b33a3ece0c8be621a6fdbe08abc9d8647`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.9400 |
| Tool accuracy | 0.8533 |
| Tool accuracy 95% CI | [0.7933, 0.9133] |
| Exact call match | 0.8000 |
| Exact call 95% CI | [0.7333, 0.8600] |
| Argument micro-F1 | 0.8276 |
| Abstention recall | 0.8333 |
| False abstention rate | 0.0303 |
| Execution success | 0.8867 |
| Composite score | 0.8355 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 35 | 0.9714 | 0.8286 | 1.0000 |
| unseen | 97 | 0.8144 | 0.7835 | 0.9175 |
| no_tool | 18 | 0.8333 | 0.8333 | 0.9444 |
| domain:calendar | 21 | 0.9524 | 0.7619 | 1.0000 |
| domain:database | 5 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 18 | 0.8333 | 0.8333 | 0.9444 |
| domain:payments | 3 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 93 | 0.8172 | 0.7849 | 0.9140 |
| domain:restaurant | 3 | 1.0000 | 1.0000 | 1.0000 |
| domain:weather | 7 | 0.8571 | 0.7143 | 1.0000 |

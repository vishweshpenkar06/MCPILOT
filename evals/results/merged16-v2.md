# Evaluation report

- Split: v2
- Records: 150
- Dataset SHA-256: `0d29a87573f0732a33cdd184f844b68c2d988e9f7c53f8bd48deaae8aa83c28e`
- Prediction SHA-256: `d0a2b81235dbcd34ab63fd1b8699eb0edc372841b5b691e32275b4fc1ef339d3`

| Metric | Value |
|---|---:|
| JSON valid | 1.0000 |
| Contract valid | 0.8933 |
| Tool accuracy | 0.7933 |
| Tool accuracy 95% CI | [0.7267, 0.8600] |
| Exact call match | 0.7467 |
| Exact call 95% CI | [0.6733, 0.8133] |
| Argument micro-F1 | 0.8100 |
| Abstention recall | 0.9444 |
| False abstention rate | 0.0758 |
| Execution success | 0.8133 |
| Composite score | 0.8024 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 35 | 0.9714 | 0.8000 | 1.0000 |
| unseen | 97 | 0.7010 | 0.6907 | 0.8351 |
| no_tool | 18 | 0.9444 | 0.9444 | 1.0000 |
| domain:calendar | 21 | 0.9524 | 0.7619 | 1.0000 |
| domain:database | 5 | 1.0000 | 1.0000 | 1.0000 |
| domain:none | 18 | 0.9444 | 0.9444 | 1.0000 |
| domain:payments | 3 | 1.0000 | 1.0000 | 1.0000 |
| domain:repo | 93 | 0.6989 | 0.6882 | 0.8280 |
| domain:restaurant | 3 | 1.0000 | 0.6667 | 1.0000 |
| domain:weather | 7 | 0.8571 | 0.7143 | 1.0000 |

# Evaluation report

- Split: test
- Records: 500
- Dataset SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- Prediction SHA-256: `756a122899768c386bd4fbc1f2dc110919b02aa6c0acfc3d49bc8dc62a2a5c3d`

| Metric | Value |
|---|---:|
| JSON valid | 0.9960 |
| Contract valid | 0.2740 |
| Tool accuracy | 0.2360 |
| Tool accuracy 95% CI | [0.2000, 0.2760] |
| Exact call match | 0.2000 |
| Exact call 95% CI | [0.1660, 0.2380] |
| Argument micro-F1 | 0.3131 |
| Abstention recall | 0.8400 |
| False abstention rate | 0.0400 |
| Execution success | 0.2320 |
| Composite score | 0.3046 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 350 | 0.1343 | 0.1057 | 0.1857 |
| unseen | 75 | 0.1067 | 0.0000 | 0.1200 |
| no_tool | 75 | 0.8400 | 0.8400 | 0.8400 |
| domain:calendar | 43 | 0.0465 | 0.0233 | 0.1163 |
| domain:database | 48 | 0.3333 | 0.3125 | 0.3333 |
| domain:none | 75 | 0.8400 | 0.8400 | 0.8400 |
| domain:payments | 65 | 0.0000 | 0.0000 | 0.0769 |
| domain:repo | 80 | 0.1000 | 0.0875 | 0.1125 |
| domain:restaurant | 63 | 0.2222 | 0.1111 | 0.2698 |
| domain:unseen | 75 | 0.1067 | 0.0000 | 0.1200 |
| domain:weather | 51 | 0.1373 | 0.1373 | 0.2549 |

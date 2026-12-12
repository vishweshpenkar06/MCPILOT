# Evaluation report

- Split: test
- Records: 500
- Dataset SHA-256: `40747aac7f3bde20e29bebdfea463e8f0a2d337e752d005c63a7e15c9286afc4`
- Prediction SHA-256: `050dcb3a71ce0acd023c1d1a5303dfbcb4d27e26fb6c492fa74ec28fe186b81a`

| Metric | Value |
|---|---:|
| JSON valid | 0.7580 |
| Contract valid | 0.7580 |
| Tool accuracy | 0.7580 |
| Tool accuracy 95% CI | [0.7180, 0.7920] |
| Exact call match | 0.7340 |
| Exact call 95% CI | [0.6940, 0.7720] |
| Argument micro-F1 | 0.8096 |
| Abstention recall | 0.5733 |
| False abstention rate | 0.0000 |
| Execution success | 0.7580 |
| Composite score | 0.7451 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 350 | 0.7943 | 0.7657 | 0.7943 |
| unseen | 75 | 0.7733 | 0.7467 | 0.7733 |
| no_tool | 75 | 0.5733 | 0.5733 | 0.5733 |
| domain:calendar | 43 | 0.6512 | 0.6279 | 0.6512 |
| domain:database | 48 | 0.6667 | 0.6667 | 0.6667 |
| domain:none | 75 | 0.5733 | 0.5733 | 0.5733 |
| domain:payments | 65 | 0.9846 | 0.9846 | 0.9846 |
| domain:repo | 80 | 0.8250 | 0.7250 | 0.8250 |
| domain:restaurant | 63 | 0.7460 | 0.7302 | 0.7460 |
| domain:unseen | 75 | 0.7733 | 0.7467 | 0.7733 |
| domain:weather | 51 | 0.8039 | 0.8039 | 0.8039 |

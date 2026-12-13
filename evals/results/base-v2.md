# Evaluation report

- Split: v2
- Records: 150
- Dataset SHA-256: `0d29a87573f0732a33cdd184f844b68c2d988e9f7c53f8bd48deaae8aa83c28e`
- Prediction SHA-256: `1b03885bedb4039d8de72afcf29f3b518033f7326c5156df3e2b214d8055ce31`

| Metric | Value |
|---|---:|
| JSON valid | 0.6000 |
| Contract valid | 0.0800 |
| Tool accuracy | 0.0667 |
| Tool accuracy 95% CI | [0.0267, 0.1133] |
| Exact call match | 0.0533 |
| Exact call 95% CI | [0.0200, 0.0933] |
| Argument micro-F1 | 0.1866 |
| Abstention recall | 0.0000 |
| False abstention rate | 0.0076 |
| Execution success | 0.0600 |
| Composite score | 0.0813 |

## Slices

| Slice | n | Tool accuracy | Exact call | Contract valid |
|---|---:|---:|---:|---:|
| seen | 35 | 0.1714 | 0.1429 | 0.1714 |
| unseen | 97 | 0.0412 | 0.0309 | 0.0619 |
| no_tool | 18 | 0.0000 | 0.0000 | 0.0000 |
| domain:calendar | 21 | 0.2381 | 0.1429 | 0.2857 |
| domain:database | 5 | 0.2000 | 0.2000 | 0.2000 |
| domain:none | 18 | 0.0000 | 0.0000 | 0.0000 |
| domain:payments | 3 | 0.0000 | 0.0000 | 0.0000 |
| domain:repo | 93 | 0.0000 | 0.0000 | 0.0108 |
| domain:restaurant | 3 | 0.6667 | 0.6667 | 0.6667 |
| domain:weather | 7 | 0.2857 | 0.2857 | 0.2857 |

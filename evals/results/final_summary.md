# Final evaluation summary

| Run | n | Tool accuracy | Exact call | Contract valid | Argument F1 | Composite |
|---|---:|---:|---:|---:|---:|---:|
| base-test | 500 | 0.0460 | 0.0440 | 0.0460 | 0.1133 | 0.0545 |
| base-validation | 500 | 0.0500 | 0.0480 | 0.0500 | 0.1360 | 0.0618 |
| constrained-test | 500 | 0.2360 | 0.2000 | 0.2740 | 0.3131 | 0.3046 |
| constrained-validation | 500 | 0.2860 | 0.2680 | 0.3200 | 0.4053 | 0.3617 |
| dummy-seed | 50 | 0.1600 | 0.1600 | 1.0000 | 0.1495 | 0.2419 |
| dummy-validation | 500 | 0.2000 | 0.2000 | 1.0000 | 0.1976 | 0.2795 |
| frontier-test | 500 | 0.7580 | 0.7340 | 0.7580 | 0.8096 | 0.7451 |
| frontier-validation | 500 | 0.7760 | 0.7640 | 0.7760 | 0.8287 | 0.7735 |
| merged16-test | 500 | 1.0000 | 0.9640 | 1.0000 | 0.9458 | 0.9820 |
| q4-test | 500 | 0.9980 | 0.9500 | 0.9980 | 0.9328 | 0.9756 |
| q4-validation | 500 | 0.9920 | 0.9780 | 0.9940 | 0.9468 | 0.9810 |
| q5-test | 500 | 1.0000 | 0.9640 | 1.0000 | 0.9411 | 0.9810 |
| q5-validation | 500 | 0.9980 | 0.9880 | 0.9980 | 0.9515 | 0.9869 |
| sft-v1-test | 500 | 1.0000 | 0.9700 | 1.0000 | 0.9512 | 0.9842 |
| sft-v1-validation | 500 | 1.0000 | 0.9900 | 1.0000 | 0.9564 | 0.9893 |

Every value is read from saved JSON reports; no metric is entered by hand.

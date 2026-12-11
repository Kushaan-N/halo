# /ckpts/repro/grpo_v11/round_00/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.973 ± 0.006 | 0.027 ± 0.006 | 1.092 ± 0.009 | 29.3 ± 0.2 | 1.000 ± 0.000 |
| medium | 500 | 0.867 ± 0.009 | 0.057 ± 0.010 | 1.073 ± 0.001 | 64.9 ± 0.9 | 0.931 ± 0.010 |
| hard | 500 | 0.403 ± 0.017 | 0.097 ± 0.005 | 1.020 ± 0.004 | 132.4 ± 4.6 | 0.530 ± 0.012 |
| heldout | 500 | 0.155 ± 0.015 | 0.105 ± 0.008 | 1.041 ± 0.004 | 161.7 ± 7.1 | 0.302 ± 0.018 |
| all | 2000 | 0.600 ± 0.004 | 0.072 ± 0.005 | 1.070 ± 0.002 | 97.1 ± 2.3 | 0.691 ± 0.006 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

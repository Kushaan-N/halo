# /ckpts/grpo_v3/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.969 ± 0.008 | 0.024 ± 0.005 | 1.112 ± 0.010 | 29.5 ± 0.2 | 0.993 ± 0.005 |
| medium | 500 | 0.907 ± 0.015 | 0.060 ± 0.003 | 1.078 ± 0.005 | 64.1 ± 0.1 | 0.984 ± 0.006 |
| hard | 500 | 0.401 ± 0.008 | 0.461 ± 0.015 | 1.019 ± 0.004 | 106.7 ± 0.0 | 0.987 ± 0.006 |
| heldout | 500 | 0.223 ± 0.001 | 0.635 ± 0.010 | 1.047 ± 0.008 | 112.8 ± 0.7 | 0.992 ± 0.006 |
| all | 2000 | 0.625 ± 0.000 | 0.295 ± 0.005 | 1.079 ± 0.002 | 78.3 ± 0.2 | 0.989 ± 0.002 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

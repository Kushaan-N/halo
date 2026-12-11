# /ckpts/repro/grpo_v7/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.984 ± 0.008 | 0.016 ± 0.008 | 1.117 ± 0.008 | 29.7 ± 0.2 | 1.000 ± 0.000 |
| medium | 500 | 0.944 ± 0.012 | 0.027 ± 0.006 | 1.086 ± 0.007 | 65.6 ± 0.3 | 0.997 ± 0.002 |
| hard | 500 | 0.779 ± 0.009 | 0.143 ± 0.014 | 1.037 ± 0.003 | 120.1 ± 1.3 | 0.989 ± 0.008 |
| heldout | 500 | 0.471 ± 0.012 | 0.297 ± 0.021 | 1.076 ± 0.004 | 140.7 ± 3.1 | 0.958 ± 0.009 |
| all | 2000 | 0.794 ± 0.004 | 0.121 ± 0.005 | 1.082 ± 0.000 | 89.0 ± 0.9 | 0.986 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

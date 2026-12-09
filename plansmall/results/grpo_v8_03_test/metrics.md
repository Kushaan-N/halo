# /ckpts/grpo_v8/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.156 ± 0.003 | 30.3 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.937 ± 0.002 | 0.057 ± 0.001 | 1.080 ± 0.002 | 64.8 ± 0.1 | 0.999 ± 0.001 |
| hard | 500 | 0.824 ± 0.020 | 0.148 ± 0.020 | 1.032 ± 0.001 | 116.9 ± 0.3 | 0.991 ± 0.001 |
| heldout | 500 | 0.545 ± 0.018 | 0.293 ± 0.016 | 1.072 ± 0.006 | 131.3 ± 0.4 | 0.967 ± 0.013 |
| all | 2000 | 0.827 ± 0.004 | 0.124 ± 0.004 | 1.090 ± 0.002 | 85.8 ± 0.2 | 0.989 ± 0.003 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

# /ckpts/grpo_v4/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.160 ± 0.000 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.973 ± 0.002 | 0.023 ± 0.003 | 1.095 ± 0.001 | 65.9 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.832 ± 0.004 | 0.147 ± 0.011 | 1.045 ± 0.001 | 120.2 ± 0.2 | 0.998 ± 0.002 |
| heldout | 500 | 0.557 ± 0.004 | 0.311 ± 0.009 | 1.093 ± 0.004 | 137.1 ± 0.8 | 1.000 ± 0.000 |
| all | 2000 | 0.841 ± 0.002 | 0.120 ± 0.004 | 1.102 ± 0.001 | 88.4 ± 0.3 | 0.999 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

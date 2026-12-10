# /ckpts/grpo_v11/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.160 ± 0.000 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.983 ± 0.004 | 0.012 ± 0.002 | 1.095 ± 0.001 | 65.8 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.882 ± 0.009 | 0.091 ± 0.008 | 1.040 ± 0.002 | 119.3 ± 0.2 | 0.999 ± 0.001 |
| heldout | 500 | 0.639 ± 0.008 | 0.231 ± 0.006 | 1.078 ± 0.007 | 134.6 ± 0.5 | 0.999 ± 0.001 |
| all | 2000 | 0.876 ± 0.002 | 0.084 ± 0.003 | 1.097 ± 0.002 | 87.5 ± 0.2 | 1.000 ± 0.000 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

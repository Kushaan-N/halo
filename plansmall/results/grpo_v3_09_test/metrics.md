# /ckpts/grpo_v3/round_09/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.961 ± 0.014 | 0.004 ± 0.003 | 1.136 ± 0.007 | 29.9 ± 0.2 | 0.965 ± 0.011 |
| medium | 500 | 0.898 ± 0.012 | 0.033 ± 0.005 | 1.089 ± 0.006 | 65.3 ± 0.2 | 0.939 ± 0.012 |
| hard | 500 | 0.806 ± 0.005 | 0.144 ± 0.006 | 1.044 ± 0.002 | 119.9 ± 0.2 | 0.973 ± 0.007 |
| heldout | 500 | 0.540 ± 0.012 | 0.290 ± 0.009 | 1.095 ± 0.006 | 136.2 ± 0.4 | 0.985 ± 0.003 |
| all | 2000 | 0.801 ± 0.002 | 0.118 ± 0.003 | 1.093 ± 0.001 | 87.8 ± 0.1 | 0.966 ± 0.002 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

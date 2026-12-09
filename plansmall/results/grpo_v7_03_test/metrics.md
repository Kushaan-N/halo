# /ckpts/grpo_v7/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.160 ± 0.000 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.965 ± 0.005 | 0.023 ± 0.002 | 1.093 ± 0.001 | 65.7 ± 0.1 | 0.999 ± 0.001 |
| hard | 500 | 0.847 ± 0.005 | 0.112 ± 0.009 | 1.041 ± 0.002 | 118.7 ± 0.2 | 0.997 ± 0.002 |
| heldout | 500 | 0.573 ± 0.011 | 0.251 ± 0.012 | 1.075 ± 0.002 | 132.8 ± 0.1 | 0.997 ± 0.003 |
| all | 2000 | 0.846 ± 0.005 | 0.097 ± 0.001 | 1.097 ± 0.000 | 86.9 ± 0.1 | 0.998 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

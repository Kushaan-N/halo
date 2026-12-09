# /ckpts/grpo_v9/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.159 ± 0.001 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.967 ± 0.005 | 0.024 ± 0.005 | 1.092 ± 0.002 | 65.6 ± 0.1 | 0.999 ± 0.001 |
| hard | 500 | 0.863 ± 0.008 | 0.093 ± 0.007 | 1.038 ± 0.002 | 119.0 ± 0.0 | 0.996 ± 0.003 |
| heldout | 500 | 0.595 ± 0.008 | 0.243 ± 0.008 | 1.074 ± 0.005 | 133.4 ± 0.5 | 0.994 ± 0.005 |
| all | 2000 | 0.857 ± 0.001 | 0.090 ± 0.001 | 1.095 ± 0.001 | 87.1 ± 0.1 | 0.997 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

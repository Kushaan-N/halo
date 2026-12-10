# /ckpts/grpo_v11/round_03/policy (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.173 ± 0.001 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.987 ± 0.004 | 0.007 ± 0.005 | 1.099 ± 0.001 | 65.6 ± 0.1 | 0.997 ± 0.002 |
| hard | 500 | 0.861 ± 0.004 | 0.111 ± 0.006 | 1.038 ± 0.002 | 119.7 ± 0.1 | 0.999 ± 0.001 |
| heldout | 500 | 0.693 ± 0.006 | 0.184 ± 0.007 | 1.090 ± 0.002 | 134.0 ± 0.7 | 0.999 ± 0.001 |
| all | 2000 | 0.885 ± 0.003 | 0.075 ± 0.003 | 1.103 ± 0.001 | 87.4 ± 0.2 | 0.999 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

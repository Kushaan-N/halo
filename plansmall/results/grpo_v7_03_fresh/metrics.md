# /ckpts/grpo_v7/round_03/policy (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.174 ± 0.000 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.981 ± 0.001 | 0.011 ± 0.001 | 1.097 ± 0.003 | 65.5 ± 0.3 | 0.999 ± 0.001 |
| hard | 500 | 0.836 ± 0.012 | 0.119 ± 0.013 | 1.037 ± 0.003 | 119.3 ± 0.3 | 0.996 ± 0.002 |
| heldout | 500 | 0.591 ± 0.010 | 0.219 ± 0.013 | 1.087 ± 0.004 | 131.8 ± 0.3 | 0.997 ± 0.001 |
| all | 2000 | 0.852 ± 0.004 | 0.087 ± 0.004 | 1.103 ± 0.001 | 86.7 ± 0.2 | 0.998 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

# /ckpts/grpo_v9/round_03/policy (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.172 ± 0.002 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.971 ± 0.003 | 0.022 ± 0.002 | 1.094 ± 0.001 | 65.3 ± 0.1 | 0.999 ± 0.001 |
| hard | 500 | 0.844 ± 0.003 | 0.116 ± 0.011 | 1.038 ± 0.002 | 119.5 ± 0.5 | 0.997 ± 0.003 |
| heldout | 500 | 0.646 ± 0.012 | 0.189 ± 0.002 | 1.088 ± 0.004 | 132.8 ± 0.5 | 0.996 ± 0.002 |
| all | 2000 | 0.865 ± 0.003 | 0.082 ± 0.002 | 1.102 ± 0.001 | 87.0 ± 0.2 | 0.998 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

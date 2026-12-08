# /ckpts/grpo_v4/round_03/policy (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.999 ± 0.001 | 0.000 ± 0.000 | 1.175 ± 0.001 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.982 ± 0.003 | 0.014 ± 0.003 | 1.101 ± 0.001 | 65.8 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.811 ± 0.009 | 0.151 ± 0.009 | 1.047 ± 0.002 | 120.5 ± 0.1 | 0.999 ± 0.001 |
| heldout | 500 | 0.594 ± 0.026 | 0.255 ± 0.023 | 1.104 ± 0.008 | 136.4 ± 0.5 | 1.000 ± 0.000 |
| all | 2000 | 0.847 ± 0.010 | 0.105 ± 0.009 | 1.111 ± 0.001 | 88.3 ± 0.1 | 1.000 ± 0.000 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

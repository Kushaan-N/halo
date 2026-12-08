# /ckpts/grpo_v1/round_05/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.997 ± 0.003 | 0.003 ± 0.003 | 1.154 ± 0.001 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.907 ± 0.008 | 0.027 ± 0.002 | 1.082 ± 0.004 | 63.6 ± 0.2 | 1.000 ± 0.000 |
| hard | 500 | 0.355 ± 0.006 | 0.511 ± 0.002 | 1.021 ± 0.001 | 104.5 ± 0.6 | 0.999 ± 0.001 |
| heldout | 500 | 0.156 ± 0.007 | 0.655 ± 0.013 | 1.047 ± 0.008 | 107.4 ± 0.9 | 0.995 ± 0.001 |
| all | 2000 | 0.604 ± 0.005 | 0.299 ± 0.003 | 1.100 ± 0.002 | 76.5 ± 0.3 | 0.999 ± 0.000 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

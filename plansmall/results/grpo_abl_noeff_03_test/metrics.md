# /ckpts/grpo_abl_noeff/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.161 ± 0.001 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.958 ± 0.005 | 0.029 ± 0.001 | 1.107 ± 0.005 | 66.6 ± 0.1 | 0.997 ± 0.001 |
| hard | 500 | 0.842 ± 0.004 | 0.132 ± 0.012 | 1.050 ± 0.002 | 121.4 ± 0.9 | 0.997 ± 0.005 |
| heldout | 500 | 0.589 ± 0.005 | 0.285 ± 0.006 | 1.124 ± 0.009 | 142.4 ± 0.9 | 0.998 ± 0.002 |
| all | 2000 | 0.847 ± 0.002 | 0.112 ± 0.004 | 1.112 ± 0.001 | 90.2 ± 0.4 | 0.998 ± 0.002 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

# /ckpts/grpo_abl_nowc/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 1.000 ± 0.000 | 0.000 ± 0.000 | 1.160 ± 0.000 | 30.4 ± 0.0 | 1.000 ± 0.000 |
| medium | 500 | 0.963 ± 0.004 | 0.029 ± 0.003 | 1.088 ± 0.002 | 65.5 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.830 ± 0.002 | 0.153 ± 0.002 | 1.041 ± 0.003 | 119.4 ± 0.1 | 0.999 ± 0.002 |
| heldout | 500 | 0.566 ± 0.016 | 0.296 ± 0.017 | 1.091 ± 0.003 | 134.9 ± 0.7 | 0.997 ± 0.003 |
| all | 2000 | 0.840 ± 0.005 | 0.119 ± 0.005 | 1.098 ± 0.001 | 87.5 ± 0.2 | 0.999 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

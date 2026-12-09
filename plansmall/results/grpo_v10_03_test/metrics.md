# /ckpts/grpo_v10/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.999 ± 0.001 | 0.001 ± 0.001 | 1.150 ± 0.005 | 30.3 ± 0.1 | 1.000 ± 0.000 |
| medium | 500 | 0.943 ± 0.005 | 0.051 ± 0.005 | 1.083 ± 0.006 | 64.9 ± 0.2 | 0.999 ± 0.001 |
| hard | 500 | 0.851 ± 0.006 | 0.123 ± 0.006 | 1.036 ± 0.000 | 118.1 ± 0.1 | 0.998 ± 0.002 |
| heldout | 500 | 0.607 ± 0.016 | 0.289 ± 0.017 | 1.064 ± 0.007 | 132.5 ± 0.5 | 0.993 ± 0.008 |
| all | 2000 | 0.850 ± 0.003 | 0.116 ± 0.004 | 1.088 ± 0.001 | 86.4 ± 0.1 | 0.998 ± 0.002 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

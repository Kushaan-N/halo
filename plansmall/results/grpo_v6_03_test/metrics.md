# /ckpts/grpo_v6/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.983 ± 0.008 | 0.017 ± 0.008 | 1.056 ± 0.008 | 29.1 ± 0.2 | 1.000 ± 0.000 |
| medium | 500 | 0.933 ± 0.011 | 0.058 ± 0.007 | 1.068 ± 0.002 | 64.3 ± 0.0 | 0.998 ± 0.002 |
| hard | 500 | 0.821 ± 0.014 | 0.150 ± 0.014 | 1.042 ± 0.004 | 120.2 ± 0.3 | 0.995 ± 0.002 |
| heldout | 500 | 0.551 ± 0.027 | 0.325 ± 0.028 | 1.102 ± 0.011 | 140.8 ± 1.3 | 0.989 ± 0.004 |
| all | 2000 | 0.822 ± 0.007 | 0.138 ± 0.003 | 1.064 ± 0.003 | 88.6 ± 0.4 | 0.995 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

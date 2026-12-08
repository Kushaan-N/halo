# /ckpts/grpo_v5/round_03/policy (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.963 ± 0.009 | 0.037 ± 0.009 | 1.043 ± 0.009 | 28.7 ± 0.1 | 1.000 ± 0.000 |
| medium | 500 | 0.935 ± 0.004 | 0.061 ± 0.004 | 1.074 ± 0.003 | 64.5 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.809 ± 0.007 | 0.166 ± 0.004 | 1.038 ± 0.002 | 118.7 ± 0.8 | 0.998 ± 0.000 |
| heldout | 500 | 0.539 ± 0.019 | 0.332 ± 0.013 | 1.081 ± 0.002 | 134.8 ± 0.6 | 0.996 ± 0.004 |
| all | 2000 | 0.812 ± 0.004 | 0.149 ± 0.003 | 1.057 ± 0.003 | 86.7 ± 0.4 | 0.999 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

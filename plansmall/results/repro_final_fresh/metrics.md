# /ckpts/repro/grpo_v11/round_00/policy (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.979 ± 0.009 | 0.021 ± 0.008 | 1.115 ± 0.005 | 29.5 ± 0.2 | 0.999 ± 0.001 |
| medium | 500 | 0.875 ± 0.010 | 0.052 ± 0.007 | 1.079 ± 0.001 | 65.2 ± 0.8 | 0.936 ± 0.007 |
| hard | 500 | 0.418 ± 0.018 | 0.083 ± 0.005 | 1.018 ± 0.002 | 137.9 ± 2.6 | 0.529 ± 0.031 |
| heldout | 500 | 0.143 ± 0.012 | 0.091 ± 0.006 | 1.049 ± 0.010 | 160.1 ± 2.0 | 0.271 ± 0.015 |
| all | 2000 | 0.604 ± 0.008 | 0.062 ± 0.005 | 1.081 ± 0.001 | 98.2 ± 0.7 | 0.684 ± 0.013 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

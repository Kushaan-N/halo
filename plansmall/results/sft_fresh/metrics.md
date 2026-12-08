# Qwen/Qwen3-4B-Instruct-2507 + /ckpts/sft/checkpoint-70 (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.909 ± 0.008 | 0.091 ± 0.008 | 1.068 ± 0.003 | 28.2 ± 0.1 | 1.000 ± 0.000 |
| medium | 500 | 0.799 ± 0.009 | 0.175 ± 0.006 | 1.068 ± 0.009 | 62.7 ± 0.2 | 1.000 ± 0.000 |
| hard | 500 | 0.312 ± 0.016 | 0.594 ± 0.011 | 1.016 ± 0.002 | 105.2 ± 0.3 | 0.996 ± 0.004 |
| heldout | 500 | 0.166 ± 0.014 | 0.716 ± 0.016 | 1.043 ± 0.004 | 109.6 ± 0.5 | 0.997 ± 0.001 |
| all | 2000 | 0.546 ± 0.007 | 0.394 ± 0.004 | 1.059 ± 0.005 | 76.5 ± 0.2 | 0.998 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

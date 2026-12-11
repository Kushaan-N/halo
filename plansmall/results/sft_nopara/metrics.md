# Qwen/Qwen3-4B-Instruct-2507 + /ckpts/sft_nopara/checkpoint-70 (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.925 ± 0.009 | 0.075 ± 0.009 | 1.079 ± 0.009 | 28.6 ± 0.1 | 1.000 ± 0.000 |
| medium | 500 | 0.803 ± 0.013 | 0.171 ± 0.015 | 1.065 ± 0.002 | 62.8 ± 0.3 | 1.000 ± 0.000 |
| hard | 500 | 0.369 ± 0.018 | 0.552 ± 0.011 | 1.019 ± 0.001 | 106.3 ± 0.2 | 0.997 ± 0.003 |
| heldout | 500 | 0.173 ± 0.004 | 0.715 ± 0.005 | 1.050 ± 0.006 | 114.8 ± 0.9 | 0.999 ± 0.002 |
| all | 2000 | 0.568 ± 0.007 | 0.378 ± 0.006 | 1.062 ± 0.003 | 78.1 ± 0.3 | 0.999 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

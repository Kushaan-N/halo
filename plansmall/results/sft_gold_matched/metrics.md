# Qwen/Qwen3-4B-Instruct-2507 + /ckpts/sft_gold_matched/checkpoint-44 (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.907 ± 0.017 | 0.093 ± 0.017 | 1.078 ± 0.004 | 28.4 ± 0.2 | 1.000 ± 0.000 |
| medium | 500 | 0.527 ± 0.003 | 0.439 ± 0.006 | 1.061 ± 0.003 | 56.0 ± 0.1 | 1.000 ± 0.000 |
| hard | 500 | 0.078 ± 0.013 | 0.882 ± 0.012 | 1.005 ± 0.002 | 91.0 ± 0.4 | 0.999 ± 0.001 |
| heldout | 500 | 0.031 ± 0.009 | 0.932 ± 0.016 | 1.026 ± 0.023 | 96.4 ± 0.5 | 1.000 ± 0.000 |
| all | 2000 | 0.386 ± 0.003 | 0.587 ± 0.005 | 1.067 ± 0.002 | 67.9 ± 0.1 | 1.000 ± 0.000 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

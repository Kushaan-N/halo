# Qwen/Qwen3-4B-Instruct-2507 + /ckpts/sft_teacher/checkpoint-46 (test)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| easy | 500 | 0.999 ± 0.001 | 0.000 ± 0.000 | 2.428 ± 0.006 | 50.4 ± 0.1 | 1.000 ± 0.000 |
| medium | 500 | 0.640 ± 0.007 | 0.350 ± 0.007 | 2.166 ± 0.004 | 97.5 ± 0.4 | 1.000 ± 0.000 |
| hard | 500 | 0.009 ± 0.006 | 0.978 ± 0.002 | 2.073 ± 0.149 | 154.6 ± 0.2 | 0.995 ± 0.002 |
| heldout | 500 | 0.035 ± 0.003 | 0.941 ± 0.006 | 1.979 ± 0.120 | 172.8 ± 1.3 | 0.998 ± 0.002 |
| all | 2000 | 0.421 ± 0.003 | 0.567 ± 0.002 | 2.317 ± 0.001 | 118.8 ± 0.4 | 0.998 ± 0.001 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

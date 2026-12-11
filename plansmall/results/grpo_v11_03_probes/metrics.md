# ohthatjeff/plansmall-qwen3-4b (fresh)

| group | n/seed | success_rate | illegal_rate | efficiency_ratio | tokens_per_plan | parse_rate |
|---|---|---|---|---|---|---|
| hard | 500 | 0.870 ± 0.011 | 0.107 ± 0.010 | 1.051 ± 0.001 | 117.5 ± 0.3 | 0.999 ± 0.001 |
| heldout | 500 | 0.711 ± 0.015 | 0.179 ± 0.018 | 1.084 ± 0.002 | 136.2 ± 0.8 | 0.999 ± 0.001 |
| all | 3000 | 0.772 ± 0.009 | 0.149 ± 0.009 | 1.056 ± 0.001 | 124.5 ± 0.0 | 0.999 ± 0.001 |
| probe_pairs | 500 | 0.849 ± 0.006 | 0.126 ± 0.012 | 1.041 ± 0.001 | 121.3 ± 0.3 | 1.000 ± 0.000 |
| probe_phrasing | 500 | 0.731 ± 0.014 | 0.123 ± 0.013 | 1.042 ± 0.004 | 119.8 ± 1.5 | 0.998 ± 0.002 |
| probe_both | 500 | 0.737 ± 0.018 | 0.116 ± 0.004 | 1.046 ± 0.002 | 120.8 ± 0.2 | 0.999 ± 0.002 |
| probe_size | 500 | 0.735 ± 0.004 | 0.242 ± 0.003 | 1.077 ± 0.006 | 131.2 ± 0.7 | 1.000 ± 0.000 |

Mean ± std over sampling seeds. efficiency_ratio = n_actions / optimal length, successful plans only.

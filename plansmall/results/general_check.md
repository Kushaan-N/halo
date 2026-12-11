# General capability check (A8)

lm-evaluation-harness 0.4.11, HF backend, bf16, `--apply_chat_template`, harness default shots and generation
settings per task, `--seed 0`, batch size 32, 1 H100, Halo eval image plus `lm_eval[ifeval]`
(`modal run modal_app/evaluate.py::general --model <model> --tag <tag>`). Same settings for every model.
The tool-use task is not included: lm-evaluation-harness has no standard tool-use task.

| task | metric | Qwen3-4B-Instruct-2507 | run 4 | run 9 | run 11 (submitted) | change, base to run 11 |
| --- | --- | --- | --- | --- | --- | --- |
| IFEval (0-shot) | prompt-level strict acc | 0.828 ± 0.016 | 0.739 ± 0.019 | 0.751 ± 0.019 | 0.745 ± 0.019 | -0.083 |
| IFEval | prompt-level loose acc | 0.861 ± 0.015 | 0.775 ± 0.018 | 0.784 ± 0.018 | 0.782 ± 0.018 | -0.079 |
| IFEval | instruction-level strict acc | 0.880 | 0.821 | 0.826 | 0.827 | -0.053 |
| IFEval | instruction-level loose acc | 0.902 | 0.844 | 0.849 | 0.853 | -0.049 |
| MMLU (0-shot, 57 subjects) | acc | 0.619 ± 0.004 | 0.694 ± 0.004 | 0.693 ± 0.004 | 0.692 ± 0.004 | +0.073 |
| GSM8K (5-shot) | exact match, strict | 0.729 ± 0.012 | 0.870 ± 0.009 | 0.865 ± 0.009 | 0.866 ± 0.009 | +0.137 |
| GSM8K | exact match, flexible | 0.793 ± 0.011 | 0.879 ± 0.009 | 0.871 ± 0.009 | 0.873 ± 0.009 | +0.080 |

± is the harness standard error (none is reported for instruction-level IFEval).

## Notes (numbers only, humans write the text)

- IFEval drops about 5 to 8 points. Only 500 of the 5,500 SFT rows were general instruction-following data, and GRPO
  trained on planning prompts only. The 12 extra GRPO rounds from run 4 to run 11 did not lower it further (run 9 and run 11 are within one standard error of run 4).
- MMLU (log-likelihood scoring) and GSM8K (generation) go up. On GSM8K the strict match gains more (+0.137) than the
  flexible one (+0.080), so part of the gain is answer format. The cause of the MMLU gain is not investigated.
- Raw harness outputs: Modal volume `plansmall-results`, `general/base`, `general/grpo_v4_03`, `general/grpo_v9_03`, `general/grpo_v11_03`.

# General capability check (A8)

lm-evaluation-harness 0.4.11, HF backend, bf16, `--apply_chat_template`, harness default shots and generation
settings per task, `--seed 0`, batch size 32, 1 H100, Halo eval image plus `lm_eval[ifeval]`
(`modal run modal_app/evaluate.py::general --model <model> --tag <tag>`). Same settings for both models.
The tool-use task is not included: lm-evaluation-harness has no standard tool-use task.

| task | metric | Qwen3-4B-Instruct-2507 | PlanSmall (run 4) | change |
| --- | --- | --- | --- | --- |
| IFEval (0-shot) | prompt-level strict acc | 0.828 ± 0.016 | 0.739 ± 0.019 | -0.089 |
| IFEval | prompt-level loose acc | 0.861 ± 0.015 | 0.775 ± 0.018 | -0.087 |
| IFEval | instruction-level strict acc | 0.880 | 0.821 | -0.059 |
| IFEval | instruction-level loose acc | 0.902 | 0.844 | -0.058 |
| MMLU (0-shot, 57 subjects) | acc | 0.619 ± 0.004 | 0.694 ± 0.004 | +0.075 |
| GSM8K (5-shot) | exact match, strict | 0.729 ± 0.012 | 0.870 ± 0.009 | +0.141 |
| GSM8K | exact match, flexible | 0.793 ± 0.011 | 0.879 ± 0.009 | +0.086 |

± is the harness standard error (none is reported for instruction-level IFEval).

## Notes (numbers only, humans write the text)

- IFEval drops about 6 to 9 points. Only 500 of the 5,500 SFT rows were general instruction-following data, and GRPO
  trained on planning prompts only.
- MMLU (log-likelihood scoring) and GSM8K (generation) go up. On GSM8K the strict match gains more (+0.141) than the
  flexible one (+0.086), so part of the gain is answer format. The cause of the MMLU gain is not investigated.
- Raw harness outputs: Modal volume `plansmall-results`, `general/base` and `general/grpo_v4_03`.

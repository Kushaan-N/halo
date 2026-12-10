# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: ft-hf
- Model: Qwen/Qwen3-4B-Instruct-2507
- Category (optimization tracks): <!-- data-processing | tokenization | sft-step-time | async-rl | weight-sync | other -->
- Reference row (optimization tracks): <!-- the row ID, the same value as extra.reference_row in submission.yaml -->
- Best-use tracks: modal, openrouter, white-circle
- Team lead: @Kushaan-N
- Branch of the public fork that holds the final code: work

## What changed and why

<!-- Three to six sentences: what you changed, where in Halo, and why it is better. -->

## Result

<!-- The headline number without and with your change, the unit, and the conditions that fix it: GPU type and
count, model, sequence length, batch size, seed, repeats. Then one line per measured point, slowdowns included. -->

Task success on the 2,000-scene fixed test set (500 each easy, medium, hard, heldout), checked by the symbolic
simulator: 0.241 for Qwen/Qwen3-4B-Instruct-2507, 0.857 for ohthatjeff/plansmall-qwen3-4b (fraction of scenes).
3 repeats (sampling seeds 0 1 2), seed 0, 1 H100, temperature 0.7, top_p 0.95, max_new_tokens 512, vLLM, one sample
per scene per seed, same settings for both models.

- test easy success: 0.687 to 1.000
- test medium success: 0.263 to 0.967
- test hard success: 0.006 to 0.863
- test heldout success: 0.008 to 0.595
- test illegal-action rate (lower is better): 0.650 to 0.090
- test actions per successful plan / optimal (lower is better): 2.006 to 1.095
- test output tokens per plan (lower is better): 135.9 to 87.1
- test parse rate: 0.991 to 0.997
- fresh 2,000 scenes (seeds from 2,000,000) success: 0.233 to 0.865
- fresh heldout success: 0.009 to 0.646

## How to reproduce

```bash
bash -c 'cd plansmall && python3 -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out /tmp/plansmall-rerun'
```

Retraining: `cd plansmall && bash training/reproduce_final.sh` (recipe `plansmall/training/configs/grpo_v9.yaml`).

<!-- GPUs it needs, the GPU type you measured on, and how many minutes it takes. -->

1 GPU, measured on H100, about 4 minutes (198 s from a clean checkout, including the model download).

## What it builds on

<!-- Anyone else's published work you reused, with links, or "nothing". The same entries as builds_on. -->

- https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507 (base model)
- https://huggingface.co/datasets/allenai/tulu-3-sft-personas-instruction-following (500 general SFT rows)

## Limits

<!-- Where it does not help, what it costs, what you did not test. -->

Only the symbolic tabletop domain (4 regions, cubes, cylinders, bowls, drawers, six primitives); not tested on real robots or other planning domains. Plans are about 10% longer than optimal on solved scenes and longer than the SFT model's on the 3,212 (sampling seed, scene) pairs both solve (1.118 vs 1.048 x optimal), with about 14% more tokens than SFT (87.1 vs 76.6); the model often uses grasp and place where one push would do. Heldout success is 0.595. IFEval prompt-level strict accuracy drops from 0.828 (base) to 0.751; MMLU and GSM8K go up (results/general_check.md). The 22 GRPO rounds of the final recipe took about 2.4 H100 hours (rollouts, training and merges).

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @Kushaan-N, 2026-12-08
- Rules read and accepted by: @payu-witta, 2026-12-09

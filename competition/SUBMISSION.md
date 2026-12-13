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

PlanSmall post-trains Qwen3-4B-Instruct-2507 with Halo into a tabletop robot task planner: it reads a text scene and an instruction and writes a JSON plan of six primitives (move_to, open, close, grasp, place, push).
Everything is under plansmall/; Halo itself is unchanged.
A pure-Python symbolic simulator (plansmall/tabletop_sim) executes each plan, checks the goal and, with an A* planner, gives the optimal plan length, so it serves as data generator, reward and eval.
Training is Halo SFT (LoRA) on 5,000 generated scenes with optimal plans plus 500 general rows, then 26 rounds of iterated offline GRPO (halo launch grpo/offline, merge after each round; plansmall/training/grpo_loop.py) with the simulator reward and a White Circle format-policy penalty, on a medium to hard curriculum.
Success on the fixed 2,000-scene test set goes from 0.241 to 0.876 and on 2,000 fresh scenes from 0.233 to 0.885, with fewer illegal actions, shorter plans and fewer output tokens than the base model.

## Result

<!-- The headline number without and with your change, the unit, and the conditions that fix it: GPU type and
count, model, sequence length, batch size, seed, repeats. Then one line per measured point, slowdowns included. -->

Task success on the 2,000-scene fixed test set (500 each easy, medium, hard, heldout), checked by the symbolic
simulator: 0.241 for Qwen/Qwen3-4B-Instruct-2507, 0.876 for ohthatjeff/plansmall-qwen3-4b (fraction of scenes).
3 repeats (sampling seeds 0 1 2), seed 0, 1 H100, temperature 0.7, top_p 0.95, max_new_tokens 512, vLLM, one sample
per scene per seed, same settings for both models.

- test easy success: 0.687 to 1.000
- test medium success: 0.263 to 0.983
- test hard success: 0.006 to 0.882
- test heldout success: 0.008 to 0.639
- test illegal-action rate (lower is better): 0.650 to 0.084
- test actions per successful plan / optimal (lower is better): 2.006 to 1.097
- test output tokens per plan (lower is better): 135.9 to 87.5
- test parse rate: 0.991 to 1.000
- fresh 2,000 scenes (seeds from 2,000,000) success: 0.233 to 0.885
- fresh heldout success: 0.009 to 0.693

## How to reproduce

```bash
bash -c 'cd plansmall && python3 -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out /tmp/plansmall-rerun'
```

Retraining: `cd plansmall && bash training/reproduce_final.sh` (recipe `plansmall/training/configs/grpo_v11.yaml`).

<!-- GPUs it needs, the GPU type you measured on, and how many minutes it takes. -->

1 GPU, measured on H100, about 4 minutes from a clean checkout, including the model download.

## What it builds on

<!-- Anyone else's published work you reused, with links, or "nothing". The same entries as builds_on. -->

- https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507 (base model)
- https://huggingface.co/datasets/allenai/tulu-3-sft-personas-instruction-following (500 general SFT rows)

## Limits

<!-- Where it does not help, what it costs, what you did not test. -->

Only the symbolic tabletop domain (4 regions, cubes, cylinders, bowls, drawers, six primitives); not tested on real robots or other planning domains. Plans are about 10% longer than optimal on solved scenes and longer than the SFT model's on the 3,234 (sampling seed, scene) pairs both solve (1.120 vs 1.048 x optimal), with about 14% more tokens than SFT (87.5 vs 76.6); the model often uses grasp and place where one push would do. Heldout success is 0.639. IFEval prompt-level strict accuracy drops from 0.828 (base) to 0.745; MMLU and GSM8K go up (results/general_check.md). The 26 GRPO rounds of the final recipe took about 2.8 H100 hours (rollouts, training and merges). Retraining is not stable: one run of training/reproduce_final.sh with the same configs, seeds and data drifted from the original, hit the valid-JSON guard in runs 9 and 11 and ended after 18 of the 26 rounds with a model at 0.600 test success (parse rate 0.691, hard 0.403, heldout 0.155; fresh 0.604); its run 7 checkpoint scored 0.794 against 0.846 for the original (results/retrain.md).

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @Kushaan-N, 2026-12-08
- Rules read and accepted by: @payu-witta, 2026-12-09

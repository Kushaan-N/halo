---
license: apache-2.0
base_model: Qwen/Qwen3-4B-Instruct-2507
library_name: transformers
pipeline_tag: text-generation
tags:
- robotics
- task-planning
- grpo
- halo
---

# PlanSmall (Qwen3-4B-Instruct-2507, SFT + GRPO)

A 4B tabletop robot task planner. Given a text description of a tabletop scene and a natural-language instruction,
it outputs a JSON plan of robot primitives (`move_to`, `open`, `close`, `grasp`, `place`, `push`). A symbolic
simulator checks each plan.

Trained with Halo (https://github.com/whitecircle/halo). Draft card: the authors will finalize it.

## Use

The prompt is `Scene.to_prompt()` from the `tabletop_sim` package in the project repository, sent as a single user
message with the model's chat template. The model answers with one JSON object:

```json
{"plan": [{"op": "open", "obj": "drawer_1"}, {"op": "grasp", "obj": "red_cube"}, {"op": "place", "obj": "red_cube", "target": "drawer_1"}]}
```

```bash
python -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out results/plansmall
```

This is a full merged checkpoint (bf16), not an adapter.

## Training

1. SFT: LoRA (r 64) on 5,000 scenes with optimal plans from the simulator's A* planner (2,000 easy, 3,000 medium;
   1,684 of them with instructions paraphrased by meta-llama/llama-3.3-70b-instruct and kept only when
   qwen/qwen-2.5-72b-instruct recovered the same goal) plus 500 general instruction-following rows from
   allenai/tulu-3-sft-personas-instruction-following. 2 epochs, seed 0.
2. GRPO: iterated offline GRPO with Halo `grpo/offline`. Each round samples 8 plans for each of 256 new training
   scenes, scores them with the simulator, trains a fresh LoRA with KL to that round's policy, and merges it.
   26 rounds in total over an easy, medium and hard curriculum, the last 12 mostly on hard scenes.
   Reward: `success - 0.15 * extra_actions - 0.5 * illegal - 1.0 * unparseable - 0.25 * (1 - White Circle policy score)`;
   the last 4 rounds use 0.3 instead of 0.15 for extra actions.

Recipe: `training/reproduce_final.sh`, configs in `training/configs/` (`sft.yaml`, `grpo_v3.yaml`, `grpo_v4.yaml`, `grpo_v7.yaml`, `grpo_v9.yaml`, `grpo_v11.yaml`).

## Results

Fixed test set: 2,000 procedurally generated scenes (500 each easy, medium, hard, heldout), 3 sampling seeds,
temperature 0.7, top_p 0.95. Heldout uses object color-kind pairs and instruction templates never seen in training.

| model | success | hard | heldout | illegal rate | actions / optimal | tokens per plan | parse rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B-Instruct-2507 | 0.241 | 0.006 | 0.008 | 0.650 | 2.006 | 135.9 | 0.991 |
| SFT only | 0.546 | 0.341 | 0.161 | 0.398 | 1.047 | 76.6 | 0.998 |
| PlanSmall (this model) | 0.876 | 0.882 | 0.639 | 0.084 | 1.097 | 87.5 | 1.000 |

On 2,000 fresh scenes (seeds from 2,000,000): base 0.233, SFT 0.546, PlanSmall 0.885 success (heldout 0.693).

## Limitations

- Only the symbolic tabletop domain of `tabletop_sim`: 4 regions, cubes, cylinders, bowls and drawers, six primitives.
  It is not tested on real robots or other planning domains.
- Plans are about 10% longer than optimal on solved scenes, and longer than the SFT model's plans on scenes both
  solve. The model often uses grasp and place where a single push would do.
- Heldout success is 0.639: scenes with unseen object pairs and instruction phrasings remain hard.
- Instruction following outside planning drops: IFEval prompt-level strict accuracy 0.828 for the base model, 0.745
  for this model. MMLU (0.619 to 0.692) and GSM8K (0.729 to 0.866, strict) go up (`results/general_check.md`).

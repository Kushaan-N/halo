---
license: odc-by
task_categories:
- text-generation
tags:
- robotics
- task-planning
- grpo
size_categories:
- 10K<n<100K
---

# PlanSmall training data

Made for the White Circle Halo Competition (post-training track `ft-hf`). Team lead: Kushaan Naskar (@Kushaan-N),
with @payu-witta. Code: https://github.com/Kushaan-N/halo/tree/work/plansmall. Writeup: https://huggingface.co/spaces/ohthatjeff/plansmall.

Training data for [ohthatjeff/plansmall-qwen3-4b](https://huggingface.co/ohthatjeff/plansmall-qwen3-4b), a 4B
tabletop robot task planner. Scenes come from the procedural generator in `tabletop_sim` (training seeds 0 to
999,999; the eval set uses seeds 1,000,000 to 1,001,999 and fresh items 2,000,000 and up).

## SFT split (`sft/train.jsonl`, 5,500 rows)

Columns: `messages` (the user and assistant turns Halo trains on), `prompt` (the user turn in the model's chat
template), `completion`, `seed`, `difficulty`, `source`, `teacher_model`, `judge_model`, `paraphrase_log` (the
teacher and judge exchange as JSON text), `scene_json` (the full scene, `Scene.to_dict()`).

| source | rows | how it was made |
| --- | --- | --- |
| bfs | 3,316 | prompt = `Scene.to_prompt()`, completion = the A* optimal plan as compact JSON |
| paraphrase | 1,684 | same, with the instruction rewritten by meta-llama/llama-3.3-70b-instruct (OpenRouter); kept only when qwen/qwen-2.5-72b-instruct, given the scene and the rewrite, returned the same goal (84.2% accepted) |
| general | 500 | instruction-following rows from allenai/tulu-3-sft-personas-instruction-following (ODC-BY) |

Simulator rows: 2,000 easy and 3,000 medium scenes. Code: `training/data_gen/make_sft.py`, `paraphrase.py`.
Contamination check against the 2,000 eval scenes: 0 exact and 0 near-duplicate matches (`results/contamination.md`);
against the 2,000 fresh scenes, and for the GRPO scenes against both sets, also 0 and 0
(`results/contamination_grpo_fresh.md`).

Known quirk: for an `in` goal the simulator also counts an object stacked on a block inside the container as inside
it, and the A* planner reaches 702 of the 1,742 `in` goals in the SFT rows that way (the same plan length as placing
the object directly). The SFT model copies this (525 of 1,720 `in` placements on the test set); after GRPO it is
110 of 3,811.

## GRPO split (`grpo/<run>/round_NN/rollouts.jsonl`)

One row per training scene: `prompt` (messages), `completions` (sampled plans from that round's policy), `rewards`
(simulator reward minus the White Circle policy penalty). 256 new scenes per round, 8 samples each. The 26 rounds of
the final model, 6,656 scenes and 53,248 sampled plans:

| run | rounds | curriculum | scene seeds from |
| --- | --- | --- | --- |
| 3 | 10 | medium x4, hard x6 | 300,000 |
| 4 | 4 | easy, medium, hard, medium | 400,000 |
| 7 | 4 | hard x4 | 700,000 |
| 9 | 4 | hard x3, medium | 720,000 |
| 11 | 4 | medium x2, hard x2 | 760,000 |

Code: `training/grpo_rollouts.py`, `training/whitecircle_score.py`, `training/grpo_loop.py`. Flags per run:
`training/reproduce_final.sh` and `results/grpo_v*/run_config.json`.

Reward: `success - c * extra_actions - 0.5 * illegal - 1.0 * unparseable - 0.25 * (1 - White Circle score)`, with
c = 0.15 in runs 3 to 9 and 0.3 in run 11.

## License

ODC-BY, following the general rows from allenai/tulu-3-sft-personas-instruction-following. Paraphrases were generated
with Llama 3.3 70B Instruct (Llama 3.3 Community License) and filtered with Qwen2.5 72B Instruct.

# Writeup skeleton (facts only, humans write the text)

Copy to `space/WRITEUP.md` and replace every TODO with prose. The Space renders `space/WRITEUP.md`. Required by the
competition: what and why, method, results before and after, how to reproduce, third-party materials with versions,
the line `Team lead: @Kushaan-N`, and a "Platforms used" section. Judges mark filler down.

## What we did and why

TODO(2 to 4 sentences: a 4B model that plans tabletop robot tasks locally, checked by a simulator)

Facts:
- Model: Qwen/Qwen3-4B-Instruct-2507, track `ft-hf`, released as `ohthatjeff/plansmall-qwen3-4b` (merged bf16).
- Input: a text scene (objects, regions, stacks, drawers, bowls) and an instruction. Output: a JSON plan of
  `move_to`, `open`, `close`, `grasp`, `place`, `push`.
- `tabletop_sim` executes the plan with strict preconditions and checks the goal. Its A* planner gives the optimal length.
- Anyone can draw fresh scenes from the generator, so the eval cannot be memorized.

## Method

TODO(prose)

Facts:
- SFT: LoRA r 64, 2 epochs, seed 0, 70 steps on 5,500 rows: 5,000 simulator scenes (2,000 easy, 3,000 medium) with
  optimal plans, 1,684 of them with LLM-paraphrased instructions (84.2% of rewrites kept by a judge), plus 500 Tulu
  instruction-following rows.
- GRPO: iterated offline GRPO with Halo `grpo/offline`, 26 rounds in 5 runs (3, 4, 7, 9, 11). Each round: 256 new
  scenes x 8 sampled plans, simulator reward, a fresh LoRA trained with KL to that round's policy, then merged.
- Reward: `success - c * extra_actions - 0.5 * illegal - 1.0 * unparseable - 0.25 * (1 - White Circle score)`,
  c = 0.15 (runs 3 to 9), 0.3 (run 11).
- Departures from the proposal: offline iterated GRPO instead of online (online needs a separate rollout server),
  KL to each round's policy instead of the SFT model, c = 0.15 instead of 0.05, a merged model instead of an adapter.
- Contamination: 0 exact and 0 near duplicates between SFT data and the 2,000 eval scenes (`results/contamination.md`).
  GRPO scenes come from training seeds 300,000 and up (all below 1,000,000), the eval from 1,000,000 up.

## Results before and after

TODO(one paragraph on the headline)

Fixed test set, 2,000 scenes, 3 sampling seeds, temperature 0.7 (`results/*/metrics.json`):

| | base | SFT | PlanSmall (run 11) |
| --- | --- | --- | --- |
| success, all | 0.241 | 0.546 | 0.876 |
| easy | 0.687 | 0.895 | 1.000 |
| medium | 0.263 | 0.787 | 0.983 |
| hard | 0.006 | 0.341 | 0.882 |
| heldout | 0.008 | 0.161 | 0.639 |
| illegal-action rate | 0.650 | 0.398 | 0.084 |
| actions / optimal (solved plans) | 2.006 | 1.047 | 1.097 |
| tokens per plan | 135.9 | 76.6 | 87.5 |
| parse rate | 0.991 | 0.998 | 1.000 |

- Fresh 2,000 scenes (seeds from 2,000,000): base 0.233, SFT 0.546, PlanSmall 0.885 (heldout 0.693).
- General check (`results/general_check.md`): IFEval prompt strict 0.828 to 0.745, MMLU 0.619 to 0.692,
  GSM8K strict 0.729 to 0.866.
- Ablations against run 4 (`results/ablations.md`): no efficiency term 0.847 vs 0.841, no White Circle 0.840 vs 0.841.

## What the data shows

TODO(prose, the judges score "data drives the result")

Facts (`results/analysis.md`):
- Heldout breakdown on 500 fresh scenes per level: unseen color-kind pairs about -0.02, unseen instruction templates
  about -0.14 (misread goals, one template at 0.41), 11 to 12 objects about -0.14 (illegal actions).
- SFT without the LLM paraphrases: 0.568 vs 0.546 (one run each).
- Optimal vs teacher plans (Qwen3-30B-A3B, zero-shot, simulator-filtered) on the same 3,109 scenes: 0.386 vs
  0.421 overall, but teacher-trained plans are 2.3 x optimal (48% of teacher steps are no-op `move_to`) and hard
  success is 0.078 vs 0.009. All 5,000 scenes with optimal plans: 0.568.
- Success by optimal plan length, SFT to run 11: 8 to 9 steps 0.340 to 0.840, 10 to 11 steps 0.126 to 0.703.
- Failures of run 11: grasping an object with something on it (322 of 502 illegal first errors).
- Sample 3 and run the first legal plan: 0.877 to 0.900 (heldout 0.634 to 0.696).
- The fresh set orders runs 4, 7, 9, 11 the same way as the test set (0.847, 0.852, 0.865, 0.885).
- GRPO stops using push: plans with a push, out of 6,000: SFT 865, run 9 115, run 11 30.

## How to reproduce

```bash
bash -c 'cd plansmall && python3 -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out /tmp/plansmall-rerun'
```

- About 4 minutes on one H100 from a clean checkout, including the model download (238 s measured 2026-12-11).
- Retraining: `cd plansmall && bash training/reproduce_final.sh`. Needs the SFT data from TODO(dataset repo URL),
  a `WHITECIRCLE_API_KEY` and a White Circle environment with `training/configs/whitecircle_policies.json`.
- Fresh scenes: add `--fresh --n 2000 --seed-offset <any seed above 2,000,000>`.

## Third-party materials

| item | version |
| --- | --- |
| Qwen/Qwen3-4B-Instruct-2507 | base model, Hub main at training time |
| allenai/tulu-3-sft-personas-instruction-following | 500 rows, ODC-BY |
| meta-llama/llama-3.3-70b-instruct (OpenRouter) | paraphrase teacher |
| qwen/qwen-2.5-72b-instruct (OpenRouter) | paraphrase judge |
| Halo | 1.3.0 (`base_commit` d18283633f), images `halo:hopper-1.3.0`, `halo:vllm-0.32.0-1.3.0` |
| vLLM | 0.32.0 (in the Halo eval image) |
| lm-evaluation-harness | 0.4.11 |
| Gradio | 6.33.0 (Space) |
| Qwen/Qwen3-30B-A3B-Instruct-2507 | teacher in the gold vs teacher ablation only (not in the submitted model) |

## Platforms used

- Modal: all training and evaluation on 1 x H100. The 26 GRPO rounds took about 2.8 H100 hours. TODO(total H100
  hours and dollars from both Modal workspaces)
- OpenRouter: 2,000 instruction rewrites by Llama 3.3 70B, each checked by Qwen2.5 72B, 1,684 kept. TODO(cost)
- White Circle: scored 52,856 sampled plans in GRPO (16,055 unique plans sent) against format policies, flag rate
  0 to 1.5% per round, penalty weight 0.25. TODO(say plainly that its ablation shows no measurable effect)

## Limitations

TODO(prose) Facts: symbolic domain only, no real robot. Plans 1.120 x optimal vs SFT 1.048 on the 3,234 (seed, scene) pairs both solve.
IFEval drops 0.083. Heldout 0.639.

Team lead: @Kushaan-N

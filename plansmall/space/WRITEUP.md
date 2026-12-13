# PlanSmall: a 4B tabletop task planner trained against a simulator

Team lead: @Kushaan-N, with @payu-witta. White Circle Halo Competition, post-training track `ft-hf`.

- Model: https://huggingface.co/ohthatjeff/plansmall-qwen3-4b
- Training data: https://huggingface.co/datasets/ohthatjeff/plansmall-data
- Code: https://github.com/Kushaan-N/halo/tree/work/plansmall

## What we did and why

A robot arm on a tabletop needs a planner that turns "put the red cube in the drawer and the blue cylinder on the
shelf" into a short sequence of legal moves. Large models can do this, but a robot wants the planner on board:
small, fast and cheap in tokens. We post-trained Qwen/Qwen3-4B-Instruct-2507 with Halo to do it. The model reads a
text description of a scene (objects, regions, stacks, bowls, drawers) and an instruction, and writes a JSON plan
made of six primitives: `move_to`, `open`, `close`, `grasp`, `place`, `push`.

The whole project rests on one small piece of code, `tabletop_sim`. It generates scenes from a seed, executes a plan
with strict preconditions (you cannot grasp an object that has something on it, or place into a closed drawer),
checks the goal, and finds the shortest legal plan with A*. That one simulator is the data generator, the reward and
the eval. Because scenes are generated, anyone can draw fresh ones, so the eval cannot be memorized.

On the fixed 2,000-scene test set, success goes from 0.241 for the base model to 0.876. On 2,000 fresh scenes it
goes from 0.233 to 0.885.

## Method

**Supervised warm start.** One Halo SFT run (LoRA rank 64, 2 epochs, 70 steps, seed 0) on 5,500 rows: 5,000
generated scenes (2,000 easy, 3,000 medium) with the simulator's optimal plan as the answer, and 500 general
instruction-following rows from Tulu 3 so the model does not forget how to do anything else. For 1,684 of the
scenes an LLM rewrote the template instruction in looser language; a second LLM acted as judge and had to recover
the same goal from the rewrite, which kept 84.2% of rewrites.

**Reinforcement learning against the simulator.** SFT only sees easy and medium scenes. The rest is 26 rounds of
iterated offline GRPO with Halo's `grpo/offline`. Each round draws 256 new scenes, samples 8 plans per scene from
the current model at the eval temperature, scores every plan in the simulator, trains a fresh LoRA on those scored
groups with a KL term to the current model, and merges it. The curriculum moves from medium to hard scenes over
five runs (3, 4, 7, 9, 11). The reward is

`success - c * extra_actions - 0.5 * illegal - 1.0 * unparseable - 0.25 * (1 - White Circle score)`

with c = 0.15 in runs 3 to 9 and 0.3 in run 11. Extra actions are counted against the optimal plan. The White
Circle term scores each output against format policies.

**What changed from our proposal.** Offline iterated GRPO instead of online GRPO (online needs a separate rollout
server), KL to each round's model instead of to the SFT model, a larger efficiency coefficient (0.15 instead of
0.05), and a merged model instead of an adapter, because every round merges.

**Two things that went wrong on the way.** In an early run the output format drifted over rounds until only 60% of
plans were valid JSON. Sampling rollouts at the eval temperature, a probability-weighted loss, a KL weight of 0.1 and
dropping unparseable samples from training fixed that run. And the efficiency penalty taught the model something we
did not intend: `push` moves an object in one step but is illegal more often, so the model stopped using it and
does grasp and place instead. Plans with a push, out of 6,000 test samples: SFT 865, run 9 115, run 11 30.

## Results before and after

Fixed test set, 2,000 scenes (500 per level), 3 sampling seeds, temperature 0.7, same settings for every model:

| | base | SFT | PlanSmall |
| --- | --- | --- | --- |
| success, all | 0.241 | 0.546 | 0.876 |
| easy | 0.687 | 0.895 | 1.000 |
| medium | 0.263 | 0.787 | 0.983 |
| hard | 0.006 | 0.341 | 0.882 |
| heldout | 0.008 | 0.161 | 0.639 |
| illegal-action rate | 0.650 | 0.398 | 0.084 |
| actions / optimal (solved plans) | 2.006 | 1.047 | 1.097 |
| tokens per plan | 135.9 | 76.6 | 87.5 |
| valid JSON | 0.991 | 0.998 | 1.000 |

The base model can already write the JSON; it fails because it does not track the world. Two thirds of its plans
break a precondition, and its solved plans are twice as long as they need to be. SFT on optimal plans fixes length
and most easy and medium scenes. GRPO is what solves hard scenes (0.341 to 0.882) and the heldout level, which has
more objects, color and kind pairs never seen in training, and instruction templates never seen in training.

- Fresh 2,000 scenes (seeds from 2,000,000): base 0.233, SFT 0.546, PlanSmall 0.885 (heldout 0.693).
- General check with lm-evaluation-harness: IFEval prompt-level strict 0.828 to 0.745, MMLU 0.619 to 0.692, GSM8K
  strict 0.729 to 0.866. Instruction following pays a price; knowledge and arithmetic do not.
- Ablations on the run 4 stage: without the efficiency term 0.847 vs 0.841 success with slightly longer plans;
  without the White Circle term 0.840 vs 0.841, no measurable change.

The replays at the bottom of this page are actual model outputs behind these numbers, step by step in the simulator.

## What the data shows

**Why heldout is hard.** We built probe levels that switch on one heldout factor at a time (500 fresh scenes each).
Unseen color and kind pairs cost about 0.02, which is noise. Unseen instruction templates cost about 0.14, almost
all as legal plans for a misread goal, and one numbered-list template alone sits at 0.41. More objects (11 to 12)
cost about 0.14, almost all as illegal actions: the model loses track of what is stacked on what.

**Longer plans are where GRPO helps most.** Success by optimal plan length, SFT to PlanSmall: 8 to 9 steps 0.340 to
0.840, 10 to 11 steps 0.126 to 0.703, 12 to 13 steps 0.020 to 0.567.

**What still fails.** Of 6,000 test samples, 502 are illegal, 241 miss the goal and 2 do not parse. The most common
error is grasping an object with something on it (322).

**Optimal plans beat teacher plans as SFT data.** A 30B teacher model solving the same scenes zero-shot writes plans
2.3 times the optimal length, with 48% of its steps a no-op `move_to`, and a student trained on them copies that
(118.8 tokens per plan against 67.9). The bigger cost is coverage: the teacher only solves the easier scenes, and
training on just those drops SFT success from 0.568 to 0.386 even with optimal plans.

**The paraphrases did not help success.** SFT without them scores 0.568 against 0.546 (one run each). They slightly
reduce misread goals on unseen templates, but at that stage most failures are illegal actions.

**A cheap deployment trick.** A robot can check legality before it moves. Sampling 3 plans and running the first
legal one lifts test success from 0.877 to 0.900 and heldout from 0.634 to 0.696.

**Run selection did not overfit the test set.** We picked among runs on the test set; the fresh set, which played
no part, orders runs 4, 7, 9 and 11 the same way (0.847, 0.852, 0.865, 0.885).

## How to reproduce

```bash
bash -c 'cd plansmall && python3 -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out /tmp/plansmall-rerun'
```

About 4 minutes on one H100 from a clean checkout in the Halo vLLM image, including the model download. For fresh
scenes add `--fresh --n 2000 --seed-offset <any seed from 2,000,000>`. Swap `--model` for
`Qwen/Qwen3-4B-Instruct-2507` to get the base numbers.

Retraining: `cd plansmall && bash training/reproduce_final.sh` in the Halo hopper image, with the SFT data from the
dataset repo, a `WHITECIRCLE_API_KEY` and a White Circle environment holding
`training/configs/whitecircle_policies.json`.

**Retraining is not stable, and we want to say so plainly.** We ran the retrain script once ourselves with the same
configs, seeds and data. GPU training is not bit-exact; the retrain drifted a few points below the original from
run 4 on, and in runs 9 and 11 the output format started to break (plans that drop JSON keys). The valid-JSON guard
stopped both runs early, so the retrain ended after 18 of the 26 rounds, with a model at 0.600 test success (valid
JSON 0.691, hard 0.403, heldout 0.155). Its run 7 checkpoint scored 0.794 against 0.846 for the original. Two
weaknesses let this through: the guard only looks at the difficulty being trained that round, and unparseable
samples are dropped from training instead of penalized, so nothing pushes back against format drift. Details are in
`results/retrain.md`. We found this too late to fix and verify, so the released checkpoint is the original run.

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
| Gradio | 6.33.0 (interactive replay app in the repo, `space/app.py`) |
| Qwen/Qwen3-30B-A3B-Instruct-2507 | teacher in the optimal vs teacher ablation only, not in the submitted model |

Coding agent: Claude Code (claude-opus-5-5, claude-fable-5-2). Session logs are in `trajectories.tar.gz`.

## Platforms used

- **Modal:** all training, evaluation, data generation and clean-checkout dry runs, each job on 1 x H100 inside the
  public Halo images. The 26 GRPO rounds of the final model took about 2.8 H100 hours; the ablations, earlier runs
  and the retrain check ran the same way. Modal is only the launcher: every step is a plain CLI that runs without it.
- **OpenRouter:** 2,000 instruction rewrites for the SFT data by Llama 3.3 70B, each checked by Qwen 2.5 72B as
  judge, 1,684 kept.
- **White Circle:** format policies scored 52,856 sampled plans during GRPO (16,055 unique plans sent) as a reward
  penalty with weight 0.25. It flagged 0 to 1.5% of plans per round. Our ablation shows no measurable effect on
  success (0.840 without, 0.841 with), so we do not claim it improved the model.

## Limitations

- A symbolic domain only: four regions, cubes, cylinders, bowls, drawers, six primitives. Not tested on a real
  robot or on other planning domains.
- Plans are longer than the SFT model's on the 3,234 (seed, scene) pairs both solve (1.120 vs 1.048 times optimal)
  and use about 14% more tokens (87.5 vs 76.6), mostly from avoiding `push`.
- Heldout success is 0.639; unseen phrasings and larger scenes each cost about 0.14.
- IFEval drops by 0.083.
- The recipe did not reproduce in our one retrain (see above).

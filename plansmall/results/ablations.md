# Ablations (A8)

Fixed test set: 2,000 scenes (500 per difficulty), sampling seeds 0 1 2, temperature 0.7, top_p 0.95, mean ± std over
seeds. Each row is `python -m plansmall.eval.run --split test --seeds 0 1 2`; the source folder is in the last column.

The ablations are measured against run 4. The submitted model is run 11 (run 4 plus 12 more GRPO rounds, mostly hard;
test success 0.876, `results/grpo_v11_03_test`).

## Setup

| row | what it is | results |
| --- | --- | --- |
| base | Qwen/Qwen3-4B-Instruct-2507 | `results/base` |
| SFT only | LoRA SFT on optimal plans, `training/configs/sft.yaml` | `results/sft` |
| SFT + GRPO (run 4) | SFT, GRPO run 3 (10 rounds), GRPO run 4 (4 rounds), White Circle penalty and efficiency term on | `results/grpo_v4_03_test` |
| final stage, no efficiency term | run 4's 4 rounds with `extra_action_coef 0` (`training/configs/reward_noeff.yaml`) | `results/grpo_abl_noeff_03_test` |
| final stage, no White Circle | run 4's 4 rounds without `--whitecircle-config` | `results/grpo_abl_nowc_03_test` |

- Both ablations start from the same policy as run 4 (run 3 round 9) with run 4's flags, scene seeds (seed base 400000), curriculum and config; only the named term changes (`results/grpo_abl_*/run_config.json`).
- Scope: they ablate the final 4 rounds only. Run 3, which all three share, was trained with both terms on.
- A second copy of the no-White-Circle job ran its round 3 again on the same saved rollouts (same config and seed) and wrote the same policy directory; the eval loaded it normally.

## Success rate

| row | easy | medium | hard | heldout | all |
| --- | --- | --- | --- | --- | --- |
| base | 0.687 | 0.263 | 0.006 | 0.008 | 0.241 ± 0.004 |
| SFT only | 0.895 | 0.787 | 0.341 | 0.161 | 0.546 ± 0.008 |
| SFT + GRPO (run 4) | 1.000 | 0.973 | 0.832 | 0.557 | 0.841 ± 0.002 |
| final stage, no efficiency term | 1.000 | 0.958 | 0.842 | 0.589 | 0.847 ± 0.002 |
| final stage, no White Circle | 1.000 | 0.963 | 0.830 | 0.566 | 0.840 ± 0.005 |

## Other metrics (all difficulties)

| row | illegal rate | efficiency ratio | tokens per plan | parse rate |
| --- | --- | --- | --- | --- |
| base | 0.650 | 2.006 | 135.9 | 0.991 |
| SFT only | 0.398 | 1.047 | 76.6 | 0.998 |
| SFT + GRPO (run 4) | 0.120 | 1.102 | 88.4 | 0.999 |
| final stage, no efficiency term | 0.112 | 1.112 | 90.2 | 0.998 |
| final stage, no White Circle | 0.119 | 1.098 | 87.5 | 0.999 |

efficiency ratio = n_actions / optimal plan length, mean over successful plans.

## Efficiency on scenes both models solved

Pairs (sampling seed, scene) that run 4 and the other row both solved; mean n_actions / optimal length.

| comparison | pairs | run 4 | other | heldout: run 4 / other |
| --- | --- | --- | --- | --- |
| vs SFT only | 3,215 | 1.121 | 1.047 | 1.085 / 1.043 |
| vs no efficiency term | 4,926 | 1.101 | 1.111 | 1.091 / 1.118 |
| vs no White Circle | 4,960 | 1.101 | 1.097 | 1.092 / 1.084 |

Run 9 vs SFT only, same definition, from the committed `results/grpo_v9_03_test/samples.jsonl.gz` and `results/sft/samples.jsonl.gz`: 3,212 pairs, run 9 1.118, SFT 1.048 (heldout 1.074 / 1.043).
Run 11 (submitted) vs SFT only, same definition (`results/grpo_v11_03_test/samples.jsonl.gz`): 3,234 pairs, run 11 1.120, SFT 1.048 (heldout 1.074 / 1.042).

## Notes for the writeup (numbers only, humans write the text)

- GRPO over SFT: +0.295 success overall, +0.491 hard, +0.396 heldout; illegal rate 0.398 to 0.120.
- Dropping the efficiency term in the final stage: success 0.841 to 0.847 (+0.006), plans on shared scenes 1.101 to 1.111 (heldout 1.091 to 1.118), tokens 88.4 to 90.2.
- Dropping White Circle in the final stage: success 0.841 to 0.840, efficiency 1.102 to 1.098, tokens 88.4 to 87.5; differences within about one std of the seed spread.
- SFT plans are shorter than GRPO plans on shared scenes (1.047 vs 1.121); GRPO adds 0.3 success, mostly hard and heldout.
- Push usage on the test set (outputs containing a `push` step, out of 6,000): SFT 865, run 9 115, run 11 30
  (`results/sft/samples.jsonl.gz`, `results/grpo_v9_03_test/samples.jsonl.gz`, `results/grpo_v11_03_test/samples.jsonl.gz`).
- Run 11 (run 9 plus 4 rounds with extra_action_coef 0.3 instead of 0.15): test success 0.857 to 0.876, heldout 0.595 to
  0.639, fresh 0.865 to 0.885; efficiency ratio 1.095 to 1.097, so the larger coefficient did not shorten plans.
- `in` goals reached by stacking on an object inside the container instead of placing into it (legal, same length):
  SFT data 702 of 1,742; SFT model 525 of 1,720 placements on the test set; run 11 110 of 3,811.

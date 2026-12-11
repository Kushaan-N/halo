# Retrain check (training/reproduce_final.sh, 2026-12-11)

`modal run --detach modal_app/train.py::reproduce` ran `training/reproduce_final.sh` unchanged on one H100 into
`/ckpts/repro`, with the same configs, seeds and data as the submitted model. Evals use the standard command
(test set, seeds 0 1 2; fresh: `--fresh --n 2000 --seed-offset 2000000`).

## Where the retrain stopped

| stage | original | retrain |
|---|---|---|
| SFT, run 3 (10 rounds), run 4 (4), run 7 (4) | all rounds | all rounds |
| run 9 (4 rounds) | all rounds | round 0 only: round 1 rollouts parse 0.893 < 0.9 guard |
| run 11 (4 rounds) | all rounds | round 0 only: round 1 rollouts parse 0.829 < 0.9 guard |
| final policy | grpo_v11/round_03 (26 rounds) | grpo_v11/round_00 (18 rounds) |

Rollout success per round (sampled at temperature 0.7 on that round's training scenes):

| round | original | retrain |
|---|---|---|
| run 4 r0 (easy) | 0.955 | 0.984 |
| run 4 r2 (hard) | 0.785 | 0.732 |
| run 7 r0 (hard) | 0.803 | 0.755 |
| run 9 r0 (hard) | 0.843 | 0.730 |
| run 9 r1 (hard) | 0.812 | 0.615 (parse 0.893) |
| run 11 r0 (medium) | 0.972 | 0.905 |
| run 11 r1 (medium) | 0.951 | 0.744 (parse 0.829) |

## Eval

| model | test success | hard | heldout | parse | fresh success |
|---|---|---|---|---|---|
| submitted (grpo_v11 r3) | 0.876 | 0.882 | 0.639 | 1.000 | 0.885 |
| original grpo_v7 r3 | 0.846 | 0.847 | 0.573 | 0.998 | |
| retrain grpo_v7 r3 | 0.794 | 0.779 | 0.471 | 0.986 | |
| retrain final (grpo_v11 r0) | 0.600 | 0.403 | 0.155 | 0.691 | 0.604 |

Full tables: `results/repro_final_test/`, `results/repro_final_fresh/`, `results/repro_v7_test/`.

## Notes

- GPU sampling and training are not bit-exact, so the retrain drifts from the original; here it drifted down from
  run 4 on.
- The retrained final model's failures are format collapse on hard and heldout (parse 0.530 and 0.302): plans keep
  the `{"plan": [...]}` shape but drop keys, e.g. `{"op":"place","orange_cylinder_2","left"}`. All 1,856
  unparseable test outputs start with `{"plan":[{"op":`.
- The parse guard checks only the current round's difficulty, so run 11 round 0 (medium, parse 0.985) passed while
  hard-scene parsing had already degraded.
- With `--drop-unparseable`, malformed samples are removed from training rather than penalised, so nothing in the
  GRPO loss pushes back against this drift.

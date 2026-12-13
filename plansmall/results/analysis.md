# Analysis of the submitted model (run 11)

Numbers for the writeup. Humans write the text. Every table is computed from committed files under `results/`.

## 1. What makes heldout hard

Heldout scenes differ from hard scenes in three ways at once: unseen color-kind pairs, the 6 unseen instruction
templates, and more objects (11 to 12 instead of 8 to 10). Four probe levels in `tabletop_sim/generator.py` (`PROBES`)
switch on one factor at a time. Run 11 on 500 fresh scenes per level, 3 sampling seeds, seeds from 3,000,000:

```bash
python -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --fresh --n 3000 --seed-offset 3000000 \
    --levels hard probe_pairs probe_phrasing probe_both probe_size heldout --seeds 0 1 2 --out results/grpo_v11_03_probes
```

| level | objects | unseen pairs | unseen templates | success | illegal | goal not met |
| --- | --- | --- | --- | --- | --- | --- |
| hard | 8 to 10 | no | no | 0.870 +/- 0.011 | 0.107 | 0.022 |
| probe_pairs | 8 to 10 | yes | no | 0.849 +/- 0.006 | 0.126 | 0.025 |
| probe_phrasing | 8 to 10 | no | yes | 0.731 +/- 0.014 | 0.123 | 0.144 |
| probe_both | 8 to 10 | yes | yes | 0.737 +/- 0.018 | 0.116 | 0.146 |
| probe_size | 11 to 12 | no | no | 0.735 +/- 0.004 | 0.242 | 0.023 |
| heldout | 11 to 12 | yes | yes | 0.711 +/- 0.015 | 0.179 | 0.109 |

Illegal and goal not met are shares of all samples (a failed plan is one or the other, parse failures are under 0.2%).
The std is over sampling seeds only. Different draws of 500 scenes move success by a few points (heldout: 0.639 on
the test set, 0.693 on the fresh set, 0.711 here), so compare rows within this table.

Success by heldout template (probe_phrasing, probe_both and heldout rows pooled):

| template | success | samples |
| --- | --- | --- |
| E, numbered | 0.414 | 765 |
| E, goal_state | 0.749 | 732 |
| E, when_done | 0.763 | 696 |
| F, before_stop | 0.786 | 732 |
| F, numbered | 0.808 | 825 |
| F, kindly | 0.840 | 750 |

Notes:
- Unseen color-kind pairs cost about 0.02, within the scene-sampling noise.
- Unseen templates cost about 0.14, almost all as goal not met (0.022 to 0.144): legal plans for a misread goal.
- One template ("Steps: (1) the blue cylinder rests on the red cylinder. (2) ...") accounts for most of it.
- More objects cost about 0.14, almost all as illegal actions (0.107 to 0.242): the stack and gripper state is lost.
- The two effects overlap: heldout (both) is 0.711, not 0.870 - 0.14 - 0.14.

## 2. SFT data ablation: LLM paraphrases

`training/configs/sft_nopara.yaml` is `sft.yaml` on the same 5,000 simulator rows and 500 general rows, with the
1,684 paraphrased instructions left as template text (`make_sft --no-paraphrase`). Same seed, steps (70) and settings.
Test set, 3 sampling seeds:

| difficulty | SFT (with paraphrases) | SFT, no paraphrases |
| --- | --- | --- |
| easy | 0.895 +/- 0.010 | 0.925 +/- 0.009 |
| medium | 0.787 +/- 0.013 | 0.803 +/- 0.013 |
| hard | 0.341 +/- 0.017 | 0.369 +/- 0.018 |
| heldout | 0.161 +/- 0.014 | 0.173 +/- 0.004 |
| all | 0.546 +/- 0.008 | 0.568 +/- 0.007 |

| heldout failure share | SFT (with paraphrases) | SFT, no paraphrases |
| --- | --- | --- |
| goal not met, all heldout | 0.099 | 0.110 |
| goal not met, template E numbered | 0.183 | 0.233 |
| illegal, all heldout | 0.737 | 0.715 |

Notes:
- The paraphrases did not raise SFT success. The run without them is 0.022 higher overall.
- They slightly reduce misread goals on unseen templates (0.110 to 0.099 on heldout, 0.233 to 0.183 on the worst
  template), but at the SFT stage most failures are illegal actions, which the paraphrases do not help.
- One training run per arm (seed 0), so differences of about 0.02 may be within training noise.
- The GRPO stages train on generator templates only, so run 11 saw no paraphrases after SFT.

## 2b. SFT data ablation: optimal plans vs a teacher model's plans

Qwen/Qwen3-30B-A3B-Instruct-2507 planned the 5,000 SFT scenes zero-shot with the same prompt and sampling as the eval
(`results/teacher_easy`, `results/teacher_medium`): success 0.863 on easy and 0.461 on medium, plans 2.47 and 2.18 x
optimal, 48% of its steps `move_to` (legal, changes nothing). Both arms below train on the 3,109 scenes it solved plus
the 500 general rows, no paraphrases (`make_sft --no-paraphrase --plans-from ...`, `--gold-on-plan-scenes` for gold).
Same settings as `sft_nopara.yaml`. Test set, 3 sampling seeds:

| | gold plans, all 5,000 scenes | gold plans, 3,109 scenes | teacher plans, same 3,109 scenes |
| --- | --- | --- | --- |
| config | `sft_nopara.yaml` | `sft_gold_matched.yaml` | `sft_teacher.yaml` |
| easy | 0.925 | 0.907 | 0.999 |
| medium | 0.803 | 0.527 | 0.640 |
| hard | 0.369 | 0.078 | 0.009 |
| heldout | 0.173 | 0.031 | 0.035 |
| all | 0.568 +/- 0.007 | 0.386 +/- 0.003 | 0.421 +/- 0.003 |
| actions / optimal (solved) | 1.062 | 1.067 | 2.317 |
| tokens per plan | 78.1 | 67.9 | 118.8 |
| move_to steps per plan | 0.0 | 0.0 | 5.1 |

Notes:
- Keeping only the scenes the teacher could solve costs the most: 0.568 to 0.386 with the same optimal plans. Those
  are the easier scenes, and hard success falls from 0.369 to 0.078.
- On the same scenes, teacher plans give more easy and medium success than optimal plans (0.999 vs 0.907, 0.640 vs
  0.527) but plans 2.3 x optimal with 75% more tokens, and hard success near zero (0.009 vs 0.078).
- One training run per arm (seed 0).

## 3. Sample three, run the first legal plan

A robot can check a plan's legality against the scene before moving, but not whether it meets the goal. Policy:
take the 3 sampling seeds in order and run the first plan that parses and has no illegal action, else the first.
Per scene, from the committed samples:

| set | difficulty | one sample (seed 0) | first legal of 3 | any of 3 succeeds |
| --- | --- | --- | --- | --- |
| test | hard | 0.890 | 0.916 | 0.932 |
| test | heldout | 0.634 | 0.696 | 0.752 |
| test | all | 0.877 | 0.900 | 0.919 |
| fresh | heldout | 0.688 | 0.756 | 0.810 |
| fresh | all | 0.883 | 0.908 | 0.927 |
| test, SFT | all | 0.537 | 0.632 | 0.649 |

"Any of 3" needs the goal check, so it is an upper bound, not a deployable number.

## 4. Success by plan length

Test set, all difficulties, bucketed by the optimal plan length:

| optimal length | samples | SFT | run 11 |
| --- | --- | --- | --- |
| 2 to 3 | 1,497 | 0.867 | 1.000 |
| 4 to 5 | 996 | 0.802 | 0.979 |
| 6 to 7 | 546 | 0.636 | 0.941 |
| 8 to 9 | 1,347 | 0.340 | 0.840 |
| 10 to 11 | 1,011 | 0.126 | 0.703 |
| 12 to 13 | 300 | 0.020 | 0.567 |
| 14 and up | 63 | 0.000 | 0.270 |

Run 11 test failures by kind: 502 illegal, 241 goal not met, 2 unparseable (of 6,000). The most common first errors:
grasping an object with something on it (322) and placing an object where it already is (143).

## 5. Run selection

Runs 7 to 11 were compared on the test set. The fresh set (2,000 scenes, seeds from 2,000,000) played no part in that
choice and orders them the same way:

| run | fresh success | fresh heldout |
| --- | --- | --- |
| 4 | 0.847 | 0.594 |
| 7 | 0.852 | 0.591 |
| 9 | 0.865 | 0.646 |
| 11 | 0.885 | 0.693 |

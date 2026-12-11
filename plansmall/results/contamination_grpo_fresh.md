# Contamination check: GRPO training scenes, and the fresh eval scenes

Extends `results/contamination.md` (SFT rows vs the fixed test set) to the 6,656 GRPO training scenes of the final
recipe (runs 3, 4, 7, 9 and 11; 26 rounds of 256 scenes) and to the 2,000 fresh eval scenes (seeds from 2,000,000).
Same checker and definitions (`plansmall/eval/contamination.py`).

```bash
python -m training.grpo_scenes --runs grpo_v3 grpo_v4 grpo_v7 grpo_v9 grpo_v11 --out /tmp/grpo_scenes.jsonl
python -c "import json; from plansmall.eval.run import fresh_scenes; f=open('/tmp/fresh_2000.jsonl','w'); [f.write(json.dumps(s.to_dict())+'\n') for s in fresh_scenes(2000, 2000000)]"
python -m plansmall.eval.contamination --train /tmp/grpo_scenes.jsonl --eval data/eval/test.jsonl --out /tmp/c1.md
python -m plansmall.eval.contamination --train /tmp/grpo_scenes.jsonl --eval /tmp/fresh_2000.jsonl --out /tmp/c2.md
python -m plansmall.eval.contamination --train data/sft/train.jsonl --eval /tmp/fresh_2000.jsonl --out /tmp/c3.md
```

`training.grpo_scenes` rebuilds each round's scenes from `results/<run>/grpo_log.jsonl` and checks the logged seeds
against the seed formula of `training/grpo_rollouts.py`.

## GRPO scenes (6,656) vs fixed test set (2,000)

| check | matches |
|---|---|
| exact (objects + goal + normalized instruction) | 0 |
| near-duplicate (same object layout + shared instruction 13-gram; general rows: any 13-gram) | 0 |
| same object layout only (different goal or wording; informational) | 1 |
| shared instruction 13-gram only (different scene; template overlap, informational) | 729 |


## GRPO scenes (6,656) vs fresh scenes (2,000)

| check | matches |
|---|---|
| exact (objects + goal + normalized instruction) | 0 |
| near-duplicate (same object layout + shared instruction 13-gram; general rows: any 13-gram) | 0 |
| same object layout only (different goal or wording; informational) | 3 |
| shared instruction 13-gram only (different scene; template overlap, informational) | 679 |


## SFT rows (5,500: 5,000 scene rows, 500 general rows) vs fresh scenes (2,000)

| check | matches |
|---|---|
| exact (objects + goal + normalized instruction) | 0 |
| near-duplicate (same object layout + shared instruction 13-gram; general rows: any 13-gram) | 0 |
| same object layout only (different goal or wording; informational) | 12 |
| shared instruction 13-gram only (different scene; template overlap, informational) | 156 |


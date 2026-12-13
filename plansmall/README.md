# PlanSmall

A small LoRA-tuned model that plans tabletop robot tasks as JSON primitives, verified by a pure-Python
symbolic simulator (`tabletop_sim`). Entry for the White Circle Halo post-training competition.

## Install and test (any machine, no GPU)

```bash
pip install -e ".[dev]"
pytest -q
```

## Simulator API

```python
from tabletop_sim import generate, execute, optimal_plan
scene = generate(seed=0, difficulty="hard")      # easy | medium | hard | heldout
print(scene.to_prompt())                          # the only prompt format
result = execute(scene, model_output_text)        # Result(success, n_actions, n_illegal, parsed, first_error)
```

## Eval

Plain command (judges' path, inside the Halo eval image `public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0`
or any environment with `vllm` or `transformers`):

```bash
python -m plansmall.eval.run --model Qwen/Qwen3-4B-Instruct-2507 --split test --seeds 0 1 2 --out results/base
python -m plansmall.eval.run --model Qwen/Qwen3-4B-Instruct-2507 --fresh --n 2000 --seed-offset 2000000 --out results/base_fresh
python -m plansmall.eval.run --model <base> --adapter <adapter_dir> --split test --seeds 0 1 2 --out results/<tag>
```

Options: `--difficulties medium --n-per-difficulty 200` (subset), `--backend vllm|hf|oracle`
(`oracle` emits optimal plans; a CPU-only pipeline check), `--fresh --levels hard probe_phrasing ...` (fresh scenes
of chosen levels, including the probe levels in `results/analysis.md`). Outputs: `metrics.json`, `metrics.md`,
`samples.jsonl` in the `--out` directory. The fixed test set is `data/eval/test.jsonl` (seeds 1,000,000 to
1,001,999, 500 per difficulty); regenerate it with `python -m plansmall.eval.run --write-test-set`.

Model outputs behind the reported numbers (every prompt, raw output, simulator result and sampling seed;
6,000 rows each) are committed gzipped as `samples.jsonl.gz` in `results/base`, `results/sft` and
`results/grpo_v9_03_test` and `results/grpo_v11_03_test` (fixed test set) and in `results/base_fresh`,
`results/sft_fresh`, `results/grpo_v9_03_fresh` and `results/grpo_v11_03_fresh` (fresh scenes). Run 11 is the submitted model. Read them with `zcat results/<tag>/samples.jsonl.gz | head`.

Same command through Modal (H100, Halo eval image):

```bash
modal run modal_app/evaluate.py --model Qwen/Qwen3-4B-Instruct-2507 --tag base
modal volume get plansmall-results base/ ./results/base/
```

## Judges' path dry run (B7)

`modal_app/dryrun.py` runs the tests and `run.command` from `competition/submission.yaml` on a `git archive` export
inside the raw Halo eval image: no `pip install`, no project image layers, no model cache.

```bash
git -C .. archive HEAD | tar -x -C /tmp/clean
CLEAN_DIR=/tmp/clean modal run modal_app/dryrun.py
```

Without Modal, the same steps inside `public.ecr.aws/whitecircle/halo:vllm-0.32.0-1.3.0` on one H100:

```bash
cd plansmall && python -m pytest -q
python3 -m plansmall.eval.run --model ohthatjeff/plansmall-qwen3-4b --split test --seeds 0 1 2 --out /tmp/plansmall-rerun
```

Measured on H100 from a clean export (`git archive`) in the raw image, model downloaded from the Hub:
- 2026-12-11, final model (run 11): 174 tests passed, 1 skipped; the eval took 238 s and
  gave success 0.876 (`results/grpo_v11_03_test`: 0.876; hard, heldout, illegal rate and efficiency match).
- Earlier, with run 9: 171 s (2026-12-09) and 223 s (2026-12-10, after the switch to `python3` and `/tmp` output), success
  0.856 both times.

Generation itself is about 8 s per sampling seed; the rest is model download and vLLM startup, which varies between runs.

## Modal setup check

```bash
modal run modal_app/common.py::hello        # training image: GPU, driver, torch, halo CLI, volumes
modal run modal_app/common.py::hello_eval   # eval image: torch, vllm, project import
```

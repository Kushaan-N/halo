# 2026-12-10: heldout probes and SFT paraphrase ablation (owner B, run on payu-witta's Modal)

Agent: Claude Code (claude-opus-5-5), working with payu-witta.

## Goal

Two cheap experiments for the writeup, on payu-witta's own Modal workspace ($30 cap), without changing the submitted
model (run 11):
1. Find out why heldout success (0.639) trails hard (0.882).
2. Measure what the LLM paraphrases in the SFT data contribute (a no-API substitute for the gold vs teacher ablation).

## Setup

- Modal workspace `payu-witta`: the human created the `huggingface` secret in the dashboard. The agent created `llm-apis`,
  `nebius` and `whitecircle` with placeholder values (the code requires them by name, these jobs use no API).
- Uploaded `data/eval/test.jsonl` to `plansmall-data:/eval/test.jsonl` so the contamination check runs.
- Git Bash rewrites `/data/...` arguments into Windows paths. Every `modal run` with a remote path needs `MSYS_NO_PATHCONV=1`.

## Code changes

- `tabletop_sim/generator.py`: `PROBES`, four levels that switch one heldout factor at a time on top of a size level.
  Standard levels are unchanged: a SHA-256 over 14,400 scenes (4 difficulties x 6 seed ranges x 600) matched before and after.
- `plansmall/eval/run.py`: `--levels` (with `--fresh`) picks the levels fresh scenes cycle through. Default unchanged.
- `tests/test_generator.py`: probe levels have the right size, pairs and templates, are not already solved, and are solvable.
- `training/configs/sft_nopara.yaml`: `sft.yaml` with the data path and output dir changed.

## Jobs (all 1 x H100 unless noted)

| job | command | time |
| --- | --- | --- |
| smoke | `modal run modal_app/evaluate.py::main --model ohthatjeff/plansmall-qwen3-4b --tag smoke_r11 --seeds 0 --extra "--difficulties easy --n-per-difficulty 20"` | 158 s, 20/20 |
| data (CPU) | `modal run modal_app/datagen.py::make_sft --out /data/sft_nopara/train.jsonl --extra "--no-paraphrase"` | 5,500 rows, contamination 0 exact, 0 near |
| SFT | `modal run --detach modal_app/train.py::sft --config training/configs/sft_nopara.yaml` | 70 steps, 319 s |
| eval | `modal run modal_app/evaluate.py::main --model Qwen/Qwen3-4B-Instruct-2507 --adapter sft_nopara/checkpoint-70 --tag sft_nopara` | 291 s |
| probes | `modal run modal_app/evaluate.py::main --model ohthatjeff/plansmall-qwen3-4b --tag grpo_v11_03_probes --extra "--fresh --levels hard probe_pairs probe_phrasing probe_both probe_size heldout --n 3000 --seed-offset 3000000"` | 266 s |

The first `modal run` without `::main` failed (several entrypoints). The first data build wrote to a mangled path
(see Setup) and was rerun.

## Results

All in `results/analysis.md`, with outputs in `results/grpo_v11_03_probes/` and `results/sft_nopara/`. A re-score of
every 7th probe output with the simulator gave 0 disagreements.

- Unseen color-kind pairs: about -0.02 (noise). Unseen templates: about -0.14, as misread goals. 11 to 12 objects:
  about -0.14, as illegal actions.
- SFT without paraphrases: 0.568 vs 0.546 overall. Paraphrases slightly reduce misread goals on unseen templates.

## Tests

`pytest -q`: see the report at the end of the session.

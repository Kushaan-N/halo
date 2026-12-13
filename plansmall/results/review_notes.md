# Review of the 100-row training sample

Read on 2026-12-13 by the coding agent (Claude Code) at the team lead's request; sample: `results/review_sample.md`
(seed 0, 60 bfs, 32 paraphrase, 8 general rows).

- All 92 scene rows: the completion succeeds in the simulator and has the optimal length.
- bfs rows (60): the template instruction states the goal tuples exactly.
- paraphrase rows (32): 30 read as clean rewrites that state the same goal. 2 are garbled teacher output that the
  judge let through (rows 1066 and 3645): the instruction contains the teacher's own commentary ("... is not
  required as the original instruction does not ask for it, so: ..."). The goal can still be read from both and the
  plan is correct for it.
- A text heuristic for the same defect (instruction over 220 characters, or containing "rephras", "original
  instruction", "as needed", "not required" or "so:") matches 35 of the 1,684 paraphrase rows in
  `data/sft/train.jsonl` (2.1%).
- general rows (8): Tulu persona instruction-following prompts with on-topic completions; nothing harmful or
  personal noticed.
- Some `in` goals are reached by stacking on an object already in the container (see the note at the top of the
  sample); the simulator counts this as inside.

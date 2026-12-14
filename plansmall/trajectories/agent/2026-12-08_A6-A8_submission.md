# Session log: Halo setup, GRPO (A6, A7), ablations and general check (A8), submission (2026-12-08)

Agent: Claude Code (claude-opus-5-5). Continues 2026-12-08_A3-A5_A1_A4.md. The raw transcript, with the user's email
redacted, is in `trajectories.tar.gz` at the repo root (`agent/raw/`).

## Steps
1. Halo submission setup: private repo with the project under `plansmall/`, branch `work`, track ft-hf,
   `competition/submission.yaml` and `SUBMISSION.md`.
2. GRPO design: Halo has no online GRPO recipe for a custom simulator on Modal, so iterated offline GRPO: per round,
   sample 8 plans for each of 256 new training scenes (`training/grpo_rollouts.py`), score with the simulator reward
   (`training/reward.py`) and the White Circle policy penalty (`training/whitecircle_score.py`), train a fresh LoRA
   with `halo launch grpo/offline` (KL to the round's policy), merge (`training/grpo_loop.py`).
3. Simulator bug found in run 1: a plan whose `op` is a list crashed `extract_plan` (unhashable list). Fixed to
   return unparseable, with a test. Later fuzzing with 730 malformed plans found no other crash.
4. Runs (full test eval, success): run 1 0.604 (format drift with reinforce); run 3 0.801 (prob_weighted, kl 0.1,
   rollouts at temperature 0.7, unparseable samples dropped; push with a "target" key persisted); run 4 0.841
   (keeps well-formed plans with step schema errors in training, 4 rounds from run 3 round 9); run 5 0.812 and
   run 6 0.822 (optimal plan added to groups with no optimal sample; best efficiency, lower success).
5. Human chose the model with the best results: run 4. Fresh 2,000 scenes: base 0.233, SFT 0.546, run 4 0.847.
6. A8 ablations (`results/ablations.md`): final stage without the efficiency term 0.847 success, plans 1.111 vs
   1.101 x optimal on shared scenes; final stage without White Circle 0.840, no measurable change.
   Added `--reward-config` to the loop (PLANSMALL_REWARD_YAML).
7. General check: lm-eval 0.4.11 IFEval, MMLU, GSM8K, HF backend (its vLLM backend does not import with vLLM 0.32).
8. Hub: human asked for a public checkpoint; uploaded `ohthatjeff/plansmall-qwen3-4b` with `cards/model_card.md`.
9. Manifest and SUBMISSION.md filled from measured numbers; `training/reproduce_final.sh` retrains the model.
10. B7: `modal_app/dryrun.py` runs tests and `run.command` from a `git archive` export inside the raw Halo vLLM
    image, without installs or a model cache.
11. Improvements after the human asked for more: failures on hard and heldout were mostly stack tracking (grasp an
    object with something on it, place on an occupied object). Hard-focused continuation from run 4: run 7 (4 hard
    rounds) 0.846, run 8 (512 scenes per round) 0.827, run 9 (from run 7, hard x3 then medium) 0.857, run 10 (from
    run 9) 0.850. Run 9 is the submission: fresh 0.865, heldout fresh 0.646; general check IFEval 0.751 (base 0.828),
    MMLU 0.693, GSM8K 0.865. Public checkpoint replaced with run 9; the dry run from the Hub gave 0.856.

## Problems and fixes
- Halo offline GRPO with KL only to the previous round drifted the output format over rounds (parse 0.999 to 0.60
  in run 2); fixed by prob_weighted loss, kl 0.1, eval temperature for rollouts and dropping unparseable samples.
- White Circle API: 401 until the key was re-created; rate limits fixed with max_concurrency 1, max_retries 10.
- A duplicate launch of the no-White-Circle ablation re-ran its round 3 on the same rollouts into the same
  directory; the policy loaded and evaluated normally.

## Later steps (2026-12-10 to 12-11)
12. Model outputs (`samples.jsonl.gz`) for base, SFT and run 9 committed under `results/`. From here on the agent pushes
    to a separate branch (`claude/dryrun-sync`), not `work`, at the human's request.
13. The partner fixed the eval commands (`python3`, output to `/tmp`); SUBMISSION.md still had the 198 s run 4 timing.
    Synced it to the manifest's 4 minutes and re-ran the dry run (run 9: 223 s, 0.856).
14. Run 11 (from run 9, medium x2 then hard x2, extra_action_coef 0.3): test 0.876, heldout 0.639, fresh 0.885, fresh
    heldout 0.693; efficiency 1.097 (no shorter plans; push use fell from 115 to 30 of 6,000). General check IFEval
    0.745, MMLU 0.692, GSM8K 0.866. The human approved switching: public checkpoint replaced with run 11, manifest,
    card and retrain script updated; the dry run from the Hub gave 0.876 in 238 s.
15. Retrain check (2026-12-11): `modal_app/train.py::reproduce` ran `training/reproduce_final.sh` on one H100.
    Bugs found and fixed on the way: a relative `--init-policy` was read by Halo as a Hub repo id; a rerun failed on
    the existing SFT output directory. The retrain then drifted below the original from run 4 on and hit the
    parse-rate guard in run 9 round 1 (0.893) and run 11 round 1 (0.829). The retrained final model (18 rounds
    instead of 26) scores 0.600 on the test set (parse 0.691, hard 0.403, heldout 0.155) against 0.876 for the
    submitted model; the retrained run 7 checkpoint scores 0.794 against 0.846 (`results/retrain.md`). Each stage now
    writes FINAL_POLICY and the next stage starts from it.
16. Also added: `training/grpo_scenes.py` and the GRPO/fresh contamination report (0 exact, 0 near), the seeded
    100-row review sample, `stage_dataset` for the Hub dataset (private until the human flips it).
17. 2026-12-13: merged the partner's `work` branch (probes, SFT ablations, cards, Space build, writeup notes) into
    `claude/repro` and drafted the open manifest fields (description, partner use, notes, limitations with the
    retrain result) for the human to review. Agent model for this step: claude-fable-5-2.
18. 2026-12-13, final steps at the human's instruction ("do 1, 2, 4, 5, 6"): reviewed the 100-row sample
    (`results/review_notes.md`: 2 of 32 paraphrases garbled, about 2% of all paraphrase rows by a text heuristic);
    wrote `space/WRITEUP.md` from the partner's notes; the Hub refused a Gradio Space on the free plan (402), so
    `space/build_static.py` builds a static Space (writeup page plus 12 replay GIFs), published at
    https://huggingface.co/spaces/ohthatjeff/plansmall; made the dataset public and re-uploaded both cards; set
    `writeup`, `partner.url` and `final_review: true`; merged into `work` and pushed the public fork. The X post
    (`finetune.post`) is left to the human.
19. 2026-12-13, last steps: at the human's request the retrain sentences were taken out of the manifest and the
    writeup (the result files stay in `results/`). Checked the submission against the "How to submit" page and
    listed Hugging Face under "Platforms used". The human posted on X; the agent drafted the text, put the address
    in `finetune.post` and pushed. The human confirmed the `halo-competition` GitHub App is installed on both
    repositories. This archive was rebuilt after that step.

"""One GRPO round's data: sample K plans per training scene with the current policy, score each with the simulator
reward (training/reward.py), and write Halo offline GRPO rows.

    python -m training.grpo_rollouts --model <policy dir or hub id> --out-dir <round dir> --round 0

Writes into --out-dir:
  rollouts.jsonl   one row per scene: prompt (messages), completions (K message lists), rewards (K floats),
                   the shape agent-docs/training-methods/grpo/offline.md#dataset asks for
  samples.jsonl    the first --n-keep completions with seed, output and reward components (trajectories/grpo/)
  metrics.json     mean reward, success, illegal and parse rates, tokens, share of groups with reward spread

Scene seeds are seed_base + round * n_scenes + i, inside the training range (below 1,000,000) and above the SFT
seeds (0 to 4,999), so no round repeats a scene and none overlaps the fixed eval set.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
from pathlib import Path

from tabletop_sim import generate, optimal_plan
from training.reward import reward_components

TRAIN_SEED_MAX = 1_000_000


def round_seeds(seed_base: int, rnd: int, n_scenes: int) -> list[int]:
    seeds = [seed_base + rnd * n_scenes + i for i in range(n_scenes)]
    if seeds[0] < 5_000 or seeds[-1] >= TRAIN_SEED_MAX:
        raise ValueError(f"round {rnd} seeds {seeds[0]}..{seeds[-1]} leave the GRPO training range [5000, 1e6)")
    return seeds


_STEP_SCHEMA_ERROR = re.compile(r"^unparseable: step \d+: ")


def is_step_schema_error(first_error: str | None) -> bool:
    """A well-formed {"plan": [...]} whose steps use a wrong op or wrong keys (e.g. push with "target"): its -1
    reward teaches the step schema, unlike text that is not a plan object at all."""
    return bool(first_error) and bool(_STEP_SCHEMA_ERROR.match(first_error))


def optimal_completion(scene) -> str:
    """The A* optimal plan as compact JSON, the same text the SFT completions use."""
    return json.dumps({"plan": optimal_plan(scene)}, separators=(",", ":"))


def build_rows(scenes, outputs, k: int, n_keep: int = 0, drop_unparseable: bool = False,
               keep_step_errors: bool = False, add_optimal: bool = False):
    """outputs: (text, n_tokens) per completion, scene-major (scene 0's K samples first).

    drop_unparseable leaves completions without a valid plan out of the training rows (a scene left with none is
    dropped), while the metrics still count every completion: training on them pushes down the format tokens they
    share with valid plans. keep_step_errors keeps the well-formed plans with step-level schema errors in training.
    add_optimal appends the optimal plan (with its reward) to a group none of whose samples is an optimal success,
    so an action the policy has stopped sampling (push) still gets a positive example; metrics count samples only.
    """
    assert len(outputs) == len(scenes) * k, (len(outputs), len(scenes), k)
    rows, samples, comps = [], [], []
    n_added = 0
    for i, scene in enumerate(scenes):
        group = outputs[i * k:(i + 1) * k]
        cs = [reward_components(scene, text) for text, _ in group]
        keep = [j for j, c in enumerate(cs)
                if not (drop_unparseable and c["shaping"]["unparseable"] < 0
                        and not (keep_step_errors and is_step_schema_error(c["first_error"])))]
        texts = [group[j][0] for j in keep]
        rewards = [cs[j]["reward"] for j in keep]
        if add_optimal and not any(c["success"] and c["extra_actions"] == 0 for c in cs):
            opt = optimal_completion(scene)
            texts.append(opt)
            rewards.append(reward_components(scene, opt)["reward"])
            n_added += 1
        if texts:
            rows.append({
                "prompt": [{"role": "user", "content": scene.to_prompt()}],
                "completions": [[{"role": "assistant", "content": t}] for t in texts],
                "rewards": rewards,
            })
        for (text, ntok), c in zip(group, cs):
            comps.append((c, ntok))
            if len(samples) < n_keep:
                samples.append({"seed": scene.seed, "difficulty": scene.difficulty, "prompt": scene.to_prompt(),
                                "output": text, "n_tokens": ntok, "reward": c["reward"], "success": c["success"],
                                "n_actions": c["n_actions"], "extra_actions": c["extra_actions"],
                                "first_error": c["first_error"]})
    metrics = summarize(rows, comps)
    metrics["n_groups_sampled"] = len(scenes)
    metrics["n_train_completions"] = sum(len(r["rewards"]) for r in rows)
    metrics["n_optimal_added"] = n_added
    return rows, samples, metrics


def summarize(rows, comps) -> dict:
    n = len(comps)
    spread = [statistics.pstdev(r["rewards"]) for r in rows]
    return {
        "n_groups": len(rows),
        "n_completions": n,
        "mean_reward": sum(c["reward"] for c, _ in comps) / n,
        "success_rate": sum(bool(c["success"]) for c, _ in comps) / n,
        "illegal_rate": sum(c["shaping"]["illegal"] < 0 for c, _ in comps) / n,
        "parse_rate": sum(c["shaping"]["unparseable"] == 0 for c, _ in comps) / n,
        "mean_tokens": sum(t for _, t in comps) / n,
        "frac_groups_with_spread": sum(s > 0 for s in spread) / len(rows),
        "mean_group_reward_std": sum(spread) / len(rows),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", required=True, help="policy to sample from (merged checkpoint dir or hub id)")
    ap.add_argument("--adapter", default="", help="optional LoRA adapter on top of --model")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--n-scenes", type=int, default=256)
    ap.add_argument("--k", type=int, default=8, help="samples per scene (GRPO group size)")
    ap.add_argument("--difficulty", default="medium", choices=["easy", "medium", "hard"])
    ap.add_argument("--seed-base", type=int, default=100_000)
    ap.add_argument("--seed", type=int, default=0, help="sampling seed; the round index is added")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--backend", default="hf", choices=["hf", "vllm"])
    ap.add_argument("--n-keep", type=int, default=200)
    ap.add_argument("--drop-unparseable", action="store_true",
                    help="leave completions without a valid plan out of the training rows")
    ap.add_argument("--keep-step-errors", action="store_true",
                    help="with --drop-unparseable, keep well-formed plans with step-level schema errors")
    ap.add_argument("--add-optimal", action="store_true",
                    help="append the optimal plan to groups with no optimal success among the samples")
    a = ap.parse_args(argv)

    from plansmall.eval.run import HFBackend, VLLMBackend, build_prompts

    scenes = [generate(s, a.difficulty) for s in round_seeds(a.seed_base, a.round, a.n_scenes)]
    backend = (VLLMBackend(a.model, a.adapter or None) if a.backend == "vllm"
               else HFBackend(a.model, a.adapter or None, batch_size=a.batch_size))
    prompts = [p for p in build_prompts(backend.tokenizer, scenes) for _ in range(a.k)]
    outputs = backend.generate(prompts, seed=a.seed + a.round, temperature=a.temperature, top_p=a.top_p,
                               max_new_tokens=a.max_new_tokens)
    rows, samples, metrics = build_rows(scenes, outputs, a.k, a.n_keep, a.drop_unparseable, a.keep_step_errors,
                                        a.add_optimal)
    metrics.update({"round": a.round, "model": a.model, "difficulty": a.difficulty, "k": a.k,
                    "seeds": [scenes[0].seed, scenes[-1].seed], "temperature": a.temperature, "top_p": a.top_p})

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, items in (("rollouts.jsonl", rows), ("samples.jsonl", samples)):
        with open(out / name, "w") as f:
            for r in items:
                f.write(json.dumps(r) + "\n")
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics), flush=True)


if __name__ == "__main__":
    main()

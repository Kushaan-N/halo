"""Add the White Circle policy term to a GRPO round's rewards.

    python -m training.whitecircle_score --round-dir <round dir> --config training/configs/whitecircle_rewards.yaml

The round's rollouts.jsonl holds simulator rewards (training.grpo_rollouts). This step:
1. writes each distinct completion of each scene once (whitecircle_input.jsonl), so the API sees no duplicate;
2. scores them with Halo's own scorer, `scripts/before_training/score_offline_grpo.py <config>`, whose `rewards` list
   holds one `whitecircle` term at weight 1, so each completion's value is its score in [0, 1]
   (agent-docs/training-methods/grpo/rewards/whitecircle.md#offline-grpo);
3. sets reward = simulator reward - whitecircle_coef * (1 - score), whitecircle_coef from configs/reward.yaml.

A completion Halo could not score (dropped from its output) keeps its simulator reward and counts in
`wc_unscored`. The simulator-only file is kept as rollouts_sim.jsonl, and the White Circle metrics are added to
metrics.json. Needs WHITECIRCLE_API_KEY in the environment.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from training.reward import REWARD_YAML

DEFAULT_COEF = 0.25


def whitecircle_coef(path: Path = REWARD_YAML) -> float:
    c = yaml.safe_load(path.read_text()) or {}
    return float(c.get("whitecircle_coef", DEFAULT_COEF))


def dedupe(rows: list[dict]) -> list[dict]:
    """One row per scene with its distinct completions, in first-seen order."""
    out = []
    for r in rows:
        seen, uniq = set(), []
        for c in r["completions"]:
            t = c[-1]["content"]
            if t not in seen:
                seen.add(t)
                uniq.append(c)
        out.append({"prompt": r["prompt"], "completions": uniq})
    return out


def score_map(scored: list[dict]) -> dict[tuple[str, str], float]:
    m = {}
    for r in scored:
        key = r["prompt"][-1]["content"]
        for c, v in zip(r["completions"], r["rewards"]):
            m[(key, c[-1]["content"])] = float(v)
    return m


def apply(rows: list[dict], scores: dict[tuple[str, str], float], coef: float):
    new, n, unscored, flagged, total = [], 0, 0, 0, 0.0
    for r in rows:
        key = r["prompt"][-1]["content"]
        rewards = []
        for c, base in zip(r["completions"], r["rewards"]):
            n += 1
            s = scores.get((key, c[-1]["content"]))
            if s is None:
                unscored += 1
                rewards.append(base)
                continue
            total += s
            flagged += s < 1.0
            rewards.append(base - coef * (1.0 - s))
        new.append({**r, "rewards": rewards})
    scored = n - unscored
    metrics = {"wc_coef": coef, "wc_completions": n, "wc_unscored": unscored,
               "wc_flag_rate": flagged / scored if scored else None,
               "wc_mean_score": total / scored if scored else None}
    return new, metrics


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round-dir", required=True)
    ap.add_argument("--config", default="training/configs/whitecircle_rewards.yaml")
    ap.add_argument("--halo-root", default=os.environ.get("HALO_ROOT", "/workspace"))
    a = ap.parse_args(argv)

    if not os.environ.get("WHITECIRCLE_API_KEY"):
        sys.exit("WHITECIRCLE_API_KEY is not set")
    rd = Path(a.round_dir)
    cfg = Path(a.config).resolve()
    sim = rd / "rollouts_sim.jsonl"
    if not sim.exists():
        shutil.copy2(rd / "rollouts.jsonl", sim)
    rows = [json.loads(line) for line in sim.open()]

    uniq = dedupe(rows)
    inp, outp = rd / "whitecircle_input.jsonl", rd / "whitecircle_scored.jsonl"
    with open(inp, "w") as f:
        for r in uniq:
            f.write(json.dumps(r) + "\n")
    env = dict(os.environ, PYTHONPATH=a.halo_root + os.pathsep + os.environ.get("PYTHONPATH", ""))
    cmd = [sys.executable, "scripts/before_training/score_offline_grpo.py", str(cfg), "--input", str(inp.resolve()),
           "--output", str(outp.resolve())]
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=a.halo_root, env=env)

    scores = score_map([json.loads(line) for line in outp.open()])
    new, m = apply(rows, scores, whitecircle_coef())
    m["wc_unique_sent"] = sum(len(r["completions"]) for r in uniq)
    with open(rd / "rollouts.jsonl", "w") as f:
        for r in new:
            f.write(json.dumps(r) + "\n")
    mp = rd / "metrics.json"
    metrics = json.loads(mp.read_text())
    metrics["mean_reward_sim"] = metrics.get("mean_reward_sim", metrics["mean_reward"])
    metrics["mean_reward"] = sum(sum(r["rewards"]) for r in new) / sum(len(r["rewards"]) for r in new)
    metrics.update(m)
    metrics["frac_groups_with_spread_wc"] = sum(len(set(r["rewards"])) > 1 for r in new) / len(new)
    mp.write_text(json.dumps(metrics, indent=2))
    print(json.dumps(m), flush=True)


if __name__ == "__main__":
    main()

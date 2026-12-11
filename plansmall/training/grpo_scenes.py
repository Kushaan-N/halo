"""Rebuild every GRPO training scene of a set of runs, for the contamination check.

python -m training.grpo_scenes --runs grpo_v3 grpo_v4 grpo_v7 grpo_v9 grpo_v11 --out /tmp/grpo_scenes.jsonl
python -m plansmall.eval.contamination --train /tmp/grpo_scenes.jsonl --eval data/eval/test.jsonl

Reads results/<run>/grpo_log.jsonl (one row per round: difficulty and the first and last scene seed) and checks the
seeds against training.grpo_rollouts.round_seeds with the run's seed_base and n_scenes from run_config.json.
Writes one row per scene: {"run", "round", "seed", "difficulty", "scene_json"}.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from tabletop_sim.api import generate
from training.grpo_rollouts import round_seeds

ROOT = Path(__file__).resolve().parent.parent


def run_scenes(run: str, results: Path = ROOT / "results"):
    args = json.loads((results / run / "run_config.json").read_text())["loop_args"]
    for line in (results / run / "grpo_log.jsonl").read_text().splitlines():
        r = json.loads(line)
        seeds = round_seeds(args["seed_base"], r["round"], args["n_scenes"])
        if [seeds[0], seeds[-1]] != list(r["seeds"]):
            raise ValueError(f"{run} round {r['round']}: log seeds {r['seeds']} != {seeds[0]}..{seeds[-1]}")
        for s in seeds:
            yield {"run": run, "round": r["round"], "seed": s, "difficulty": r["difficulty"],
                   "scene_json": json.dumps(generate(s, r["difficulty"]).to_dict())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    n = 0
    with open(a.out, "w") as f:
        for run in a.runs:
            for row in run_scenes(run):
                f.write(json.dumps(row) + "\n")
                n += 1
    print(f"wrote {n} scenes to {a.out}")


if __name__ == "__main__":
    main()

"""A fixed random sample of SFT training rows, laid out for a human read-through (CLAUDE.md section 7).

python -m training.data_gen.review_sample --train data/sft/train.jsonl --n 100 --seed 0 --out results/review_sample.md

Scene rows show the scene, the instruction (the paraphrase for paraphrase rows), the goal and the completion, with the
simulator's verdict on the completion and its length against the optimal plan. General rows show the prompt and the
completion, truncated. Each row ends with an empty "reviewer" line for notes.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter

from tabletop_sim.api import Scene, execute, optimal_plan

TRUNC = 700


def _clip(text: str, n: int = TRUNC) -> str:
    text = text.strip()
    return text if len(text) <= n else text[:n] + f" [... {len(text) - n} more characters]"


def _chat_user_text(row: dict) -> str:
    p = row["prompt"]
    start = p.find("<|im_start|>user\n")
    end = p.find("<|im_end|>")
    return p[start + len("<|im_start|>user\n"):end] if start >= 0 and end > start else p


def render(i: int, idx: int, row: dict) -> str:
    head = f"### {i}. row {idx}, source {row['source']}"
    if row["source"] == "general":
        meta = json.loads(row["paraphrase_log"] or "{}")
        return "\n".join([
            head + f", {meta.get('dataset', '')} `{meta.get('id', '')}`", "",
            "**Prompt**", "", "```text", _clip(_chat_user_text(row)), "```", "",
            "**Completion**", "", "```text", _clip(row["completion"]), "```", "",
            "Reviewer:", ""])
    scene = Scene.from_dict(json.loads(row["scene_json"]))
    res = execute(scene, row["completion"])
    opt = len(optimal_plan(scene))
    objs = [f"{o.name} ({o.region}" + (f", on {o.on}" if o.on else "") + (f", in {o.inside}" if o.inside else "")
            + (", open" if o.kind == "drawer" and o.is_open else "") + ")" for o in scene.objects]
    lines = [head + f", seed {row['seed']}, {row['difficulty']}", "",
             "- Objects: " + "; ".join(objs),
             f"- Instruction: {scene.instruction}",
             f"- Goal: {list(map(list, scene.goal))}",
             f"- Completion: `{row['completion']}`",
             f"- Simulator: success {res.success}, {res.n_actions} actions, optimal {opt}"
             + (f", error: {res.first_error}" if res.first_error else "")]
    if row["source"] == "paraphrase":
        lines.append(f"- Teacher: {row['teacher_model']}; judge: {row['judge_model']}")
    return "\n".join(lines + ["", "Reviewer:", ""])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default="data/sft/train.jsonl")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results/review_sample.md")
    a = ap.parse_args(argv)
    rows = [json.loads(line) for line in open(a.train, encoding="utf-8")]
    picked = sorted(random.Random(a.seed).sample(range(len(rows)), a.n))
    counts = Counter(rows[i]["source"] for i in picked)
    out = [f"# Training data review sample", "",
           f"{a.n} rows drawn uniformly from `{a.train}` ({len(rows)} rows) with `random.Random({a.seed})`; "
           f"regenerate with `python -m training.data_gen.review_sample --train {a.train} --n {a.n} --seed {a.seed}`.",
           "Sources in the sample: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ".", "",
           "Note: for an `in` goal the simulator also counts an object stacked on a block that is inside the container "
           "as inside it, and the A* planner sometimes reaches the goal that way (same plan length as placing it "
           "directly), so some completions place onto an object rather than into the container.", ""]
    out += [render(i + 1, idx, rows[idx]) for i, idx in enumerate(picked)]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"wrote {a.n} rows to {a.out} ({dict(counts)})")


if __name__ == "__main__":
    main()

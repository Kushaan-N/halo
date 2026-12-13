"""Assemble a static Hugging Face Space: the writeup as one HTML page plus replay GIFs of real eval outputs.

python -m space.build_static --out DIR      (run from plansmall/; needs markdown-it-py and pillow)

Static Spaces need no runtime. The Gradio app (space/app.py, space/build.py) is the interactive version.
Replays: the first `--per-level` test scenes of each level (sampling seed 0) where PlanSmall succeeds and the base
model fails, base and PlanSmall side by side, from the committed samples.
"""
from __future__ import annotations

import argparse
import gzip
import html
import json
import shutil
from pathlib import Path

from markdown_it import MarkdownIt

from space.render2d import render_frames, save_gif
from tabletop_sim.api import generate

README = """---
title: PlanSmall
emoji: 🤖
sdk: static
pinned: false
license: apache-2.0
short_description: A 4B tabletop robot task planner trained with Halo
---

PlanSmall: Qwen3-4B-Instruct-2507 post-trained with Halo (SFT, then GRPO against a symbolic simulator) to plan
tabletop robot tasks. White Circle Halo Competition, post-training track `ft-hf`.
Team lead: @Kushaan-N, with @payu-witta.

Model: https://huggingface.co/ohthatjeff/plansmall-qwen3-4b
Code: https://github.com/Kushaan-N/halo/tree/work/plansmall
"""

CSS = """
body{font-family:system-ui,sans-serif;line-height:1.55;max-width:920px;margin:0 auto;padding:16px;color:#1c1c1c;background:#fff}
table{border-collapse:collapse;margin:12px 0;display:block;overflow-x:auto}
th,td{border:1px solid #ccc;padding:4px 10px;text-align:left}
code{background:#f1f1f1;padding:1px 4px;border-radius:3px}
pre{background:#f1f1f1;padding:10px;overflow-x:auto}pre code{padding:0}
.pair{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 24px}.pair figure{margin:0;flex:1 1 380px}
.pair img{width:100%;border:1px solid #ccc}a{color:#0b57d0}
"""


def _samples(tag: str, seed: int = 0) -> dict:
    out = {}
    with gzip.open(Path("results") / tag / "samples.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["seed"] == seed:
                out[r["scene_seed"]] = r
    return out


def replays(out: Path, per_level: int) -> str:
    base, ours = _samples("base"), _samples("grpo_v11_03_test")
    (out / "replays").mkdir()
    parts = ["<h2>Replays</h2>", "<p>Real outputs from the eval runs behind the numbers (test set, sampling seed 0), "
             "replayed in the simulator that scores them. Left: base model. Right: PlanSmall.</p>"]
    for level in ("medium", "hard", "heldout"):
        picked = [s for s in sorted(ours) if ours[s]["difficulty"] == level and ours[s]["result"]["success"]
                  and not base[s]["result"]["success"]][:per_level]
        for s in picked:
            scene = generate(s, level)
            for name, row in (("base", base[s]), ("plansmall", ours[s])):
                save_gif(render_frames(scene, row["output"]), out / "replays" / f"{level}_{s}_{name}.gif")
            parts.append(f"<h3>{level}, scene seed {s}</h3><p>{html.escape(scene.instruction)}</p>"
                         f'<div class="pair"><figure><img src="replays/{level}_{s}_base.gif" alt="base model replay">'
                         f"<figcaption>Base</figcaption></figure>"
                         f'<figure><img src="replays/{level}_{s}_plansmall.gif" alt="PlanSmall replay">'
                         f"<figcaption>PlanSmall</figcaption></figure></div>")
    return "\n".join(parts)


def build(out: Path, per_level: int = 2):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    body = MarkdownIt("commonmark").enable("table").render(Path("space/WRITEUP.md").read_text(encoding="utf-8"))
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>PlanSmall</title>'
            f"<style>{CSS}</style></head><body>{body}\n{replays(out, per_level)}</body></html>")
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "README.md").write_text(README, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-level", type=int, default=2)
    a = ap.parse_args()
    build(Path(a.out), a.per_level)


if __name__ == "__main__":
    main()

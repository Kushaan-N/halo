import base64
import gzip
import io
import json
import random
from functools import lru_cache
from pathlib import Path

import gradio as gr

from space.render2d import render_frames, save_gif
from tabletop_sim.api import DIFFICULTIES, execute, generate

RUNS = {"Base": ("base", "base_fresh"), "SFT": ("sft", "sft_fresh"), "PlanSmall": ("grpo_v11_03_test", "grpo_v11_03_fresh")}
NAMES = {"Base": "Qwen3-4B-Instruct-2507 (base)", "SFT": "SFT only", "PlanSmall": "PlanSmall (SFT + GRPO run 11)"}
SPLITS = {"Fixed test set": 0, "Fresh scenes": 1}
FILTERS = ["All scenes", "PlanSmall solves, other fails", "Both solve", "Both fail", "Other solves, PlanSmall fails"]
METRICS = [("success_rate", "success", 3), ("illegal_rate", "illegal-action rate", 3), ("efficiency_ratio", "actions / optimal", 3), ("tokens_per_plan", "tokens per plan", 1), ("parse_rate", "parse rate", 3)]


@lru_cache(maxsize=None)
def _samples(tag):
    rows = {}
    with gzip.open(Path("results") / tag / "samples.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[(int(r["scene_seed"]), int(r["seed"]))] = (r["difficulty"], r["output"], int(r["n_tokens"]), int(r["opt_len"]))
    return rows


def _tag(model, split):
    return RUNS[model][SPLITS[split]]


@lru_cache(maxsize=None)
def _metrics(tag):
    return json.loads((Path("results") / tag / "metrics.json").read_text(encoding="utf-8"))["metrics"]


def _solved(model, split, scene_seed, seed):
    diff, out, _, _ = _samples(_tag(model, split))[(scene_seed, seed)]
    return execute(generate(scene_seed, diff), out).success


def scene_choices(split, diff, other, seed, kind):
    rows = _samples(_tag("PlanSmall", split))
    seeds = sorted(s for (s, k), r in rows.items() if k == seed and r[0] == diff)
    if kind != "All scenes":
        want = {"PlanSmall solves, other fails": (True, False), "Both solve": (True, True), "Both fail": (False, False), "Other solves, PlanSmall fails": (False, True)}[kind]
        seeds = [s for s in seeds if (_solved("PlanSmall", split, s, seed), _solved(other, split, s, seed)) == want]
    return seeds


@lru_cache(maxsize=256)
def _gif(scene_seed, diff, output):
    buf = io.BytesIO()
    save_gif(render_frames(generate(scene_seed, diff), output), buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f'<img src="data:image/gif;base64,{data}" style="width:100%;border-radius:6px">'


def _verdict(res, n_tokens, opt_len):
    if not res.parsed:
        head = "**Unparseable output**"
    elif res.n_illegal:
        head = f"**Illegal action at step {res.n_actions}:** {res.first_error}"
    elif res.success:
        head = "**Success**"
    else:
        head = "**Goal not met** after the last action"
    return f"{head}\n\nActions: {res.n_actions} (optimal {opt_len})  \nOutput tokens: {n_tokens}"


def _panel(model, split, scene_seed, seed):
    diff, out, n_tokens, opt_len = _samples(_tag(model, split))[(scene_seed, seed)]
    res = execute(generate(scene_seed, diff), out)
    return f"### {NAMES[model]}", _gif(scene_seed, diff, out), _verdict(res, n_tokens, opt_len), out


def _scene_text(scene):
    prompt = scene.to_prompt()
    objs = prompt.split("Scene:\n", 1)[1].split("\n\nInstruction:", 1)[0]
    return f"**Instruction:** {scene.instruction}\n\n**Scene** (seed {scene.seed}, {scene.difficulty}):\n\n{objs}"


def show(split, diff, other, seed, scene_seed):
    if scene_seed is None:
        return ["No scene matches this filter."] + [""] * 8
    scene_seed = int(scene_seed)
    seed = int(seed)
    left = _panel(other, split, scene_seed, seed)
    right = _panel("PlanSmall", split, scene_seed, seed)
    return [_scene_text(generate(scene_seed, diff)), *left, *right]


def refresh(split, diff, other, seed, kind):
    seeds = scene_choices(split, diff, other, int(seed), kind)
    first = seeds[0] if seeds else None
    return gr.update(choices=seeds, value=first), f"{len(seeds)} scenes"


def pick_random(split, diff, other, seed, kind):
    seeds = scene_choices(split, diff, other, int(seed), kind)
    return gr.update(value=random.choice(seeds) if seeds else None)


def _cell(m, key, digits):
    return f"{m[key]['mean']:.{digits}f} +/- {m[key]['std']:.{digits}f}"


def results_markdown():
    out = []
    for split, idx in SPLITS.items():
        ms = {name: _metrics(tags[idx]) for name, tags in RUNS.items()}
        out.append(f"### {split}: success rate by difficulty\n")
        out.append("| difficulty | " + " | ".join(NAMES[n] for n in RUNS) + " |")
        out.append("|---|" + "---|" * len(RUNS))
        for diff in [*DIFFICULTIES, "all"]:
            out.append(f"| {diff} | " + " | ".join(_cell(ms[n][diff], "success_rate", 3) for n in RUNS) + " |")
        out.append(f"\n### {split}: all difficulties\n")
        out.append("| metric | " + " | ".join(NAMES[n] for n in RUNS) + " |")
        out.append("|---|" + "---|" * len(RUNS))
        for key, label, digits in METRICS:
            out.append(f"| {label} | " + " | ".join(_cell(ms[n]["all"], key, digits) for n in RUNS) + " |")
        out.append("")
    out.append("Mean +/- std over sampling seeds 0, 1 and 2 (temperature 0.7, top_p 0.95), one sample per scene per seed. "
               "Actions / optimal counts successful plans only. Fixed test set: 500 scenes per difficulty (seeds 1,000,000 "
               "to 1,001,999). Fresh scenes: 2,000 new scenes from seed 2,000,000.")
    return "\n".join(out)


def general_check_markdown():
    path = Path("results") / "general_check.md"
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8").splitlines()
    table = [line.replace("\u00b1", "+/-") for line in lines if line.startswith("|")]
    return "### General capability check (lm-evaluation-harness)\n\n" + "\n".join(table)


def writeup_markdown():
    path = Path("space") / "WRITEUP.md"
    return path.read_text(encoding="utf-8") if path.exists() else "The writeup is on its way."


def build():
    with gr.Blocks(title="PlanSmall") as demo:
        gr.Markdown("# PlanSmall\nA 4B tabletop robot task planner post-trained with Halo (SFT, then GRPO against a symbolic simulator).")
        with gr.Tab("Replay"):
            gr.Markdown("Real model outputs from the eval runs behind the reported numbers, replayed step by step in the simulator that scores them.")
            with gr.Row():
                split = gr.Radio(list(SPLITS), value="Fixed test set", label="Scenes")
                diff = gr.Dropdown(DIFFICULTIES, value="hard", label="Difficulty")
                other = gr.Radio(["Base", "SFT"], value="Base", label="Compare PlanSmall with")
                seed = gr.Radio(["0", "1", "2"], value="0", label="Sampling seed")
            with gr.Row():
                kind = gr.Dropdown(FILTERS, value="PlanSmall solves, other fails", label="Show")
                scene = gr.Dropdown([], label="Scene seed")
                count = gr.Markdown()
                rnd = gr.Button("Random scene")
            scene_md = gr.Markdown()
            with gr.Row():
                with gr.Column():
                    l_title, l_gif, l_res = gr.Markdown(), gr.HTML(), gr.Markdown()
                    l_raw = gr.Code(label="Raw output", language="json", wrap_lines=True)
                with gr.Column():
                    r_title, r_gif, r_res = gr.Markdown(), gr.HTML(), gr.Markdown()
                    r_raw = gr.Code(label="Raw output", language="json", wrap_lines=True)
            filters = [split, diff, other, seed, kind]
            outputs = [scene_md, l_title, l_gif, l_res, l_raw, r_title, r_gif, r_res, r_raw]
            for c in filters:
                c.change(refresh, filters, [scene, count])
            scene.change(show, [split, diff, other, seed, scene], outputs)
            rnd.click(pick_random, filters, scene)
            demo.load(refresh, filters, [scene, count])
        with gr.Tab("Results"):
            gr.Markdown(results_markdown())
            gr.Markdown(general_check_markdown())
        with gr.Tab("Writeup"):
            gr.Markdown(writeup_markdown())
    return demo


if __name__ == "__main__":
    build().launch()

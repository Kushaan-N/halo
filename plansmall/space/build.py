import argparse
import shutil
from pathlib import Path

from space.app import RUNS

README = """---
title: PlanSmall
sdk: gradio
sdk_version: {gradio}
app_file: app.py
pinned: false
license: apache-2.0
short_description: A 4B tabletop robot task planner trained with Halo
---

PlanSmall: Qwen3-4B-Instruct-2507 post-trained with Halo (SFT, then GRPO against a symbolic simulator) to plan
tabletop robot tasks. Made for the White Circle Halo Competition (post-training track `ft-hf`).
Team lead: Kushaan Naskar (@Kushaan-N), with @payu-witta.

Model: https://huggingface.co/ohthatjeff/plansmall-qwen3-4b
Code: https://github.com/Kushaan-N/halo/tree/work/plansmall

The replays are the model outputs behind the reported numbers, scored by the same simulator.
"""


def build(out: Path):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy("space/app.py", out / "app.py")
    (out / "space").mkdir()
    shutil.copy("space/render2d.py", out / "space" / "render2d.py")
    if Path("space/WRITEUP.md").exists():
        shutil.copy("space/WRITEUP.md", out / "space" / "WRITEUP.md")
    shutil.copytree("tabletop_sim", out / "tabletop_sim", ignore=shutil.ignore_patterns("__pycache__"))
    for tag in sorted({t for pair in RUNS.values() for t in pair}):
        (out / "results" / tag).mkdir(parents=True)
        for name in ("metrics.json", "samples.jsonl.gz"):
            shutil.copy(Path("results") / tag / name, out / "results" / tag / name)
    shutil.copy("results/general_check.md", out / "results" / "general_check.md")
    shutil.copy("space/requirements.txt", out / "requirements.txt")
    pins = dict(line.split("==") for line in Path("space/requirements.txt").read_text().split() if "==" in line)
    (out / "README.md").write_text(README.format(gradio=pins["gradio"]), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Assemble the Hugging Face Space folder (run from plansmall/).")
    ap.add_argument("--out", required=True)
    build(Path(ap.parse_args().out))


if __name__ == "__main__":
    main()

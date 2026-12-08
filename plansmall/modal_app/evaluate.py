"""Eval on Modal. Calls the plain CLI `python -m plansmall.eval.run`; no project logic here.

modal run modal_app/evaluate.py --model Qwen/Qwen3-4B-Instruct-2507 --tag base
modal run modal_app/evaluate.py --model <id> --tag base_medium200 --extra "--difficulties medium --n-per-difficulty 200"
modal run modal_app/evaluate.py::many --models "<id1>,<id2>" --extra "--difficulties medium --n-per-difficulty 200"
modal volume get plansmall-results base/ ./results/base/
modal run modal_app/evaluate.py::general --model Qwen/Qwen3-4B-Instruct-2507 --tag base   (lm-eval general check, A8)
"""
import shlex
import subprocess
import sys

from modal_app.common import GPU, VOLUMES, app, eval_image, general_image, hf_cache, results_vol, secrets

# A8 general check: lm-evaluation-harness tasks, run on general_image.
GENERAL_TASKS = "ifeval,mmlu,gsm8k"



@app.function(image=eval_image, gpu=GPU, volumes=VOLUMES, secrets=secrets, timeout=60 * 40)
def run_eval(model: str, adapter: str = "", seeds: str = "0 1 2", tag: str = "base", extra: str = ""):
    cmd = [sys.executable, "-m", "plansmall.eval.run", "--model", model, "--split", "test",
           "--seeds", *seeds.split(), "--out", f"/results/{tag}"]
    if adapter:
        cmd += ["--adapter", f"/ckpts/{adapter}"]
    cmd += shlex.split(extra)
    print(" ".join(cmd), flush=True)
    try:
        subprocess.run(cmd, check=True, cwd="/repo")
    finally:
        results_vol.commit()
        hf_cache.commit()
    return tag


@app.function(image=eval_image, volumes=VOLUMES, timeout=60 * 45)
def run_eval_many(models: list[str], seeds: str = "0 1 2", extra: str = ""):
    tags = [m.replace("/", "__") for m in models]
    return list(run_eval.starmap([(m, "", seeds, t, extra) for m, t in zip(models, tags)]))


@app.function(image=general_image, gpu=GPU, volumes=VOLUMES, secrets=secrets, timeout=60 * 60 * 3)
def general_check(model: str, tag: str, tasks: str = GENERAL_TASKS, limit: str = ""):
    """Same settings for every model: HF backend (lm-eval's vLLM backend does not import against the image's
    vLLM 0.32), chat template, harness defaults per task, seed 0."""
    cmd = ["lm_eval", "--model", "hf", "--model_args", f"pretrained={model},dtype=bfloat16",
           "--tasks", tasks, "--apply_chat_template", "--batch_size", "32", "--seed", "0",
           "--output_path", f"/results/general/{tag}"]
    if limit:
        cmd += ["--limit", limit]
    print(" ".join(cmd), flush=True)
    try:
        subprocess.run(cmd, check=True, cwd="/repo")
    finally:
        results_vol.commit()
        hf_cache.commit()
    return tag


@app.local_entrypoint()
def general(model: str, tag: str, tasks: str = GENERAL_TASKS, limit: str = ""):
    print(general_check.remote(model, tag, tasks, limit))


@app.local_entrypoint()
def main(model: str, adapter: str = "", tag: str = "base", seeds: str = "0 1 2", extra: str = ""):
    print(run_eval.remote(model, adapter, seeds, tag, extra))


@app.local_entrypoint()
def many(models: str, seeds: str = "0 1 2", extra: str = ""):
    print(run_eval_many.remote([m.strip() for m in models.split(",") if m.strip()], seeds, extra))

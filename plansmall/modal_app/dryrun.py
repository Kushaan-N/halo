"""B7: the judges' path. Runs the submission's commands from a clean export of the repo inside the raw public Halo
vLLM image: no pip install, no project image layers, no Modal code on the path.

git -C .. archive HEAD | tar -x -C <clean dir>
CLEAN_DIR=<clean dir> modal run modal_app/dryrun.py
"""
import os
import subprocess
import sys
import time

import modal

from modal_app.common import _ADD_MODAL_DEPS, GPU, HALO_EVAL_IMAGE

CLEAN_DIR = os.environ.get("CLEAN_DIR", "")

image = modal.Image.from_registry(
    HALO_EVAL_IMAGE,
    setup_dockerfile_commands=['RUN command -v python || ln -s "$(command -v python3)" /usr/local/bin/python',
                               *_ADD_MODAL_DEPS],
).entrypoint([]).add_local_python_source("modal_app")
if CLEAN_DIR:
    image = image.add_local_dir(CLEAN_DIR, remote_path="/clean")

app = modal.App("plansmall-dryrun", image=image)


# No HF cache volume: the model downloads from the public Hub repo as it would for the judges.
@app.function(gpu=GPU, timeout=60 * 40)
def judges_path(command: str):
    steps = [
        ("tests", f"cd /clean/plansmall && {sys.executable} -m pytest -q -p no:cacheprovider 2>&1 | tail -3"),
        ("run.command", command),
    ]
    for name, cmd in steps:
        t = time.time()
        print(f"=== {name}: {cmd}", flush=True)
        r = subprocess.run(cmd, shell=True, cwd="/clean")
        print(f"=== {name}: exit {r.returncode}, {time.time() - t:.0f} s", flush=True)


@app.local_entrypoint()
def main():
    import yaml
    if not CLEAN_DIR:
        raise SystemExit("set CLEAN_DIR to a clean export of the repo")
    command = yaml.safe_load(open(os.path.join(CLEAN_DIR, "competition/submission.yaml")))["run"]["command"]
    judges_path.remote(command)

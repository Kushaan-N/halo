"""Training on Modal (H100, Halo hopper image). Calls the plain CLIs; no project logic here.

modal run modal_app/train.py::sft --config training/configs/sft_smoke.yaml
modal run --detach modal_app/train.py::sft --config training/configs/sft.yaml
modal volume get plansmall-ckpts sft/ ./ckpts/sft/

Datasets come from the plansmall-data volume (/data), checkpoints go to plansmall-ckpts (/ckpts/<run>).
A restart resumes from the latest complete checkpoint in the run's output_dir.
"""
import shlex
import subprocess
import sys
import threading

from modal_app.common import GPU, HALO_IMAGE, VOLUMES, _sh, app, ckpt_vol, hf_cache, secrets

_COMMIT_EVERY_S = 600


def _periodic_commit(stop: threading.Event):
    while not stop.wait(_COMMIT_EVERY_S):
        try:
            ckpt_vol.commit()
        except Exception as e:  # a failed background commit must not kill training
            print(f"[train] periodic commit failed: {e}", flush=True)


@app.function(gpu=GPU, volumes=VOLUMES, timeout=60 * 60 * 3, secrets=secrets,
              env={"HALO_IMAGE_NAME": HALO_IMAGE})
def sft(config: str = "training/configs/sft.yaml"):
    resolved = "/tmp/sft.resolved.yaml"
    prep = subprocess.run(
        [sys.executable, "-m", "training.prepare_run", "--config", config, "--data-root", "/data",
         "--ckpt-root", "/ckpts", "--strip-prefix", "--out-config", resolved],
        check=True, cwd="/repo", capture_output=True, text=True)
    extra = prep.stdout.split()
    _sh(f"cat {resolved}")
    stop = threading.Event()
    threading.Thread(target=_periodic_commit, args=(stop,), daemon=True).start()
    try:
        _sh(shlex.join(["halo", "launch", "sft", resolved, *extra]))
        _sh(shlex.join([sys.executable, "-m", "training.prepare_run", "--config", config, "--data-root", "/data",
                        "--ckpt-root", "/ckpts", "--strip-prefix", "--finalize"]))
    finally:
        stop.set()
        ckpt_vol.commit()
        hf_cache.commit()


@app.function(gpu=GPU, volumes=VOLUMES, timeout=60 * 60 * 6, secrets=secrets,
              env={"HALO_IMAGE_NAME": HALO_IMAGE})
def grpo(config: str = "training/configs/grpo_v1.yaml", run: str = "grpo_v1",
         init_adapter: str = "sft/checkpoint-70", extra: str = ""):
    """modal run --detach modal_app/train.py::grpo --config training/configs/grpo_v1.yaml [--extra "--rounds 1"]
    A restart skips the rounds already DONE in /ckpts/<run>."""
    stop = threading.Event()
    threading.Thread(target=_periodic_commit, args=(stop,), daemon=True).start()
    try:
        _sh(shlex.join([sys.executable, "-m", "training.grpo_loop", "--config", config, "--run-dir", f"/ckpts/{run}",
                        "--init-adapter", f"/ckpts/{init_adapter}", *shlex.split(extra)]))
    finally:
        stop.set()
        ckpt_vol.commit()
        hf_cache.commit()


@app.function(volumes=VOLUMES, timeout=60 * 10, secrets=secrets)
def whitecircle_policies(environment_id: str, policies: str = "training/configs/whitecircle_policies.json",
                         dry_run: bool = False, region: str = ""):
    """modal run modal_app/train.py::whitecircle_policies --environment-id <id> [--dry-run]
    Creates the policies in the White Circle environment and prints the rewards: block for whitecircle_rewards.yaml."""
    cmd = ["halo", "run", "create-whitecircle-policies", "--environment-id", environment_id,
           "--policies", f"/repo/{policies}"] + (["--dry-run"] if dry_run else []) \
        + (["--region", region] if region else [])
    _sh(shlex.join(cmd))


@app.function(volumes=VOLUMES, timeout=60 * 60, secrets=secrets)
def whitecircle_score(round_dir: str, config: str = "training/configs/whitecircle_rewards.yaml"):
    """modal run modal_app/train.py::whitecircle_score --round-dir grpo_smoke/round_00
    Adds the White Circle penalty to an existing round's rollouts (training.whitecircle_score)."""
    try:
        _sh(shlex.join([sys.executable, "-m", "training.whitecircle_score", "--round-dir", f"/ckpts/{round_dir}",
                        "--config", config]))
    finally:
        ckpt_vol.commit()

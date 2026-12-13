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

from modal_app.common import GPU, HALO_IMAGE, VOLUMES, _sh, app, ckpt_vol, data_vol, hf_cache, secrets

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


@app.function(gpu=GPU, volumes=VOLUMES, timeout=60 * 60 * 12, secrets=secrets,
              env={"HALO_IMAGE_NAME": HALO_IMAGE})
def reproduce(run: str = "repro"):
    """modal run --detach modal_app/train.py::reproduce [--run repro]
    Runs training/reproduce_final.sh unchanged (the judges' retrain path) with ckpts/ on /ckpts/<run> and
    data/sft/ from the data volume. A restart skips GRPO rounds already DONE; SFT resumes from its checkpoint."""
    _sh(f"mkdir -p /ckpts/{run} /repo/data && ln -sfn /ckpts/{run} /repo/ckpts && ln -sfn /data/sft /repo/data/sft")
    _sh("command -v python || ln -s \"$(command -v python3)\" /usr/local/bin/python")
    stop = threading.Event()
    threading.Thread(target=_periodic_commit, args=(stop,), daemon=True).start()
    try:
        _sh("bash training/reproduce_final.sh")
    finally:
        stop.set()
        ckpt_vol.commit()
        hf_cache.commit()


@app.function(volumes=VOLUMES, timeout=60 * 30)
def stage_dataset(runs: str = "grpo_v3,grpo_v4,grpo_v7,grpo_v9,grpo_v11", out: str = "hub"):
    """modal run modal_app/train.py::stage_dataset
    Copies the full training data into /data/<out>/ for hf_push --repo-type dataset --path <out>:
    sft/train.jsonl and sft/contamination.md, and grpo/<run>/round_NN/rollouts.jsonl for each run."""
    _sh(f"rm -rf /data/{out} && mkdir -p /data/{out}/sft && cp /data/sft/train.jsonl /data/sft/contamination.md "
        f"/data/{out}/sft/")
    for run in runs.split(","):
        _sh(f"for d in /ckpts/{run}/round_*; do mkdir -p /data/{out}/grpo/{run}/$(basename $d) && "
            f"cp $d/rollouts.jsonl /data/{out}/grpo/{run}/$(basename $d)/; done")
    _sh(f"find /data/{out} -type f | sort && du -sh /data/{out}")
    data_vol.commit()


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


@app.function(volumes=VOLUMES, timeout=60 * 60, secrets=secrets)
def hf_push(path: str = "", repo_id: str = "", repo_type: str = "model", private: bool = True, card: str = "",
            whoami: bool = False, make_public: bool = False):
    """modal run modal_app/train.py::hf_push --whoami
    modal run modal_app/train.py::hf_push --path grpo_v4/round_03/policy --repo-id <user>/<name> [--no-private]
    modal run modal_app/train.py::hf_push --repo-id <user>/<name> --repo-type dataset --make-public
    Uploads /ckpts/<path> (or /data/<path> for datasets and Spaces) to the Hub with HF_TOKEN; --card is a repo file used as
    README.md. Upload only when the humans say so (CLAUDE.md rule 12)."""
    from huggingface_hub import HfApi
    api = HfApi()
    if whoami:
        print("hub user:", api.whoami()["name"], flush=True)
        return
    root = "/ckpts" if repo_type == "model" else "/data"
    if make_public:  # flips an existing repo to public and uploads nothing
        api.update_repo_settings(repo_id, repo_type=repo_type, private=False)
        print("public:", repo_type, repo_id, flush=True)
        return
    api.create_repo(repo_id, repo_type=repo_type, private=private, exist_ok=True,
                    **({"space_sdk": "static"} if repo_type == "space" else {}))
    if path:  # an empty --path updates only the card
        api.upload_folder(repo_id=repo_id, repo_type=repo_type, folder_path=f"{root}/{path}",
                          ignore_patterns=["*.pt", "optimizer*", "rng_state*", "trainer_state.json"])
    if card:
        api.upload_file(repo_id=repo_id, repo_type=repo_type, path_or_fileobj=f"/repo/{card}",
                        path_in_repo="README.md")
    prefix = {"model": "", "dataset": "datasets/", "space": "spaces/"}[repo_type]
    print("uploaded", f"https://huggingface.co/{prefix}{repo_id}", flush=True)

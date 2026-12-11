"""GRPO as iterated offline GRPO: sample on-policy, score with the simulator, train one Halo offline GRPO pass,
merge, repeat. Runs inside the Halo training image on one GPU; Modal only launches it (modal_app/train.py::grpo).

    python -m training.grpo_loop --config training/configs/grpo_v1.yaml --run-dir ckpts/grpo_v1 \
        --init-adapter ckpts/sft/checkpoint-70 --rounds 10

Layout of --run-dir:
  policy_init/              the SFT adapter merged into its base (merge_peft_adapters.py): round 0's policy
  round_NN/rollouts.jsonl   training.grpo_rollouts output (also samples.jsonl, metrics.json); with
                            --whitecircle-config, training.whitecircle_score adds the policy penalty
                            (simulator-only rewards stay in rollouts_sim.jsonl)
  round_NN/grpo.yaml        the resolved Halo config for this round
  round_NN/train/           Halo offline GRPO output_dir (a fresh LoRA on top of the round's policy)
  round_NN/policy/          that LoRA merged into the round's policy: the next round's policy
  round_NN/DONE             written last; a restart skips finished rounds and redoes the first unfinished step
  grpo_log.jsonl            one line per round: rollout metrics plus the trainer's last logged losses and KL
  run_config.json           config, seed, git commit, Halo image, GPU

The KL term (kl_beta) is to the round's own sampling policy, since PEFT scores its reference with the adapter
disabled and each round's LoRA starts on that round's merged policy.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

from training.prepare_run import ROOT, _git_commit, _gpu

TOKENIZER_FILES = ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt", "special_tokens_map.json",
                   "added_tokens.json", "chat_template.jinja", "generation_config.json")


def _run(cmd: list[str], cwd: str | None = None, log: Path | None = None, env: dict | None = None):
    print("+ " + " ".join(cmd), flush=True)
    if log is None:
        subprocess.run(cmd, check=True, cwd=cwd, env=env)
        return
    with open(log, "a") as f:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            sys.stdout.write(line)
            f.write(line)
        if p.wait() != 0:
            raise subprocess.CalledProcessError(p.returncode, cmd)


def _is_policy(d: Path) -> bool:
    return (d / "config.json").exists() and any(d.glob("*.safetensors")) and (d / "tokenizer_config.json").exists()


def merge(adapter_dir: Path, out_dir: Path, halo_root: str, fallback_tokenizer: Path | None):
    if out_dir.exists():
        shutil.rmtree(out_dir)
    env = dict(os.environ, PYTHONPATH=halo_root + os.pathsep + os.environ.get("PYTHONPATH", ""))
    _run([sys.executable, "scripts/after_training/merge_peft_adapters.py", "--adapter_dir", str(adapter_dir),
          "--output_dir", str(out_dir)], cwd=halo_root, env=env)
    if fallback_tokenizer is not None:  # vLLM / HF sampling need the tokenizer beside the weights
        for name in TOKENIZER_FILES:
            src = fallback_tokenizer / name
            if src.exists() and not (out_dir / name).exists():
                shutil.copy2(src, out_dir / name)
    if not _is_policy(out_dir):
        raise RuntimeError(f"merge left no loadable checkpoint in {out_dir}")


def curriculum(spec: str) -> list[str]:
    """'medium:4,hard:6' -> ['medium'] * 4 + ['hard'] * 6."""
    out = []
    for part in spec.split(","):
        name, n = part.strip().split(":")
        if name not in ("easy", "medium", "hard"):
            raise ValueError(f"curriculum difficulty {name!r} is not a training difficulty")
        out += [name] * int(n)
    return out


def final_adapter(train_dir: Path) -> Path | None:
    cands = [d for d in train_dir.glob("checkpoint-*") if (d / "adapter_config.json").exists()]
    if cands:
        return max(cands, key=lambda d: int(d.name.split("-")[1]))
    return train_dir if (train_dir / "adapter_config.json").exists() else None


def trainer_summary(log: Path) -> dict:
    """Last values of the trainer's logged dicts (loss, kl, logps) from the round's train log."""
    last, n = {}, 0
    if not log.exists():
        return last
    for line in log.read_text(errors="replace").splitlines():
        s = line.strip()
        i = s.find("{'")
        if i < 0 or not s.endswith("}"):
            continue
        try:
            d = ast.literal_eval(s[i:])
        except Exception:
            continue
        if isinstance(d, dict) and ("loss" in d or "train_loss" in d):
            n += "loss" in d
            for k, v in d.items():
                try:
                    last[k] = float(v)
                except (TypeError, ValueError):
                    pass
    last["n_logged_steps"] = n
    return last


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="training/configs/grpo_v1.yaml")
    ap.add_argument("--run-dir", default="ckpts/grpo_v1")
    ap.add_argument("--init-adapter", default="ckpts/sft/checkpoint-70", help="SFT LoRA adapter to start from")
    ap.add_argument("--init-policy", default="", help="a merged checkpoint to start from instead of --init-adapter")
    ap.add_argument("--rounds", type=int, default=10)
    ap.add_argument("--n-scenes", type=int, default=256)
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--difficulty", default="medium")
    ap.add_argument("--curriculum", default="",
                    help="difficulty per round as name:rounds pairs, e.g. medium:4,hard:6 (overrides --difficulty "
                         "and --rounds)")
    ap.add_argument("--seed-base", type=int, default=100_000)
    ap.add_argument("--backend", default="hf", choices=["hf", "vllm"])
    ap.add_argument("--halo-root", default=os.environ.get("HALO_ROOT", "/workspace"),
                    help="Halo checkout that `halo launch` and the merge script run from")
    ap.add_argument("--temperature", type=float, default=1.0, help="rollout sampling temperature")
    ap.add_argument("--drop-unparseable", action="store_true",
                    help="leave completions without a valid plan out of each round's training rows")
    ap.add_argument("--keep-step-errors", action="store_true",
                    help="with --drop-unparseable, keep well-formed plans whose steps break the schema")
    ap.add_argument("--add-optimal", action="store_true",
                    help="append the A* optimal plan to groups whose samples include no optimal success")
    ap.add_argument("--min-parse-rate", type=float, default=0.0,
                    help="stop before training a round whose rollouts parse below this rate (0 = never)")
    ap.add_argument("--whitecircle-config", default="",
                    help="rewards YAML with a whitecircle term; adds the White Circle policy penalty each round")
    ap.add_argument("--keep-policies", type=int, default=0,
                    help="merged policies to keep (older round_NN/policy dirs are deleted; 0 keeps all)")
    ap.add_argument("--reward-config", default="",
                    help="reward coefficients YAML instead of training/configs/reward.yaml (ablations); "
                         "passed to the rollout and White Circle steps as PLANSMALL_REWARD_YAML")
    a = ap.parse_args(argv)
    if a.reward_config:
        rc = Path(a.reward_config) if os.path.isabs(a.reward_config) else ROOT / a.reward_config
        if not rc.is_file():
            raise FileNotFoundError(rc)
        os.environ["PLANSMALL_REWARD_YAML"] = str(rc)

    cfg_path = ROOT / a.config if not os.path.isabs(a.config) else Path(a.config)
    base_cfg = yaml.safe_load(cfg_path.read_text())
    seed = int(base_cfg.get("seed", 0))
    run = Path(a.run_dir) if os.path.isabs(a.run_dir) else ROOT / a.run_dir
    run.mkdir(parents=True, exist_ok=True)
    (run / "run_config.json").write_text(json.dumps({
        "config": base_cfg, "config_path": a.config, "loop_args": vars(a), "seed": seed, "git_commit": _git_commit(),
        "halo_image": os.environ.get("HALO_IMAGE_NAME"), "gpu": _gpu(),
    }, indent=2))

    # Round 0's policy: the SFT adapter merged into its base.
    if a.init_policy:
        # Absolute, because halo launch runs with cwd=--halo-root and reads a relative path as a Hub repo id.
        policy = Path(a.init_policy) if os.path.isabs(a.init_policy) else ROOT / a.init_policy
    else:
        policy = run / "policy_init"
        if not _is_policy(policy):
            adapter = Path(a.init_adapter) if os.path.isabs(a.init_adapter) else ROOT / a.init_adapter
            merge(adapter, policy, a.halo_root, fallback_tokenizer=None)

    schedule = curriculum(a.curriculum) if a.curriculum else [a.difficulty] * a.rounds
    for r, difficulty in enumerate(schedule):
        rd = run / f"round_{r:02d}"
        if (rd / "DONE").exists():
            policy = rd / "policy" if _is_policy(rd / "policy") else policy
            continue
        rd.mkdir(parents=True, exist_ok=True)
        t0 = time.time()

        if not (rd / "metrics.json").exists():
            _run([sys.executable, "-m", "training.grpo_rollouts", "--model", str(policy), "--out-dir", str(rd),
                  "--round", str(r), "--n-scenes", str(a.n_scenes), "--k", str(a.k), "--difficulty", difficulty,
                  "--seed-base", str(a.seed_base), "--seed", str(seed), "--backend", a.backend,
                  "--temperature", str(a.temperature)] + (["--drop-unparseable"] if a.drop_unparseable else [])
                 + (["--keep-step-errors"] if a.keep_step_errors else [])
                 + (["--add-optimal"] if a.add_optimal else []),
                 cwd=str(ROOT))
        parse_rate = json.loads((rd / "metrics.json").read_text())["parse_rate"]
        if parse_rate < a.min_parse_rate:
            (run / "STOPPED").write_text(f"round {r}: rollout parse rate {parse_rate:.3f} < {a.min_parse_rate}\n")
            print(f"[grpo] stopping: round {r} rollouts parse at {parse_rate:.3f} < {a.min_parse_rate}; "
                  f"the last good policy is {policy}", flush=True)
            break
        if a.whitecircle_config and "wc_completions" not in json.loads((rd / "metrics.json").read_text()):
            _run([sys.executable, "-m", "training.whitecircle_score", "--round-dir", str(rd),
                  "--config", a.whitecircle_config, "--halo-root", a.halo_root], cwd=str(ROOT))
        t_roll = time.time() - t0

        train = rd / "train"
        adapter = final_adapter(train) if train.exists() else None
        if adapter is None:
            if train.exists():
                shutil.rmtree(train)  # a partial pass: Halo refuses a non-empty output_dir
            cfg = dict(base_cfg, model_name_or_path=str(policy), dataset=[str(rd / "rollouts.jsonl")],
                       output_dir=str(train), seed=seed + r)
            (rd / "grpo.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
            _run(["halo", "launch", "grpo/offline", str(rd / "grpo.yaml")], log=rd / "train.log")
            adapter = final_adapter(train)
            if adapter is None:
                raise RuntimeError(f"round {r}: Halo finished without an adapter in {train}")
        t_train = time.time() - t0 - t_roll

        merge(adapter, rd / "policy", a.halo_root, fallback_tokenizer=policy)
        t_merge = time.time() - t0 - t_roll - t_train

        metrics = json.loads((rd / "metrics.json").read_text())
        line = {"round": r, "difficulty": difficulty, **{k: v for k, v in metrics.items() if k != "model"},
                "policy": str(policy),
                "trainer": trainer_summary(rd / "train.log"),
                "seconds": {"rollouts": round(t_roll), "train": round(t_train), "merge": round(t_merge)}}
        with open(run / "grpo_log.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")
        (rd / "DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%S"))
        print(f"[grpo] round {r} done: reward {metrics['mean_reward']:.3f} success {metrics['success_rate']:.3f} "
              f"spread {metrics['frac_groups_with_spread']:.2f} ({line['seconds']})", flush=True)

        policy = rd / "policy"
        if a.keep_policies:
            done = sorted(d for d in run.glob("round_*/policy") if d != policy)
            for old in done[:max(0, len(done) - (a.keep_policies - 1))]:
                shutil.rmtree(old, ignore_errors=True)

    # The next stage of training/reproduce_final.sh starts from this, also when the parse guard stopped early.
    (run / "FINAL_POLICY").write_text(f"{policy}\n")
    print(f"[grpo] final policy: {policy}", flush=True)


if __name__ == "__main__":
    main()

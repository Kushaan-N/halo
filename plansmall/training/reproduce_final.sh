#!/bin/bash
# Retrain the submitted PlanSmall model from scratch, inside the Halo hopper image (public.ecr.aws/whitecircle/halo:hopper-1.3.0),
# from this project's directory (plansmall/). One H100. Run with: bash training/reproduce_final.sh
#
# Stages (the same flags as the runs we report; see results/grpo_v{3,4,7,9,11}/run_config.json):
#   1. SFT warm start: LoRA on data/sft/train.jsonl, 2 epochs, seed 0 (training/configs/sft.yaml) -> ckpts/sft/checkpoint-70
#   2. GRPO run 3: 10 rounds of iterated offline GRPO from the SFT adapter, curriculum medium x4 then hard x6
#   3. GRPO run 4: 4 rounds from run 3's round 9 policy, curriculum easy, medium, hard, medium
#   4. GRPO run 7: 4 hard rounds from run 4's round 3 policy
#   5. GRPO run 9: 4 rounds from run 7's round 3 policy, curriculum hard x3, then medium
#   6. GRPO run 11: 4 rounds from run 9's round 3 policy, curriculum medium x2 then hard x2, extra_action_coef 0.3
#      (training/configs/reward_eff2.yaml)
# The final model is ckpts/grpo_v11/round_03/policy (a merged full checkpoint).
# Each stage starts from the previous stage's FINAL_POLICY: its last round, or its last good round if the
# --min-parse-rate guard stopped it early (GPU sampling is not bit-exact, so a retrain can differ; see README).
#
# Needs WHITECIRCLE_API_KEY for the White Circle policy penalty in stages 2 to 6, and the White Circle policies
# from training/configs/whitecircle_policies.json in the environment named by training/configs/whitecircle_rewards.yaml.
# HALO_ROOT defaults to /workspace (the Halo checkout in the image).
set -euo pipefail
HALO_ROOT="${HALO_ROOT:-/workspace}"
WC=training/configs/whitecircle_rewards.yaml

# 1. SFT (skipped on a rerun once ckpts/sft/checkpoint-70 exists; the GRPO stages skip rounds already DONE)
if [ ! -d ckpts/sft/checkpoint-70 ]; then
    python -m training.prepare_run --config training/configs/sft.yaml --out-config /tmp/sft.resolved.yaml
    halo launch sft /tmp/sft.resolved.yaml
    python -m training.prepare_run --config training/configs/sft.yaml --finalize
fi

# 2. GRPO run 3
python -m training.grpo_loop --config training/configs/grpo_v3.yaml --run-dir ckpts/grpo_v3 \
    --init-adapter ckpts/sft/checkpoint-70 --rounds 10 --curriculum medium:4,hard:6 --seed-base 300000 \
    --temperature 0.7 --drop-unparseable --min-parse-rate 0.95 --whitecircle-config "$WC" --halo-root "$HALO_ROOT"

# 3. GRPO run 4
python -m training.grpo_loop --config training/configs/grpo_v4.yaml --run-dir ckpts/grpo_v4 \
    --init-policy "$(cat ckpts/grpo_v3/FINAL_POLICY)" --rounds 4 --curriculum easy:1,medium:1,hard:1,medium:1 \
    --seed-base 400000 --temperature 0.7 --drop-unparseable --keep-step-errors --min-parse-rate 0.9 \
    --whitecircle-config "$WC" --halo-root "$HALO_ROOT"

# 4. GRPO run 7
python -m training.grpo_loop --config training/configs/grpo_v7.yaml --run-dir ckpts/grpo_v7 \
    --init-policy "$(cat ckpts/grpo_v4/FINAL_POLICY)" --rounds 4 --curriculum hard:4 --n-scenes 256 \
    --seed-base 700000 --temperature 0.7 --drop-unparseable --keep-step-errors --min-parse-rate 0.9 \
    --whitecircle-config "$WC" --halo-root "$HALO_ROOT"

# 5. GRPO run 9
python -m training.grpo_loop --config training/configs/grpo_v9.yaml --run-dir ckpts/grpo_v9 \
    --init-policy "$(cat ckpts/grpo_v7/FINAL_POLICY)" --rounds 4 --curriculum hard:3,medium:1 --n-scenes 256 \
    --seed-base 720000 --temperature 0.7 --drop-unparseable --keep-step-errors --min-parse-rate 0.9 \
    --whitecircle-config "$WC" --halo-root "$HALO_ROOT"

# 6. GRPO run 11 (final)
python -m training.grpo_loop --config training/configs/grpo_v11.yaml --run-dir ckpts/grpo_v11 \
    --init-policy "$(cat ckpts/grpo_v9/FINAL_POLICY)" --rounds 4 --curriculum medium:2,hard:2 --n-scenes 256 \
    --seed-base 760000 --temperature 0.7 --drop-unparseable --keep-step-errors --min-parse-rate 0.9 \
    --whitecircle-config "$WC" --reward-config training/configs/reward_eff2.yaml --halo-root "$HALO_ROOT"

echo "final model: $(cat ckpts/grpo_v11/FINAL_POLICY)"

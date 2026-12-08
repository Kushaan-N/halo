import json

import pytest

from tabletop_sim import generate, optimal_plan
from training.grpo_loop import final_adapter, trainer_summary
from training.grpo_rollouts import build_rows, round_seeds


def _opt(scene):
    return json.dumps({"plan": optimal_plan(scene)})


def test_round_seeds_disjoint_and_in_range():
    a, b = round_seeds(100_000, 0, 256), round_seeds(100_000, 1, 256)
    assert not set(a) & set(b) and a[0] == 100_000 and b[0] == 100_256
    with pytest.raises(ValueError):
        round_seeds(999_900, 0, 256)
    with pytest.raises(ValueError):
        round_seeds(0, 0, 10)  # SFT seeds


def test_build_rows_shape_and_metrics():
    scenes = [generate(100_000 + i, "medium") for i in range(3)]
    k = 4
    outputs = []
    for i, s in enumerate(scenes):
        good = (_opt(s), 50)
        bad = ("not json", 3)
        outputs += [good] * k if i == 0 else [good, good, bad, bad]
    rows, samples, m = build_rows(scenes, outputs, k, n_keep=5)
    assert len(rows) == 3 and len(samples) == 5
    r0 = rows[0]
    assert set(r0) == {"prompt", "completions", "rewards"}
    assert r0["prompt"] == [{"role": "user", "content": scenes[0].to_prompt()}]
    assert r0["completions"][0] == [{"role": "assistant", "content": outputs[0][0]}]
    assert r0["rewards"] == [1.0] * k
    assert rows[1]["rewards"] == [1.0, 1.0, -1.0, -1.0]
    assert m["n_completions"] == 12
    assert m["success_rate"] == pytest.approx(8 / 12)
    assert m["parse_rate"] == pytest.approx(8 / 12)
    assert m["frac_groups_with_spread"] == pytest.approx(2 / 3)
    assert m["mean_reward"] == pytest.approx((8 - 4) / 12)
    json.dumps(rows)  # serializable


def test_build_rows_rejects_wrong_count():
    s = [generate(100_000, "medium")]
    with pytest.raises(AssertionError):
        build_rows(s, [("x", 1)] * 3, 4)


def test_trainer_summary_and_final_adapter(tmp_path):
    log = tmp_path / "train.log"
    log.write_text("noise\n{'loss': '0.12', 'kl': '0.003', 'epoch': '0.5'}\n"
                   "{'loss': '0.10', 'kl': '0.004', 'epoch': '1'}\n{'train_runtime': '30.1', 'train_loss': '0.11'}\n")
    s = trainer_summary(log)
    assert s["loss"] == 0.10 and s["kl"] == 0.004 and s["train_loss"] == 0.11 and s["n_logged_steps"] == 2
    assert final_adapter(tmp_path) is None
    for n in (5, 12):
        d = tmp_path / f"checkpoint-{n}"
        d.mkdir()
        (d / "adapter_config.json").write_text("{}")
    assert final_adapter(tmp_path).name == "checkpoint-12"


def test_curriculum_schedule():
    from training.grpo_loop import curriculum
    assert curriculum("medium:2,hard:3") == ["medium"] * 2 + ["hard"] * 3
    with pytest.raises(ValueError):
        curriculum("heldout:2")


def test_drop_unparseable_keeps_metrics_over_all():
    scenes = [generate(100_000 + i, "medium") for i in range(2)]
    good = (_opt(scenes[0]), 50)
    outputs = [good, ("junk", 2), good, ("junk", 2)] + [("junk", 2)] * 4
    rows, _, m = build_rows(scenes, outputs, 4, drop_unparseable=True)
    assert len(rows) == 1 and rows[0]["rewards"] == [1.0, 1.0]  # scene 1 had no valid plan
    assert m["n_completions"] == 8 and m["parse_rate"] == pytest.approx(2 / 8)
    assert m["n_train_completions"] == 2 and m["n_groups_sampled"] == 2


def test_keep_step_errors_keeps_wrong_key_push_but_drops_junk():
    from training.grpo_rollouts import is_step_schema_error
    s = generate(100_000, "medium")
    good = (_opt(s), 50)
    wrong_key = ('{"plan":[{"op":"push","obj":"red_cube","target":"left"}]}', 20)
    outputs = [good, wrong_key, ("junk", 2), ('{"plan":[{"op":"grasp","obj":"x"}],"a":1}', 9)]
    rows, _, m = build_rows([s], outputs, 4, drop_unparseable=True, keep_step_errors=True)
    assert rows[0]["rewards"] == [1.0, -1.0]
    assert [c[0]["content"] for c in rows[0]["completions"]] == [good[0], wrong_key[0]]
    assert is_step_schema_error("unparseable: step 0: keys for push must be ['obj', 'op', 'region']")
    assert not is_step_schema_error("unparseable: step 0 is not an object")
    assert not is_step_schema_error("unparseable: no JSON object found") and not is_step_schema_error(None)


def test_add_optimal_appends_plan_only_when_no_optimal_sample():
    from training.grpo_rollouts import optimal_completion
    s = generate(100_000, "medium")
    good = (_opt(s), 50)
    junk = ("junk", 2)
    rows, _, m = build_rows([s, s], [good, junk, junk, junk], 2, add_optimal=True)
    assert len(rows[0]["rewards"]) == 2  # already has an optimal success: nothing added
    assert rows[1]["completions"][-1][0]["content"] == optimal_completion(s) and rows[1]["rewards"] == [-1.0, -1.0, 1.0]
    assert m["n_optimal_added"] == 1 and m["n_completions"] == 4  # metrics count samples only

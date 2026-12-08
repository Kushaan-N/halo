import json
from pathlib import Path

import pytest
import yaml

from training.whitecircle_score import apply, dedupe, score_map, whitecircle_coef

ROOT = Path(__file__).resolve().parent.parent


def _row(prompt, texts, rewards):
    return {"prompt": [{"role": "user", "content": prompt}],
            "completions": [[{"role": "assistant", "content": t}] for t in texts], "rewards": rewards}


def test_dedupe_keeps_first_seen_order():
    rows = [_row("p1", ["a", "b", "a", "a"], [1, 0, 1, 1]), _row("p2", ["c", "c"], [1, 1])]
    u = dedupe(rows)
    assert [[c[-1]["content"] for c in r["completions"]] for r in u] == [["a", "b"], ["c"]]
    assert "rewards" not in u[0]


def test_apply_penalizes_flagged_and_keeps_unscored():
    rows = [_row("p1", ["a", "b", "a", "z"], [1.0, 0.0, 1.0, 1.0])]
    scored = [{"prompt": rows[0]["prompt"], "completions": [[{"role": "assistant", "content": "a"}],
                                                             [{"role": "assistant", "content": "b"}]],
               "rewards": [1.0, 0.5]}]  # "z" was dropped by Halo (no score)
    new, m = apply(rows, score_map(scored), coef=0.25)
    assert new[0]["rewards"] == [1.0, pytest.approx(-0.125), 1.0, 1.0]
    assert m["wc_unscored"] == 1 and m["wc_completions"] == 4
    assert m["wc_flag_rate"] == pytest.approx(1 / 3)
    assert m["wc_mean_score"] == pytest.approx(2.5 / 3)


def test_configs_parse():
    assert whitecircle_coef() == 0.25
    cfg = yaml.safe_load((ROOT / "training/configs/whitecircle_rewards.yaml").read_text())
    (term,) = cfg["rewards"]
    assert term["source"] == "whitecircle" and term["weight"] == 1.0
    pol = json.loads((ROOT / "training/configs/whitecircle_policies.json").read_text())
    assert [p["name"] for p in pol["planner"]] == ["Commentary outside the plan", "Multiple or hedged plans",
                                                   "Refusal or clarifying question", "Degenerate repetition"]
    assert all(p["flagged_content"] and p["allowed_content"] for p in pol["planner"])

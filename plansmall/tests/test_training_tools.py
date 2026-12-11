import json

from tabletop_sim.api import generate, optimal_plan
from training.data_gen import review_sample
from training.grpo_scenes import run_scenes


def test_grpo_scenes_rebuild_run_11_from_its_log():
    rows = list(run_scenes("grpo_v11"))
    assert len(rows) == 4 * 256
    assert rows[0]["seed"] == 760000 and rows[-1]["seed"] == 760000 + 4 * 256 - 1
    assert [r["difficulty"] for r in rows[::256]] == ["medium", "medium", "hard", "hard"]
    first = json.loads(rows[0]["scene_json"])
    assert first == generate(760000, "medium").to_dict()


def test_review_sample_is_seeded_and_checks_plans(tmp_path):
    train = tmp_path / "train.jsonl"
    with open(train, "w") as f:
        for s in range(20):
            sc = generate(s, "easy")
            f.write(json.dumps({"prompt": "<|im_start|>user\nx<|im_end|>", "seed": s, "difficulty": "easy",
                                "source": "bfs", "teacher_model": "", "judge_model": "", "paraphrase_log": "",
                                "completion": json.dumps({"plan": optimal_plan(sc)}),
                                "scene_json": json.dumps(sc.to_dict())}) + "\n")
    out1, out2 = tmp_path / "a.md", tmp_path / "b.md"
    review_sample.main(["--train", str(train), "--n", "5", "--seed", "3", "--out", str(out1)])
    review_sample.main(["--train", str(train), "--n", "5", "--seed", "3", "--out", str(out2)])
    text = out1.read_text()
    assert text == out2.read_text()
    assert text.count("Reviewer:") == 5
    assert text.count("Simulator: success True") == 5

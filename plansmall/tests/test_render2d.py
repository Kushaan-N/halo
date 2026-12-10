import json

import pytest

pytest.importorskip("PIL")

from PIL import Image
from tabletop_sim.api import DIFFICULTIES, execute, generate, optimal_plan
from space.render2d import BAD, GOAL_MISS, H, OK, W, render_frames, save_gif


def _border(img):
    return img.getpixel((3, 3))


def _stacked(seed):
    s = generate(seed, "hard")
    base = next(o.name for o in s.objects if o.on is None and any(p.on == o.name for p in s.objects))
    return s, base


@pytest.mark.parametrize("diff", DIFFICULTIES)
def test_optimal_plan_ends_in_success(diff):
    s = generate(3, diff)
    steps = optimal_plan(s)
    frames = render_frames(s, json.dumps({"plan": steps}))
    assert len(frames) == len(steps) + 1
    assert all(f.size == (W, H) for f in frames)
    assert _border(frames[-1]) == OK
    assert _border(frames[0]) != OK


def test_illegal_action_gets_red_frame():
    s, base = _stacked(1)
    text = json.dumps({"plan": [{"op": "move_to", "region": "left"}, {"op": "grasp", "obj": base}]})
    assert execute(s, text).n_illegal == 1
    frames = render_frames(s, text)
    assert len(frames) == 3
    assert _border(frames[-1]) == BAD
    assert _border(frames[-2]) != BAD


def test_unknown_object_is_illegal():
    s = generate(0, "easy")
    frames = render_frames(s, json.dumps({"plan": [{"op": "grasp", "obj": "no_such_cube"}]}))
    assert len(frames) == 2
    assert _border(frames[-1]) == BAD


def test_unparseable_output_is_one_red_frame():
    frames = render_frames(generate(0, "easy"), "I would grasp the red cube.")
    assert len(frames) == 1
    assert _border(frames[0]) == BAD


def test_unmet_goal_gets_gray_frame():
    frames = render_frames(generate(0, "medium"), json.dumps({"plan": []}))
    assert len(frames) == 2
    assert _border(frames[-1]) == GOAL_MISS


def test_gif_round_trip(tmp_path):
    s = generate(5, "hard")
    frames = render_frames(s, json.dumps({"plan": optimal_plan(s)}))
    path = tmp_path / "replay.gif"
    save_gif(frames, path)
    assert Image.open(path).n_frames == len(frames)

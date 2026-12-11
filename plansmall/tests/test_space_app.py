import pytest

pytest.importorskip("gradio")

from space import app
from tabletop_sim.api import execute, generate

SPLIT = "Fixed test set"


def test_filters_partition_the_scenes():
    total = app.scene_choices(SPLIT, "hard", "Base", 0, "All scenes")
    parts = [set(app.scene_choices(SPLIT, "hard", "Base", 0, k)) for k in app.FILTERS[1:]]
    assert len(total) == 500
    assert sum(len(p) for p in parts) == len(total)
    assert set().union(*parts) == set(total)


def test_winning_filter_matches_the_simulator():
    for s in app.scene_choices(SPLIT, "medium", "SFT", 1, "PlanSmall solves, other fails")[:20]:
        assert app._solved("PlanSmall", SPLIT, s, 1)
        assert not app._solved("SFT", SPLIT, s, 1)


def test_show_reports_the_simulator_verdict():
    s = app.scene_choices(SPLIT, "hard", "Base", 0, "PlanSmall solves, other fails")[0]
    out = app.show(SPLIT, "hard", "Base", "0", s)
    _, base_out, _, _ = app._samples("base")[(s, 0)]
    res = execute(generate(s, "hard"), base_out)
    assert out[7].startswith("**Success**")
    assert not out[3].startswith("**Success**")
    assert out[4] == base_out
    if res.n_illegal:
        assert res.first_error in out[3]
    assert out[2].startswith('<img src="data:image/gif;base64,')


def test_results_table_has_reported_headline():
    md = app.results_markdown()
    assert "| all | 0.241 +/- 0.004 | 0.546 +/- 0.008 | 0.876 +/- 0.002 |" in md
    assert "| all | 0.233 +/- 0.006 | 0.546 +/- 0.007 | 0.885 +/- 0.003 |" in md


def test_empty_filter_shows_message():
    out = app.show(SPLIT, "hard", "Base", "0", None)
    assert out[0] == "No scene matches this filter."
    assert len(out) == 9

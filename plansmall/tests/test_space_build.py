from pathlib import Path

import pytest

pytest.importorskip("gradio")

from space.app import RUNS
from space.build import build


def test_build_lays_out_a_runnable_space(tmp_path):
    out = tmp_path / "space"
    build(out)
    assert (out / "app.py").read_text() == Path("space/app.py").read_text()
    assert (out / "space" / "render2d.py").exists() and (out / "tabletop_sim" / "api.py").exists()
    for tag in {t for pair in RUNS.values() for t in pair}:
        assert (out / "results" / tag / "metrics.json").exists()
        assert (out / "results" / tag / "samples.jsonl.gz").exists()
    readme = (out / "README.md").read_text()
    assert readme.startswith("---\n") and "app_file: app.py" in readme
    assert "sdk_version: 6.33.0" in readme and "gradio==6.33.0" in (out / "requirements.txt").read_text()
    assert "White Circle Halo Competition" in readme


def test_build_replaces_an_old_folder(tmp_path):
    out = tmp_path / "space"
    out.mkdir()
    (out / "stale.txt").write_text("x")
    build(out)
    assert not (out / "stale.txt").exists()

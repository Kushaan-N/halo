import pytest

pytest.importorskip("markdown_it")
pytest.importorskip("PIL")

from space.build_static import build  # noqa: E402


def test_static_space_has_the_writeup_and_replays(tmp_path):
    out = tmp_path / "s"
    build(out, per_level=1)
    page = (out / "index.html").read_text(encoding="utf-8")
    assert "Team lead: @Kushaan-N" in page and "Platforms used" in page and "<table>" in page
    assert len(list((out / "replays").glob("*.gif"))) == 6
    assert "sdk: static" in (out / "README.md").read_text(encoding="utf-8")

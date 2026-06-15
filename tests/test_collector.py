import base64
import time
from pathlib import Path

from web.collector import collect_outputs


def _write(path: Path, content: bytes, mtime: float):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    import os
    os.utime(path, (mtime, mtime))


def test_collects_fresh_files_per_agent(tmp_path):
    since = time.time()
    fresh = since + 10
    stale = since - 10

    _write(tmp_path / "Content" / "topic.md", b"# research", fresh)
    _write(tmp_path / "Output" / "topic.md", b"# article", fresh)
    _write(tmp_path / "Output" / "topic-embedded.html", b"<!doctype html><p>x</p>", fresh)
    _write(tmp_path / "yuval" / "outputs" / "img.png", b"\x89PNGdata", fresh)
    _write(tmp_path / "guy" / "QA_Reports" / "r.md", b"# qa", fresh)
    # stale file must be ignored
    _write(tmp_path / "Content" / "old.md", b"# old", stale)

    result = collect_outputs(tmp_path, since)

    agents = {a["id"]: a for a in result["agents"]}
    assert agents["chen"]["content"] == "# research"
    assert agents["yael"]["content"] == "# article"
    assert agents["guy"]["content"] == "# qa"
    assert agents["yuval"]["type"] == "images"
    assert agents["yuval"]["images"][0].startswith("data:image/png;base64,")
    decoded = base64.b64decode(agents["yuval"]["images"][0].split(",", 1)[1])
    assert decoded == b"\x89PNGdata"
    assert result["final"]["html"] == "<!doctype html><p>x</p>"


def test_missing_outputs_marked_gracefully(tmp_path):
    since = time.time()
    result = collect_outputs(tmp_path, since)
    agents = {a["id"]: a for a in result["agents"]}
    assert agents["chen"]["content"] == "לא הופק תוצר"
    assert agents["yuval"]["images"] == []
    assert result["final"]["html"] is None


def test_embedded_html_preferred_over_plain(tmp_path):
    since = time.time()
    _write(tmp_path / "Output" / "topic.html", b"<p>plain</p>", since + 5)
    _write(tmp_path / "Output" / "topic-embedded.html", b"<p>embedded</p>", since + 1)
    result = collect_outputs(tmp_path, since)
    # embedded is preferred even though the plain file is newer
    assert result["final"]["html"] == "<p>embedded</p>"

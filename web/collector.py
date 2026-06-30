import base64
from pathlib import Path

NOT_PRODUCED = "לא הופק תוצר"


def _fresh_files(directory: Path, suffixes: tuple[str, ...], since_ts: float) -> list[Path]:
    """Return files in directory whose suffix matches and mtime > since_ts, newest first."""
    if not directory.is_dir():
        return []
    matches = [
        p
        for p in directory.iterdir()
        if p.is_file()
        and p.suffix.lower() in suffixes
        and p.stat().st_mtime > since_ts
    ]
    matches.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return matches


def _newest_text(directory: Path, suffixes: tuple[str, ...], since_ts: float) -> str | None:
    files = _fresh_files(directory, suffixes, since_ts)
    if not files:
        return None
    return files[0].read_text(encoding="utf-8")


def _img_to_data_uri(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def collect_outputs(root: Path, since_ts: float) -> dict:
    """Collect each agent's output produced after since_ts into a uniform structure."""
    root = Path(root)

    chen = _newest_text(root / "Content", (".md",), since_ts)
    yael = _newest_text(root / "Output", (".md",), since_ts)
    guy = _newest_text(root / "guy" / "QA_Reports", (".md",), since_ts)

    yuval_imgs = [
        _img_to_data_uri(p)
        for p in _fresh_files(root / "yuval" / "outputs", (".png",), since_ts)
    ]

    # Final article: prefer the self-contained embedded HTML.
    final_files = _fresh_files(root / "Output", (".html",), since_ts)
    embedded = next((p for p in final_files if p.stem.endswith("-embedded")), None)
    final_path = embedded or (final_files[0] if final_files else None)
    final_html = final_path.read_text(encoding="utf-8") if final_path else None

    return {
        "agents": [
            {"id": "chen", "name": "חן", "icon": "🔍", "type": "markdown",
             "content": chen or NOT_PRODUCED},
            {"id": "yael", "name": "יעל", "icon": "✍️", "type": "markdown",
             "content": yael or NOT_PRODUCED},
            {"id": "yuval", "name": "יובל", "icon": "🎨", "type": "images",
             "images": yuval_imgs},
            {"id": "guy", "name": "גיא", "icon": "✅", "type": "markdown",
             "content": guy or NOT_PRODUCED},
        ],
        "final": {"type": "html", "html": final_html},
    }

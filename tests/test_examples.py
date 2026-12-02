"""Public snapshot checks. Run from the snapshot root: python -m tests.test_examples"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emojifics.compose import compose, compose_text, cover_context, find, lookup
from emojifics.paths import DATA_DIR


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass

    assert compose(["shark", "water", "swimmer", "boat", "blood"]) == "🦈🌊🏊🚤🩸"
    assert (
        compose(["shark", "water", "swimmer", "boat", "blood"], classifier="movies")
        == "🦈🌊🏊🚤🩸🎥"
    )
    assert compose_text("a shark in the water, a swimmer, a boat, blood") == "🦈🌊🏊🚤🩸"
    assert compose(["be", "aye", "inn"]) == "🐝👁️🏨"
    assert "inn" not in cover_context("the inn was full")

    health = find("healthcare")
    assert health and health[0].kind == "cue"
    assert health[0].name == "healthcare" and health[0].key == "hospital"
    assert lookup("healthcare") is None
    waves = find("🌊")
    assert waves and waves[0].name == "wave" and waves[0].emoji == "🌊"
    assert lookup("🌊") is None
    movies = find("movie")
    assert movies and movies[0].kind == "classifier" and movies[0].name == "movies"
    assert movies[0].emoji == "🎥"
    assert all(hit.name != "blood" for hit in movies)
    assert find("spiderman")[0].name == "spider"
    assert find("spider-man")[0].name == "spider"

    for name in ("examples.csv", "review_posts.csv", "cover_slices.csv"):
        with (DATA_DIR / name).open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                tags = [t for t in (row.get("concepts") or "").split("|") if t]
                if tags:
                    assert compose(tags) == row["eg_word"], row.get("name")
                expected = [c for c in (row.get("cover") or "").split("|") if c]
                text = row.get("text") or ""
                if text and expected:
                    assert cover_context(text) == expected, row.get("title") or row.get("id")
                    assert compose_text(text) == row["eg_word"], row.get("title") or row.get("id")

    from emojifics.install import install

    with tempfile.TemporaryDirectory() as tmp:
        dest = install(tmp)
        signs = json.loads((dest / "signs.json").read_text(encoding="utf-8"))
        assert signs["signs"]["shark"]["emoji"] == "🦈"
        assert not any(dest.rglob("*.png"))

    found = subprocess.check_output(
        [sys.executable, "-m", "emojifics", "find", "healthcare"],
        cwd=ROOT,
        text=True,
    )
    assert found.splitlines()[0] == "cue\thealthcare\thospital\t🏥"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

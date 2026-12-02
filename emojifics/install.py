"""First-run: build the local pack onto disk.

Emoji binaries and fonts are NOT stored on GitHub. This command:

- creates a local pack directory outside git tracking
- default: gitignored `assets/set/` under the repo
- writes pack-manifest.json (created_at, recipe version, binaries are local)
- materializes Unicode chrome from recipes already in git
- if custom MIT recipes exist (Unicode-thin concepts), builds those locally
  from recipes — they are not committed

This command does NOT:

- download or clone a third-party pack before that repo has been reviewed
- generate title-look glyphs
- mass-assign any consumer catalog
"""

from __future__ import annotations

import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from emojifics.compose import (
    load_aboutness,
    load_classifiers,
    load_dark_humor,
    load_lexicon,
    verify_examples,
)
from emojifics.paths import (
    DEFAULT_PACK_DIR,
    PACK_ENV,
    pack_dir as resolve_pack_dir,
    recipe_version,
    require_recipes,
)

# Explicit non-goals — do not implement downloads or catalog writes.
FORBIDDEN_UPSTREAMS = ("fluentui-emoji", "twemoji", "noto-emoji", "NotoEmoj")


def _recipe_version() -> str:
    return recipe_version()


def _load_custom_recipes(path: Path | None = None) -> list[dict[str, str]]:
    path = path or (require_recipes() / "custom_recipes.csv")
    if not path.exists():
        return []
    rows: list[dict[str, str]] = []
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            concept = (row.get("concept") or "").strip()
            if not concept:
                continue
            rows.append({k: (v or "").strip() for k, v in row.items()})
    return rows


def _write_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def install(pack_dir: str | Path | None = None) -> Path:
    """Build the local pack. Returns the pack directory."""
    dest = resolve_pack_dir(pack_dir)
    dest.mkdir(parents=True, exist_ok=True)
    custom_dir = dest / "custom"
    custom_dir.mkdir(parents=True, exist_ok=True)

    recipe_version = _recipe_version()
    marks = load_classifiers()
    signs = load_lexicon()
    about = load_aboutness()
    examples = verify_examples()
    custom_recipes = _load_custom_recipes()

    chrome = {
        "grammar": "[depicting…][classifier?]",
        "note": (
            "EG word: picture vars in order, optional classifier last. "
            "Shown script is emoji-sized Unicode. hiero columns are parked. "
            "Binaries are local, not on GitHub."
        ),
        "classifiers": marks,
        "aboutness": [
            {"cue": cue, "concept": "|".join(concepts)} for cue, concepts in about
        ],
        "dark_humor": sorted(load_dark_humor()),
        "lexicon_emoji": {k: s.emoji for k, s in signs.items() if s.emoji},
        "lexicon_hiero": {k: s.hiero for k, s in signs.items() if s.hiero},
        "examples": examples,
    }
    _write_json(dest / "chrome.json", chrome)

    signs_export = {
        "recipe_version": recipe_version,
        "shown_script": "emoji",
        "note": (
            "Stable sign list for callers. Unicode interchange only. "
            "gardiner/hiero are parked. Not a shown script."
        ),
        "signs": {
            k: {
                "emoji": s.emoji,
                "role": s.role,
                "notes": s.notes,
                "gardiner": s.gardiner,
                "hiero": s.hiero,
            }
            for k, s in signs.items()
        },
    }
    _write_json(dest / "signs.json", signs_export)

    # Custom MIT pictographs (when Unicode is thin): built here from recipes,
    # never committed, never title-look, never a cloned third-party pack.
    custom_index: list[dict[str, str]] = []
    for row in custom_recipes:
        concept = row["concept"]
        sidecar = {
            "concept": concept,
            "recipe": row,
            "note": (
                "Custom MIT emoji slot. Built at install from recipes. "
                "Not a title-look glyph. Not a Fluent/Twemoji/Noto download."
            ),
        }
        _write_json(custom_dir / f"{concept}.json", sidecar)
        custom_index.append({"concept": concept, "file": f"custom/{concept}.json"})
    _write_json(
        custom_dir / "index.json",
        {
            "count": len(custom_index),
            "items": custom_index,
            "note": (
                "Empty until a Unicode-thin concept is added to "
                "data/custom_recipes.csv. Then re-run install; binaries stay local."
            ),
        },
    )

    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest = {
        "created_at": created_at,
        "recipe_version": recipe_version,
        "note": (
            "Emoji binaries are local; they are not stored on GitHub. "
            "Unicode strings are the chrome. Custom MIT emoji (when Unicode "
            "is thin) are built at install from recipes and are not committed."
        ),
        "pack_dir": str(dest),
        "binaries": "not warehoused; Unicode chrome; skins call art at display",
        "chrome": "unicode",
        "signs": "signs.json",
        "shown_script": "emoji",
        "skins": {
            "system": "OS color emoji font at display",
            "noto": "Noto Color Emoji webfont at display; not vendored",
            "twemoji": "Twemoji SVG via CDN at display (CC-BY 4.0); not vendored",
        },
        "third_party_packs": (
            "not downloaded; review any third-party repo before use"
        ),
        "title_look_glyphs": False,
    }
    _write_json(dest / "pack-manifest.json", manifest)

    # Refuse to have fetched known upstreams into the pack.
    for root, _dirs, files in os.walk(dest):
        joined = " ".join(files).lower() + " " + root.lower()
        for needle in FORBIDDEN_UPSTREAMS:
            if needle.lower() in joined:
                raise RuntimeError(
                    f"refusing pack content that looks like {needle}; "
                    "do not clone third-party emoji repos"
                )

    return dest


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        prog="python -m emojifics install",
        description="Build the local emoji pack from recipes in git.",
    )
    parser.add_argument(
        "--pack-dir",
        default=None,
        help=f"Override pack dir (default {DEFAULT_PACK_DIR} or ${PACK_ENV})",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    path = install(pack_dir=args.pack_dir)
    print(f"Pack ready: {path}")
    print("Unicode chrome + signs.json. Nothing was downloaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

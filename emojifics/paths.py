"""Repo-root, recipes, and default pack-path helpers."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from importlib.resources import as_file, files
from pathlib import Path

# emojifics/emojifics/paths.py -> repo root
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DEFAULT_PACK_DIR = REPO_ROOT / "assets" / "set"
PACK_ENV = "EMOJIFICS_PACK"
RECIPES_ENV = "EMOJIFICS_RECIPES"


def _env(primary: str, _compat: str | None = None) -> str | None:
    return os.environ.get(primary)


def recipes_resource():
    """Packaged recipes.json (wheel or editable install)."""
    return files("emojifics").joinpath("recipes.json")


def recipes_path(override: str | Path | None = None) -> Path:
    """Filesystem path to recipes.json."""
    if override:
        return Path(override).expanduser().resolve()
    env = _env(RECIPES_ENV)
    if env:
        return Path(env).expanduser().resolve()
    clone = DATA_DIR / "recipes.json"
    if clone.is_file():
        return clone
    with as_file(recipes_resource()) as path:
        return Path(path)


@lru_cache(maxsize=1)
def load_recipes_blob() -> dict:
    """One JSON blob: signs, aboutness, dark_humor, classifiers, recipe_version."""
    env = _env(RECIPES_ENV)
    if env:
        path = Path(env).expanduser().resolve()
        return json.loads(path.read_text(encoding="utf-8"))
    resource = recipes_resource()
    with as_file(resource) as path:
        return json.loads(Path(path).read_text(encoding="utf-8"))


def recipe_version() -> str:
    return str(load_recipes_blob().get("recipe_version") or "")


def require_recipes() -> Path:
    """Clone data/ dir (fixtures, custom_recipes). Runtime lexicon is recipes.json."""
    if not DATA_DIR.is_dir():
        raise FileNotFoundError(
            f"EG data missing at {DATA_DIR}. "
            "Clone the repo and run pip install -e . from the clone."
        )
    return DATA_DIR


def pack_dir(override: str | Path | None = None) -> Path:
    """Local pack directory (gitignored assets/set/ under the clone).

    Override with --pack-dir or EMOJIFICS_PACK.
    """
    if override:
        return Path(override).expanduser().resolve()
    env = _env(PACK_ENV)
    if env:
        return Path(env).expanduser().resolve()
    return DEFAULT_PACK_DIR

"""emojifics: context → picture vars (emoji-sized Unicode; Egyptian parked).

Recipes in git. Local pack built at install. Binaries are not stored on GitHub.
"""

from emojifics.compose import (
    FindHit,
    Sign,
    compose,
    compose_text,
    cover_context,
    dark_humor,
    find,
    load_classifiers,
    load_lexicon,
    lookup,
    scan_text,
)
from emojifics.layout import quadrat_groups
from emojifics.paths import pack_dir

__version__ = "0.3.0"

__all__ = [
    "FindHit",
    "Sign",
    "compose",
    "compose_text",
    "cover_context",
    "dark_humor",
    "find",
    "load_classifiers",
    "load_lexicon",
    "lookup",
    "quadrat_groups",
    "scan_text",
    "pack_dir",
    "__version__",
]

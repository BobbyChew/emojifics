"""Deterministic EG composer.

An Egyptian-style word — picture vars in order, optional classifier
last, variable length. Shown script is emoji (including Unicode
symbols at emoji size). script=hiero is parked.

No LLM. No image generation. Collisions are OK.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

from emojifics.paths import load_recipes_blob

Script = Literal["emoji", "hiero", "both"]

SCRIPTS = ("emoji", "hiero", "both")


@dataclass(frozen=True)
class Sign:
    concept: str
    emoji: str
    hiero: str = ""
    gardiner: str = ""
    role: str = "logogram"
    notes: str = ""

    def glyph(self, script: str) -> str:
        if script == "hiero":
            return self.hiero
        return self.emoji


# Native EG words (classifier last, no hyphen, no fixed width).
SHARK_WORD = "🦈🌊🏊🚤🩸"
SHARK_FILM = "🦈🌊🏊🚤🩸🎥"
FISH_HIERO = "𓆛𓈖𓊛"

# Closed-class / false-friend keys: do not fire in phrase scan.
PHRASE_SKIP = frozenset(
    {
        "no",
        "up",
        "down",
        "or",
        "so",
        "if",
        "ok",
        "check",
        "date",
        "party",
        "cool",
        "alien",  # lexicon is UFO, not immigration
        "fork",  # lexicon is cutlery, not a junction
        "hand",  # "on the other hand"
        "face",  # "face the"
        "head",  # "head of"
        "arm",  # "arm of"
        "foot",  # "foot of"
        "bat",  # baseball, not the animal
        "banned",  # 🈲 is tagged inventory, not the English word
        "sparkle",  # dingbat; sparkles already covers glitter prose
        "man",  # "one-man", not a depicting adult male
        "strike",  # "strikes again", not a punch
        "stop",  # "stop a ghost", not a stop sign
        "cut",  # "cut short", not scissors
        "collision",  # iceberg collision is not a boom
        "time",  # "at the time", not an alarm
        "person",  # "1,500 people", not a depicting adult
        "people",  # alias of person; same spray
        "world",  # "in a world where" / "the world's top", not the globe
        "fire",  # "fired upon" / "suppressive fire", not a flame
        "morning",  # "the next morning", not a sunrise
        "human",  # alias of person; "human remains" is not a depicting adult
        "present",  # "in the present", not a gift
        "visa",  # credit-card brand; "visa status" is the passport cue
        "rock",  # music / "rock the"; "throws a rock" is the stone cue
        "mine",  # "that's mine"; "abandoned mine" is the shaft cue
        "safe",  # "beaches safe"; "a safe" is the padlock cue
    }
)


def _is_phonogram(sign: Sign | None) -> bool:
    return bool(sign) and (sign.role or "").lower() == "phonogram"


def _skip_surface(key: str, signs: dict[str, Sign]) -> bool:
    """Closed-class skips, plus phonograms (tagged compose only)."""
    if key in PHRASE_SKIP:
        return True
    return _is_phonogram(signs.get(key))


def _recipes(path: Path | None = None) -> dict:
    if path is None:
        return load_recipes_blob()
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_classifiers(path: Path | None = None) -> dict[str, str]:
    """Classifier key → emoji mark."""
    blob = _recipes(path)
    marks = blob.get("classifiers") or {}
    return {str(k): str(v) for k, v in marks.items() if k and v}


def load_genre_marks(path: Path | None = None) -> dict[str, str]:
    return load_classifiers(path)


def _load_genre_marks(path: Path | None = None) -> dict[str, str]:
    return load_classifiers(path)


def _resolve_alias(concept: str, raw: dict, seen: set[str]) -> dict:
    if concept in seen:
        return {}
    seen.add(concept)
    row = raw.get(concept) or {}
    if not isinstance(row, dict):
        return {}
    target = (row.get("alias_of") or "").strip().lower()
    if not target:
        return dict(row)
    base = _resolve_alias(target, raw, seen)
    merged = dict(base)
    for key in ("role", "notes"):
        if row.get(key):
            merged[key] = row[key]
    return merged


def load_lexicon(path: Path | None = None) -> dict[str, Sign]:
    """concept → Sign. Aliases resolve via alias_of. Empty hiero copied from same-emoji primary."""
    raw = _recipes(path).get("signs") or {}
    signs: dict[str, Sign] = {}
    for concept, row in raw.items():
        key = (concept or "").strip().lower()
        if not key or key in signs:
            continue
        fields = _resolve_alias(key, raw, set())
        emoji = (fields.get("emoji") or "").strip()
        hiero = (fields.get("hiero") or "").strip()
        if not emoji and not hiero:
            continue
        signs[key] = Sign(
            concept=key,
            emoji=emoji,
            hiero=hiero,
            gardiner=(fields.get("gardiner") or "").strip(),
            role=(fields.get("role") or "").strip() or "logogram",
            notes=(fields.get("notes") or "").strip(),
        )
    by_emoji: dict[str, Sign] = {}
    for sign in signs.values():
        if sign.emoji and sign.hiero and sign.emoji not in by_emoji:
            by_emoji[sign.emoji] = sign
    filled: dict[str, Sign] = {}
    for key, sign in signs.items():
        if sign.hiero or not sign.emoji or sign.emoji not in by_emoji:
            filled[key] = sign
            continue
        src = by_emoji[sign.emoji]
        filled[key] = Sign(
            concept=sign.concept,
            emoji=sign.emoji,
            hiero=src.hiero,
            gardiner=sign.gardiner or src.gardiner,
            role=sign.role,
            notes=sign.notes,
        )
    return filled


def _load_lexicon(path: Path | None = None) -> dict[str, str]:
    """concept → emoji (install / old callers)."""
    return {k: v.emoji for k, v in load_lexicon(path).items() if v.emoji}


def lookup(concept: str, *, script: Script = "emoji") -> str | None:
    """Return the picture for one concept, or None.

    Exact sign key only. Cues are not keys; use ``find``.
    """
    key = (concept or "").strip().lower()
    if not key:
        return None
    sign = load_lexicon().get(key)
    if sign is None:
        return None
    if script == "both":
        parts = [p for p in (sign.emoji, sign.hiero) if p]
        return " / ".join(parts) if parts else None
    pic = sign.glyph("hiero" if script == "hiero" else "emoji")
    return pic or None


@dataclass(frozen=True)
class FindHit:
    """One dictionary hit from ``find``.

    ``kind`` is ``primary``, ``alias``, ``classifier``, ``cue``, ``note``, or
    ``emoji``. ``name`` is the English or the sign key that matched. ``key``
    is the primary, the classifier, or several keys joined with ``|`` when a
    cue emits a short word.
    """

    kind: str
    name: str
    key: str
    emoji: str


_FIND_KIND_ORDER = {
    "primary": 0,
    "alias": 1,
    "classifier": 2,
    "cue": 3,
    "note": 4,
    "emoji": 5,
}


def _fold_picture(pic: str) -> str:
    return (pic or "").replace("\ufe0f", "").replace("\ufe0e", "")


def _compact(text: str) -> str:
    return "".join(ch for ch in text.casefold() if ch.isalnum())


def _compact_prefix(query: str, key: str) -> bool:
    """True when ``key`` starts a longer compound such as spider in spiderman."""
    compact_q = _compact(query)
    compact_key = _compact(key)
    return (
        len(compact_key) >= 4
        and len(compact_q) > len(compact_key)
        and compact_q.startswith(compact_key)
    )


def _note_tokens(notes: str) -> set[str]:
    """Whole words in a note. Hyphenated compounds stay one token."""
    tokens: set[str] = set()
    for chunk in notes.replace("/", " ").split():
        token = chunk.strip(".,;:()[]\"'`“”‘’—").casefold()
        token = token.strip("-")
        if token:
            tokens.add(token)
    return tokens


def find(query: str) -> list[FindHit]:
    """Search primaries, aliases, classifiers, cues, notes, and emoji.

    ``lookup`` stays an exact sign key. ``healthcare`` is a cue: it shows
    up here and still returns ``None`` from ``lookup``. An emoji query
    returns every sign key that uses that picture, primary first.
    """
    raw_q = (query or "").strip()
    if not raw_q:
        return []
    folded = raw_q.casefold()
    picture_q = _fold_picture(raw_q)
    blob = _recipes()
    raw_signs = blob.get("signs") or {}
    signs = load_lexicon()
    alias_of: dict[str, str] = {}
    for concept, row in raw_signs.items():
        key = (concept or "").strip().lower()
        if not key or not isinstance(row, dict):
            continue
        target = (row.get("alias_of") or "").strip().lower()
        if target:
            alias_of[key] = target

    def resolved_primary(key: str) -> str:
        seen: set[str] = set()
        cur = key
        while cur in alias_of and cur not in seen:
            seen.add(cur)
            cur = alias_of[cur]
        return cur

    def picture_for(keys: Iterable[str]) -> str:
        parts: list[str] = []
        for key in keys:
            sign = signs.get(key)
            if sign and sign.emoji and sign.emoji not in parts:
                parts.append(sign.emoji)
        return "".join(parts)

    hits: list[tuple[int, int, int, str, FindHit]] = []
    seen: set[tuple[str, str, str]] = set()

    def add(exact: bool, kind: str, name: str, key: str, emoji: str) -> None:
        row_id = (kind, name, key)
        if row_id in seen or not emoji:
            return
        seen.add(row_id)
        hit = FindHit(kind, name, key, emoji)
        hits.append(
            (
                0 if exact else 1,
                _FIND_KIND_ORDER[kind],
                0 if name == key else 1,
                name,
                hit,
            )
        )

    want_picture = any(ord(ch) > 127 for ch in raw_q)
    if want_picture:
        for key, sign in signs.items():
            if not sign.emoji:
                continue
            if _fold_picture(sign.emoji) != picture_q and sign.emoji != raw_q:
                continue
            add(True, "emoji", key, resolved_primary(key), sign.emoji)

    if folded:
        for concept, row in raw_signs.items():
            key = (concept or "").strip().lower()
            if not key or not isinstance(row, dict) or key not in signs:
                continue
            primary = resolved_primary(key)
            emoji = signs[key].emoji
            kind = "alias" if key in alias_of else "primary"
            if key == folded:
                add(True, kind, key, primary, emoji)
                if kind == "primary":
                    for alias, target in alias_of.items():
                        if alias not in signs or resolved_primary(alias) != key:
                            continue
                        add(True, "alias", alias, key, signs[alias].emoji)
            elif len(folded) >= 3 and folded in key:
                add(False, kind, key, primary, emoji)
            elif _compact_prefix(folded, key):
                add(False, kind, key, primary, emoji)
            notes = (row.get("notes") or "").strip()
            if notes and key != folded and folded in _note_tokens(notes):
                add(False, "note", key, primary, emoji)

        for cue, seq in load_aboutness():
            keys = [k for k in seq if k in signs]
            if not keys:
                continue
            emoji = picture_for(keys)
            key_field = "|".join(keys)
            if cue == folded or (len(folded) >= 3 and folded in cue):
                add(cue == folded, "cue", cue, key_field, emoji)
            elif folded in keys:
                add(True, "cue", cue, key_field, emoji)

    for name, emoji in load_classifiers().items():
        key = (name or "").strip().lower()
        if not key or not emoji:
            continue
        label = key.replace("_", " ")
        exact = folded in {key, label}
        partial = (not exact) and len(folded) >= 3 and (
            folded in key or folded in label
        )
        if exact or partial:
            add(exact, "classifier", key, key, emoji)

    hits.sort()
    return [hit for _exact, _kind, _primary_first, _name, hit in hits]


def _unique_pictures(
    concepts: Iterable[str],
    signs: dict[str, Sign],
    script: str,
) -> list[str]:
    hits: list[str] = []
    seen_keys: set[str] = set()
    seen_pics: set[str] = set()
    for raw in concepts:
        key = (raw or "").strip().lower()
        if not key or key in seen_keys:
            continue
        seen_keys.add(key)
        sign = signs.get(key)
        if sign is None:
            continue
        pic = sign.glyph(script)
        if pic and pic not in seen_pics:
            seen_pics.add(pic)
            hits.append(pic)
    return hits


def compose(
    concepts: list[str],
    *,
    classifier: str | None = None,
    script: Script = "emoji",
    marks: dict[str, str] | None = None,
    lexicon: dict[str, Sign] | dict[str, str] | None = None,
) -> str:
    """Return a glyphic word.

    Depicting picture vars in order, optional classifier last. Shown
    ``script`` is emoji. ``hiero`` / ``both`` are parked.
    """
    if script not in SCRIPTS:
        raise ValueError(f"unknown script: {script!r}")

    classifiers = marks if marks is not None else load_classifiers()
    if lexicon is None:
        signs = load_lexicon()
    elif lexicon and isinstance(next(iter(lexicon.values()), None), Sign):
        signs = lexicon  # type: ignore[assignment]
    else:
        signs = {
            k: Sign(concept=k, emoji=v) if isinstance(v, str) else v
            for k, v in lexicon.items()
        }

    if script == "both":
        emoji_word = _compose_eg(
            concepts, classifier=classifier, script="emoji", classifiers=classifiers, signs=signs
        )
        hiero_word = _compose_eg(
            concepts, classifier=classifier, script="hiero", classifiers=classifiers, signs=signs
        )
        if not emoji_word and not hiero_word:
            raise ValueError(f"no picture vars for {concepts!r}")
        if not hiero_word or emoji_word == hiero_word:
            return emoji_word
        if not emoji_word:
            return hiero_word
        return f"{emoji_word} / {hiero_word}"

    word = _compose_eg(
        concepts, classifier=classifier, script=script, classifiers=classifiers, signs=signs
    )
    if not word:
        raise ValueError(f"no picture vars for {concepts!r} in script {script!r}")
    return word


def _compose_eg(
    concepts: list[str],
    *,
    classifier: str | None,
    script: str,
    classifiers: dict[str, str],
    signs: dict[str, Sign],
) -> str:
    hits = _unique_pictures(concepts, signs, script)
    mark = ""
    if classifier:
        key = classifier.strip()
        if key not in classifiers:
            raise ValueError(f"unknown classifier: {classifier!r}")
        if script == "hiero":
            # Film etc. have no Egyptian sign; don't invent one.
            csign = signs.get(key)
            mark = (csign.hiero if csign else "") or ""
        else:
            mark = classifiers[key]
        if mark:
            hits = hits + [mark]
    return "".join(hits)


def _normalize_phrase(text: str) -> str:
    text = re.sub(r"https?://\S+", " ", text)
    text = text.lower().replace("'", "")
    # "U.S." / "U.S.A." are the country, not the pronoun "us"
    text = re.sub(r"\bu\.s\.a\.?", " usa ", text)
    text = re.sub(r"\bu\.s\.", " usa ", text)
    # fiance / cafe: keep letters after stripping accents (NFKD)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return f" {text.strip()} "


# English surface forms only (not new concepts). Phrase scan, not lexicon fill.
_IRREGULAR_FORMS = {
    "hero": ("heroes",),
    "woman": ("women",),
    "man": ("men",),
    "person": ("people",),
    "child": ("children",),
    "country": ("countries",),
    "company": ("companies",),
    "sink": ("sank", "sunk"),
}


def _phrase_forms(key: str) -> list[str]:
    spaced = key.replace("_", " ")
    forms = [spaced]
    if "_" in key:
        forms.append(key.replace("_", "-"))
    if spaced.endswith("y") and len(spaced) > 3:
        forms.append(spaced[:-1] + "ies")
    elif not spaced.endswith("s"):
        forms.append(spaced + "s")
    forms.extend(_IRREGULAR_FORMS.get(key, ()))
    return forms


def _concept_seq(value: object) -> tuple[str, ...]:
    if isinstance(value, (list, tuple)):
        parts = value
    else:
        parts = str(value or "").split("|")
    return tuple(p.strip().lower() for p in parts if p and str(p).strip())


def load_aboutness(path: Path | None = None) -> list[tuple[str, tuple[str, ...]]]:
    """English that is about existing pictures (not new signs).

    A cue may name one concept or a short word (`lightning|exclamation`).
    """
    blob = _recipes(path)
    about = blob.get("aboutness") or {}
    rows: list[tuple[str, tuple[str, ...]]] = []
    if isinstance(about, dict):
        for cue, concept in about.items():
            c1 = (cue or "").strip().lower()
            seq = _concept_seq(concept)
            if c1 and seq:
                rows.append((c1, seq))
        return rows
    for row in about:
        if not isinstance(row, dict):
            continue
        cue = (row.get("cue") or "").strip().lower()
        seq = _concept_seq(row.get("concepts") or row.get("concept"))
        if cue and seq:
            rows.append((cue, seq))
    return rows


def load_dark_humor(path: Path | None = None) -> frozenset[str]:
    """Cues that get `dark_humor()` at cover time (skull first)."""
    raw = _recipes(path).get("dark_humor") or []
    if isinstance(raw, dict):
        raw = list(raw)
    return frozenset(str(c).strip().lower() for c in raw if str(c).strip())


def dark_humor(concepts: Iterable[str]) -> list[str]:
    """Inject skull before the thing. Closed grim joke, not a mood detector.

    Tagged compose stays honest: `compose(["airplane"])` is still just the
    plane. Covering calls this for cues listed in recipes `dark_humor`.
    """
    keys: list[str] = []
    seen: set[str] = set()
    for raw in concepts:
        key = (raw or "").strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        keys.append(key)
    if not keys:
        return ["skull"]
    if keys[0] == "skull":
        return keys
    return ["skull", *keys]


def _add_phrase_hits(
    found: list[tuple[int, int, tuple[str, ...], int]],
    hay: str,
    phrase: str,
    keys: str | Iterable[str],
) -> None:
    if len(phrase) < 3:
        return
    if isinstance(keys, str):
        seq = (keys,)
    else:
        seq = tuple(k for k in keys if k)
    if not seq:
        return
    needle = f" {phrase} "
    start = 0
    while True:
        i = hay.find(needle, start)
        if i < 0:
            return
        inner = i + 1
        found.append((inner, inner + len(phrase), seq, len(phrase)))
        start = i + 1


def _keys_from_spans(
    found: list[tuple[int, int, tuple[str, ...], int]],
    signs: dict[str, Sign],
) -> list[str]:
    found.sort(key=lambda row: (-row[3], row[0]))
    occupied: list[tuple[int, int]] = []
    kept: list[tuple[int, int, tuple[str, ...]]] = []
    for a, b, seq, _n in found:
        if any(a < e and b > s for s, e in occupied):
            continue
        occupied.append((a, b))
        kept.append((a, b, seq))
    kept.sort(key=lambda row: row[0])
    keys: list[str] = []
    seen_pic: set[str] = set()
    for _a, _b, seq in kept:
        for key in seq:
            sign = signs.get(key)
            if sign is None:
                continue
            pic = sign.emoji or sign.hiero
            if not pic or pic in seen_pic:
                continue
            seen_pic.add(pic)
            keys.append(key)
    return keys


def scan_text(text: str, *, signs: dict[str, Sign] | None = None) -> list[str]:
    """Lexicon keys whose surface forms appear in `text`. Not the coverer."""
    signs = signs if signs is not None else load_lexicon()
    hay = _normalize_phrase(text)
    found: list[tuple[int, int, tuple[str, ...], int]] = []
    for key in signs:
        if _skip_surface(key, signs):
            continue
        for phrase in _phrase_forms(key):
            _add_phrase_hits(found, hay, phrase, key)
    return _keys_from_spans(found, signs)


def cover_context(
    text: str,
    *,
    signs: dict[str, Sign] | None = None,
    about: list[tuple[str, tuple[str, ...]]] | None = None,
) -> list[str]:
    """What is this context, and which inventory pictures describe it?

    Not a word transcript. Aboutness can reach hospital for healthcare, etc.
    A cue may emit several pictures for one English span. Duplicate pictures
    dropped. Length is commensurate with the source. No five-cap. No pad.
    """
    signs = signs if signs is not None else load_lexicon()
    about = about if about is not None else load_aboutness()
    grim = load_dark_humor()
    hay = _normalize_phrase(text)
    found: list[tuple[int, int, tuple[str, ...], int]] = []
    for key in signs:
        if _skip_surface(key, signs):
            continue
        for phrase in _phrase_forms(key):
            _add_phrase_hits(found, hay, phrase, key)
    for cue, concepts in about:
        seq = tuple(
            c
            for c in concepts
            if c in signs and not _is_phonogram(signs.get(c))
        )
        if not seq:
            continue
        if cue in grim:
            seq = tuple(dark_humor(seq))
        needle = _normalize_phrase(cue).strip()
        _add_phrase_hits(found, hay, needle, seq)
    return _keys_from_spans(found, signs)


def compose_text(
    text: str,
    *,
    classifier: str | None = None,
    script: Script = "emoji",
    marks: dict[str, str] | None = None,
    lexicon: dict[str, Sign] | dict[str, str] | None = None,
) -> str:
    """Describe the context with inventory pictures, then compose."""
    if lexicon is None:
        signs: dict[str, Sign] = load_lexicon()
    elif lexicon and isinstance(next(iter(lexicon.values()), None), Sign):
        signs = lexicon  # type: ignore[assignment]
    else:
        signs = {
            k: Sign(concept=k, emoji=v) if isinstance(v, str) else v
            for k, v in lexicon.items()
        }
    concepts = cover_context(text, signs=signs)
    if not concepts:
        return ""
    return compose(
        concepts,
        classifier=classifier,
        script=script,
        marks=marks,
        lexicon=signs,
    )


def verify_examples() -> dict[str, str]:
    """Locked native words (classifier last, variable length)."""
    out: dict[str, str] = {}
    shark = compose(["shark", "water", "swimmer", "boat", "blood"])
    if shark != SHARK_WORD:
        raise ValueError(f"shark word: expected {SHARK_WORD!r}, got {shark!r}")
    out["shark"] = shark

    film = compose(["shark", "water", "swimmer", "boat", "blood"], classifier="movies")
    if film != SHARK_FILM:
        raise ValueError(f"shark film: expected {SHARK_FILM!r}, got {film!r}")
    out["shark_film"] = film

    fish = compose(["fish", "water", "boat"], script="hiero")
    if fish != FISH_HIERO:
        raise ValueError(f"fish hiero: expected {FISH_HIERO!r}, got {fish!r}")
    out["fish_hiero"] = fish

    phrase = compose_text("a shark in the water, a swimmer, a boat, blood")
    if phrase != SHARK_WORD:
        raise ValueError(f"phrase shark: expected {SHARK_WORD!r}, got {phrase!r}")
    out["phrase_shark"] = phrase
    return out


def print_examples() -> None:
    try:
        import sys

        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    for name, glyphic in verify_examples().items():
        print(f"{name}: {glyphic}")


if __name__ == "__main__":
    print_examples()

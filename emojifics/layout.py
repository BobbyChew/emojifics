"""Display layout for EG words.

The composed glyphic stays a linear Unicode string. Quadrats group
picture units at display time. Do not insert Egyptian format controls
(U+13430+) into emoji words.
"""

from __future__ import annotations

_REGIONAL = range(0x1F1E6, 0x1F1FF + 1)
_JOINERS = {0x200D, 0xFE0F, 0xFE0E, 0x20E3}
_TEXT_DEFAULT_SMP = frozenset(
    {
        0x1F004,
        0x1F170,
        0x1F171,
        0x1F17E,
        0x1F17F,
        0x1F202,
        0x1F21A,
        0x1F22F,
        0x1F237,
    }
)


def picture_units(text: str) -> list[str]:
    """Keep flag pairs and ZWJ sequences whole."""
    chars = list(text)
    units: list[str] = []
    i = 0
    while i < len(chars):
        o = ord(chars[i])
        if o in _REGIONAL and i + 1 < len(chars) and ord(chars[i + 1]) in _REGIONAL:
            units.append(chars[i] + chars[i + 1])
            i += 2
            continue
        chunk = chars[i]
        i += 1
        while i < len(chars) and ord(chars[i]) in _JOINERS:
            chunk += chars[i]
            i += 1
            if chunk.endswith("\u200d") and i < len(chars):
                chunk += chars[i]
                i += 1
        units.append(chunk)
    return units


def with_emoji_presentation(unit: str) -> str:
    """Force emoji-size color presentation for text-default dingbats (U+FE0F)."""
    if not unit or "\ufe0f" in unit or "\ufe0e" in unit:
        return unit
    o = ord(unit[0])
    if o in _REGIONAL:
        return unit
    if o in _TEXT_DEFAULT_SMP:
        return unit + "\uFE0F"
    if o >= 0x1F000:
        return unit
    if 0x203C <= o <= 0x3299:
        return unit + "\uFE0F"
    return unit


def quadrat_groups(units: list[str]) -> list[list[str]]:
    """Chunk picture units into pairs (virtual squares). Leftover 1 stays a cell."""
    clean = [u for u in units if (u or "").strip()]
    n = len(clean)
    if n == 0:
        return []
    out: list[list[str]] = []
    i = 0
    while i < n:
        if n - i == 3:
            out.append(clean[i : i + 2])
            i += 2
            continue
        take = 2 if n - i >= 2 else 1
        out.append(clean[i : i + take])
        i += take
    return out

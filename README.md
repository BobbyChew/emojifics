# emojifics

emojifics turns tags or a short text into an emoji-sized Unicode word. A word is depicting signs, then an optional classifier. Length follows the source. The pictures are Unicode, so a skin (the system font, or a CDN font at display) draws them. This repository does not ship emoji artwork.

See `data/grammar.md` for the word and `data/covering.md` for primaries, aliases, and cues.

## Install

```bash
pip install emojifics
```

From a checkout:

```bash
pip install -e .
python -m tests.test_examples
```

## Use

```python
from emojifics import compose, compose_text, find, lookup

compose(["shark", "water", "swimmer", "boat", "blood"])
# 🦈🌊🏊🚤🩸

compose(["shark", "water", "swimmer", "boat", "blood"], classifier="movies")
# 🦈🌊🏊🚤🩸🎥

compose_text("a shark in the water, a swimmer, a boat, blood")
# 🦈🌊🏊🚤🩸

lookup("healthcare")
# None  — a cue is not a sign key

find("healthcare")[0]
# cue  healthcare  hospital  🏥

find("🌊")[0].name
# wave
```

```bash
python -m emojifics compose shark water swimmer boat blood
python -m emojifics compose --text "a shark in the water, a swimmer, a boat, blood"
python -m emojifics find healthcare
python -m emojifics find 🌊
python -m emojifics lookup wave
```

`find` prints one hit per line: `kind`, `name`, `key`, picture. It matches primaries, aliases, classifiers, cues, whole words in notes, and emoji. A compound such as `spiderman` reaches the sign it starts with. `lookup` stays an exact sign key.

## Layout

- `emojifics/recipes.json` — signs, cues, classifiers
- `data/grammar.md` — word shape
- `data/covering.md` — how English reaches a picture
- `data/examples.csv` — tagged words
- `data/review_posts.csv` — short covering lines
- `data/cover_slices.csv` — covering slices and traps
- `schema.md` — glyphic fields

MIT license. Code and recipes are in git. Emoji binaries are not.

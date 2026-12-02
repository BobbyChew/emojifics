# Schema

This repo owns **glyphics** (composed sign sequences) and is the source of truth for the **local pack**. Prose captions belong to the caller, not EG.

A glyphic is **emoji-sized Unicode** (color emoji, dingbats, old keyboard-hidden signs). Same Egyptian-style word structure. Not a Middle Egyptian translator. `script=hiero` is parked.

Recipes (sign list, classifiers, grammar) stay in git. Fonts and emoji **binaries** are not stored on GitHub. `python -m emojifics install` builds the pack onto local disk (default: gitignored `assets/set/`): `chrome.json`, `signs.json`, `pack-manifest.json` with display-skin pointers. No cloned artwork.

Artwork EG may use: Unicode and system emoji, including symbols at emoji size. MIT-licensed emoji artwork is a good source once the grant is reviewed. No Apple/Google sheets. No Discord packs. No artwork in git.

## glyphic

A glyphic is an Egyptian-style **word**: depicting signs, then optional classifier(s). Variable length.

| Field | Type | Notes |
|-------|------|-------|
| signs | TEXT | Concatenated Unicode (emoji / symbols at emoji size), **linear**. Quadrats are display-only. Logograms in order, then mute classifier(s) if any. No required hyphen. No required width. |
| script | TEXT | `emoji` (shown). `hiero` / `both` exist in code and are parked. |
| caption | TEXT | Verbose description of the thing. **Owned by the caller.** This repo does not store or generate captions. |

Sign-list columns (recipes): `concept`, `role`, `emoji`, `gardiner`, `hiero` (Unicode). `gardiner` / `hiero` are parked. Extra symbols use notes prefix `symbol:`. `role=phonogram` is tagged compose only.

**Primaries, aliases, cues** (how English reaches a picture) are documented in `data/covering.md`. Short form: a primary owns the Unicode cell; an alias is another `signs` key with `alias_of`; a cue is `aboutness` English that covering scans but `lookup` does not. `find` searches keys, aliases, cues, notes, and emoji. A cue may emit several pictures. `dark_humor()` prepends skull for a closed cue list.

## Composition rule

Minimize while covering: picture vars for the context, no pad, no spray. Length is commensurate with the source (a tweet stays short; long-form with more facts is a longer word).

1. Resolve concept tags via the sign list (`emojifics/recipes.json`), **or** cover free text (`cover_context`: surface forms + aboutness cues → existing pictures; algorithm in `data/covering.md`). Do not treat a post or article as a keyword index.
2. Emit depicting signs in order, skipping duplicates, in the requested script (skip a script cell that is empty). Tagged input: exactly those vars, including `role=phonogram`. Cover: a minimal describing set; phonograms are skipped. No five-cap. No pad.
3. If a classifier is supplied, append it at the **end** as one more var (classifiers in `recipes.json`).

Deterministic. No LLM required. Collisions OK — glyphics describe, they do not uniquely identify.

A caller may serialize the same pictures differently. That shape is the caller’s, not this schema. EG itself has no required width, hyphen, or leading mark.

Review fixtures (`data/examples.csv`, `data/review_posts.csv`, `data/cover_slices.csv`) lock tagged words, cover posts, and the liked covering slice. The gallery at `python -m emojifics preview` composes them live (`#covering` is the slice); a stale flag means the csv no longer matches `compose()` / `cover_context()`.

## Spirit

- `🐟🌊🚤` — fish, water, boat
- `🦈🌊🏊🚤🩸` — shark, water, swimmer, boat, blood
- `🦈🌊🏊🚤🩸🎥` — same word, film classifier last
- `🚫👻🏙️⚡🔦` — modern depicting
- `🈲☎️☺️` — old / hidden Unicode at emoji size
- `🐝👁️🏨` — tagged phonograms only (`be`, `aye`, `inn`); cover never emits these keys

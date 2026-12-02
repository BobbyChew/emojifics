# Covering: primaries, aliases, cues

Readers: this is the **recipe graph** and the **cover algorithm**. Compose does not need an LLM. The tables in `emojifics/recipes.json` *are* the knowledge. Live counts live in that file (`recipe_version` today `0.3.27`). Grammar of the emitted word is `grammar.md`. Glyphic fields are `schema.md`.

## Three English kinds, one picture

A **picture** is one Unicode sign (shown emoji / symbol at emoji size; parked Gardiner/hiero on the same row). English reaches that picture in three ways:

| Kind | Where | Is it a lexicon key? | `lookup("…")` | `compose(["…"])` | `cover_context("…")` |
|------|--------|----------------------|---------------|------------------|----------------------|
| **Primary** | `signs` row with `emoji` (and optional `role`, `gardiner`, `hiero`, `notes`) | Yes | Yes | Yes | Yes, via the key’s surface forms |
| **Alias** | `signs` row with `alias_of` → another key | Yes | Yes | Yes | Yes, via *this* key’s surface forms (same picture) |
| **Cue** | `aboutness` map: phrase → one `signs` key, or a short `|`-separated word | **No** | **No** | **No** | Yes: the phrase in the haystack emits the **target key(s)** in order |

```
healthcare  ──cue──►  hospital  ──primary──►  🏥
water       ──alias─►  wave      ──primary──►  🌊
wave        ────────►  wave      ──primary──►  🌊
```

**Primary** = the main English name for the picture (`wave`, `hospital`).  
**Alias** = another *callable* name for the **same** picture (`water` → `wave`). Not a second emoji.  
**Cue** = English that is *about* a picture (or a short word of pictures) but must not become a sign (`healthcare` is not a hospital drawing; covering still wants 🏥). `dark_humor()` is a closed inject: listed cues get skull first (`flight delayed` → 💀✈️). It is not a mood detector. Tagged `compose(["airplane"])` stays the plane.

Do not add a new picture because English varied. That is a cue (or an alias). Add a picture when Unicode already has the thing (♿, 🔋), or a post has a load-bearing fact with **no** sign. Stretch pictures (🛢️ for a flotation barrel) stay empty.

## Recipe schema (the DB)

`emojifics/recipes.json` is one blob:

```json
{
  "recipe_version": "0.3.27",
  "classifiers": { "movies": "🎥" },
  "signs": {
    "wave": { "emoji": "🌊", "gardiner": "N35", "hiero": "𓈖", "notes": "ocean / water surface" },
    "ocean": { "alias_of": "wave" },
    "water": { "alias_of": "wave" },
    "hospital": { "emoji": "🏥" }
  },
  "aboutness": {
    "healthcare": "hospital",
    "tiger shark": "shark",
    "high voltage": "lightning|exclamation"
  },
  "dark_humor": ["flight delayed", "flight delay"]
}
```

```mermaid
erDiagram
    RECIPES ||--o{ SIGN : signs
    RECIPES ||--o{ CUE : aboutness
    RECIPES ||--o{ CLASSIFIER : classifiers
    SIGN ||--o| SIGN : alias_of
    SIGN ||--|| PICTURE : depicts
    CUE }o--|| SIGN : target

    RECIPES {
        string recipe_version
    }
    SIGN {
        string key PK
        string alias_of "empty on primary"
        string emoji "primary only"
        string role "logogram default"
        string notes
        string gardiner "parked"
        string hiero "parked"
    }
    CUE {
        string phrase PK
        string concepts "one key, or several in order"
    }
    CLASSIFIER {
        string key PK
        string emoji
    }
    PICTURE {
        string unicode
    }
```

| Object | Cardinality | Rule |
|--------|-------------|------|
| Primary → picture | 1 → 1 | One depicting Unicode cell. No second primary for the same emoji. |
| Alias → primary | many → 1 | `alias_of` chains resolve in `load_lexicon()` (`_resolve_alias`). Cycles drop. An alias may override `role` / `notes` only. |
| Cue → concept key(s) | many → 1..n | Targets must exist in `signs`. May be a primary **or** an alias (`seaside` → `sea` → same 🌊 as `wave`). One English span may emit a **short word** (`high voltage` → `lightning`, `exclamation`). Cover **emits the named targets in order**, not a rewritten primary. |
| Classifier | separate map | Mute mark appended last by tagged `compose(..., classifier=)`. Not a covering table. Some signs also have `role=classifier`. |

Pack export (`python -m emojifics install`): aliases are **flattened** into `signs.json` / `chrome.json` (`lexicon_emoji` includes every resolved key). Aboutness is copied as `{cue, concept}` rows. Runtime compose still reads the package blob, not the pack, unless the caller overrides.

## Which English belongs where

| If the English… | Put it as | Why |
|-----------------|-----------|-----|
| Is the usual name of the picture, and callers should tag it | Primary | `compose(["wave"])` |
| Is another usual name of the **same** picture (`ocean`, `swimmer`) | Alias | Tagged compose and surface scan both work |
| Is about the picture but would be a false sign if it were a key (`healthcare`, `medicare`) | Cue | `lookup` stays honest; cover still hits |
| Needs several pictures to describe the thing without the false friend (`bridal shower`, `jet ski`) | Cue to a short `|` word | One span, several pictures. Do not leave it empty |
| Is grammar / closed-class spray (`hand`, `present`, `one-man`’s `man`) | `PHRASE_SKIP` in `compose.py`, not a cue | Cover must not treat it as a picture |
| Stands for **sound**, not the object (`be` 🐝) | `role=phonogram` | Tagged compose only; cover skips |

Cues are **not** aliases with the picture omitted. An alias is a key. A cue is haystack English.

## Find

`lookup` is an exact sign key. `find` searches the same graph:

| Query | Hits |
|-------|------|
| `wave` | the primary, then aliases (`water`, `ocean`, `sea`) |
| `healthcare` | the cue. `lookup("healthcare")` stays `None` |
| `aquatic` | the shark note |
| `🌊` | every key that draws that picture, primary first |

`python -m emojifics find healthcare` prints `kind`, `name`, `key`, and the picture, one hit per line.

## Cover algorithm

`cover_context(text)` in `emojifics/compose.py`. Deterministic. No WordNet, no embeddings, no LLM at runtime.

```mermaid
flowchart TD
    T[raw text] --> N["_normalize_phrase"]
    N --> H["haystack with spaces"]
    H --> S["scan surface forms of every signs key"]
    H --> C["scan aboutness cue phrases"]
    S --> F["hit list: start, end, concept key, length"]
    C --> F
    F --> G["sort longest span first"]
    G --> O["drop overlapping spans"]
    O --> R["restore left-to-right order"]
    R --> U["drop duplicate pictures"]
    U --> K["concept keys"]
    K --> W["compose: pictures in order, optional classifier last"]
```

1. **Normalize.** Lowercase, strip URLs and combining marks, `U.S.` / `U.S.A.` → `usa`, keep `[a-z0-9]` runs as tokens, wrap in spaces.
2. **Surface scan.** For each `signs` key that is not `PHRASE_SKIP` and not `role=phonogram`, generate `_phrase_forms` (spacing, simple plurals, a small irregular list). Match as `" {phrase} "` in the haystack. The hit’s concept is **that key** (so `water` in prose emits `water`, which resolves to 🌊).
3. **Cue scan.** For each `aboutness` pair `(cue, concepts)`, keep concepts that are in the lexicon and not skipped. If the cue is listed in `dark_humor`, wrap with `dark_humor()` (skull first, then the thing). Match the cue the same way as a surface form. The hit occupies the **whole cue span** and emits the **sequence** (`healthcare` → `hospital`; `flight delayed` → `skull`, `airplane`).
4. **Greedy spans.** Sort hits by longer phrase first, then leftmost. Occupied character ranges cannot overlap. Then sort keepers by start index.
5. **Unique pictures.** Walk keepers in span order, then each sequence in order; skip if that key has no picture or the picture was already kept. Length follows distinct load-bearing pictures, not a five-count.

Do not leave a load-bearing thing empty when the inventory can describe it with a short word. False friends still must not steal the wrong picture (`bridal shower` is 👰🎁, not rain).

`scan_text` is step 2 only (helper). `compose_text` is `cover_context` then `compose`. Tagged `compose(concepts)` skips the haystack: it resolves each key through `load_lexicon()` (aliases included) and emits unique pictures in caller order.

Minimum cue / phrase length in the scanner is **3** characters (`_add_phrase_hits`). Prefer multiword cues (`quality care`, `law enforcement`).

## Worked row

Post says “quality care at the hospital.”

| Span | Kind | Emits | Picture |
|------|------|-------|---------|
| `hospital` | primary surface | `hospital` | 🏥 |
| `quality care` | cue | `doctor` | 🩺 |

`healthcare` is not in that sentence, so that cue does not fire. `lookup("quality care")` is still `None`.

## Cue seeds

Compose does not load a thesaurus or a model. A cue lands only when its target is already a sign, the cue is not itself a sign key, it is at least 3 characters, and the fixture replay still locks.

Do not clone CLDR, emojilib, Fluent, Twemoji, or Noto into this repository. Do not vendor emoji artwork.

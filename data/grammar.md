# Grammar

EG writes hieroglyphics: pictures of things, used the way Egyptian signs were used.

v1 **pictures** are emoji-sized Unicode (color emoji, dingbats, old keyboard-hidden signs). The **word** still follows Egyptian structure. Egyptian lineart is parked.

This is not a Middle Egyptian translator.

Recipes in git. Artwork (emoji packs) in a local pack after install. Use sources EG is allowed to use: Unicode interchange; **MIT and other keepable licenses** after review.

## Sign roles

The same sign can do different jobs, as in Egyptian:

| Role | Job | Spoken? |
|------|-----|---------|
| Logogram / pictogram | The picture is the word | Yes |
| Phonogram | The picture stands for sound (rebus). Tagged compose only; never cover. | Yes (sound) |
| Determinative / classifier | Mute class mark, usually last, names the kind of thing | No |

## Word

```
[depicting and/or phonetic signs…] [classifier(s)]
```

- Variable length. No required hyphen. No required leading mark.
- Compose is deterministic. No LLM required. Collisions OK.
- Default reading direction: left to right.
- Quadrats are a **display** grouping (pairs in virtual squares). The composed string stays linear Unicode. Do not insert Egyptian format controls (U+13430+) into emoji words.

## Picture vars

Visualize the context **minimally but comprehensively** through picture vars (each depicting sign is a slot whose value is a picture).

- Comprehensive: every load-bearing fact gets a picture if the list has one. Keep adjacency. No generic pad.
- Minimal: as few vars as will cover it. No required width. No spraying every match from a long phrase.
- Scale: cover length is commensurate with the source. A tweet is a few pictures. An article with more load-bearing facts is a longer word. Do not freeze tweet-width. Do not pad a long empty text.
- Tagged input: emit exactly the caller’s vars, in order.
- Free text: describe the context with inventory pictures (`cover_context`). Unusual-but-recognizable is fine. Do not only transcribe keys that happen to appear. A cue may fill several vars for one English span. Do not leave a thing empty when a short word can describe it. Primaries, aliases, and cues: `covering.md`.
- Classifier is an extra var at the end, optional.
- Phonograms are depicting vars that stand for sound. Callers tag them. Cover never picks them.

## Scripts

Shown compose is **emoji** (including Unicode symbols at emoji size). Old “banned” / keyboard-hidden signs belong here when they are Unicode RGI — keitai ideographs, text-default dingbats with U+FE0F.

`script=hiero` still exists in code. Gardiner/Unicode hieroglyph fields stay on signs in `recipes.json`. They are **not** a shown product surface. Do not invent a hieroglyph for “film camera.” Do not mix lineart into a shown emoji word.

## Sources

- Unicode / system emoji, including dingbats and keitai signs at emoji size.
- MIT-licensed emoji artwork is a **good** source.
- Review a third-party repository before it is cloned or vendored. No Apple/Google sheets. No Discord packs. No title-look drawings of logos, stills, or packages.
- Emoji binaries stay off git.

## Spirit (Egyptian order)

Depicting signs first. Classifier last, if present.

| context | EG word |
|---------|---------|
| fish, water, boat | `🐟🌊🚤` |
| shark, water, swimmer, boat, blood | `🦈🌊🏊🚤🩸` |
| same, classified as film | `🦈🌊🏊🚤🩸🎥` |
| prohibition, ghost, city, lightning, flashlight | `🚫👻🏙️⚡🔦` |
| ship, iceberg, wave, down, cold | `🚢🧊🌊⬇️🥶` |
| banned, old phone, white smile | `🈲☎️☺️` |
| be, aye, inn (tagged phonograms) | `🐝👁️🏨` |

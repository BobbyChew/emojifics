# assets/set

Local pack. Built by `python -m emojifics install`. Binaries stay on local disk and are gitignored.

Install writes `pack-manifest.json`, Unicode chrome, and `signs.json`. It does not warehouse emoji PNG or SVG files. A display skin (system font, Noto, Twemoji) draws the same codepoints at preview time when a caller asks for that skin. Shown pictures are emoji-sized Unicode.

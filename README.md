# Ostsatz

Two open-source type families inspired by East German print and television
design. Both are original drawings. Each covers the same 287 characters,
including German umlauts, ß, ẞ, quotation marks, arrows and tabular digits.

[![Wegweiser in a station sign and Bildfunk in a TV listing](Ostsatz.png)](Ostsatz.pdf)

[View the specimen (PDF)](Ostsatz.pdf) · [Download the project (ZIP)](https://github.com/jfilter/ostsatz/archive/refs/heads/main.zip)

To try the fonts, unpack the ZIP and open [index.html](index.html) locally.
Type a line and switch between families to compare it. The preview loads
the fonts from the adjacent `fonts` folder and works offline.

## Fonts

Install a TTF file on your computer or use WOFF2 on the web. The variable
edition of Wegweiser has its own family name in the font menu, so it can
be installed alongside the static weights.

| Family | Weight | Desktop | Web |
| --- | --- | --- | --- |
| Ostsatz Wegweiser | Variable 400–700 | [TTF](fonts/OstsatzWegweiser-Variable.ttf) | [WOFF2](fonts/OstsatzWegweiser-Variable.woff2) |
| Ostsatz Wegweiser | Regular 400 | [TTF](fonts/OstsatzWegweiser-Regular.ttf) | [WOFF2](fonts/OstsatzWegweiser-Regular.woff2) |
| Ostsatz Wegweiser | Medium 500 | [TTF](fonts/OstsatzWegweiser-Medium.ttf) | [WOFF2](fonts/OstsatzWegweiser-Medium.woff2) |
| Ostsatz Wegweiser | Bold 700 | [TTF](fonts/OstsatzWegweiser-Bold.ttf) | [WOFF2](fonts/OstsatzWegweiser-Bold.woff2) |
| Ostsatz Bildfunk | Regular 400 | [TTF](fonts/OstsatzBildfunk-Regular.ttf) | [WOFF2](fonts/OstsatzBildfunk-Regular.woff2) |

## Design

**Wegweiser** means signpost. This sans serif has a single-storey *g*,
a curved foot on the lowercase *l* and a compact lowercase alphabet.
Gert Wunderlich’s Maxima was a reference. Historical specimens are available
in Typoart’s [1971 catalogue](https://d-nb.info/1382696493) and
[1985 phototypesetting catalogue](https://d-nb.info/1382696477).

**Bildfunk** takes its cue from [Axel Bertram’s work on Videtur for East
German television](https://ilovetypography.com/2013/04/06/socialist-tv-typeface-videtur-finally-freed/).
The letters have short serifs and a two-storey *g*. They are drawn on a
20-cell grid per em and exported as scalable outlines. Try 20, 40 or 60 px
at normal zoom to see the grid clearly.

## Edit and build

The editable sources are the two Wegweiser masters in the
[designspace](sources/OstsatzWegweiser.designspace) and the
[Bildfunk master](sources/OstsatzBildfunk-Regular.ufo).
Keep corresponding points in the same order across the Wegweiser masters.
The build uses no scans or third-party fonts.

With Python 3.12 and uv, run these commands from the repository root.

```sh
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python build.py
.venv/bin/python specimen.py
.venv/bin/python -m unittest -v test_fonts
```

The default build compiles the UFOs into `fonts/`. The specimen script
uses those binaries to render the PDF and the image above.

**Regenerating sources overwrites all three UFO masters and the designspace.**
Save any manual edits first. To change the drawings programmatically,
edit the relevant files and run `.venv/bin/python build.py --generate`
in place of the default build.

| Source | Contents |
| --- | --- |
| [draw.py](draw.py) and [symbols.py](symbols.py) | Wegweiser curves and symbols |
| [screen_letters.py](screen_letters.py) and [screen.py](screen.py) | Bildfunk bitmaps, accents and contour generation |
| [build.py](build.py) | Font metadata, Wegweiser kerning and exports |
| [test_fonts.py](test_fonts.py) | Character coverage, shaping, spacing, raster fidelity and variable font checks |

## License

Copyright (c) 2026, civico GmbH. The fonts and their sources are distributed
under the [SIL Open Font License 1.1](OFL.txt).

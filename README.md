# Ostsatz

Ostsatz is a collection of four original open-source typefaces inspired by
East German print, television, typewriters and computers.

[![Wegweiser, Bildfunk, Typenrad and Raster 80 in use](Ostsatz.png)](Ostsatz.pdf)

[Try the fonts](https://jfilter.github.io/ostsatz/) · [View the specimen (PDF)](Ostsatz.pdf) · [Download the project (ZIP)](https://github.com/jfilter/ostsatz/archive/refs/heads/main.zip)

To try the fonts, unpack the ZIP and open [index.html](index.html) locally.
Type a line and switch between families to compare it. [Compare Typenrad and Raster 80](https://jfilter.github.io/ostsatz/?schrift=typenrad)
with code, shell output or your own text. The offline preview loads the
fonts from the adjacent `fonts` folder.

**Looking for Ostsatz Terminal?** It is now available as
[Filter Mono](https://github.com/jfilter/filter-mono) with the same outlines
and spacing. Use the new family name and file URLs in your project.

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
| Ostsatz Typenrad | Regular 400 | [TTF](fonts/OstsatzTypenrad-Regular.ttf) | [WOFF2](fonts/OstsatzTypenrad-Regular.woff2) |
| Ostsatz Raster 80 | Regular 400 | [TTF](fonts/OstsatzRaster80-Regular.ttf) | [WOFF2](fonts/OstsatzRaster80-Regular.woff2) |

Wegweiser and Bildfunk each cover 287 characters. Typenrad and Raster 80
share 159 characters, including printable ASCII, German umlauts, ß, ẞ,
arrows and basic box-drawing and block characters.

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

**Typenrad** takes its angular curves from the Quadro 10/12 type wheel
shown in the [Erika 3004 accessory sheet](https://erika-electronic.de/downloads/historische_dokumente.pdf#page=2).
Look for the flat sides of the *o*, the bent arm of the *r* and the hook
at the foot of the *t*. The design builds on Ostsatz Terminal, retaining
its slashed zero and fixed width of 0.6 em.

**Raster 80** uses a 4 × 10 grid inspired by the 80-column mode
[documented in the KC 85 D004 manual](https://8bit-museum.de/scans/robotron/kc85-d004manual.pdf#page=18).
Letters occupy up to three columns and eight rows. The fourth column
separates adjacent letters. Each cell is 0.4 em wide. At 20 px, 80 characters
span 640 px in Raster 80 and 960 px in Typenrad. Try multiples of 10 px
to keep the pixel grid crisp.

## Edit and build

The editable sources are the two Wegweiser masters in the
[designspace](sources/OstsatzWegweiser.designspace) and individual UFOs for
[Bildfunk](sources/OstsatzBildfunk-Regular.ufo),
[Typenrad](sources/OstsatzTypenrad-Regular.ufo) and
[Raster 80](sources/OstsatzRaster80-Regular.ufo).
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

**Regenerating sources overwrites all five UFO masters and the designspace.**
Save any manual edits first. To change the drawings programmatically,
edit the relevant files and run `.venv/bin/python build.py --generate`
in place of the default build.

| Source | Contents |
| --- | --- |
| [draw.py](draw.py) and [symbols.py](symbols.py) | Wegweiser curves and symbols |
| [screen_letters.py](screen_letters.py) and [screen.py](screen.py) | Bildfunk bitmaps, accents and contour generation |
| [typenrad.py](typenrad.py) and [raster80.py](raster80.py) | Monospaced outlines, bitmap masks and terminal graphics |
| [build.py](build.py) | Font metadata, Wegweiser kerning and exports |
| [test_fonts.py](test_fonts.py) | Character coverage, shaping, spacing, raster fidelity and variable font checks |

## License

Copyright (c) 2026, civico GmbH. The fonts and their sources are distributed
under the [SIL Open Font License 1.1](OFL.txt).

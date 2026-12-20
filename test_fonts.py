"""Run against built static and variable binaries, including the web exports."""

import itertools
import unittest
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from string import ascii_letters, digits
from tempfile import TemporaryDirectory
from typing import ClassVar
from unittest.mock import patch

import pathops
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

import specimen
from build import (
    FAMILY,
    OUT,
    PIXEL_STEM,
    SCREEN,
    SCREEN_STEM,
    STEM,
    STYLES,
    TYPENRAD_STEM,
)
from raster80 import ART, BLOCK, BOX, grid
from screen import CELL, bitmaps, outline

PRINT_FAMILIES = ("Kraftwerk", "Stahlbau", "Mehrspur", "Register", "Lesesaal")


TECHNICAL = ("Messwarte", "Vorschub", "Leuchtpunkt", "Gravur", "Stellwerk", "Foyer")
# x-height, figure width and OS/2 width class.
DISPLAY = {
    "Zielfilm": (566, 502, 4),
    "Zuglauf": (504, 468, 3),
    "Dessau": (520, 588, 5),
    "Masche": (510, 620, 5),
    "Schlaghose": (540, 612, 5),
    "Blitzlicht": (566, 630, 5),
    "Welle": (555, 620, 5),
    "Antrieb": (550, 680, 6),
    "Solist": (496, 624, 5),
    "Tanzabend": (568, 672, 6),
    "Klause": (500, 554, 4),
    "Zwinger": (408, 760, 8),
    "Glanz": (510, 596, 5),
    "Duett": (490, 460, 3),
    "Fanfare": (520, 650, 6),
    "Luftsprung": (485, 525, 4),
    "Elfmeter": (550, 698, 6),
    "Rennbahn": (520, 628, 5),
    "Saison": (475, 342, 2),
    "Seebad": (522, 485, 3),
    "Flugplan": (540, 880, 8),
    "Reigen": (515, 610, 5),
    "Konfekt": (530, 650, 5),
    "Kiste": (520, 604, 4),
    "Fibel": (436, 520, 5),
    "Buchkunst": (470, 520, 5),
    "Export": (520, 588, 4),
    "Gegenstrom": (515, 560, 4),
    "Messzahl": (510, 546, 4),
    "Trickfilm": (535, 640, 5),
    "Leuchtreklame": (495, 636, 6),
    "Wertzeichen": (505, 650, 5),
    "Lichtspiel": (550, 412, 2),
    "Kaufhalle": (515, 610, 5),
    "Lausitz": (525, 538, 4),
}
WIDTHS = {"Eng": 3, "Regular": 5, "Breit": 7}


def shaping_font(font):
    binary = BytesIO()
    # HarfBuzz expects uncompressed sfnt tables, including for web font tests.
    flavor = font.flavor
    try:
        font.flavor = None
        font.save(binary)
    finally:
        font.flavor = flavor
    return hb.Font(hb.Face(binary.getvalue()))


def shaped(font, text, kerning=True):
    face = font if isinstance(font, hb.Font) else shaping_font(font)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(face, buf, {"kern": kerning})
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


class Typeface(unittest.TestCase):
    def font(self, style, ext="ttf"):
        return TTFont(OUT / f"{STEM}-{style}.{ext}")

    def test_formats(self):
        names = set()
        for style in [*STYLES, "Variable"]:
            desktop = self.font(style)
            web = self.font(style, "woff2")
            self.assertEqual(desktop.getBestCmap(), web.getBestCmap())
            self.assertEqual(desktop["hmtx"].metrics, web["hmtx"].metrics)
            for f in (desktop, web):
                self.assertEqual(f["OS/2"].fsType, 0)
                self.assertEqual(f["OS/2"].usWeightClass, STYLES.get(style, 400))
                self.assertIn("Open Font License", f["name"].getDebugName(13))
                self.assertEqual("fvar" in f, style == "Variable")
                self.assertIn("GPOS", f)
                self.assertNotIn("DSIG", f)
            self.assertNotIn(desktop["name"].getDebugName(6), names)
            names.add(desktop["name"].getDebugName(6))

    def test_names(self):
        for ext in ("ttf", "woff2"):
            ids = set()
            for stem, base, styles in [
                (STEM, FAMILY, [*STYLES, "Variable"]),
                (SCREEN_STEM, SCREEN, ["Regular"]),
                (TYPENRAD_STEM, "Ostsatz Typenrad", ["Regular"]),
                (PIXEL_STEM, "Ostsatz Raster 80", ["Regular"]),
                *((f"Ostsatz{n}", f"Ostsatz {n}", ["Regular"]) for n in PRINT_FAMILIES),
                *(
                    (f"Ostsatz{n}", f"Ostsatz {n}", list(WIDTHS) if n == "Gravur" else ["Regular"])
                    for n in (*TECHNICAL, *DISPLAY)
                ),
            ]:
                for style in styles:
                    names = TTFont(OUT / f"{stem}-{style}.{ext}")["name"]
                    family = base
                    if style == "Variable":
                        family += " Variable"
                    self.assertEqual(names.getBestFamilyName(), family)
                    self.assertEqual(
                        names.getBestSubFamilyName(), "Regular" if style == "Variable" else style
                    )
                    self.assertIn("civico GmbH", names.getDebugName(0))
                    self.assertNotIn(names.getDebugName(3), ids)
                    ids.add(names.getDebugName(3))

    def test_text(self):
        for style in STYLES:
            f = self.font(style)
            required = {*range(32, 127), *range(160, 256), *map(ord, "ẞ€„“”–—…←→↑↓")}
            self.assertFalse(required - f.getBestCmap().keys())
            text = "Übergröße „Zwölf“ – Straße, GRÜẞE 24,50 € →"
            self.assertTrue(all(i and advance > 0 for i, advance in shaped(f, text)))
            self.assertEqual(shaped(f, "äöü"), shaped(f, "a\u0308o\u0308u\u0308"))
            self.assertEqual(shaped(f, "\u0378")[0][0], 0)
            for pair in ("AV", "To", "ÄV"):
                self.assertLess(shaped(f, pair)[0][1], shaped(f, pair, False)[0][1])
            self.assertGreater(shaped(f, "(j")[0][1], shaped(f, "(j", False)[0][1])
            self.assertEqual(shaped(f, "nn"), shaped(f, "nn", False))
            self.assertEqual(len({adv for _, adv in shaped(f, "0123456789")}), 1)
            for ch in "ĺľ":
                self.assertEqual(f["glyf"][f.getBestCmap()[ord(ch)]].numberOfContours, 2)
            z = f["glyf"][f.getBestCmap()[ord("z")]]
            self.assertGreaterEqual(sum(x < 60 and y >= 375 for x, y in z.coordinates), 2)

    def test_clearance(self):
        for style in STYLES:
            font = self.font(style)
            glyphs = font.getGlyphSet()
            for pair in ("(ȷ", "[ȷ", "\\ȷ", "_ȷ", "f˜", "_j", "nn"):
                with self.subTest(style=style, pair=pair):
                    left, right = pathops.Path(), pathops.Path()
                    for c, path in zip(pair, (left, right)):
                        glyphs[font.getBestCmap()[ord(c)]].draw(path.getPen())
                    advance = shaped(font, pair)[0][1]
                    shifted = right.transform(translateX=advance)
                    overlap = pathops.op(left, shifted, pathops.PathOp.INTERSECTION)
                    self.assertEqual(overlap.area, 0)

    def test_weight_axis(self):
        f = self.font("Variable")
        (a,) = f["fvar"].axes
        self.assertEqual(
            (a.axisTag, a.minValue, a.defaultValue, a.maxValue), ("wght", 400, 400, 700)
        )
        self.assertEqual(
            [i.coordinates["wght"] for i in f["fvar"].instances], list(STYLES.values())
        )
        areas = []
        for weight in range(400, 701, 50):
            font = instantiateVariableFont(f, {"wght": weight})
            glyphs = font.getGlyphSet()
            for code, key in font.getBestCmap().items():
                if chr(code).isspace():
                    continue
                bounds = BoundsPen(glyphs)
                glyphs[key].draw(bounds)
                self.assertIsNotNone(bounds.bounds, key)
                self.assertGreaterEqual(bounds.bounds[1], font["hhea"].descent, key)
                self.assertLessEqual(bounds.bounds[3], font["hhea"].ascent, key)
            area = AreaPen(glyphs)
            glyphs[font.getBestCmap()[ord("o")]].draw(area)
            areas.append(abs(area.value))
            for style, expected in STYLES.items():
                if weight == expected:
                    self.assertEqual(
                        shaped(font, "TAV Äußere"), shaped(self.font(style), "TAV Äußere")
                    )
        self.assertTrue(all(a < b for a, b in itertools.pairwise(areas)))


class PrintFamilies(unittest.TestCase):
    def font(self, family, ext="ttf"):
        return TTFont(OUT / f"Ostsatz{family}-Regular.{ext}")

    def test_formats_and_coverage(self):
        required = set(self.font("Wegweiser").getBestCmap())
        self.assertEqual(len(required), 287)
        for family in PRINT_FAMILIES:
            desktop = self.font(family)
            web = self.font(family, "woff2")
            with self.subTest(family=family):
                self.assertEqual(set(desktop.getBestCmap()), required)
                self.assertEqual(web.getBestCmap(), desktop.getBestCmap())
                self.assertEqual(web["hmtx"].metrics, desktop["hmtx"].metrics)
                for f in (desktop, web):
                    self.assertEqual(f["name"].getDebugName(6), f"Ostsatz{family}-Regular")
                    self.assertIn("Open Font License", f["name"].getDebugName(13))
                    self.assertEqual(f["OS/2"].fsType, 0)
                    self.assertEqual(f["OS/2"].usWeightClass, 400)
                    self.assertNotIn("fvar", f)
                    self.assertEqual(f["OS/2"].sxHeight, f["glyf"]["x"].yMax)
                for code, key in desktop.getBestCmap().items():
                    g = desktop["glyf"][key]
                    self.assertEqual(g, web["glyf"][key], key)
                    self.assertGreater(desktop["hmtx"][key][0], 0, key)
                    if chr(code).isspace():
                        self.assertEqual(g.numberOfContours, 0, key)
                        continue
                    self.assertGreater(g.numberOfContours, 0, key)
                    self.assertTrue(
                        desktop["hhea"].descent <= g.yMin < g.yMax <= desktop["hhea"].ascent, key
                    )
                    self.assertLess(g.xMin, g.xMax, key)
                    start = 0
                    for end in g.endPtsOfContours:
                        self.assertGreaterEqual(len(set(g.coordinates[start : end + 1])), 3, key)
                        start = end + 1
                for c in "Ľľ":
                    hook = desktop["glyf"][desktop.getBestCmap()[ord(c)]]
                    self.assertLess(hook.yMax, 770, c)
                    self.assertEqual(hook.numberOfContours, 6 if family == "Mehrspur" else 2, c)

    def test_shaping(self):
        for family in PRINT_FAMILIES:
            with self.subTest(family=family):
                font = self.font(family)
                self.assertEqual(shaped(font, "äöü"), shaped(font, "a\u0308o\u0308u\u0308"))
                self.assertEqual(shaped(font, "\u0378")[0][0], 0)
                self.assertTrue(
                    all(gid and width > 0 for gid, width in shaped(font, "Grüße, ÖL – ẞ → 9 €"))
                )
                self.assertEqual(len({adv for _, adv in shaped(font, "0123456789")}), 1)
                for c in "äörkg":
                    lower, upper = [
                        font["glyf"][font.getBestCmap()[ord(k)]] for k in (c, c.upper())
                    ]
                    self.assertEqual(lower == upper, family in ("Stahlbau", "Mehrspur"))

    def test_designs(self):
        def width(name):
            return sum(
                advance for _, advance in shaped(self.font(name), "Zentrale Auskunft 06 73 42")
            )

        self.assertLess(width("Register"), 0.86 * width("Wegweiser"))
        self.assertGreater(width("Lesesaal"), 1.15 * width("Register"))
        self.assertEqual(self.font("Lesesaal")["glyf"]["g"].numberOfContours, 3)
        self.assertEqual(self.font("Register")["glyf"]["g"].numberOfContours, 2)
        self.assertEqual(self.font("Mehrspur")["glyf"]["O"].numberOfContours, 6)
        for family in ("Register", "Lesesaal"):
            f = self.font(family)
            self.assertLess(shaped(f, "To")[0][1], shaped(f, "To", False)[0][1])
            self.assertEqual(shaped(f, "nn"), shaped(f, "nn", False))
        for family in ("Kraftwerk", "Register"):
            font = ImageFont.truetype(OUT / f"Ostsatz{family}-Regular.ttf", 80)
            self.assertEqual(len({bytes(font.getmask(c)) for c in "Il1"}), 3)

    def test_clearance(self):
        for family in (*PRINT_FAMILIES, *DISPLAY):
            font = self.font(family)
            glyphs = font.getGlyphSet()
            pairs = ("AV", "ÄV", "To", "Ta", "fr", "f!", "(j", "nn", "rg", "f\\", "\\_")
            if family in ("Masche", "Schlaghose", "Blitzlicht"):
                pairs += ("ma", "sc", "ch", "he", "ßl", "Gl", "ro", "TZ", "tz", "Wo", "85", "Är")
            if family in ("Zielfilm", "Zuglauf", "Dessau"):
                pairs += (
                    "Lö",
                    "öß",
                    "ßn",
                    "Er",
                    "rf",
                    "Me",
                    "ng",
                    "E1",
                    "11",
                    "02",
                    "07",
                    "Tã",
                    "Tõ",
                )
            if family in DISPLAY:
                pairs += ("Rh", "Ko", "JU", "tt", "ÜG", "wo", "50", "ßl", "Fr", "Sc", "CC", "Fa")
            face = shaping_font(font)
            if family == "Fibel":
                lower = "abcdefghijklmnopqrstuvwxyzäöüß"
                pairs += tuple(a + b for a in lower for b in lower)
            for pair in pairs:
                with self.subTest(family=family, pair=pair):
                    left, right = pathops.Path(), pathops.Path()
                    run = shaped(face, pair)
                    self.assertEqual(len(run), 2)
                    for (gid, _), path in zip(run, (left, right)):
                        glyphs[font.getGlyphName(gid)].draw(path.getPen())
                    # Leave at least 25 units between the crossbar and the tilde.
                    margin = 25 if pair in ("Tã", "Tõ") else 0
                    shifted = right.transform(translateX=run[0][1] - margin)
                    overlap = pathops.op(left, shifted, pathops.PathOp.INTERSECTION)
                    if family == "Fibel" and (
                        pair in ("Rh", "Ko") or all(c.islower() for c in pair)
                    ):
                        # A single round join at one of the two handwriting levels.
                        height = (
                            310 if pair[0] in "bovwö" and pair[1] in "efhijklmnrtuxyzü" else 145
                        )
                        x1, y1, x2, y2 = overlap.bounds
                        self.assertAlmostEqual((y1 + y2) / 2, height, delta=2)
                        self.assertTrue(40 < x2 - x1 < 50 and 40 < y2 - y1 < 50)
                        self.assertTrue(1400 < overlap.area < 1600)
                    else:
                        self.assertEqual(overlap.area, 0)


class TechnicalFamilies(unittest.TestCase):
    # Repertoire size, cell width, top and bottom grid lines.
    instruments: ClassVar = {
        "Messwarte": (227, 640, 950, -250),
        "Vorschub": (165, 520, 900, -200),
        "Leuchtpunkt": (185, 600, 800, -200),
        "Stellwerk": (196, 1000, 800, -200),
    }

    def font(self, family, style="Regular", ext="ttf"):
        return TTFont(OUT / f"Ostsatz{family}-{style}.{ext}")

    def test_formats_and_coverage(self):
        for family in (*TECHNICAL, *DISPLAY):
            mono = family in self.instruments
            reference = self.font("Typenrad" if mono else "Wegweiser").getBestCmap()
            styles = {"Gravur": WIDTHS, "Buchkunst": ("Regular", "Italic")}
            for style in styles.get(family, ("Regular",)):
                with self.subTest(family=family, style=style):
                    font = self.font(family, style)
                    web = self.font(family, style, "woff2")
                    cm = font.getBestCmap()
                    self.assertTrue(reference.keys() <= cm.keys())
                    count = self.instruments[family][0] if mono else 287
                    self.assertEqual(len(cm), 373 if family == "Lausitz" else count)
                    self.assertEqual(cm, web.getBestCmap())
                    self.assertEqual(font["hmtx"].metrics, web["hmtx"].metrics)
                    for f in (font, web):
                        self.assertEqual(f["name"].getDebugName(6), f"Ostsatz{family}-{style}")
                        self.assertEqual(f["OS/2"].usWeightClass, 400)
                        width_class = DISPLAY[family][2] if family in DISPLAY else WIDTHS[style]
                        self.assertEqual(f["OS/2"].usWidthClass, width_class)
                        self.assertEqual(f["OS/2"].fsType, 0)
                        self.assertIn("Open Font License", f["name"].getDebugName(13))
                        self.assertEqual(f["post"].isFixedPitch, int(mono))
                        self.assertEqual("GPOS" in f, not mono)
                        self.assertEqual(f["head"].unitsPerEm, 1000)
                    for code, key in cm.items():
                        g = font["glyf"][key]
                        self.assertEqual(g, web["glyf"][key], key)
                        self.assertGreater(font["hmtx"][key][0], 0, key)
                        if chr(code).isspace():
                            self.assertEqual(g.numberOfContours, 0, key)
                            continue
                        self.assertGreater(g.numberOfContours, 0, key)
                        self.assertTrue(
                            font["hhea"].descent <= g.yMin < g.yMax <= font["hhea"].ascent, key
                        )
                        self.assertLess(g.xMin, g.xMax, key)
                    self.assertEqual(shaped(font, "äöü"), shaped(font, "a\u0308o\u0308u\u0308"))
                    self.assertTrue(
                        all(gid and adv > 0 for gid, adv in shaped(font, "Rücklauf 01 / 35 °C → ẞ"))
                    )
                    self.assertEqual(shaped(font, "\u0378")[0][0], 0)
                    self.assertEqual(len({adv for _, adv in shaped(font, "0123456789")}), 1)

    def test_display_families(self):
        word = "Rückfahrt Lößnig – Straße 16 →"
        samples = set()
        for family, (x_height, digit_width, _) in DISPLAY.items():
            f = self.font(family)
            with self.subTest(family=family):
                self.assertEqual(f["OS/2"].sCapHeight, 710)
                self.assertEqual(f["OS/2"].sxHeight, x_height)
                self.assertEqual({adv for _, adv in shaped(f, "0123456789")}, {digit_width})
                self.assertEqual(len(shaped(f, word)), len(word))
                self.assertTrue(all(gid and width > 0 for gid, width in shaped(f, word)))
                self.assertLess(shaped(f, "AV")[0][1], shaped(f, "AV", False)[0][1])
                self.assertEqual(shaped(f, "11"), shaped(f, "11", False))
                cmap = f.getBestCmap()
                self.assertNotEqual(f["glyf"][cmap[ord("a")]], f["glyf"][cmap[ord("A")]])
                self.assertNotEqual(f["hmtx"][cmap[ord("i")]][0], f["hmtx"][cmap[ord("W")]][0])
                mask = ImageFont.truetype(OUT / f"Ostsatz{family}-Regular.ttf", 80)
                self.assertEqual(len({bytes(mask.getmask(c)) for c in "0123456789"}), 10)
                samples.add(bytes(mask.getmask(word)))
        self.assertEqual(len(samples), 35)

    def test_buchkunst_text_pair(self):
        for ext in ("ttf", "woff2"):
            roman = self.font("Buchkunst", ext=ext)
            italic = self.font("Buchkunst", "Italic", ext)
            self.assertEqual(italic["name"].getBestFamilyName(), "Ostsatz Buchkunst")
            self.assertEqual(italic["name"].getBestSubFamilyName(), "Italic")
            self.assertEqual(italic["OS/2"].fsSelection & 65, 1)
            self.assertEqual(roman["OS/2"].fsSelection & 65, 64)
            self.assertEqual(italic["head"].macStyle & 2, 2)
            self.assertEqual(italic["post"].italicAngle, -11)
            for char in "ag":
                self.assertNotEqual(
                    italic["glyf"][char].coordinates, roman["glyf"][char].coordinates
                )
            self.assertLess(italic["glyf"]["f"].yMin, 0)
            self.assertEqual({adv for _, adv in shaped(italic, "0123456789")}, {520})

    def test_school_connections(self):
        for ext in ("ttf", "woff2"):
            face = self.font("Fibel", ext=ext)
            base = [shaped(face, c)[0] for c in "ol"]
            high = shaped(face, "ol")
            self.assertEqual([width for _, width in high], [width for _, width in base])
            self.assertTrue(all(h[0] != b[0] for h, b in zip(high, base)))
            self.assertEqual(shaped(face, "al"), [shaped(face, c)[0] for c in "al"])
            self.assertEqual(shaped(face, "öl"), shaped(face, "o\u0308l"))

    def test_lausitz_languages(self):
        text = "Budyšin Chóśebuz Łódź Żary Praha Москва Київ Мінск София"
        letters = "ĆČĚŁŃÓŘŠŚŹŽŔĹĄĘŻŚĆЁІЇЄҐЎ" + "".join(chr(i) for i in range(0x410, 0x430))
        for ext in ("ttf", "woff2"):
            face = self.font("Lausitz", ext=ext)
            self.assertTrue(all(gid and adv > 0 for gid, adv in shaped(face, text)))
            self.assertFalse(set(map(ord, letters + letters.lower())) - face.getBestCmap().keys())
            self.assertEqual(shaped(face, "Chóśebuz"), shaped(face, "Cho\u0301s\u0301ebuz"))
            self.assertEqual(shaped(face, "Ёї"), shaped(face, "Е\u0308і\u0308"))
        self.assertEqual(shaped(self.font("Export"), "Д")[0][0], 0)

    def test_instrument_digits_and_stencil(self):
        for ext in ("ttf", "woff2"):
            face = self.font("Messzahl", ext=ext)
            segments = [face["glyf"][face.getBestCmap()[ord(c)]].numberOfContours for c in digits]
            self.assertEqual(segments, [6, 2, 5, 5, 4, 5, 6, 3, 7, 6])
            self.assertGreater(
                self.font("Wertzeichen", ext=ext)["glyf"]["zero"].numberOfContours, 20
            )
            # Every closed contour of the cut stencil must be solid ink.
            for name in ("Export", "Buchkunst"):
                face = self.font(name, ext=ext)
                glyphs = face.getGlyphSet()
                holes = set()
                for code, key in face.getBestCmap().items():
                    path = pathops.Path()
                    glyphs[key].draw(path.getPen())
                    if any(not c.clockwise for c in path.contours):
                        holes.add(chr(code))
                if name == "Export":
                    self.assertEqual(holes, set())
                else:
                    self.assertTrue(set("AOB8") <= holes)

    def test_lettering_details(self):
        for name, angle in (("Luftsprung", -14), ("Flugplan", -14), ("Reigen", -23)):
            self.assertEqual(self.font(name)["post"].italicAngle, angle)
        for name, char, contours in (
            ("Rennbahn", "zero", 4),
            ("Konfekt", "o", 4),
            ("Glanz", "O", 4),
            ("Tanzabend", "U", 2),
        ):
            with self.subTest(family=name):
                self.assertEqual(self.font(name)["glyf"][char].numberOfContours, contours)
        self.assertGreater(self.font("Elfmeter")["glyf"]["w"].numberOfContours, 30)
        self.assertLess(self.font("Antrieb")["glyf"]["a"].yMin, -100)
        self.assertLess(self.font("Seebad")["glyf"]["Udieresis"].yMax, 800)

    def test_joining_letters(self):
        face = self.font("Zwinger")
        for char in "now":
            glyph = face["glyf"][char]
            self.assertEqual((glyph.xMin, glyph.xMax), (0, face["hmtx"][char][0]))
        face = self.font("Duett")
        glyph = face["glyf"]["t"]
        advance = shaped(face, "tt")[0][1]
        self.assertEqual(advance, glyph.xMax - glyph.xMin)
        self.assertLess(advance, shaped(face, "tt", False)[0][1])

    def test_fashion_details(self):
        def mask(family, char):
            font = ImageFont.truetype(OUT / f"Ostsatz{family}-Regular.ttf", 1000)
            pixels = font.getmask(char, mode="L")
            return Image.frombytes("L", pixels.size, bytes(pixels))

        # In Masche the sides of the o are much thicker than its hairlines.
        oval = mask("Masche", "o")
        w, h = oval.size
        across = sum(oval.getpixel((x, h // 2)) > 127 for x in range(w))
        down = sum(oval.getpixel((w // 2, y)) > 127 for y in range(h))
        self.assertGreater(down, 20)
        self.assertGreater(across, 4 * down)

        # The opening in Schlaghose sits well above the visual centre.
        oval = mask("Schlaghose", "o")
        w, h = oval.size
        middle = [oval.getpixel((w // 2, y)) for y in range(h)]
        opening = [y for y, ink in enumerate(middle) if ink < 128]
        self.assertGreater(len(opening), 80)
        self.assertLess(sum(opening) / len(opening), h * 0.44)
        self.assertLess(mask("Schlaghose", "·").height, mask("Schlaghose", "•").height)

        for fmt in ("ttf", "woff2"):
            f = self.font("Blitzlicht", ext=fmt)
            self.assertEqual(f["post"].italicAngle, -16)
            self.assertAlmostEqual(
                f["hhea"].caretSlopeRun / f["hhea"].caretSlopeRise, 0.287, places=3
            )
        # Check both complete stripes and the cut edges on solid stems.
        flash = self.font("Blitzlicht")
        for char in ascii_letters + digits:
            stripes = mask("Blitzlicht", char)
            bottom = flash["glyf"][flash.getBestCmap()[ord(char)]].yMin
            baseline = stripes.height + bottom
            for low, high in ((176, 202), (444, 470)):
                gap = stripes.crop((0, baseline - high, stripes.width, baseline - low))
                self.assertIsNone(gap.getbbox(), (char, low))
                if char in "Hh8":
                    for row in (baseline - high - 1, baseline - low):
                        ink = stripes.crop((0, row, stripes.width, row + 1))
                        self.assertIsNotNone(ink.getbbox(), (char, row))

    def test_instrument_cells(self):
        for family, (_, width, top, bottom) in self.instruments.items():
            f = self.font(family)
            with self.subTest(family=family):
                self.assertEqual({adv for adv, _ in f["hmtx"].metrics.values()}, {width})
                self.assertEqual((f["hhea"].ascent, f["hhea"].descent), (top, bottom))
                self.assertEqual(f["OS/2"].panose.bProportion, 9)
                cm = f.getBestCmap()
                for code, k in cm.items():
                    g = f["glyf"][k]
                    if not g.numberOfContours:
                        continue
                    # Diagonal rails overlap their neighbours at the tile corners.
                    extra = (
                        59
                        if family == "Stellwerk" and chr(code) in "╱╲╳\ue000\ue001\ue002\ue003"
                        else 0
                    )
                    self.assertTrue(-extra <= g.xMin < g.xMax <= width + extra, k)
                for a, b in ("0O", "I1", "B8", "S5", "ßẞ"):
                    self.assertNotEqual(f["glyf"][cm[ord(a)]], f["glyf"][cm[ord(b)]])
                if family != "Leuchtpunkt":
                    for c in "─█":
                        g = f["glyf"][cm[ord(c)]]
                        self.assertEqual((g.xMin, g.xMax), (0, width))
                    for c in "│█":
                        g = f["glyf"][cm[ord(c)]]
                        self.assertEqual((g.yMin, g.yMax), (bottom, top))

    def test_rails(self):
        f = self.font("Stellwerk")

        def edge(c, y):
            g = f["glyf"][f.getBestCmap()[ord(c)]]
            return sorted(x for x, h in g.coordinates if h == y)

        for right, left in (("╱", "╱"), ("\ue000", "\ue003")):
            self.assertEqual(edge(right, 800), [941, 1059])
            self.assertEqual(edge(left, -200), [-59, 59])
        for left, right in (("╲", "╲"), ("\ue001", "\ue002")):
            self.assertEqual(edge(left, 800), [-59, 59])
            self.assertEqual(edge(right, -200), [941, 1059])
        self.assertEqual(edge("─", 800), [])
        for family, chars in (("Messwarte", "╬╋┼"), ("Stellwerk", "┼⊕")):
            f = self.font(family)
            for c in chars:
                g = f["glyf"][f.getBestCmap()[ord(c)]]
                self.assertEqual(
                    (g.xMin, g.xMax, g.yMin, g.yMax),
                    (0, f["hhea"].advanceWidthMax, f["hhea"].descent, f["hhea"].ascent),
                )

    def test_lamps(self):
        f = self.font("Leuchtpunkt")
        self.assertEqual(sum(a for _, a in shaped(f, "LINIE 02 BEREIT   48 STK")), 14400)
        for code, k in f.getBestCmap().items():
            g = f["glyf"][k]
            if not g.numberOfContours:
                continue
            dots = set()
            start = 0
            for end in g.endPtsOfContours:
                x, y = zip(*g.coordinates[start : end + 1])
                self.assertEqual((max(x) - min(x), max(y) - min(y)), (80, 80))
                self.assertTrue(any(flag & 1 == 0 for flag in g.flags[start : end + 1]))
                self.assertIn(min(x), range(60, 461, 100))
                self.assertIn(min(y), range(0, 601, 100))
                dots.add((min(x), min(y)))
                start = end + 1
            self.assertEqual(len(dots), g.numberOfContours)
            if chr(code) == "█":
                self.assertEqual(len(dots), 35)
        self.assertEqual(f["glyf"]["A"], f["glyf"]["a"])

    def test_engraving_widths(self):
        lengths = []
        for style in WIDTHS:
            font = self.font("Gravur", style)
            lengths.append(sum(w for _, w in shaped(font, "Gebläse 03")))
            hyphen = font["glyf"][font.getBestCmap()[ord("-")]]
            self.assertEqual(hyphen.yMax - hyphen.yMin, 74)
            for char, strokes in (("|", 1), ("¦", 2)):
                bar = font["glyf"][font.getBestCmap()[ord(char)]]
                self.assertEqual(bar.numberOfContours, strokes)
                self.assertEqual(bar.xMax - bar.xMin, 74)
        self.assertLess(lengths[0], lengths[1])
        self.assertLess(lengths[1], lengths[2])


class Catalogue(unittest.TestCase):
    def test_groups_and_suggestions(self):
        ids, groups, options = set(), set(), []

        class Preview(HTMLParser):
            def handle_starttag(self, tag, attrs):
                fields = dict(attrs)
                if "id" in fields:
                    ids.add(fields["id"])
                if tag == "button" and "data-group" in fields:
                    groups.add(fields["data-group"])
                if tag == "input" and fields.get("name") == "family":
                    options.append(fields)

        parser = Preview()
        parser.feed(Path(__file__).with_name("index.html").read_text(encoding="utf-8"))
        parser.close()
        names = {
            "Wegweiser",
            "Bildfunk",
            "Typenrad",
            "Raster 80",
            *PRINT_FAMILIES,
            *TECHNICAL,
            *DISPLAY,
        }
        self.assertCountEqual([option["value"] for option in options], names)
        self.assertEqual({o["data-style"] for o in options}, groups - {"all", "new"})
        self.assertEqual(sum("data-new" in o for o in options), 11)
        slugs = {name.lower().replace(" ", "") for name in names}
        for option in options:
            key = option["id"]
            with self.subTest(family=key):
                self.assertEqual(key, option["value"].lower().replace(" ", ""))
                self.assertIn(key + "-reading", ids)
                self.assertIn(key + "-files", ids)
                related = option["data-similar"].split()
                self.assertEqual(len(related), 3)
                self.assertEqual(len(set(related)), 3)
                self.assertLessEqual(set(related), slugs - {key})


class Specimen(unittest.TestCase):
    def test_print_pages(self):
        pages = {}
        draw = specimen.line

        def record(pdf, x, top, text, size, style="Regular", *args, **kwargs):
            pages.setdefault(pdf.getPageNumber(), []).append((style, text))
            if style == "Zielfilm" and text in ("Zielfilm", "Lößnig"):
                # Ascenders, umlauts and descenders must clear both window edges.
                upper, lower = (130, 308) if text == "Zielfilm" else (319, 445)
                face = TTFont(specimen.PATHS[style])
                for c in text:
                    g = face["glyf"][face.getBestCmap()[ord(c)]]
                    self.assertGreater(top - size * g.yMax / 1000, upper + 6)
                    self.assertLess(top - size * g.yMin / 1000, lower - 6)
            draw(pdf, x, top, text, size, style, *args, **kwargs)

        with TemporaryDirectory() as tmp, patch.object(specimen, "ROOT", Path(tmp)):
            with patch.object(specimen, "line", record):
                specimen.main()
            self.assertTrue((Path(tmp) / "Ostsatz.pdf").read_bytes().startswith(b"%PDF-"))
            with Image.open(Path(tmp) / "Ostsatz.png") as cover:
                self.assertEqual(cover.size, (2160, 6120))
        self.assertEqual(set(pages), set(range(1, 51)))
        for number, family in enumerate((*PRINT_FAMILIES, *TECHNICAL, *DISPLAY), 5):
            lines = pages[number]
            self.assertIn(("Bold", f"Ostsatz {family}"), lines)
            self.assertIn(("Medium", f"{number:02} / 50"), lines)
            self.assertEqual(
                {style for style, _ in lines} & {*PRINT_FAMILIES, *TECHNICAL, *DISPLAY}, {family}
            )
        for style in ("GravurEng", "Gravur", "GravurBreit"):
            self.assertIn((style, "Gebläse 03"), pages[13])
        for number, family, phrase in (
            (16, "Zielfilm", "Lößnig"),
            (17, "Zuglauf", "Suhl - Meiningen"),
            (18, "Dessau", "E 11 002"),
            (19, "Masche", "masche"),
            (20, "Schlaghose", "Cord"),
            (21, "Blitzlicht", "BLITZLICHT"),
            (22, "Welle", "Die Bässe rollen"),
            (23, "Antrieb", "autokino"),
            (24, "Solist", "Jazz am Fluss"),
            (25, "Tanzabend", "TANZ IM MAI"),
            (26, "Klause", "Abendbrot"),
            (27, "Zwinger", "am kai"),
            (28, "Glanz", "KINO"),
            (29, "Duett", "violett"),
            (30, "Fanfare", "Farbe"),
            (31, "Luftsprung", "Gegenwind"),
            (32, "Elfmeter", "Tor am Abend"),
            (33, "Rennbahn", "START"),
            (34, "Saison", "Winterreisen"),
            (35, "Seebad", "KÜSTE"),
            (36, "Flugplan", "ABFLUG"),
            (37, "Reigen", "Zuckerguss"),
            (38, "Konfekt", "Bonbons"),
            (39, "Kiste", "BRAUSE"),
            (40, "Fibel", "Sonne und Wind"),
            (41, "Buchkunst", "Erstes Kapitel"),
            (42, "Export", "ROBOTRON"),
            (43, "Gegenstrom", "Krach im Hof"),
            (44, "Messzahl", "+012.805"),
            (45, "Trickfilm", "Kunterbunt"),
            (46, "Leuchtreklame", "Nachtpost"),
            (47, "Wertzeichen", "Fünfzig"),
            (48, "Lichtspiel", "BERLIN"),
            (49, "Kaufhalle", "Pflaumenkuchen"),
            (50, "Lausitz", "Budyšin"),
        ):
            self.assertIn((family, phrase), pages[number])
        self.assertIn(("BuchkunstItalic", "Im Lesegarten"), pages[41])
        self.assertIn(("Lausitz", "Читаем вместе"), pages[50])
        with self.assertRaisesRegex(ValueError, "missing glyphs"):
            specimen.shape("A\u0378", "Register", 12)
        with self.assertRaisesRegex(ValueError, "Outside the text area"):
            specimen.line(None, specimen.RIGHT, 100, "Too wide", 24, "Lesesaal")

    def test_missing_fonts(self):
        with TemporaryDirectory() as tmp, patch.object(specimen, "ROOT", Path(tmp)):
            paths = {
                name: Path(tmp) / f"{name}.ttf"
                for name in (*PRINT_FAMILIES, *TECHNICAL, *DISPLAY, "GravurEng", "GravurBreit")
            }
            with patch.dict(specimen.PATHS, paths), self.assertRaises(SystemExit) as exc:
                specimen.main()
            for path in paths.values():
                self.assertIn(path.name, str(exc.exception))
            self.assertFalse(list(Path(tmp).iterdir()))


class Bildfunk(unittest.TestCase):
    path = OUT / f"{SCREEN_STEM}-Regular.ttf"

    def test_formats_and_grid(self):
        desktop = TTFont(self.path)
        web = TTFont(self.path.with_suffix(".woff2"))
        self.assertEqual(desktop.getBestCmap(), web.getBestCmap())
        self.assertEqual(desktop["hmtx"].metrics, web["hmtx"].metrics)
        wegweiser = TTFont(OUT / f"{STEM}-Regular.ttf")
        self.assertEqual(set(wegweiser.getBestCmap()), set(desktop.getBestCmap()))
        for f in (desktop, web):
            self.assertEqual(f["OS/2"].fsType, 0)
            self.assertEqual(f["OS/2"].usWeightClass, 400)
            self.assertIn("Open Font License", f["name"].getDebugName(13))
            self.assertNotIn("fvar", f)
            for code, key in f.getBestCmap().items():
                with self.subTest(glyph=key):
                    width, bearing = f["hmtx"][key]
                    self.assertEqual(width % CELL, 0)
                    self.assertGreater(width, 0)
                    if chr(code).isspace():
                        continue
                    g = f["glyf"][key]
                    self.assertGreaterEqual(bearing, CELL)
                    self.assertLessEqual(g.xMax, width - CELL)
                    self.assertGreaterEqual(g.yMin, f["hhea"].descent)
                    self.assertLessEqual(g.yMax, f["hhea"].ascent)
                    self.assertTrue(all(x % CELL == y % CELL == 0 for x, y in g.coordinates))
        self.assertEqual(len({adv for _, adv in shaped(desktop, "0123456789")}), 1)
        self.assertEqual(shaped(desktop, "äöü"), shaped(desktop, "a\u0308o\u0308u\u0308"))
        self.assertTrue(all(gid for gid, _ in shaped(desktop, "Grüße aus Weißensee – 14 °C → ẞ")))

    def test_pixels(self):
        for scale in (1, 2, 3):
            font = ImageFont.truetype(self.path, 20 * scale)
            for c, (top, rows) in bitmaps().items():
                if len(c) != 1:
                    continue
                with self.subTest(scale=scale, char=c):
                    grid = Image.new("L", (len(rows[0]) + 2, 24))
                    for y, row in enumerate(rows):
                        for x, pixel in enumerate(row):
                            if pixel == "#":
                                grid.putpixel((x + 1, 19 - top + y), 255)
                    image = Image.new("L", (grid.width * scale, grid.height * scale))
                    ImageDraw.Draw(image).text((0, 19 * scale), c, font=font, anchor="ls", fill=255)
                    expected = grid.resize(image.size, Image.Resampling.NEAREST)
                    self.assertTrue(image == expected, f"Raster mismatch at {scale * 20}px for {c}")

    def test_invalid_bitmap(self):
        from ufoLib2 import Font

        for rows in [("##", "#"), ("##", "X.")]:
            with self.assertRaisesRegex(ValueError, "test row 1"):
                outline(Font().newGlyph("test"), 2, rows)


class Monospaced(unittest.TestCase):
    faces = ((TYPENRAD_STEM, 600, 900, -300), (PIXEL_STEM, 400, 800, -200))

    def test_cells(self):
        required = set(range(32, 127)) | set(map(ord, "ÄÖÜẞäöüß€→←↑↓✓─│┌┐└┘├┤┬┴┼▀▄█▌▐"))
        charset = set(TTFont(OUT / f"{TYPENRAD_STEM}-Regular.ttf").getBestCmap())
        self.assertFalse(required - charset)
        self.assertEqual(len(charset), 159)
        for stem, width, top, bottom in self.faces:
            for ext in ("ttf", "woff2"):
                with self.subTest(family=stem, format=ext):
                    font = TTFont(OUT / f"{stem}-Regular.{ext}")
                    self.assertEqual(set(font.getBestCmap()), charset)
                    self.assertEqual(font["head"].unitsPerEm, 1000)
                    self.assertEqual(font["OS/2"].fsType, 0)
                    self.assertIn("Open Font License", font["name"].getDebugName(13))
                    self.assertEqual(font["post"].isFixedPitch, 1)
                    self.assertEqual(font["OS/2"].panose.bProportion, 9)
                    self.assertEqual(font["OS/2"].xAvgCharWidth, width)
                    self.assertEqual({adv for adv, _ in font["hmtx"].metrics.values()}, {width})
                    self.assertEqual((font["hhea"].ascent, font["hhea"].descent), (top, bottom))
                    for code, key in font.getBestCmap().items():
                        g = font["glyf"][key]
                        if chr(code).isspace():
                            self.assertEqual(g.numberOfContours, 0)
                            continue
                        self.assertGreater(g.numberOfContours, 0, key)
                        self.assertTrue(0 <= g.xMin < g.xMax <= width, key)
                        self.assertTrue(bottom <= g.yMin < g.yMax <= top, key)
                    for ch in "─█":
                        g = font["glyf"][font.getBestCmap()[ord(ch)]]
                        self.assertEqual((g.xMin, g.xMax), (0, width))
                    for ch in "│█":
                        g = font["glyf"][font.getBestCmap()[ord(ch)]]
                        self.assertEqual((g.yMin, g.yMax), (bottom, top))

    def test_code_and_identifiers(self):
        line = 'if (O0[i] !== null) { log("Grüße"); } // ✓'
        for stem, width, _, _ in self.faces:
            path = OUT / f"{stem}-Regular.ttf"
            font = TTFont(path)
            run = shaped(font, line)
            self.assertEqual(len(run), len(line))
            self.assertTrue(all(gid and advance == width for gid, advance in run))
            self.assertEqual(shaped(font, "äöü"), shaped(font, "a\u0308o\u0308u\u0308"))
            self.assertEqual(shaped(font, "\u0378"), [(0, width)])
            for size in (20, 40):
                raster = ImageFont.truetype(path, size)
                labels = "0Oo1lI|8B5S"
                self.assertEqual(len({bytes(raster.getmask(c)) for c in labels}), len(labels))
                self.assertEqual(raster.getlength("0" * 80), 80 * size * width / 1000)

    def test_accented_vowels(self):
        font = TTFont(OUT / f"{TYPENRAD_STEM}-Regular.ttf")

        def lowercase(ch):
            # Compare the exact curves before platform-specific rasterization.
            glyph = font["glyf"][font.getBestCmap()[ord(ch)]]
            body = []
            start = 0
            for end in glyph.endPtsOfContours:
                coords = glyph.coordinates[start : end + 1]
                if max(y for _, y in coords) <= 560:
                    body.append((coords, glyph.flags[start : end + 1]))
                start = end + 1
            self.assertTrue(body)
            return body

        for group in ("aàá", "eèé", "iìí", "oòó", "uùú"):
            for c in group[1:]:
                with self.subTest(char=c):
                    self.assertEqual(lowercase(c), lowercase(group[0]))
                    glyph = font["glyf"][font.getBestCmap()[ord(c)]]
                    self.assertGreater(glyph.yMax, 700)

    def test_comparison_operators(self):
        for plain, combined in (("<", "≤"), (">", "≥")):
            with self.subTest(char=combined):
                angle = {(x, y - 2) for x, y in grid(plain)}
                self.assertEqual(grid(combined), angle | {(0, 7), (1, 7), (2, 7)})

    def test_raster80_raster(self):
        self.assertEqual(len({frozenset(grid(c)) for c in ART}), len(ART))
        for scale in (1, 2, 3, 4):
            font = ImageFont.truetype(OUT / f"{PIXEL_STEM}-Regular.ttf", 10 * scale)
            for c in ART | BOX | BLOCK:
                with self.subTest(scale=scale, char=c):
                    pixels = grid(c)
                    if c in ART:
                        self.assertLessEqual(len(ART[c].strip("0")), 8)
                        self.assertTrue(all(0 <= x < 3 and 0 <= y < 10 for x, y in pixels))
                    reference = Image.new("L", (4, 10))
                    for xy in pixels:
                        reference.putpixel(xy, 255)
                    image = Image.new("L", (4 * scale, 10 * scale))
                    ImageDraw.Draw(image).text((0, 8 * scale), c, font=font, anchor="ls", fill=255)
                    self.assertEqual(image, reference.resize(image.size, Image.Resampling.NEAREST))


if __name__ == "__main__":
    unittest.main()

"""Generate the Ostsatz UFO sources or compile the desktop and web fonts."""

import os
import unicodedata
from argparse import ArgumentParser
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont
from ufo2ft import compileTTF, compileVariableTTF
from ufoLib2 import Font

import alltag
import buchseite
import fernweh
import plattentanz
import reiseziele
import schaustuecke
from blitzlicht import master as blitzlicht
from dessau import master as dessau
from draw import master
from foyer import master as foyer
from gravur import master as gravur
from kraftwerk import master as kraftwerk
from leuchtpunkt import master as leuchtpunkt
from masche import master as masche
from mehrspur import master as mehrspur
from messwarte import master as messwarte
from schlaghose import master as schlaghose
from stahlbau import master as stahlbau
from stellwerk import master as stellwerk
from text_faces import lesesaal, register
from vorschub import master as vorschub
from zielfilm import master as zielfilm
from zuglauf import master as zuglauf

FAMILY = "Ostsatz Wegweiser"
STEM = FAMILY.replace(" ", "")
SCREEN = "Ostsatz Bildfunk"
SCREEN_STEM = SCREEN.replace(" ", "")
TYPENRAD = "Ostsatz Typenrad"
TYPENRAD_STEM = TYPENRAD.replace(" ", "")
PIXEL = "Ostsatz Raster 80"
PIXEL_STEM = PIXEL.replace(" ", "")
# Drawing, x-height, optional scale for the shared kerning pairs.
PRINT_FAMILIES = {
    "Kraftwerk": (kraftwerk, 544, None),
    "Stahlbau": (stahlbau, 710, None),
    "Mehrspur": (mehrspur, 710, None),
    "Register": (register, 548, 0.68),
    "Lesesaal": (lesesaal, 510, 0.85),
}
# Drawing, cap height, x-height, ascender, descender and line metrics.
INSTRUMENTS = {
    "Messwarte": (messwarte, 700, 500, 750, -200, 950, -250),
    "Vorschub": (vorschub, 700, 500, 700, -200, 900, -200),
    "Leuchtpunkt": (leuchtpunkt, 680, 680, 680, -100, 800, -200),
    "Stellwerk": (stellwerk, 660, 480, 660, -200, 800, -200),
}
SIGNAGE = {"Gravur": {"Eng": 3, "Regular": 5, "Breit": 7}, "Foyer": {"Regular": 5}}
TECHNICAL_FAMILIES = ("Messwarte", "Vorschub", "Leuchtpunkt", "Gravur", "Stellwerk", "Foyer")
# Drawing, x-height and OS/2 width class.
DISPLAY_FAMILIES = {
    "Zielfilm": (zielfilm, 566, 4),
    "Zuglauf": (zuglauf, 504, 3),
    "Dessau": (dessau, 520, 5),
    "Masche": (masche, 510, 5),
    "Schlaghose": (schlaghose, 540, 5),
    "Blitzlicht": (blitzlicht, 566, 5),
    "Welle": (plattentanz.welle, 555, 5),
    "Antrieb": (reiseziele.antrieb, 550, 6),
    "Solist": (plattentanz.solist, 496, 5),
    "Tanzabend": (plattentanz.tanzabend, 568, 6),
    "Klause": (schaustuecke.klause, 500, 4),
    "Zwinger": (reiseziele.zwinger, 408, 8),
    "Glanz": (schaustuecke.glanz, 510, 5),
    "Duett": (reiseziele.duett, 490, 3),
    "Fanfare": (plattentanz.fanfare, 520, 6),
    "Luftsprung": (plattentanz.luftsprung, 485, 4),
    "Elfmeter": (schaustuecke.elfmeter, 550, 6),
    "Rennbahn": (schaustuecke.rennbahn, 520, 5),
    "Saison": (reiseziele.saison, 475, 2),
    "Seebad": (reiseziele.seebad, 522, 3),
    "Flugplan": (reiseziele.flugplan, 540, 8),
    "Reigen": (plattentanz.reigen, 515, 5),
    "Konfekt": (schaustuecke.konfekt, 530, 5),
    "Kiste": (schaustuecke.kiste, 520, 4),
    "Fibel": (buchseite.fibel, 436, 5),
    "Buchkunst": (buchseite.buchkunst, 470, 5),
    "Export": (alltag.export, 520, 4),
    "Gegenstrom": (alltag.gegenstrom, 515, 4),
    "Messzahl": (alltag.messzahl, 510, 4),
    "Trickfilm": (alltag.trickfilm, 535, 5),
    "Leuchtreklame": (fernweh.leuchtreklame, 495, 6),
    "Wertzeichen": (fernweh.wertzeichen, 505, 5),
    "Lichtspiel": (fernweh.lichtspiel, 550, 2),
    "Kaufhalle": (alltag.kaufhalle, 515, 5),
    "Lausitz": (fernweh.lausitz, 525, 4),
}
STYLES = {"Regular": 400, "Medium": 500, "Bold": 700}
ROOT = Path(__file__).parent.resolve()
SOURCES = ROOT / "sources"
OUT = ROOT / "fonts"
os.environ.setdefault("SOURCE_DATE_EPOCH", "1797638400")


def kern(font, scale=1):
    # Apply the same pairs to accented letters of the same shape.
    groups = {}
    for g in font:
        if g.unicode:
            char = chr(g.unicode)
            base = unicodedata.normalize("NFD", char)[0]
            groups.setdefault(base, []).append(g.name)
    pairs = [
        ("A", "VWY", -64),
        ("A", "T", -58),
        ("A", "OQCG", -22),
        ("A", "vwy", -30),
        ("AVW", ".,", -20),
        ("VYW", "A", -64),
        ("VYWT", ".,", -72),
        ("FY", "aoe", -39),
        ("Y", "aocegs", -66),
        ("Y", "u", -42),
        ("Y", "OQCG", -36),
        ("V", "OQCG", -22),
        ("VW", "aoceg", -40),
        ("VW", "uy", -22),
        ("T", "A", -57),
        ("T", "acegoqs", -72),
        ("T", "unmryvw", -49),
        ("T", "OQCG", -30),
        ("F", "A", -42),
        ("P", "A", -47),
        ("FP", ".,", -69),
        ("L", "TWVY", -65),
        ("L", "OQCG", -23),
        ("L", "vwy", -37),
        ("K", "OQCG", -33),
        ("K", "eyou", -23),
        ("X", "OCG", -23),
        ("OD", "AVYX", -22),
        ("R", "TY", -16),
        ("r", ".,", -53),
        ("r", "acdegqo", -12),
        ("vwy", ".,", -44),
        ("vwy", "aoe", -12),
        ("o", "vwxy", -12),
        ("k", "ecoq", -17),
        ("f", ".,", -21),
        ("f", "!?”’", 36),
        ("A", "’”", -59),
        ("“‘", "A", -59),
        (".,", "’”", -60),
        ("T", "-", -47),
        ("([\\_", "jȷ", 55),
        ("f", "˜", 20),
    ]
    for left, right, value in pairs:
        for a in left:
            for b in right:
                for l in groups[a]:
                    for r in groups[b]:
                        font.kerning[l, r] = round(value * scale) if value < 0 else value


def set_info(font, family, style, weight):
    info = font.info
    info.familyName = family
    info.styleName = style
    info.styleMapFamilyName = family
    info.styleMapStyleName = style.lower()
    info.versionMajor, info.versionMinor = 0, 100
    info.unitsPerEm = 1000
    info.capHeight, info.xHeight = 710, 510
    info.ascender, info.descender = 755, -225
    info.openTypeOS2WeightClass = weight
    info.openTypeOS2Type = []
    info.openTypeOS2WidthClass = 5
    info.openTypeOS2Selection = [7]
    info.openTypeOS2VendorID = "NONE"
    info.openTypeOS2TypoAscender = 965
    info.openTypeOS2TypoDescender = -245
    info.openTypeOS2TypoLineGap = 0
    info.openTypeOS2WinAscent = 965
    info.openTypeOS2WinDescent = 245
    info.openTypeHheaAscender = 965
    info.openTypeHheaDescender = -245
    info.openTypeHheaLineGap = 0
    info.postscriptUnderlinePosition = -115
    info.postscriptUnderlineThickness = 56
    info.copyright = "Copyright (c) 2026, civico GmbH"
    info.openTypeNameManufacturer = "civico GmbH"
    info.openTypeNameLicense = (
        "This Font Software is licensed under the SIL Open Font License, Version 1.1."
    )
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    font.glyphOrder = sorted(font.keys(), key=lambda key: font[key].unicode or 0)


def generate():
    doc = DesignSpaceDocument()
    doc.addAxisDescriptor(name="Weight", tag="wght", minimum=400, default=400, maximum=700)
    for style, weight in STYLES.items():
        doc.addInstanceDescriptor(
            name=FAMILY + " " + style,
            familyName=FAMILY,
            styleName=style,
            designLocation={"Weight": weight},
        )
        if style == "Medium":
            continue
        font = master((weight - 400) / 300)
        kern(font)
        set_info(font, FAMILY, style, weight)
        source = SOURCES / f"{STEM}-{style}.ufo"
        font.save(source, overwrite=True)
        doc.addSourceDescriptor(
            name=FAMILY + " " + style,
            familyName=FAMILY,
            styleName=style,
            path=str(source),
            designLocation={"Weight": weight},
            copyInfo=weight == 400,
            copyFeatures=weight == 400,
        )
    doc.write(SOURCES / f"{STEM}.designspace")


def generate_screen():
    from screen import master as screen_master

    font = screen_master()
    set_info(font, SCREEN, "Regular", 400)
    font.info.capHeight, font.info.xHeight = 700, 500
    font.info.ascender, font.info.descender = 700, -200
    font.info.openTypeOS2TypoAscender = font.info.openTypeOS2WinAscent = 950
    font.info.openTypeOS2TypoDescender = -250
    font.info.openTypeOS2WinDescent = 250
    font.info.openTypeHheaAscender, font.info.openTypeHheaDescender = 950, -250
    font.save(SOURCES / f"{SCREEN_STEM}-Regular.ufo", overwrite=True)


def generate_monospaced():
    from raster80 import master as pixel_master
    from typenrad import master as typenrad_master

    for family, build, ascent, descent in [
        (TYPENRAD, typenrad_master, 900, 300),
        (PIXEL, pixel_master, 800, 200),
    ]:
        font = build()
        set_info(font, family, "Regular", 400)
        info = font.info
        pixel = family == PIXEL
        info.postscriptIsFixedPitch = True
        info.openTypeOS2Panose = [2, 11, 5, 9, 3, 4, 3, 5, 2, 4]
        info.openTypeOS2WidthClass = 3 if pixel else 5
        info.capHeight, info.xHeight = (700, 500) if pixel else (702, 528)
        info.ascender, info.descender = (700, -200) if pixel else (754, -226)
        info.openTypeHheaAscender = info.openTypeOS2TypoAscender = info.openTypeOS2WinAscent = (
            ascent
        )
        info.openTypeHheaDescender = info.openTypeOS2TypoDescender = -descent
        info.openTypeOS2WinDescent = descent
        font.save(SOURCES / (family.replace(" ", "") + "-Regular.ufo"), overwrite=True)


def generate_print():
    for family, (build, x_height, kern_scale) in PRINT_FAMILIES.items():
        font = build()
        set_info(font, f"Ostsatz {family}", "Regular", 400)
        font.info.xHeight = x_height
        if family == "Register":
            font.info.openTypeOS2WidthClass = 3
        if kern_scale is not None:
            kern(font, kern_scale)
        font.save(SOURCES / f"Ostsatz{family}-Regular.ufo", overwrite=True)


def generate_technical():
    for family, (build, cap, x, asc, desc, top, bottom) in INSTRUMENTS.items():
        font = build()
        set_info(font, f"Ostsatz {family}", "Regular", 400)
        info = font.info
        info.postscriptIsFixedPitch = True
        info.openTypeOS2Panose = [2, 11, 5, 9, 3, 4, 3, 5, 2, 4]
        info.capHeight, info.xHeight = cap, x
        info.ascender, info.descender = asc, desc
        info.openTypeHheaAscender = info.openTypeOS2TypoAscender = info.openTypeOS2WinAscent = top
        info.openTypeHheaDescender = info.openTypeOS2TypoDescender = bottom
        info.openTypeOS2WinDescent = -bottom
        font.save(SOURCES / f"Ostsatz{family}-Regular.ufo", overwrite=True)
    for family, styles in SIGNAGE.items():
        for style, width in styles.items():
            font = gravur(style) if family == "Gravur" else foyer()
            set_info(font, f"Ostsatz {family}", style, 400)
            info = font.info
            info.xHeight = 510 if family == "Gravur" else 530
            info.openTypeOS2WidthClass = width
            if style != "Regular":
                info.styleMapFamilyName = f"Ostsatz {family} {style}"
                info.styleMapStyleName = "regular"
            font.save(SOURCES / f"Ostsatz{family}-{style}.ufo", overwrite=True)


def display_styles(family):
    if family == "Buchkunst":
        return ("Regular", "Italic")
    return ("Regular",)


def generate_display():
    for family, (build, x_height, width) in DISPLAY_FAMILIES.items():
        for style in display_styles(family):
            font = buchseite.buchkunst_italic() if style == "Italic" else build()
            set_info(font, f"Ostsatz {family}", style, 400)
            font.info.xHeight = x_height
            font.info.openTypeOS2WidthClass = width
            font.save(SOURCES / f"Ostsatz{family}-{style}.ufo", overwrite=True)


def save(font, stem, style):
    font.recalcTimestamp = False
    font["head"].created = font["head"].modified = int(os.environ["SOURCE_DATE_EPOCH"]) + 2082844800
    OUT.mkdir(exist_ok=True)
    for fmt in ("ttf", "woff2"):
        font.flavor = None if fmt == "ttf" else fmt
        font.save(OUT / f"{stem}-{style}.{fmt}")


def compile_fonts():
    doc = DesignSpaceDocument.fromfile(SOURCES / f"{STEM}.designspace")
    doc.loadSourceFonts(Font.open)
    vf = compileVariableTTF(doc, useProductionNames=True, cubicConversionError=0.0007)
    buildStatTable(
        vf,
        [
            {
                "tag": "wght",
                "name": "Weight",
                "values": [
                    {"value": v, "name": n, "flags": 2 if v == 400 else 0}
                    for n, v in STYLES.items()
                ],
            }
        ],
    )
    for key in vf.getGlyphOrder():
        glyph = vf["glyf"][key]
        if glyph.numberOfContours > 0:
            glyph.flags[0] |= 0x40
    fonts = {"Variable": vf}
    for style, value in STYLES.items():
        font = instantiateVariableFont(
            vf, {"wght": value}, updateFontNames=True, overlap=OverlapMode.REMOVE
        )
        fonts[style] = font
    # Simultaneous installation must not shadow the static Regular.
    prefix = STEM + "Variable"
    names = vf["name"]
    replacements = {
        1: FAMILY + " Variable",
        3: "0.100;NONE;" + prefix + "-Regular",
        4: FAMILY + " Variable Regular",
        6: prefix + "-Regular",
        25: prefix,
    }
    for key, value in replacements.items():
        names.setName(value, key, 3, 1, 0x409)
    for style, font in fonts.items():
        save(font, STEM, style)


def compile_static():
    faces = [(stem, "Regular") for stem in (SCREEN_STEM, TYPENRAD_STEM, PIXEL_STEM)]
    for family in (*PRINT_FAMILIES, *TECHNICAL_FAMILIES, *DISPLAY_FAMILIES):
        for style in SIGNAGE.get(family, display_styles(family)):
            faces.append((f"Ostsatz{family}", style))
    for stem, style in faces:
        font = Font.open(SOURCES / f"{stem}-{style}.ufo")
        # Some stroked paths contain quadratic segments.
        options = {"overlapsBackend": "pathops"} if stem not in (SCREEN_STEM, PIXEL_STEM) else {}
        save(compileTTF(font, removeOverlaps=True, **options), stem, style)


if __name__ == "__main__":
    args = ArgumentParser()
    args.add_argument(
        "--generate",
        action="store_true",
        help="Replace UFO masters with the parametric drawings",
    )
    if args.parse_args().generate:
        SOURCES.mkdir(exist_ok=True)
        generate()
        generate_screen()
        generate_monospaced()
        generate_print()
        generate_technical()
        generate_display()
    compile_fonts()
    compile_static()

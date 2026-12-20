"""Build the Ostsatz specimen from the static typefaces."""

from io import BytesIO
from types import SimpleNamespace

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as EmbeddedFont
from reportlab.pdfbase.ttfonts import shapeFragWord
from reportlab.pdfgen.canvas import Canvas

from build import (
    DISPLAY_FAMILIES,
    FAMILY,
    OUT,
    PIXEL_STEM,
    PRINT_FAMILIES,
    ROOT,
    SCREEN,
    SCREEN_STEM,
    STEM,
    STYLES,
    TECHNICAL_FAMILIES,
    TYPENRAD_STEM,
)

PATHS = {style: OUT / f"{STEM}-{style}.ttf" for style in STYLES}
PATHS["Bildfunk"] = OUT / f"{SCREEN_STEM}-Regular.ttf"
PATHS["Typenrad"] = OUT / f"{TYPENRAD_STEM}-Regular.ttf"
PATHS["Raster80"] = OUT / f"{PIXEL_STEM}-Regular.ttf"
for name in (*PRINT_FAMILIES, *TECHNICAL_FAMILIES, *DISPLAY_FAMILIES):
    PATHS[name] = OUT / f"Ostsatz{name}-Regular.ttf"
PATHS["BuchkunstItalic"] = OUT / "OstsatzBuchkunst-Italic.ttf"
for style in ("Eng", "Breit"):
    PATHS[f"Gravur{style}"] = OUT / f"OstsatzGravur-{style}.ttf"
POPPY, GOLD = "#FF6040", "#FFC92B"
VIOLET, PINK = "#33184F", "#FF9CCB"
GREEN, WINE = "#005945", "#872042"
CHARCOAL, ORANGE = "#181C22", "#FF9869"
EMERALD, MINT = "#0C221E", "#8EF3BF"
PANEL, PHOSPHOR = "#102420", "#97F6B1"
MACHINE, ICE = "#0A4773", "#CAE8FF"
DISPLAY, LAMP = "#1B0E10", "#FF6347"
ENAMEL, TILE, LIGHT = "#204C44", "#DED9BC", "#FFD750"
TRAM, IVORY = "#15252F", "#FFF3CC"
STRIPE, BOARD = "#AB3119", "#F7EED4"
ENGINE, SILVER, OXIDE = "#1B2024", "#F3F1E4", "#81291C"
RASPBERRY, BLUSH = "#BA0053", "#FFEEDE"
DENIM, HIDE, COCOA = "#1D3354", "#F2BC77", "#552510"
LILAC, ROSE, LIME, SKY = "#21142C", "#FFB6D2", "#DBFA82", "#9CE8FF"
TITLES = (
    FAMILY,
    FAMILY,
    SCREEN,
    "Ostsatz Typenrad / Raster 80",
    *(f"Ostsatz {name}" for name in (*PRINT_FAMILIES, *TECHNICAL_FAMILIES, *DISPLAY_FAMILIES)),
)
BLUE = HexColor("#073DB9")
PAPER, INK, RED = map(HexColor, ("#F7F6F0", "#151914", "#C4330F"))
W, H = A4
LEFT, RIGHT = 36, W - 36
WIDTH = RIGHT - LEFT


def shape(text, style, size):
    font = pdfmetrics.getFont(style)
    missing = set(map(ord, text)) - font.face.charToGlyph.keys()
    if missing:
        raise ValueError(f"{style}: missing glyphs {sorted(map(chr, missing))}")
    run = [
        font.stringWidth(text, size),
        (SimpleNamespace(fontName=style, fontSize=size), text),
    ]
    width, (_, glyphs) = shapeFragWord(run, features={"kern": True, "liga": False})
    return width, glyphs


def line(pdf, x, top, text, size, style="Regular", color=INK, *, end=False):
    width, glyphs = shape(text, style, size)
    if end:
        x -= width
    if x < LEFT - 1 or x + width > RIGHT + 1:
        raise ValueError(f"Outside the text area: {text}")
    pdf.setFillColor(color)
    pdf.setFont(style, size)
    pdf.drawString(x, H - top, glyphs)


def rule(pdf, top, x=LEFT, width=WIDTH, color=INK, thickness=0.65):
    pdf.setFillColor(color)
    pdf.rect(x, H - top, width, thickness, fill=1, stroke=0)


def page(pdf, page_no):
    rule(pdf, H, 0, W, PAPER, H)
    title = TITLES[page_no - 1]
    line(pdf, LEFT, 38, title, 12, "Bold")
    line(pdf, W / 2, 38, "Version 0.1", 11, "Medium")
    line(pdf, RIGHT, 38, f"{page_no:02} / {len(TITLES):02}", 11, "Medium", end=True)
    rule(pdf, 52, thickness=1.5)


def footer(pdf, color):
    rule(pdf, H - 55, color=color)
    line(pdf, LEFT, H - 31, "civico GmbH", 11, "Medium", color)
    line(pdf, RIGHT, H - 31, "SIL Open Font License 1.1", 11, "Medium", color, end=True)
    pdf.showPage()


def poster(pdf):
    page(pdf, 1)
    title_size = min(140, WIDTH / shape("Wegweiser", "Bold", 1)[0])
    line(pdf, LEFT, 79 + title_size * 0.72, "Wegweiser", title_size, "Bold")

    # Split the actual lowercase contour at its baseline.
    with TTFont(PATHS["Medium"]) as font:
        cmap = font.getBestCmap()
        g = font["glyf"][cmap[ord("g")]]
        x_height = font["glyf"][cmap[ord("x")]].yMax
        scale = min((H - 343) / (g.yMax - g.yMin), (WIDTH - 150) / (g.xMax - g.xMin))
        size = scale * font["head"].unitsPerEm
        left = (W - (g.xMin + g.xMax) * scale) / 2
        base = (H - 95 + 248 + (g.yMax + g.yMin) * scale) / 2

    rule(pdf, H, 0, W, RED, H - base)
    pdf.setFont("Medium", size)
    for y, height, color in [(H - base, base, RED), (0, H - base, PAPER)]:
        pdf.saveState()
        clip = pdf.beginPath()
        clip.rect(0, y, W, height)
        pdf.clipPath(clip, stroke=0)
        pdf.setFillColor(color)
        pdf.drawString(left, H - base, "g")
        pdf.restoreState()

    for top, label, color in (
        (base - x_height * scale, "x-H\u00f6he", INK),
        (base, "Grundlinie", INK),
        (base - g.yMin * scale, "Unterl\u00e4nge", PAPER),
    ):
        line(pdf, LEFT, top - 7, label, 10.5, "Medium", color)
        for x in (LEFT, RIGHT - 60):
            rule(pdf, top, x, 60, color)
    line(pdf, RIGHT, base - x_height * scale - 7, "Medium", 10.5, "Medium", end=True)
    footer(pdf, PAPER)


def samples(pdf):
    page(pdf, 2)
    sample = "Gr\u00fc\u00dfe aus Leipzig"
    x = LEFT + 104
    size = min(48, (RIGHT - x) / max(shape(sample, s, 1)[0] for s in STYLES))
    for i, (style, weight) in enumerate(STYLES.items()):
        y = 116 + 64 * i
        line(pdf, LEFT, y - 16, style, 13, style)
        line(pdf, LEFT, y, str(weight), 11, "Medium", RED)
        line(pdf, x, y, sample, size, style)

    rule(pdf, 279)
    line(pdf, LEFT, 306, "Zeichenauswahl", 13, "Bold", RED)
    alphabets = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
    alpha_size = min(30, WIDTH / max(shape(s, "Regular", 1)[0] for s in alphabets))
    for y, letters in zip((347, 385), alphabets):
        line(pdf, LEFT, y, letters, alpha_size)
    line(
        pdf,
        LEFT,
        426,
        "\u00c4\u00d6\u00dc \u00e4\u00f6\u00fc \u00df \u1e9e",
        alpha_size,
    )
    line(pdf, RIGHT, 426, "0123456789", alpha_size, end=True)
    line(
        pdf,
        LEFT,
        468,
        "\u201e \u201c  \u00bb \u00ab  ! ? \u2026  ( ) [ ]  & @ % + = \u20ac",
        24,
    )
    line(pdf, RIGHT, 468, "\u2190 \u2191 \u2192 \u2193", 24, "Bold", RED, end=True)

    rule(pdf, 500)
    body, leading = 13, 19
    line(pdf, LEFT, 528, "Lesetext", 13, "Bold", RED)
    line(pdf, RIGHT, 528, f"Regular   {body} / {leading} pt", 11, "Medium", end=True)
    line(pdf, LEFT, 576, "Ein Blatt im Gegenlicht", 32, "Medium")
    paragraphs = (
        (
            "H\u00e4lt man die Buchseite gegen ein Fenster, tauchen zwischen den Zeilen "
            "die Buchstaben der R\u00fcckseite auf. Nur am Rand bleibt ein schmaler "
            "Streifen frei. Dort zeigt sich im hellen Papier der Umriss eines "
            "Schl\u00fcssels mit drei Zacken."
        ),
        (
            "Der Papiermacher hat den Schl\u00fcssel aus Draht gebogen und auf dem "
            "Sieb befestigt. Sch\u00f6pft er damit einen Bogen Papier, bleiben \u00fcber "
            "dem Draht weniger Fasern liegen. Hier f\u00e4llt sp\u00e4ter mehr Licht "
            "durch das Blatt. So entsteht das Wasserzeichen."
        ),
    )
    column = (WIDTH - 24) / 2
    for i, paragraph in enumerate(paragraphs):
        text = ""
        y = 611
        for word in paragraph.split():
            trial = (text + " " + word).strip()
            if shape(trial, "Regular", body)[0] > column:
                line(pdf, LEFT + i * (column + 24), y, text, body)
                y += leading
                text = word
            else:
                text = trial
        if y > H - 78:
            raise ValueError("Text column exceeds the footer")
        line(pdf, LEFT + i * (column + 24), y, text, body)
    footer(pdf, INK)


def screen_page(pdf):
    page(pdf, 3)
    line(pdf, LEFT, 149, "Bildfunk", 110, "Bildfunk", BLUE)
    rule(pdf, 496, 0, W, BLUE, 311)
    line(pdf, LEFT, 226, "KANAL 2", 20, "Bildfunk", PAPER)
    line(pdf, RIGHT, 226, "19.30 Uhr", 20, "Bildfunk", PAPER, end=True)
    colors = (
        "#F7F6F0",
        "#FFD03C",
        "#65D4D5",
        "#58B165",
        "#D181BB",
        "#E8583A",
        "#17265A",
    )
    for i, color in enumerate(colors):
        rule(pdf, 304, LEFT + i * WIDTH / 7, WIDTH / 7 + 0.1, HexColor(color), 50)
    line(pdf, LEFT, 384, "Guten Abend", 70, "Bildfunk", PAPER)
    line(pdf, LEFT, 433, "Das Wetter für morgen", 30, "Bildfunk", PAPER)
    line(pdf, LEFT, 469, "Rostock  14 °C    Leipzig  18 °C", 20, "Bildfunk", PAPER)
    line(pdf, LEFT, 539, "Zeichenauswahl", 13, "Bold", BLUE)
    line(pdf, RIGHT, 539, "Regular   400", 11, "Medium", end=True)
    for i, row in enumerate(
        (
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "abcdefghijklmnopqrstuvwxyz",
            "ÄÖÜ äöü ß ẞ   0123456789   I l 1   O 0",
            "„ “   » «   ! ? …   & @ % + = €   ← ↑ → ↓",
        )
    ):
        line(pdf, LEFT, 576 + 33 * i, row, 20, "Bildfunk")
    rule(pdf, 697)
    line(pdf, LEFT, 727, "20 Einheiten pro Geviert", 15, "Bold", BLUE)
    line(
        pdf,
        LEFT,
        750,
        "Die kurzen Serifen und das zweistöckige g sind direkt im Raster gezeichnet.",
        12,
    )
    line(
        pdf,
        LEFT,
        768,
        "Probiere die Schrift am Bildschirm in 20, 40 oder 60 Pixeln aus.",
        12,
    )
    footer(pdf, INK)


def monospace_page(pdf):
    page(pdf, 4)
    letter = (
        "Erfurt, den 12. Oktober 1989",
        "Bestellung Nr. 08/89",
        "Bitte liefern Sie zur Erprobung",
        "zehn Farbbänder für die Erika 3004.",
    )
    for i, (style, name, category, background, highlight) in enumerate(
        (
            ("Typenrad", "Typenrad", "03   /   SCHREIBMASCHINE", CHARCOAL, ORANGE),
            ("Raster80", "Raster 80", "04   /   PIXEL", EMERALD, MINT),
        )
    ):
        top = 76 + 296 * i
        accent = HexColor(highlight)
        advance = shape("0", style, 20)[0]
        rule(pdf, top + 296, 0, W, HexColor(background), 296)
        line(pdf, LEFT, top + 30, category, 11, "Bold", accent)
        line(
            pdf,
            RIGHT,
            top + 30,
            f"20 pt   /   {advance:g} pt pro Zeichen",
            11,
            "Medium",
            PAPER,
            end=True,
        )
        line(pdf, LEFT, top + 108, name, 80, style, accent)
        rule(pdf, top + 109, LEFT + shape(name, style, 80)[0] + 8, 32, accent, 6)
        for j, text in enumerate(letter):
            line(pdf, LEFT, top + 148 + 25 * j, text, 20, style, PAPER)
        line(pdf, LEFT, top + 271, "0O  1lI|  5S  8B  {[]}  =>", 30, style, accent)

    line(pdf, LEFT, 701, "Eine Zeile, zwei Breiten", 15, "Bold")
    notes = (
        "Schriftproben von Quadro 10/12 für die Erika 3004 gaben den Anstoß zu Typenrad.",
        "Wo in Typenrad 40 Zeichen stehen, passen bei gleicher Schriftgröße 60 in Raster 80.",
        "Die Null trägt in Typenrad einen Schrägstrich, in Raster 80 einen Punkt.",
    )
    for i, text in enumerate(notes):
        line(pdf, LEFT, 728 + i * 19, text, 12)
    footer(pdf, INK)


def fit(pdf, top, text, style, color=INK, *, x=LEFT, width=WIDTH):
    size = width / shape(text, style, 1)[0]
    line(pdf, x, top, text, size, style, color)


def colophon(pdf, title, first, second):
    rule(pdf, 697)
    line(pdf, LEFT, 726, title, 15, "Bold")
    line(pdf, LEFT, 750, first, 12)
    line(pdf, LEFT, 768, second, 12)
    footer(pdf, INK)


def kraftwerk_page(pdf):
    page(pdf, 5)
    rule(pdf, 672, 0, W, HexColor(POPPY), 596)
    line(pdf, LEFT, 114, "Freitag, 20 Uhr", 26, "Kraftwerk")
    line(pdf, RIGHT, 114, "Hafenbühne", 26, "Kraftwerk", end=True)
    rule(pdf, 133, thickness=3)
    fit(pdf, 278, "VOLLE", "Kraftwerk")
    fit(pdf, 407, "KRAFT", "Kraftwerk")
    fit(pdf, 514, "VORAUS", "Kraftwerk")
    rule(pdf, 539, thickness=3)
    fit(pdf, 622, "Nacht der großen Schiffe", "Kraftwerk")
    colophon(
        pdf,
        "Kraftwerk   /   Plakatschrift",
        "In den schweren, weich gerundeten Formen bleiben schmale Einschnitte frei.",
        "Die Anregung gab eine unveröffentlichte Studie von Werner Schulze aus dem Jahr 1985.",
    )


def stahlbau_page(pdf):
    page(pdf, 6)
    gold = HexColor(GOLD)
    fit(pdf, 150, "STAHLBAU", "Stahlbau")
    rule(pdf, 590, 0, W, gold, 415)
    for y in (175, 554):
        for i in range(-1, 15):
            x = i * 44
            beam = pdf.beginPath()
            beam.moveTo(x, H - y)
            beam.lineTo(x + 24, H - y)
            beam.lineTo(x + 48, H - y - 36)
            beam.lineTo(x + 24, H - y - 36)
            beam.close()
            pdf.setFillColor(INK)
            pdf.drawPath(beam, fill=1, stroke=0)
    fit(pdf, 349, "HALLE", "Stahlbau")
    fit(pdf, 524, "03", "Stahlbau", width=264)
    rule(pdf, 520, LEFT + 291, 4, INK, 145)
    for i, word in enumerate(("MONTAGE", "TOR  B", "WEST")):
        line(pdf, RIGHT, 407 + i * 56, word, 42, "Stahlbau", end=True)
    fit(pdf, 673, "0123456789", "Stahlbau")
    colophon(
        pdf,
        "Stahlbau   /   Versalien",
        "Gerade Schnitte an den Ecken geben den Rundungen von O und B ihre Kontur.",
        "Den Anstoß gab eine unveröffentlichte Studie von Fritz Richter aus dem Jahr 1985.",
    )


def mehrspur_page(pdf):
    page(pdf, 7)
    pink, violet = HexColor(PINK), HexColor(VIOLET)
    rule(pdf, 672, 0, W, violet, 596)
    fit(pdf, 176, "MEHRSPUR", "Mehrspur", pink)
    line(pdf, LEFT, 208, "SEITE A", 22, "Mehrspur", PAPER)
    line(pdf, RIGHT, 208, "33 1/3", 22, "Mehrspur", PAPER, end=True)
    # Three continuous tracks cross the label in a half-turn round each spindle.
    pdf.saveState()
    pdf.setStrokeColor(pink)
    pdf.setLineWidth(10)
    r, y = WIDTH / 4, H - 379
    left, right = LEFT + r, RIGHT - r
    for offset in (-19, 0, 19):
        groove = pdf.beginPath()
        a, b = r + offset, r - offset
        groove.moveTo(-2, y - a)
        groove.lineTo(left, y - a)
        groove.arcTo(left - a, y - a, left + a, y + a, 270, 90)
        groove.arcTo(right - b, y - b, right + b, y + b, 180, -90)
        groove.lineTo(W + 2, y + b)
        pdf.drawPath(groove, stroke=1, fill=0)
        for x in (left, right):
            pdf.circle(x, y, 62 + offset, stroke=1, fill=0)
    pdf.restoreState()
    fit(pdf, 646, "STEREO", "Mehrspur", PAPER)
    colophon(
        pdf,
        "Mehrspur   /   Versalien",
        "Drei Linien folgen den Bögen des S. In den Geraden des E bleibt der Abstand gleich.",
        "Erhard Kaiser zeichnete seine Quadro 1985 mit vier Linien. Sie gab den Anstoß zu Mehrspur.",
    )


def register_page(pdf):
    page(pdf, 8)
    green = HexColor(GREEN)
    rule(pdf, 216, 0, W, green, 140)
    line(pdf, LEFT, 115, "Leipzig Hauptbahnhof", 25, "Register", PAPER)
    line(pdf, RIGHT, 115, "Musterfahrplan", 18, "Register", PAPER, end=True)
    line(pdf, LEFT, 191, "Abfahrten", 84, "Register", PAPER)
    line(pdf, RIGHT, 191, "08–10 Uhr", 44, "Register", PAPER, end=True)
    columns = (LEFT + 9, LEFT + 97, LEFT + 211, RIGHT - 9)
    for i, title in enumerate(("Zeit", "Zug", "Ziel", "Gleis")):
        line(pdf, columns[i], 248, title, 17, "Register", green, end=i == 3)
    rule(pdf, 258, color=green, thickness=2)
    trains = (
        ("08.02", "RE 12", "Saalfeld", "04"),
        ("08.14", "S 5", "Zwickau", "11"),
        ("08.27", "RE 50", "Dresden", "09"),
        ("08.31", "RB 20", "Eisenach", "18"),
        ("08.48", "S 2", "Dessau", "15"),
        ("09.05", "RE 13", "Magdeburg", "03"),
        ("09.16", "S 6", "Geithain", "12"),
        ("09.28", "RB 110", "Döbeln", "16"),
        ("09.39", "S 4", "Torgau", "06"),
        ("09.57", "RE 10", "Cottbus", "02"),
    )
    for row, train in enumerate(trains):
        top = 258 + row * 41
        if row % 2 == 0:
            rule(pdf, top + 41, color=HexColor("#D6E8DB"), thickness=41)
        for i, text in enumerate(train):
            line(
                pdf,
                columns[i],
                top + 30,
                text,
                27,
                "Register",
                green if i == 0 else INK,
                end=i == 3,
            )
    rule(pdf, 668, color=green, thickness=2)
    colophon(
        pdf,
        "Register   /   Verzeichnisschrift",
        "Alle zehn Ziffern sind gleich breit. So stehen die Minuten in jeder Zeile genau übereinander.",
        "Die schmalen Buchstaben greifen eine Idee aus Karl-Heinz Langes Minima von 1984 auf.",
    )


def lesesaal_page(pdf):
    page(pdf, 9)
    wine = HexColor(WINE)
    fit(pdf, 174, "Lesesaal", "Lesesaal", wine)
    rule(pdf, 206, color=wine)
    line(pdf, LEFT, 255, "Die letzte Seite", 39, "Lesesaal")
    line(pdf, RIGHT, 395, "g", 291, "Lesesaal", wine, end=True)
    column = 338
    y = 299
    for paragraph in (
        "Ganz hinten in dem alten grünen Buch klebt eine kleine Tasche aus Papier. In ihr steckt eine Karte. Oben steht der Titel des Buches, darunter folgen zwei Spalten mit Zahlen.",
        "Links hat die Bibliothekarin in blauer Tinte die Nummern der Leser eingetragen. Rechts stehen die Tage, an denen sie das Buch zurückbringen sollten.",
        "Die ersten sieben Stempel liegen dicht beieinander. Dann vergehen fünf Jahre bis zum nächsten Datum. Wo mag das Buch in dieser Zeit gewesen sein?",
    ):
        text = ""
        for word in paragraph.split():
            trial = (text + " " + word).strip()
            if shape(trial, "Lesesaal", 17)[0] > column:
                line(pdf, LEFT, y, text, 17, "Lesesaal")
                y += 26
                text = word
            else:
                text = trial
        line(pdf, LEFT, y, text, 17, "Lesesaal")
        y += 37
    if y > 657:
        raise ValueError("Lesesaal text exceeds the sample area")
    rule(pdf, 647, color=wine)
    line(pdf, LEFT, 670, "Lesetext   /   17 auf 26 Punkt", 13, "Lesesaal", wine)
    line(pdf, RIGHT, 670, "Doppelstöckiges g", 13, "Lesesaal", wine, end=True)
    colophon(
        pdf,
        "Lesesaal   /   Humanistische Grotesk",
        "Im Wort „grünen“ reicht die geschlossene Schleife des g unter die Grundlinie.",
        "Anregung für Lesesaal war Karl-Heinz Langes Publica aus dem Jahr 1983.",
    )


def messwarte_page(pdf):
    page(pdf, 10)
    green, amber = HexColor(PHOSPHOR), HexColor(GOLD)
    rule(pdf, 672, 0, W, HexColor(PANEL), 596)
    line(pdf, LEFT, 113, "Kühlwasser   /   Kreis 02", 17, "Messwarte", green)
    line(pdf, RIGHT, 113, "14.28 Uhr", 17, "Messwarte", PAPER, end=True)
    rule(pdf, 131, color=green)
    fit(pdf, 223, "Messwarte", "Messwarte", green)
    diagram = (
        "    ┌──────────┐",
        "  ┌─┤ Pumpe 01 ├───┐",
        "  │ └──────────┘   │",
        "──┤                ├───▶ K 02",
        "  │ ┌──────────┐   │",
        "  └─┤ Pumpe 02 ├───┘",
        "    └──────────┘",
    )
    size = WIDTH / shape(max(diagram, key=len), "Messwarte", 1)[0]
    for row, text in enumerate(diagram):
        line(pdf, LEFT, 274 + row * 1.2 * size, text, size, "Messwarte", green)
    for i, (name, value) in enumerate(
        (("Vorlauf", "18,4 °C"), ("Rücklauf", "36,8 °C"), ("Druck", "245 kPa"))
    ):
        top = 495 + i * 58
        rule(pdf, top, color=green)
        line(pdf, LEFT, top + 40, name, 30, "Messwarte", PAPER)
        line(pdf, RIGHT, top + 40, value, 30, "Messwarte", amber, end=True)
    colophon(
        pdf,
        "Messwarte   /   Prozessleittechnik",
        "Das Schaubild besteht aus Schriftzeichen. Bei 120 % Zeilenhöhe schließen die Rohre bündig.",
        "Vorbild für die Zeichenwahl war der Symboleditor des Teltower Leitsystems audatec.",
    )


def vorschub_page(pdf):
    page(pdf, 11)
    blue = HexColor(MACHINE)
    rule(pdf, 226, 0, W, blue, 150)
    fit(pdf, 192, "Vorschub", "Vorschub", PAPER)
    line(pdf, LEFT, 269, "Achse", 20, "Vorschub", blue)
    line(pdf, RIGHT, 269, "Position in mm", 20, "Vorschub", blue, end=True)
    for i, (axis, value) in enumerate(
        (("X", "+0248.650"), ("Y", "−0012.080"), ("Z", "+0300.125"), ("W", "+0000.000"))
    ):
        top = 285 + 77 * i
        rule(pdf, top, color=blue)
        line(pdf, LEFT, top + 59, axis, 58, "Vorschub", blue)
        line(pdf, RIGHT, top + 59, value, 58, "Vorschub", end=True)
    rule(pdf, 593, color=blue, thickness=2)
    for i in range(81):
        tick = 19 if i % 10 == 0 else 12 if i % 5 == 0 else 6
        rule(pdf, 593 + tick, LEFT + i * (WIDTH - 1) / 80, 1, blue, tick)
    line(pdf, LEFT, 657, "O0   I1   S5   B8", 28, "Vorschub", blue)
    line(pdf, RIGHT, 657, "0123456789", 28, "Vorschub", blue, end=True)
    colophon(
        pdf,
        "Vorschub   /   Maschinenanzeige",
        "In der Null verläuft ein schräger Strich. Beim großen O bleibt die Mitte frei.",
        "Die Programmieransicht der CNC 600-3 gab die Idee für den Ziffernvergleich.",
    )


def leuchtpunkt_page(pdf):
    page(pdf, 12)
    red, dim = HexColor(LAMP), HexColor("#48201D")
    rule(pdf, 672, 0, W, HexColor(DISPLAY), 596)
    line(pdf, LEFT, 125, "LEUCHTPUNKT", 33, "Leuchtpunkt", red)
    line(pdf, RIGHT, 125, "5 × 7", 33, "Leuchtpunkt", red, end=True)
    for text, color in (("██", dim), ("24", red)):
        fit(pdf, 455, text, "Leuchtpunkt", color)
    # The same unlit positions remain visible behind each message.
    for i, message in enumerate(
        ("HALLE 03 / PUMPE BEREIT", "MOTOR 2   ↑   1250 U/MIN", "TEMPERATUR         62 °C")
    ):
        size = (WIDTH - 5 * 7) / shape("0" * 24, "Leuchtpunkt", 1)[0]
        if len(message) > 24:
            raise ValueError(f"Display overflow: {message}")
        for group in range(6):
            x = LEFT + group * (4 * size * 0.6 + 7)
            content = message.ljust(24)[group * 4 : group * 4 + 4]
            line(pdf, x, 520 + i * 56, "████", size, "Leuchtpunkt", dim)
            line(pdf, x, 520 + i * 56, content, size, "Leuchtpunkt", red)
    colophon(
        pdf,
        "Leuchtpunkt   /   Punktmatrix",
        "Jeder Buchstabe hat fünf Spalten und sieben Zeilen. Sechs Gruppen ergeben 24 Stellen.",
        "Die Anzeige des Handgeräts K9425 und der Baustein VQC 10 gaben den Anstoß.",
    )


def gravur_page(pdf):
    page(pdf, 13)
    ink = HexColor(ENAMEL)
    fit(pdf, 195, "Gravur", "Gravur", ink)
    for i, (style, label) in enumerate(
        (("GravurEng", "Eng"), ("Gravur", "Regular"), ("GravurBreit", "Breit"))
    ):
        top = 223 + i * 151
        rule(pdf, top + 130, color=ink, thickness=130)
        for x in (LEFT + 13, RIGHT - 13):
            for y in (top + 13, top + 117):
                pdf.setFillColor(PAPER)
                pdf.circle(x, H - y, 3.8, stroke=0, fill=1)
        line(pdf, LEFT + 36, top + 35, label, 17, style, PAPER)
        line(pdf, RIGHT - 36, top + 35, "48 pt", 17, style, PAPER, end=True)
        line(pdf, LEFT + 36, top + 99, "Gebläse 03", 48, style, PAPER)
    colophon(
        pdf,
        "Gravur   /   Drei Breiten",
        "Die Striche der drei Schilder sind gleich stark. Ihre runden Enden erinnern an eine Fräse.",
        "Anregung für die drei Breiten war die TGL 0-1451 vom September 1962, Seite 9.",
    )


def stellwerk_page(pdf):
    page(pdf, 14)
    tile = HexColor(TILE)
    fit(pdf, 147, "Stellwerk", "Stellwerk")
    line(pdf, LEFT, 211, "West", 21, "Stellwerk")
    line(pdf, RIGHT, 211, "Ost", 21, "Stellwerk", end=True)
    rule(pdf, 539, 0, W, tile, 297)
    # Private-use tracks have a horizontal through line and one diagonal arm.
    ne, nw, se, sw = "\ue000\ue001\ue002\ue003"
    tracks = (
        "         ①",
        f"   ╶─{sw}───────{se}─╴",
        "    ╱         ╲",
        "   ╱     ②     ╲",
        f"──{ne}─{se}─────────{sw}─{nw}──",
        "     ╲       ╱",
        "      ╲  ③  ╱",
        f"      ╶{nw}───{ne}╴",
    )
    size = WIDTH / 19
    height = len(tracks) * size
    top = 390.5 - height / 2
    grid = HexColor("#C8C2A4")
    for col in range(20):
        rule(pdf, top + height, LEFT + col * size, 0.42, grid, height)
    for row in range(len(tracks) + 1):
        rule(pdf, top + row * size, color=grid, thickness=0.42)
    for i, text in enumerate(tracks):
        line(pdf, LEFT, top + (i + 0.8) * size, text, size, "Stellwerk", RED if i == 4 else INK)
    line(pdf, LEFT, 588, "Strecke A", 24, "Stellwerk", RED)
    line(pdf, RIGHT, 588, "Gleis 02", 24, "Stellwerk", RED, end=True)
    rule(pdf, 610)
    line(pdf, LEFT, 655, "Abzweige", 24, "Stellwerk")
    line(pdf, RIGHT, 655, f"─{ne}─ ─{nw}─ ─{se}─ ─{sw}─", 20, "Stellwerk", end=True)
    colophon(
        pdf,
        "Stellwerk   /   Gleisbild",
        "Linien, Abzweige und Ziffern stehen im gleichen Raster. Jedes Feld lässt sich austauschen.",
        "Das RFT-Druckblatt Si-So 20 zeigt einen Gleisbildtisch mit Feldern von 40 × 40 mm.",
    )


def foyer_page(pdf):
    page(pdf, 15)
    yellow = HexColor(LIGHT)
    rule(pdf, 672, 0, W, INK, 596)
    line(pdf, LEFT, 361, "5", 365, "Foyer", yellow)
    line(pdf, RIGHT, 164, "Foyer", 82, "Foyer", PAPER, end=True)
    line(pdf, RIGHT, 354, "↑", 177, "Foyer", yellow, end=True)
    for i, (destination, arrow) in enumerate(
        (("Großer Saal", "→"), ("Dachgarten", "↑"), ("Garderobe", "←"))
    ):
        top = 393 + i * 89
        rule(pdf, top, color=PAPER)
        line(pdf, LEFT, top + 61, destination, 48, "Foyer", PAPER)
        line(pdf, RIGHT, top + 61, arrow, 52, "Foyer", yellow, end=True)
    colophon(
        pdf,
        "Foyer   /   Leuchtschrift",
        "Die große Fünf markiert das Geschoss. Breite Pfeile weisen den Weg zu den Räumen.",
        "Die Leuchttafeln im Palast der Republik in Berlin waren die Anregung für diesen Entwurf.",
    )


def zielfilm_page(pdf):
    page(pdf, 16)
    night, cream = HexColor(TRAM), HexColor(IVORY)
    rule(pdf, 672, 0, W, night, 596)
    line(pdf, LEFT, 114, "Leipzig   /   Roßplatz", 20, "Zielfilm", cream)
    line(pdf, RIGHT, 114, "Wagen 1144", 20, "Zielfilm", cream, end=True)
    rule(pdf, 130, color=cream)
    fit(pdf, 285, "Zielfilm", "Zielfilm", cream, x=LEFT + 18, width=WIDTH - 36)
    # Line number and destination occupy separate windows in the blind.
    rule(pdf, 456, 0, W, cream, 148)
    rule(pdf, 445, LEFT + 123, WIDTH - 123, night, 126)
    line(pdf, LEFT, 418, "16", 103, "Zielfilm", night)
    label_width = shape("Lößnig", "Zielfilm", 103)[0]
    line(pdf, (W + 123 - label_width) / 2, 410, "Lößnig", 103, "Zielfilm", cream)
    for i, (number, name) in enumerate(
        (("16", "Wiederitzsch"), ("E", "Messe"), ("E", "Betriebshof"))
    ):
        top = 519 + i * 64
        line(pdf, LEFT, top, number, 45, "Zielfilm", HexColor(GOLD))
        line(pdf, RIGHT, top, name, 45, "Zielfilm", cream, end=True)
        if i < 2:
            rule(pdf, top + 16, color=cream)
    colophon(
        pdf,
        "Zielfilm   /   Straßenbahn",
        "Über der Frontscheibe teilen sich wenige Buchstaben den Platz mit einer großen Nummer.",
        "Die Anregung gab eine Aufnahme der Leipziger Linie 16 am Roßplatz vom 24. Juni 1985.",
    )


def zuglauf_page(pdf):
    page(pdf, 17)
    vermilion, board = HexColor(STRIPE), HexColor(BOARD)
    rule(pdf, 672, 0, W, board, 596)
    line(pdf, LEFT, 114, "Städteexpress", 25, "Zuglauf", vermilion)
    line(pdf, RIGHT, 114, "Ex 157", 25, "Zuglauf", vermilion, end=True)
    rule(pdf, 133, color=vermilion, thickness=3)
    fit(pdf, 264, "Rennsteig", "Zuglauf", vermilion)
    rule(pdf, 329, 0, W, vermilion, 9)
    fit(pdf, 406, "Berlin - Halle - Erfurt", "Zuglauf")
    fit(pdf, 489, "Suhl - Meiningen", "Zuglauf", x=LEFT + 51, width=WIDTH - 102)
    rule(pdf, 534, 0, W, vermilion, 9)
    stops = ("Berlin", "Halle", "Erfurt", "Suhl", "Meiningen")
    rule(pdf, 593, LEFT + 44, WIDTH - 88, INK, 3)
    for i, stop in enumerate(stops):
        x = LEFT + 44 + i * (WIDTH - 88) / 4
        pdf.setFillColor(INK)
        pdf.circle(x, H - 591.5, 8, fill=1, stroke=0)
        pdf.setFillColor(vermilion if i in (0, 4) else board)
        pdf.circle(x, H - 591.5, 4.2, fill=1, stroke=0)
        label_width = shape(stop, "Zuglauf", 21)[0]
        line(pdf, x - label_width / 2, 635, stop, 21, "Zuglauf")
    colophon(
        pdf,
        "Zuglauf   /   Ortsnamen am Reisezug",
        "Die enge Schrift lässt auch längere Ortsnamen auf einer Tafel zusammenrücken.",
        "Vorbild waren die schwarzen Streckenangaben des Zuglaufschilds „Rennsteig“ von 1976.",
    )


def dessau_page(pdf):
    page(pdf, 18)
    black, metal, paint = HexColor(ENGINE), HexColor(SILVER), HexColor(OXIDE)
    rule(pdf, 672, 0, W, paint, 596)
    fit(pdf, 226, "Dessau", "Dessau", PAPER)
    rule(pdf, 432, color=black, thickness=174)
    for x in (LEFT + 15, W / 2, RIGHT - 15):
        for top in (271, 419):
            pdf.setFillColor(metal)
            pdf.circle(x, H - top, 3, stroke=0, fill=1)
    fit(pdf, 392, "E 11 002", "Dessau", metal, x=LEFT + 31, width=WIDTH - 62)
    fit(pdf, 526, "0123456789", "Dessau", PAPER)
    rule(pdf, 555, color=PAPER, thickness=1.5)
    line(pdf, LEFT, 600, "Baureihe", 32, "Dessau", PAPER)
    line(pdf, RIGHT, 600, "E 11", 32, "Dessau", PAPER, end=True)
    line(pdf, LEFT, 648, "Strichstärke am Schild", 25, "Dessau", PAPER)
    line(pdf, RIGHT, 648, "28 mm", 25, "Dessau", PAPER, end=True)
    colophon(
        pdf,
        "Dessau   /   Lokschilder",
        "Die Eins hat eine steile Fahne, die Null einen engen Innenraum mit geraden Seiten.",
        "Anregung für das Alphabet waren die breiten Dessauer Ziffern der E 11 001 und 002.",
    )


def masche_page(pdf):
    page(pdf, 19)
    berry, blush = HexColor(RASPBERRY), HexColor(BLUSH)
    rule(pdf, 672, 0, W, blush, 596)
    line(pdf, LEFT, 114, "Mode und Handarbeit", 23, "Masche")
    line(pdf, RIGHT, 114, "Herbst 85", 23, "Masche", end=True)
    rule(pdf, 130)
    fit(pdf, 260, "masche", "Masche", berry)
    rule(pdf, 292, color=berry, thickness=3)
    fit(pdf, 381, "Mäntel aus Wolle", "Masche")
    rule(pdf, 468, 0, W, berry, 58)
    line(pdf, LEFT, 450, "Schnittbogen", 31, "Masche", blush)
    line(pdf, RIGHT, 450, "36 bis 48", 31, "Masche", blush, end=True)
    fit(pdf, 591, "Rot & Rosa", "Masche", berry)
    line(pdf, LEFT, 647, "Ein Schal für zwei", 28, "Masche")
    line(pdf, RIGHT, 647, "Modell 18", 28, "Masche", end=True)
    colophon(
        pdf,
        "Masche   /   Modeheft",
        "Im kleinen m verbinden feine Bögen die breiten Stämme. Das c endet in einer Kugel.",
        "Die Anregung gab der Titel von „modische maschen“ aus dem Herbst 1985.",
    )


def schlaghose_page(pdf):
    page(pdf, 20)
    denim, hide, cocoa = map(HexColor, (DENIM, HIDE, COCOA))
    rule(pdf, 672, 0, W, denim, 596)
    fit(pdf, 175, "Schlaghose", "Schlaghose", hide)
    # A stitched oval patch held by two loops of denim.
    pdf.setFillColor(hide)
    pdf.ellipse(LEFT, H - 534, RIGHT, H - 216, stroke=0, fill=1)
    pdf.saveState()
    pdf.setStrokeColor(cocoa)
    pdf.setLineWidth(1.7)
    pdf.setDash(6, 4)
    pdf.ellipse(LEFT + 12, H - 522, RIGHT - 12, H - 228)
    pdf.restoreState()
    for x in (LEFT + 33, RIGHT - 33):
        rule(pdf, 414, x - 5, 10, cocoa, 78)
        rule(pdf, 400, 0 if x < W / 2 else x, LEFT + 33, denim, 50)
    for text, top, size in (("Zwickau", 288, 30), ("Größe 48", 485, 29)):
        line(
            pdf, (W - shape(text, "Schlaghose", size)[0]) / 2, top, text, size, "Schlaghose", cocoa
        )
    fit(pdf, 420, "Cord", "Schlaghose", cocoa, x=LEFT + 85, width=WIDTH - 170)
    rule(pdf, 572, color=hide)
    line(pdf, LEFT, 631, "Weites Bein", 42, "Schlaghose", PAPER)
    line(pdf, RIGHT, 631, "76 cm", 42, "Schlaghose", PAPER, end=True)
    colophon(
        pdf,
        "Schlaghose   /   Jeansetikett",
        "Im kleinen o liegt der Innenraum hoch. Dadurch wirkt der untere Bogen besonders schwer.",
        "Vorbild für die Formen war der Aufnäher einer Goldfuchs-Jeans aus Zwickau.",
    )


def blitzlicht_page(pdf):
    page(pdf, 21)
    plum, rose = HexColor(LILAC), HexColor(ROSE)
    rule(pdf, 672, 0, W, rose, 596)
    # The packaging grid stays upright behind the slanted letters.
    grid = HexColor("#D686AC")
    for x in range(-10, 11):
        rule(pdf, 672, W / 2 + x * 28, 0.65, grid, 596)
    for top in range(94, 672, 28):
        rule(pdf, top, 0, W, grid)
    line(pdf, LEFT, 128, "Studio 85", 26, "Blitzlicht", plum)
    line(pdf, RIGHT, 128, "Nr. 03", 26, "Blitzlicht", plum, end=True)
    fit(pdf, 237, "BLITZLICHT", "Blitzlicht", plum, x=LEFT + 6, width=WIDTH - 12)
    rule(pdf, 420, 0, W, plum, 150)
    fit(pdf, 389, "FARBE", "Blitzlicht", rose, x=LEFT + 50, width=WIDTH - 100)
    for i, (name, shade) in enumerate((("Rosa", ROSE), ("Eisblau", SKY), ("Limette", LIME))):
        x = LEFT + (i + 0.5) * WIDTH / 3
        pdf.setStrokeColor(plum)
        pdf.setLineWidth(3)
        pdf.setFillColor(HexColor(shade))
        pdf.circle(x, H - 522, 58, stroke=1, fill=1)
        number = f"0{i + 1}"
        line(pdf, x - shape(number, "Blitzlicht", 49)[0] / 2, 539, number, 49, "Blitzlicht", plum)
        line(pdf, x - shape(name, "Blitzlicht", 29)[0] / 2, 630, name, 29, "Blitzlicht", plum)
    colophon(
        pdf,
        "Blitzlicht   /   Kosmetik",
        "Die Buchstaben neigen sich um 16 Grad nach rechts. Beide Schnitte bleiben waagerecht.",
        "Anregung für den Entwurf war die Verpackung der Kosmetikserie Florena Action von 1985.",
    )


EDITIONS = (
    (
        "Welle",
        "Plattenhülle",
        "Rh",
        "Die Bässe rollen",
        "Seite B",
        "33 U/min",
        "#2B1846",
        "#FFE257",
        "Weite Bögen und spitze Enden geben der Zeile ihren Rhythmus.",
        "Anregung war Klaus Vonderwerths Hülle für die AMIGA-Platte „Rhythmus 72“.",
    ),
    (
        "Antrieb",
        "Bandname",
        "ab",
        "autokino",
        "Reihe 03",
        "22 Uhr",
        "#FF9767",
        "#302048",
        "Das a öffnet den Kreis. Das b führt ihn mit einem geraden Strich nach oben.",
        "Vorbild war der Bandname Automobil auf der Rückseite von „Disco Tip“ aus dem Jahr 1977.",
    ),
    (
        "Solist",
        "Jazzplatte",
        "Ja",
        "Jazz am Fluss",
        "Quartett",
        "Nr. 07",
        "#231B17",
        "#FFBF47",
        "Breite Plattenserifen treffen am Fuß des J auf einen runden Abschluss.",
        "Vorbild war das J auf einer Jazzplatte von Nat King Cole. Das Cover ist von Christoph Ehbets.",
    ),
    (
        "Tanzabend",
        "Getränkekarte",
        "JU",
        "TANZ IM MAI",
        "Einlass",
        "19 Uhr",
        "#501957",
        "#FFDE8D",
        "Runde Umrisse verbinden Großbuchstaben und kleinere Kapitälchen.",
        "Angeregt von einer Getränkekarte zum „Jugendtanz“ am Berliner Fernsehturm von 1974.",
    ),
    (
        "Klause",
        "Speisekarte",
        "Kl",
        "Abendbrot",
        "Küche",
        "bis 23 Uhr",
        "#FFAC48",
        "#24180E",
        "Die gebrochenen Bögen bilden scharfe Ecken und kleine Rauten.",
        "Anregung war die Speisekarte der Astoria Klause im Leipziger Interhotel von 1974.",
    ),
    (
        "Zwinger",
        "Tanzcafé",
        "Zw",
        "am kai",
        "Tanz",
        "ab acht",
        "#173C48",
        "#A1FFFF",
        "Die niedrigen, breiten Buchstaben ergeben eine feine Linie über die ganze Zeile.",
        "Vorbild war der Schriftzug „am Zwinger“ auf einer Dresdner Speisekarte.",
    ),
    (
        "Glanz",
        "Buchtitel",
        "KO",
        "KINO",
        "Reihe",
        "08",
        "#77211D",
        "#FFF1CB",
        "Die schmale Lichtkante folgt der Rundung des O und den schrägen Armen des K.",
        "Anregung war der Titel des Buchs „Kosmetik“ aus dem Verlag für die Frau.",
    ),
    (
        "Duett",
        "Flakon",
        "tt",
        "violett",
        "Eau de parfum",
        "15 ml",
        "#F1DCDD",
        "#431634",
        "Schmale Stämme und feine Querstriche. Zwei kleine t bilden ein Paar.",
        "Das Etikett auf der Florena-Dose „Quartett apart“ gab die Idee für den Entwurf.",
    ),
    (
        "Fanfare",
        "Faltschachtel",
        "Fa",
        "Farbe",
        "Kupferrot",
        "Nr. 6",
        "#FFD1AF",
        "#8A1044",
        "Weich abgerundete Serifen geben dem F einen breiten Stand.",
        "Drei Buchstaben auf der Florena-Schachtel „Fan“ gaben die Anregung für das Alphabet.",
    ),
    (
        "Luftsprung",
        "Radsport",
        "An",
        "Gegenwind",
        "Etappe 4",
        "85 km",
        "#103831",
        "#FFE99C",
        "Ein schneller Strich nach rechts, ein kurzer Bogen zurück. Die Zeile neigt sich nach vorn.",
        "Vorbild war „Anekdoten“ auf einem Friedensfahrt-Heft von Klaus Ullrich aus dem Jahr 1962.",
    ),
    (
        "Elfmeter",
        "Sportzeitung",
        "wo",
        "Tor am Abend",
        "Heimspiel",
        "3 zu 2",
        "#F6EDCB",
        "#14296C",
        "Der dunkle Rand und die Punkte im Inneren ergeben zusammen einen zweiten Ton.",
        "Angeregt vom Zeitungskopf der „fuwo“ vom 23. Mai 1989.",
    ),
    (
        "Rennbahn",
        "Motorsport",
        "50",
        "START",
        "Runde 50",
        "1:28,4",
        "#7C151D",
        "#FFE3A0",
        "Eine helle Linie folgt den Ecken der Ziffern. Aus der 50 wurde ein ganzes Alphabet.",
        "Vorbild war ein Kahla-Krug zum 50. Internationalen Schleizer Dreieck-Rennen.",
    ),
    (
        "Saison",
        "Reiseprospekt",
        "R8",
        "Winterreisen",
        "Januar",
        "1981",
        "#A8013D",
        "#FFF3D1",
        "Die Ziffern sind ebenso schmal wie die hohen Buchstaben. Achte auf die beiden Bögen der 8.",
        "Angeregt vom Saisonprospekt „Reisen ’80/’81“ des Reisebüros der DDR.",
    ),
    (
        "Seebad",
        "Wanderkarte",
        "ÜG",
        "KÜSTE",
        "Wanderweg",
        "12 km",
        "#FDDED1",
        "#96241B",
        "Die Umlautstriche reichen in das Ü hinein. So bleibt der obere Rand der Zeile fast gerade.",
        "Vorbild war der rote Titelstreifen auf einer Wanderkarte von Rügen.",
    ),
    (
        "Flugplan",
        "Sommerflugplan",
        "FL",
        "ABFLUG",
        "Tor 6",
        "07.40",
        "#123568",
        "#FFF2DA",
        "Breite Buchstaben und flache Enden bilden eine geschlossene, nach rechts geneigte Zeile.",
        "Der Schriftzug auf dem Interflug-Sommerflugplan von 1988 gab die Anregung.",
    ),
    (
        "Reigen",
        "Süßtafel",
        "Sc",
        "Zuckerguss",
        "Mit Nüssen",
        "100 g",
        "#155039",
        "#FFF6DA",
        "Die runden Kleinbuchstaben folgen dem Schwung des großen S.",
        "Anregung war die weiße Schrift auf der grünen Rotstern-Süßtafel „Schlager“ von 1976.",
    ),
    (
        "Konfekt",
        "Schokoladenpapier",
        "Co",
        "Bonbons",
        "Orange",
        "12 Stück",
        "#442414",
        "#FFD097",
        "Runde Kappen schließen das C ab. Beim o trifft die Kontur wieder auf ihren Anfang.",
        "Vorbild war das Papier von „Cocos in Schokolade“ mit dem Vermerk „Design Forchner“.",
    ),
    (
        "Kiste",
        "Flaschenetikett",
        "CC",
        "BRAUSE",
        "Zitrone",
        "0,5 l",
        "#FFCC48",
        "#30201D",
        "Kantige Buchstaben und versetzte Kanten lassen die Zeichen räumlich erscheinen.",
        "Die beiden großen C auf einem Club-Cola-Etikett aus Zernsdorf gaben die Idee für den Entwurf.",
    ),
)


def edition_page(pdf, number, item):
    """Use a different printed format for each set of three lettering studies."""
    name, kind, pair, sample, label, value, background, ink, detail, reference = item
    page(pdf, number)
    bg, fg = HexColor(background), HexColor(ink)
    rule(pdf, 672, 0, W, bg, 596)

    def center(text, y, limit, width=WIDTH, x=W / 2, color=fg):
        size = min(limit, width / shape(text, name, 1)[0])
        advance = shape(text, name, size)[0]
        line(pdf, x - advance / 2, y + size * 0.31, text, size, name, color)

    def circle(x, y, radius, color=fg, *, solid=False):
        pdf.setLineWidth(1.6)
        pdf.setStrokeColor(color)
        pdf.setFillColor(color)
        pdf.circle(x, H - y, radius, stroke=1, fill=int(solid))

    def band(y, height):
        rule(pdf, y + height / 2, 0, W, fg, height)

    if number <= 24:
        # A record sleeve, with the lettering repeated on the centre label.
        center(name, 146, 114, WIDTH - 20)
        for radius in (118, 127, 136, 145):
            circle(W / 2, 373, radius)
        circle(W / 2, 373, 91, solid=True)
        circle(W / 2, 373, 6, bg, solid=True)
        center(pair, 335, 56, 121, color=bg)
        center(value, 409, 23, 128, color=bg)
        center(label, 374, 23, 104, 91)
        center("STEREO", 374, 23, 104, W - 91)
        center(sample, 596, 102, WIDTH - 12)
    elif number <= 27:
        for inset, thickness in ((18, 2), (25, 1)):
            pdf.setLineWidth(thickness)
            pdf.setStrokeColor(fg)
            pdf.rect(inset, H - 672 + inset, W - inset * 2, 596 - 2 * inset)
        center(name, 185, 106, WIDTH - 22)
        rule(pdf, 263, color=fg, thickness=1.5)
        center(sample, 333, 90, WIDTH - 20)
        center(pair, 462, 125)
        rule(pdf, 548, color=fg, thickness=1.5)
        center(label, 591, 39, 223, W / 4)
        center(value, 591, 39, 223, W * 0.75)
    elif number <= 30:
        center(label, 139, 34)
        for radius in (51, 60):
            circle(W / 2, 238, radius)
        center(pair, 238, 56, 83)
        center(name, 377, 119)
        band(516, 123)
        center(sample, 516, 93, WIDTH - 12, color=bg)
        center(value, 625, 33)
    elif number <= 33:
        for i in range(3):
            rule(pdf, 100 + i * 12, 0, W, fg, 5)
        center(name, 203, 100, WIDTH - 22)
        band(372, 179)
        center(pair, 372, 150, 218, W / 4, bg)
        center(value, 372, 70, 212, W * 0.75, bg)
        rule(pdf, 445, W / 2, 1.5, bg, 145)
        center(sample, 542, 98, WIDTH - 28)
        center(label, 629, 32)
    elif number <= 36:
        center(name, 165, 122, WIDTH - 20)
        rule(pdf, 252, 0, W, fg, 2)
        center(sample, 349, 126, WIDTH - 30)
        band(548, 172)
        center(label, 510, 43, 251, 168, bg)
        center(value, 585, 51, 251, 168, bg)
        circle(431, 548, 70, bg)
        center(pair, 548, 73, 110, 431, bg)
    else:
        center(name, 167, 107, WIDTH - 26)
        band(362, 151)
        center(sample, 362, 105, WIDTH - 26, color=bg)
        for pos, text in enumerate((label, pair, value)):
            x = W / 2 + (pos - 1) * 178
            circle(x, 555, 77)
            center(text, 555, 54 if pos == 1 else 29, 119, x)
    colophon(pdf, f"{name}   /   {kind}", detail, reference)


STUDIES = (
    (
        "Fibel",
        "Schreibheft",
        "oe",
        "Sonne und Wind",
        "Montag",
        "Heft 1",
        "#fff9ec",
        "#183d95",
        "Kleine Buchstaben verbinden sich auf zwei Höhen. Vergleiche oe und ne.",
        "Eine freie Studie zur Schulausgangsschrift der DDR von 1968.",
    ),
    (
        "Buchkunst",
        "Buchseite",
        "ag",
        "Im Lesegarten",
        "Erstes Kapitel",
        "Seite 17",
        "#ede3c9",
        "#492420",
        "Das a und das g wechseln in der Kursiven ihre Form.",
        "Anregung war Albert Kaprs Leipziger Antiqua für den VEB Typoart.",
    ),
    (
        "Export",
        "Transportkiste",
        "B8",
        "ROBOTRON",
        "KISTE 04",
        "BERLIN",
        "#dbac6e",
        "#231d13",
        "Stege halten die Innenflächen der Zeichen beim Schneiden fest.",
        "Nach einer Schablonenaufschrift auf einer Transportkiste für Robotron-Geräte.",
    ),
    (
        "Gegenstrom",
        "Konzertplakat",
        "89",
        "Krach im Hof",
        "Einlass 19 Uhr",
        "20. Mai",
        "#201a19",
        "#ffdb99",
        "Kippende Ziffern und unregelmäßige Ränder geben den Takt vor.",
        "Zwei Konzertplakate von 1987 und 1989 gaben die Anregung.",
    ),
    (
        "Messzahl",
        "Messgerät",
        "28",
        "+012.805",
        "X 03",
        "mm",
        "#121f1b",
        "#c4ff6c",
        "Die 8 nutzt alle sieben Segmente der Ziffern. Für Buchstaben kommen Linien dazu.",
        "Anregung war die Anzeigeeinheit AE80 für Längen und Winkel.",
    ),
    (
        "Trickfilm",
        "Kinderbuch",
        "ei",
        "Kunterbunt",
        "Band 3",
        "ab 6",
        "#ffce46",
        "#642055",
        "Wechselnde Höhen bringen Bewegung in die Zeile.",
        "Angeregt vom Titel des Kinderbuchs „Stelzenbeins Suche nach dem Onkel“.",
    ),
    (
        "Leuchtreklame",
        "Leuchtschrift",
        "PS",
        "Nachtpost",
        "Schalter 2",
        "bis 22 Uhr",
        "#231837",
        "#ffbbda",
        "Die schmalen Öffnungen erinnern an die Enden gebogener Leuchtröhren.",
        "Vorbild waren die vier Buchstaben am Postamt N 4 am Berliner Nordbahnhof.",
    ),
    (
        "Wertzeichen",
        "Wertdruck",
        "50",
        "Fünfzig",
        "Nr. 0724",
        "Serie B",
        "#fbded9",
        "#70183e",
        "Feine Binnenlinien geben den Ziffern eine zweite Kontur.",
        "Die 50 auf einem Fünfzig-Mark-Schein der DDR gab die Anregung.",
    ),
    (
        "Lichtspiel",
        "Filmvorspann",
        "BE",
        "BERLIN",
        "Rolle 1",
        "35 mm",
        "#171819",
        "#fffbe6",
        "Eine feine Lichtkante trennt die schmalen Lettern von ihrem Schatten.",
        "Ausgangspunkt war der Vorspann des DEFA-Films „Berlin – Ecke Schönhauser …“.",
    ),
    (
        "Kaufhalle",
        "Preistafel",
        "75",
        "Pflaumenkuchen",
        "1 Stück",
        "0,75 M",
        "#fff5dc",
        "#0b437b",
        "Die Ziffern neigen sich nach rechts und stehen bündig untereinander.",
        "Vorbild war eine Preistafel für Konditorwaren aus der Sammlung des DDR Museums.",
    ),
    (
        "Lausitz",
        "Ortstafel",
        "ČЇ",
        "Budyšin",
        "Bautzen",
        "Lausitz",
        "#ffca26",
        "#131c1c",
        "Zwei Alphabete mit gemeinsamen Proportionen. Oben stehen sorbische Ortsnamen.",
        "Anregungen waren eine zweisprachige Ortstafel und ein Russischlehrbuch.",
    ),
)


def study_page(pdf, number, item):
    name, kind, pair, sample, label, value, background, ink, detail, reference = item
    page(pdf, number)
    bg, fg = HexColor(background), HexColor(ink)
    rule(pdf, 672, 0, W, bg, 596)

    def center(text, y, limit, width=WIDTH - 20, x=W / 2, color=fg, face=name):
        size = min(limit, width / shape(text, face, 1)[0])
        advance = shape(text, face, size)[0]
        line(pdf, x - advance / 2, y + size * 0.31, text, size, face, color)

    def panel(top, height, color=fg, pad=0):
        rule(pdf, top + height, pad, W - 2 * pad, color, height)

    if name == "Fibel":
        for y, text in zip(
            (180, 310, 440, 570),
            (name, sample, "Wolken über dem See", "oe   ne   ol   al"),
            strict=True,
        ):
            for offset in (-48, -12, 24, 46):
                rule(pdf, y + offset, color=HexColor("#82ACCC"))
            center(text, y, 78, WIDTH - 48)
        rule(pdf, 672, LEFT, 1, HexColor("#C45860"), 596)
    elif name == "Buchkunst":
        center(name, 160, 91)
        center(label, 242, 22)
        rule(pdf, 277, color=fg)
        center(sample, 337, 60, face="BuchkunstItalic")
        for y, text in enumerate(
            (
                "Im Garten hinter der Bibliothek",
                "lagen die ersten Äpfel im Gras.",
                "Ich legte das Buch zur Seite",
                "und ließ die Seite offen.",
            )
        ):
            center(text, 412 + y * 36, 26)
        rule(pdf, 576, color=fg)
        center("ag   ff   123", 618, 32, 220, W * 0.28)
        center("ag   ff   123", 618, 32, 220, W * 0.72, face="BuchkunstItalic")
    elif name == "Export":
        for y in (95, 615):
            panel(y, 36)
        center(name.upper(), 212, 93)
        center(sample, 361, 98)
        rule(pdf, 453, color=fg, thickness=3)
        center(label, 520, 45, 215, W * 0.26)
        center(value, 520, 45, 215, W * 0.74)
    elif name == "Gegenstrom":
        center(name, 159, 95)
        panel(244, 235)
        center(sample, 356, 112, color=bg)
        center(value, 536, 72)
        center(label, 622, 38)
    elif name == "Messzahl":
        center(name, 160, 78)
        panel(246, 224, pad=18)
        panel(250, 216, bg, 22)
        center(sample, 351, 112)
        center("0123456789", 537, 58)
        center("X 03    Y 14    +8 mm", 615, 31)
    elif name == "Trickfilm":
        for x, y, radius in ((77, 148, 34), (162, 120, 14), (W - 112, 570, 45), (W - 197, 616, 16)):
            pdf.setFillColor(fg)
            pdf.circle(x, H - y, radius, fill=1, stroke=0)
        center(name, 269, 99)
        center(sample, 417, 102)
        center(label, 568, 32, 200, 155)
    elif name == "Leuchtreklame":
        for offset in (0, 5):
            pdf.setStrokeColor(fg)
            pdf.roundRect(
                24 + offset,
                H - 630 + offset,
                W - 48 - 2 * offset,
                510 - 2 * offset,
                34,
                stroke=1,
                fill=0,
            )
        center(name, 206, 74)
        center(sample, 364, 108)
        center(label, 501, 43)
        center(value, 566, 33)
    elif name == "Wertzeichen":
        for y in (98, 628):
            for i in range(7):
                rule(pdf, y + i * 3, color=fg)
        center(name, 198, 62)
        center(pair, 355, 238)
        center(sample, 518, 60)
        center(label, 590, 26, 220, W * 0.27)
        center(value, 590, 26, 220, W * 0.73)
    elif name == "Lichtspiel":
        for x in (11, W - 34):
            for y in range(92, 660, 38):
                rule(pdf, y + 13, x, 23, fg, 17)
        center(name, 217, 129)
        center(sample, 422, 210)
        center(label, 601, 47, 190, W * 0.27)
        center(value, 601, 47, 190, W * 0.73)
    elif name == "Kaufhalle":
        center(name, 168, 91)
        for i, (product, price) in enumerate(
            ((sample, "0,75"), ("Apfelkuchen", "0,65"), ("Hörnchen", "0,30"), ("Mohnzopf", "1,20"))
        ):
            rule(pdf, 253 + i * 90, color=fg)
            center(product, 291 + i * 90, 41, 306, 200)
            center(price, 291 + i * 90, 41, 126, 477)
        rule(pdf, 613, color=fg)
    elif name == "Lausitz":
        pdf.setStrokeColor(fg)
        pdf.setLineWidth(7)
        pdf.roundRect(24, H - 648, W - 48, 548, 30, stroke=1, fill=0)
        center(sample, 199, 97)
        center("Chóśebuz", 320, 91)
        rule(pdf, 400, color=fg, thickness=2)
        center("Читаем вместе", 479, 58, WIDTH - 55)
        center("Łódź    Київ    Мінск    София", 569, 35, WIDTH - 55)
    colophon(pdf, f"{name}   /   {kind}", detail, reference)


def cover():
    """Render the repository sample using only the actual font binaries."""
    width, height = 720, 360
    cream, black = "#F7F6F0", "#151914"
    cells = (
        (
            "Grotesk",
            "Bold",
            "Wegweiser",
            "Hauptbahnhof   →   Gleis 8",
            "#C4330F",
            cream,
        ),
        (
            "Fernsehen",
            "Bildfunk",
            "Bildfunk",
            "19.30 Uhr   Das Wetter",
            "#073DB9",
            cream,
        ),
        (
            "Schreibmaschine",
            "Typenrad",
            "Typenrad",
            "Erfurt, den 12. Oktober 1989",
            CHARCOAL,
            ORANGE,
        ),
        (
            "Pixel",
            "Raster80",
            "Raster 80",
            'print("Grüße aus Leipzig!")',
            EMERALD,
            MINT,
        ),
        (
            "Plakat",
            "Kraftwerk",
            "Kraftwerk",
            "Freitag, 20 Uhr   Hafenbühne",
            POPPY,
            black,
        ),
        ("Versalien", "Stahlbau", "STAHLBAU", "HALLE 03   TOR B", GOLD, black),
        ("Drei Linien", "Mehrspur", "MEHRSPUR", "SEITE A   STEREO", VIOLET, PINK),
        (
            "Verzeichnis",
            "Register",
            "Register",
            "08.27   Dresden   Gleis 09",
            GREEN,
            cream,
        ),
        ("Lesetext", "Lesesaal", "Lesesaal", "Die letzte Seite", cream, WINE),
        ("Leitstand", "Messwarte", "Messwarte", "Pumpe 02 ───▶ 245 kPa", PANEL, PHOSPHOR),
        ("Maschine", "Vorschub", "Vorschub", "X +0248.650   Y −0012.080", ICE, MACHINE),
        ("Punktmatrix", "Leuchtpunkt", "LEUCHTPUNKT", "HALLE 03 / PUMPE BEREIT", DISPLAY, LAMP),
        ("Geräteschild", "Gravur", "Gravur", "Gebläse 03   220 V", ENAMEL, cream),
        ("Gleisbild", "Stellwerk", "Stellwerk", "West ──⊕── Ost", TILE, black),
        ("Leuchtschrift", "Foyer", "Foyer", "Großer Saal   →   5", black, LIGHT),
        ("Straßenbahn", "Zielfilm", "Zielfilm", "16   Lößnig", TRAM, IVORY),
        ("Städteexpress", "Zuglauf", "Zuglauf", "Berlin - Halle - Erfurt", BOARD, STRIPE),
        ("Lokschilder", "Dessau", "Dessau", "E 11 002", OXIDE, SILVER),
        ("Modeheft", "Masche", "Masche", "Mäntel aus Wolle", BLUSH, RASPBERRY),
        ("Jeans", "Schlaghose", "Schlaghose", "Cord   Größe 48", DENIM, HIDE),
        ("Kosmetik", "Blitzlicht", "Blitzlicht", "FARBE   Studio 85", ROSE, LILAC),
        *(
            (kind, name, name, sample, bg, fg)
            for name, kind, _, sample, _, _, bg, fg, _, _ in (*EDITIONS, *STUDIES)
        ),
    )
    image = Image.new("RGB", (3 * width, (len(cells) + 2) // 3 * height))
    pen = ImageDraw.Draw(image)
    for i, (category, style, title, sample, background, color) in enumerate(cells):
        x, y = i % 3 * width, i // 3 * height
        pen.rectangle((x, y, x + width - 1, y + height - 1), fill=background)
        for text, face, baseline, limit in (
            (f"{i + 1:02}   /   {category.upper()}", "Medium", 59, 24),
            (title, style, 208, 148),
            (sample, style, 309, 46),
        ):
            advance = max(
                shape(text, face, 1)[0],
                ImageFont.truetype(PATHS[face], 1000).getlength(text) / 1000,
            )
            size = min(limit, int((width - 84) / advance))
            if face in ("Bildfunk", "Raster80"):
                size -= size % 20
            font = ImageFont.truetype(PATHS[face], size)
            if font.getlength(text) > width - 76:
                raise ValueError(f"Cover line too wide: {text}")
            pen.text((x + 42, y + baseline), text, font=font, anchor="ls", fill=color)
    if len(cells) % 3 != 2:
        raise ValueError("The cover needs one free cell for the edition details")
    x, y = 2 * width, image.height - height
    pen.rectangle((x, y, image.width, image.height), fill=black)
    for text, face, baseline, size in (
        ("OSTSATZ", "Bold", 59, 24),
        (f"{len(cells)} Familien", "Bold", 208, 100),
        ("SIL Open Font License 1.1", "Medium", 309, 38),
    ):
        font = ImageFont.truetype(PATHS[face], size)
        pen.text((x + 42, y + baseline), text, font=font, anchor="ls", fill=cream)
    image.save(ROOT / "Ostsatz.png")


def main():
    missing = [p.name for p in PATHS.values() if not p.is_file()]
    if missing:
        raise SystemExit("Missing fonts: " + ", ".join(missing))
    for style, path in PATHS.items():
        pdfmetrics.registerFont(EmbeddedFont(style, str(path)))
    output = BytesIO()
    pdf = Canvas(output, pagesize=A4, initialFontName="Regular", invariant=True, lang="de-DE")
    pdf.setAuthor("civico GmbH")
    pdf.setCreator("civico GmbH")
    pdf.setSubject(
        ", ".join(
            (
                "Wegweiser",
                "Bildfunk",
                "Typenrad",
                "Raster 80",
                *PRINT_FAMILIES,
                *TECHNICAL_FAMILIES,
                *DISPLAY_FAMILIES,
            )
        )
    )
    pdf.setTitle("Ostsatz / Schriftprobe 0.1")
    poster(pdf)
    samples(pdf)
    screen_page(pdf)
    monospace_page(pdf)
    kraftwerk_page(pdf)
    stahlbau_page(pdf)
    mehrspur_page(pdf)
    register_page(pdf)
    lesesaal_page(pdf)
    messwarte_page(pdf)
    vorschub_page(pdf)
    leuchtpunkt_page(pdf)
    gravur_page(pdf)
    stellwerk_page(pdf)
    foyer_page(pdf)
    zielfilm_page(pdf)
    zuglauf_page(pdf)
    dessau_page(pdf)
    masche_page(pdf)
    schlaghose_page(pdf)
    blitzlicht_page(pdf)
    for number, item in enumerate(EDITIONS, start=22):
        edition_page(pdf, number, item)
    for number, item in enumerate(STUDIES, start=40):
        study_page(pdf, number, item)
    pdf.save()
    cover()
    (ROOT / "Ostsatz.pdf").write_bytes(output.getvalue())


if __name__ == "__main__":
    main()

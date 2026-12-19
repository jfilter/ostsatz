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
    FAMILY,
    OUT,
    PIXEL_STEM,
    PRINT_FAMILIES,
    ROOT,
    SCREEN,
    SCREEN_STEM,
    STEM,
    STYLES,
    TYPENRAD_STEM,
)

PATHS = {style: OUT / f"{STEM}-{style}.ttf" for style in STYLES}
PATHS["Bildfunk"] = OUT / f"{SCREEN_STEM}-Regular.ttf"
PATHS["Typenrad"] = OUT / f"{TYPENRAD_STEM}-Regular.ttf"
PATHS["Raster80"] = OUT / f"{PIXEL_STEM}-Regular.ttf"
for name in PRINT_FAMILIES:
    PATHS[name] = OUT / f"Ostsatz{name}-Regular.ttf"
POPPY, GOLD = "#FF6040", "#FFC92B"
VIOLET, PINK = "#33184F", "#FF9CCB"
GREEN, WINE = "#005945", "#872042"
CHARCOAL, ORANGE = "#181C22", "#FF9869"
EMERALD, MINT = "#0C221E", "#8EF3BF"
TITLES = (
    FAMILY,
    FAMILY,
    SCREEN,
    "Ostsatz Typenrad / Raster 80",
    *(f"Ostsatz {name}" for name in PRINT_FAMILIES),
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


def cover():
    """Render the repository sample using only the actual font binaries."""
    width, height = 720, 360
    image = Image.new("RGB", (3 * width, 3 * height))
    pen = ImageDraw.Draw(image)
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
    )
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
    pdf.setSubject(", ".join(("Wegweiser", "Bildfunk", "Typenrad", "Raster 80", *PRINT_FAMILIES)))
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
    pdf.save()
    cover()
    (ROOT / "Ostsatz.pdf").write_bytes(output.getvalue())


if __name__ == "__main__":
    main()

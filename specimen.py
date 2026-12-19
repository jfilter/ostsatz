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
CHARCOAL, ORANGE = "#181C22", "#FF9869"
EMERALD, MINT = "#0C221E", "#8EF3BF"
TITLES = (FAMILY, FAMILY, SCREEN, "Ostsatz Typenrad / Raster 80")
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
    run = [font.stringWidth(text, size), (SimpleNamespace(fontName=style, fontSize=size), text)]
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
    line(pdf, LEFT, 426, "\u00c4\u00d6\u00dc \u00e4\u00f6\u00fc \u00df \u1e9e", alpha_size)
    line(pdf, RIGHT, 426, "0123456789", alpha_size, end=True)
    line(pdf, LEFT, 468, "\u201e \u201c  \u00bb \u00ab  ! ? \u2026  ( ) [ ]  & @ % + = \u20ac", 24)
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
    colors = ("#F7F6F0", "#FFD03C", "#65D4D5", "#58B165", "#D181BB", "#E8583A", "#17265A")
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
    line(pdf, LEFT, 768, "Probiere die Schrift am Bildschirm in 20, 40 oder 60 Pixeln aus.", 12)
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


def cover():
    """Render the repository sample using only the actual font binaries."""
    image = Image.new("RGB", (1920, 960), "#C4330F")
    pen = ImageDraw.Draw(image)
    pen.rectangle((960, 0, 1919, 479), fill="#073DB9")
    pen.rectangle((0, 480, 959, 959), fill=CHARCOAL)
    pen.rectangle((960, 480, 1919, 959), fill=EMERALD)

    def label(x, y, text, style, size, color="#F7F6F0"):
        shape(text, style, size)
        font = ImageFont.truetype(PATHS[style], size)
        if font.getlength(text) > 840:
            raise ValueError(f"Cover line too wide: {text}")
        pen.text((x, y), text, font=font, anchor="ls", fill=color)

    label(60, 84, "01   /   GROTESK", "Medium", 32)
    label(1020, 84, "02   /   FERNSEHEN", "Medium", 32)
    label(56, 281, "Wegweiser", "Bold", 164)
    label(1012, 281, "Bildfunk", "Bildfunk", 180)
    label(60, 416, "Hauptbahnhof   →   Gleis 8", "Regular", 48)
    label(1020, 416, "19.30 Uhr   Das Wetter", "Bildfunk", 40)
    label(60, 564, "03   /   SCHREIBMASCHINE", "Medium", 32, ORANGE)
    label(1020, 564, "04   /   PIXEL", "Medium", 32, MINT)
    label(54, 761, "Typenrad", "Typenrad", 170, ORANGE)
    label(1020, 761, "Raster 80", "Raster80", 180, MINT)
    label(60, 896, "Erfurt, den 12. Oktober 1989", "Typenrad", 48)
    label(1020, 896, 'print("Grüße aus Leipzig!")', "Raster80", 50)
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
    pdf.setSubject("Wegweiser, Bildfunk, Typenrad und Raster 80")
    pdf.setTitle("Ostsatz / Schriftprobe 0.1")
    poster(pdf)
    samples(pdf)
    screen_page(pdf)
    monospace_page(pdf)
    pdf.save()
    cover()
    (ROOT / "Ostsatz.pdf").write_bytes(output.getvalue())


if __name__ == "__main__":
    main()

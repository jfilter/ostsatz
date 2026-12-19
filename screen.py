"""Draw Bildfunk on a grid of 20 cells per em. Rows run from top to bottom."""

import re
from unicodedata import decomposition

import pyclipper
from ufoLib2 import Font

from draw import name
from screen_letters import LETTERS

CELL = 50


def repeat(row, count):
    return [row] * count


def double(rows, gap=".."):
    return [row + gap + row for row in rows]


def mirror(rows):
    return [row[::-1] for row in rows]


def rotate(rows):
    return ["".join(col[::-1]) for col in zip(*rows, strict=True)]


def symbols():
    dot = ["##", "##"]
    comma = [".##", ".##", ".#.", "##."]
    apostrophe = comma
    paren = ["...##", "..##.", ".##.."] + repeat("##...", 10) + [".##..", "..##.", "...##"]
    brace = ["...###", "..##.."] + repeat("..##..", 4) + [".##...", "##...."]
    brace += brace[::-1]
    bracket = ["#####"] + repeat("##...", 14) + ["#####"]
    slash = ["." * x + "##" + "." * (7 - x) for x in range(7, -1, -1) for _ in range(2)]
    chevron = ["...##", "..##.", ".##..", "##...", ".##..", "..##.", "...##"]
    angle = ["." * x + "###" + "." * (6 - x) for x in (6, 4, 2, 0, 2, 4, 6)]
    arrow = ["....##......", "...##.......", "..##........", ".##........."]
    arrow = arrow + repeat("#" * 12, 2) + arrow[::-1]
    question = [
        "..#####..",
        ".#######.",
        "##.....##",
        "##.....##",
        ".......##",
        "......##.",
        ".....##..",
        "....##...",
        "...##....",
        "...##....",
        ".........",
        ".........",
        "...##....",
        "...##....",
    ]
    cross = ["##......##", ".##....##.", "..##..##..", "...####...", "....##...."]
    bar = ["#########"] * 2
    plus = repeat("....##....", 4) + repeat("##########", 2) + repeat("....##....", 4)
    tilde = [".###....#", "##.##..##", "#...####."]
    percent = [
        ".###......##",
        "##.##....##.",
        "##.##....##.",
        "##.##...##..",
        ".###...##...",
        "......##....",
        "......##....",
        ".....##.....",
        ".....##.....",
        "....##..###.",
        "...##..##.##",
        "..##...##.##",
        "..##...##.##",
        ".##.....###.",
    ]
    ampersand = [
        "...####....",
        "..######...",
        ".##....##..",
        ".##....##..",
        "..##..##...",
        "...####....",
        "...###.....",
        "..#####.###",
        ".##..##..##",
        "##....####.",
        "##.....##..",
        "##....####.",
        ".######.###",
        "..####...##",
    ]
    euro = [
        ".....#####.",
        "....#######",
        "...##....##",
        "..##.......",
        "..##.......",
        "##########.",
        "..##.......",
        "..##.......",
        "#########..",
        "..##.......",
        "..##.......",
        "...##....##",
        "....#######",
        ".....#####.",
    ]
    number = repeat("...##...##.", 3) + repeat("###########", 2) + repeat("..##...##..", 4)
    number += repeat("###########", 2) + repeat(".##...##...", 3)
    at = [
        "....######....",
        "..##########..",
        ".##........##.",
        "##..........##",
        "##...###.##.##",
        "##..#######.##",
        "##.##....##.##",
        "##.##....##.##",
        "##.##....##.##",
        "##..#########.",
        "##...####.##..",
        ".##...........",
        "..##########..",
        "....#######...",
    ]
    dollar = [
        "....##....",
        "....##....",
        "..######..",
        ".########.",
        "##..##..##",
        "##..##....",
        ".##.##....",
        "..#####...",
        "...#####..",
        "....##.##.",
        "....##..##",
        "##..##..##",
        ".########.",
        "..######..",
        "....##....",
        "....##....",
    ]
    section = [
        "..####..",
        ".######.",
        "##....##",
        "##......",
        ".###....",
        ".#####..",
        "##..###.",
        "##....##",
        ".###..##",
        "..#####.",
        "....###.",
        "......##",
        "##....##",
        ".######.",
        "..####..",
    ]
    return {
        ".notdef": (14, ["#########"] + repeat("##.....##", 12) + ["#########"]),
        ".": (2, dot),
        ",": (2, comma),
        ":": (10, dot + repeat("..", 6) + dot),
        ";": (10, [".##", ".##"] + repeat("...", 6) + comma),
        "!": (14, repeat("##", 10) + ["..", ".."] + dot),
        "?": (14, question),
        "'": (14, repeat("##", 4)),
        '"': (14, repeat("##..##", 4)),
        "’": (14, apostrophe),
        "‘": (14, rotate(rotate(apostrophe))),
        "‚": (2, comma),
        "“": (14, double(rotate(rotate(apostrophe)), ".")),
        "”": (14, double(apostrophe, ".")),
        "„": (2, double(comma, ".")),
        "…": (2, repeat("##...##...##", 2)),
        "·": (6, dot),
        "•": (7, [".##.", "####", "####", ".##."]),
        "(": (15, paren),
        ")": (15, mirror(paren)),
        "{": (15, brace),
        "}": (15, mirror(brace)),
        "[": (15, bracket),
        "]": (15, mirror(bracket)),
        "/": (15, slash),
        "\\": (15, mirror(slash)),
        "|": (15, repeat("##", 18)),
        "¦": (15, repeat("##", 8) + ["..", ".."] + repeat("##", 8)),
        "‹": (9, chevron),
        "›": (9, mirror(chevron)),
        "«": (9, double(chevron, "")),
        "»": (9, double(mirror(chevron), "")),
        "<": (9, angle),
        ">": (9, mirror(angle)),
        "←": (11, arrow),
        "→": (11, mirror(arrow)),
        "↑": (12, rotate(arrow)),
        "↓": (12, rotate(arrow)[::-1]),
        "-": (6, repeat("######", 2)),
        "–": (6, repeat("#" * 10, 2)),
        "—": (6, repeat("#" * 18, 2)),
        "_": (-2, repeat("#" * 10, 2)),
        "+": (10, plus),
        "−": (6, bar),
        "=": (8, bar + ["." * 9] * 2 + bar),
        "±": (12, plus + ["." * 10] + ["#" * 10]),
        "×": (10, cross + cross[-2::-1]),
        "÷": (
            10,
            ["....##...."] * 2
            + ["." * 10] * 2
            + ["#" * 10] * 2
            + ["." * 10] * 2
            + ["....##...."] * 2,
        ),
        "~": (7, tilde),
        "^": (14, ["...##...", "..####..", ".##..##.", "##....##"]),
        "`": (14, ["##..", ".##.", "..##"]),
        "´": (14, ["..##", ".##.", "##.."]),
        "*": (
            14,
            [
                "...##...",
                "#..##..#",
                ".######.",
                "..####..",
                ".######.",
                "#..##..#",
                "...##...",
            ],
        ),
        "°": (14, [".###.", "##.##", "##.##", "##.##", ".###."]),
        "%": (14, percent),
        "&": (14, ampersand),
        "€": (14, euro),
        "#": (14, number),
        "@": (14, at),
        "$": (15, dollar),
        "§": (14, section),
    }


def extras():
    one = ("..##.", ".###.", "..##.", "..##.", "..##.", "..##.", ".####")
    two = (".###.", "##.##", "...##", "..##.", ".##..", "##...", "#####")
    three = ("####.", "...##", "...##", ".###.", "...##", "...##", "####.")
    four = ("...##", "..###", ".#.##", ".#.##", "#####", "...##", "...##")

    def fraction(num, den):
        rows = [r + "." * 7 for r in num] + ["." * 7 + r for r in den]
        for y, row in enumerate(rows):
            x = 10 - round(y * 10 / 13)
            rows[y] = row[:x] + "##" + row[x + 2 :]
        return rows

    def circled(inner):
        top = ["....######....", "..##......##..", ".#..........#."]
        return top + ["#.." + r + "..#" for r in inner] + top[::-1]

    return {
        "©": (
            14,
            circled(
                [
                    "..####..",
                    ".##..##.",
                    "##......",
                    "##......",
                    "##......",
                    "##......",
                    ".##..##.",
                    "..####..",
                ]
            ),
        ),
        "®": (
            14,
            circled(
                [
                    ".#####..",
                    ".##..##.",
                    ".##..##.",
                    ".#####..",
                    ".####...",
                    ".##.##..",
                    ".##..##.",
                    ".##..##.",
                ]
            ),
        ),
        "¢": (
            12,
            [
                "....##...",
                "....##...",
                "..#####..",
                ".##.####.",
                "##..##.##",
                "##..##...",
                "##..##...",
                "##..##...",
                "##..##...",
                "##..##.##",
                ".##.####.",
                "..#####..",
                "....##...",
                "....##...",
            ],
        ),
        "£": (
            14,
            [
                "....####..",
                "...######.",
                "..##....##",
                "..##....##",
                "..##......",
                "..##......",
                "########..",
                "..##......",
                "..##......",
                "..##......",
                "..##......",
                ".##.....##",
                "##########",
                "##########",
            ],
        ),
        "¤": (
            10,
            [
                "##......##",
                ".########.",
                ".##....##.",
                ".##....##.",
                ".##....##.",
                ".##....##.",
                ".########.",
                "##......##",
            ],
        ),
        "¥": (
            14,
            [
                "##......##",
                "##......##",
                ".##....##.",
                ".##....##.",
                "..##..##..",
                "...####...",
                "##########",
                "....##....",
                "....##....",
                "##########",
                "....##....",
                "....##....",
                "....##....",
                "....##....",
            ],
        ),
        "¶": (
            14,
            [
                "..########",
                ".#########",
                *repeat("######.##.", 5),
                ".#####.##.",
                "..####.##.",
                *repeat("....##.##.", 5),
            ],
        ),
        "ª": (14, [".###.", "...##", ".####", "##.##", ".####", ".....", "#####"]),
        "º": (14, [".###.", "##.##", "##.##", "##.##", ".###.", ".....", "#####"]),
        "¬": (8, ["########", "########", "......##", "......##", "......##"]),
        "¹": (14, one),
        "²": (14, two),
        "³": (14, three),
        "¼": (14, fraction(one, four)),
        "½": (14, fraction(one, two)),
        "¾": (14, fraction(three, four)),
    }


def accents(alphabet):
    marks = {
        "0300": ["##..", ".##.", "..##"],
        "0301": ["..##", ".##.", "##.."],
        "0302": ["..##..", ".####.", "##..##"],
        "0303": [".##...#", "####.##", "#..###."],
        "0304": ["######", "######"],
        "0307": ["##", "##"],
        "0308": ["##..##", "##..##"],
        "030A": ["####", "#..#", "####"],
        "030C": ["##..##", ".####.", "..##.."],
        "0327": ["..##", ".##.", "..##", "###."],
    }
    for key, char in zip(list(marks)[2:], "ˆ˜¯˙¨˚ˇ¸", strict=True):
        yield char, (0 if char == "¸" else 14, marks[key])
    for code in range(0xC0, 0x180):
        parts = decomposition(chr(code)).split()
        if len(parts) != 2 or parts[1] not in marks:
            continue
        base = chr(int(parts[0], 16))
        if base not in "AaCcEeIiNnOoSsUuYyZzRrGg" and chr(code) not in "Ĺĺ":
            continue
        top, rows = alphabet["ı" if base == "i" else base]
        mark = marks[parts[1]]
        width = max(len(mark[0]), len(rows[0]))
        if parts[1] == "0327":
            if base not in "CcSs":
                continue
            combined = list(rows) + mark
        else:
            combined = mark + ["." * width] + list(rows)
            top += len(mark) + 1
        yield chr(code), (top, [r.center(width, ".") for r in combined])


def outline(glyph, top, rows):
    """Union horizontal runs so adjacent pixels share a single contour."""
    width = len(rows[0])
    glyph.width = (width + 2) * CELL
    paths = pyclipper.Pyclipper()
    for i, row in enumerate(rows):
        if len(row) != width or set(row) - {"#", "."}:
            raise ValueError(f"{glyph.name} row {i}: invalid bitmap {row!r}")
        y = top - i
        for match in re.finditer("#+", row):
            a, b = match.start() + 1, match.end() + 1
            paths.AddPath([(a, y), (a, y - 1), (b, y - 1), (b, y)], pyclipper.PT_SUBJECT, True)
    pen = glyph.getPen()
    for path in paths.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO):
        pen.moveTo(tuple(v * CELL for v in path[0]))
        for x, y in path[1:]:
            pen.lineTo((x * CELL, y * CELL))
        pen.closePath()


def bitmaps():
    chars = LETTERS | symbols() | extras()
    chars.update(dict(accents(LETTERS)))
    for c in "‐‑\u00ad":
        chars[c] = chars["-"]
    for c, base in [("¡", "!"), ("¿", "?")]:
        chars[c] = (10, rotate(rotate(chars[base][1])))
    return chars


def master():
    font = Font()
    for c, (top, rows) in bitmaps().items():
        glyph = font.newGlyph(name(c))
        if len(c) == 1:
            glyph.unicode = ord(c)
        outline(glyph, top, rows)
    for c in " \u00a0\u2009\u202f":
        glyph = font.newGlyph(name(c))
        glyph.unicode = ord(c)
        glyph.width = CELL * (6 if c in " \u00a0" else 3)
    return font

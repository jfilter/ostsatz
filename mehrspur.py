"""Mehrspur display capitals. Three unbroken strokes share one centre line."""

from unicodedata import decomposition

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.svgLib.path import parse_path

from draw import Drawing, name


def lanes(path, size=1, clip=None, under=None):
    """Cut two channels in a ribbon. Shared branches merge before cutting."""
    centre = pathops.Path()
    parse_path(path, centre.getPen())

    def stroke(width, skeleton=centre):
        result = pathops.Path(skeleton)
        result.stroke(width * size, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 3)
        result.convertConicsToQuads()
        result.simplify()
        return result

    outside = pathops.op(stroke(162), stroke(94), pathops.PathOp.DIFFERENCE)
    result = pathops.op(outside, stroke(34), pathops.PathOp.UNION)
    if under:
        bridge = pathops.Path()
        parse_path(under, bridge.getPen())
        result = pathops.op(result, stroke(214, bridge), pathops.PathOp.DIFFERENCE)
    if clip:
        x0, y0, x1, y1 = clip
        box = pathops.Path()
        parse_path(f"M{x0} {y0}H{x1}V{y1}H{x0}Z", box.getPen())
        result = pathops.op(result, box, pathops.PathOp.INTERSECTION)
    return result


def master():
    d = Drawing(0)
    stem = "M126 0V710"

    def rail(path, size=1, clip=None, under=None):
        lanes(path, size, clip, under).draw(RoundingPen(d.g.getPen()))

    def draw(c, width, *strokes):
        d.start(c, width)
        for stroke in strokes:
            if isinstance(stroke, str):
                rail(stroke)
            else:
                rail(*stroke)

    def clone(c, original):
        draw(c, d.font[name(original)].width)
        d.copy(original)

    def point(x, y, radius=80):
        d.ring(x - radius, y - radius, x + radius, y + radius, radius * 0.39, radius * 0.39)
        d.dot(x, y, radius * 0.53)

    def upright(c, width, *strokes):
        draw(c, width, stem, *strokes)

    draw(".notdef", 650, ("M94 55H556V655H94Z", 0.65), ("M187 192L463 518", 0.52))
    draw(" ", 300)
    # The arches in A, M and U share their vertical tangents.
    draw("A", 708, "M126 0V420C126 550 211 635 354 635S582 550 582 420V0", "M233 262H475")
    upright(
        "B", 698, "M233 629H400C607 629 607 355 400 355H233 M233 355H422C642 355 642 81 422 81H233"
    )
    draw("C", 630, "M596 629H387C220 629 111 511 111 355S220 81 387 81H596")
    upright("D", 714, "M233 629H325C485 629 603 520 603 355S485 81 325 81H233")
    draw("E", 610, "M566 629H251Q126 629 126 504V206Q126 81 251 81H566", "M233 355H510")
    draw("F", 595, "M563 629H251Q126 629 126 504V0", "M233 355H501")
    draw("G", 715, "M618 629H386C227 629 111 518 111 355S227 81 386 81H588V355H358")
    upright("H", 716, "M590 0V710", "M233 355H483")
    draw("I", 252, stem)
    draw("J", 538, "M412 710V290C412 152 329 81 207 81H28")
    upright("K", 704, ("M643 855L328 355L643 -145", 1, (0, 0, 704, 710)))
    draw("L", 565, "M126 710V206Q126 81 251 81H539")
    draw("M", 958, "M126 0V460C126 695 479 695 479 460V0 M479 0V460C479 695 832 695 832 460V0")
    upright("N", 740, "M614 0V710", ("M164 668L576 42", 1, (233, 0, 507, 710)))
    circle = "M391 635C548 635 671 512 671 355S548 75 391 75S111 198 111 355S234 635 391 635Z"
    draw("O", 782, circle)
    upright("P", 662, "M233 629H392C605 629 605 307 392 307H233")
    tail = "M472 274L698 41"
    draw("Q", 782, (circle, 1, None, tail), tail)
    upright(
        "R",
        699,
        "M233 629H395C607 629 607 315 395 315H233",
        ("M350 352L612 -93", 1, (233, 0, 673, 210)),
    )
    draw("S", 635, "M572 629H257C67 629 67 355 257 355H378C568 355 568 81 378 81H54")
    draw("T", 626, "M21 629H605", "M313 522V0")
    draw("U", 708, "M126 710V290C126 160 211 75 354 75S582 160 582 290V710")
    draw("V", 723, ("M77 800L361.5 68L646 800", 1, (12, 0, 711, 710)))
    draw("W", 958)
    d.copy("M", 958, 710, -1, -1)
    diagonal = "M53 817L655 -107"
    draw(
        "X",
        708,
        (diagonal, 1, (0, 0, 708, 710)),
        ("M655 817L53 -107", 1, (0, 0, 708, 710), diagonal),
    )
    draw("Y", 700, ("M73 780L350 321L627 780 M350 321V0", 1, (0, 0, 700, 710)))
    draw("Z", 656, "M43 629H619", "M37 81H613", ("M606 643L50 67", 1, (37, 188, 619, 522)))
    draw(
        "ẞ",
        724,
        "M126 0V440C126 554 207 635 338 635C490 635 546 545 477 441L415 352H456C663 352 663 81 456 81H233",
    )
    clone("ß", "ẞ")

    # Tabular figures.
    draw(
        "0",
        680,
        "M111 410C111 557 204 635 340 635S569 557 569 410V300C569 153 476 75 340 75S111 153 111 300Z",
    )
    draw("1", 680, ("M159 433L470 578V0", 1, (38, 0, 580, 710)))
    draw("2", 680, "M76 629H420C619 629 619 355 420 355H267C178 355 121 300 121 210V81H608")
    draw("3", 680, "M68 629H389C592 629 592 355 389 355H160 M160 355H409C622 355 622 81 409 81H68")
    draw("4", 680, ("M406 788L123 226H675", 1, (18, 0, 655, 710)), "M483 491V334 M483 119V0")
    draw("5", 680, "M596 629H139V368H411C621 368 621 81 411 81H68")
    draw(
        "6",
        680,
        "M545 629H397C215 629 111 515 111 323V245C111 140 178 75 289 75H419C619 75 619 374 419 374H232",
    )
    draw("7", 680, ("M55 629H509L170 -110", 1, (55, 0, 651, 710)))
    draw(
        "8",
        680,
        "M265 355C74 355 74 635 265 635H415C606 635 606 355 415 355Z M260 355C62 355 62 75 260 75H420C618 75 618 355 420 355Z",
    )
    draw("9", 680)
    d.copy("6", 680, 710, -1, -1)

    # Keyboard punctuation, signs and mathematical symbols.
    draw(".", 246)
    point(123, 80)
    draw(",", 246, ("M165 111L81 -118", 0.76))
    draw(":", 246)
    point(123, 80)
    point(123, 441)
    clone(";", ",")
    point(123, 441)
    draw("!", 246, "M123 710V224")
    point(123, 80)
    draw("?", 624, "M56 629H343C566 629 566 342 343 342H297V213")
    point(297, 80)
    draw("'", 192, ("M96 710V489", 0.71))
    draw('"', 357, ("M96 710V489 M261 710V489", 0.71))
    draw("-", 474, ("M45 336H429", 0.81))
    draw("–", 664, ("M28 336H636", 0.81))
    draw("—", 998, ("M28 336H970", 0.81))
    draw("_", 630, ("M18 -123H612", 0.76))
    draw("(", 354, ("M270 757C44 536 44 179 270 -44", 0.82))
    draw(")", 354)
    d.copy("(", 354, 0, -1)
    draw("[", 353, ("M304 702H114V8H304", 0.79))
    draw("]", 353)
    d.copy("[", 353, 0, -1)
    draw(
        "{",
        418,
        (
            "M385 701H297Q209 701 209 589V487Q209 355 62 355Q209 355 209 223V121Q209 9 297 9H385",
            0.70,
        ),
    )
    draw("}", 418)
    d.copy("{", 418, 0, -1)
    draw("/", 510, ("M416 756L94 -46", 0.78))
    draw("\\", 510)
    d.copy("/", 510, 0, -1)
    draw("|", 239, ("M119 770V-70", 0.76))
    draw("+", 626, ("M61 355H565 M313 607V103", 0.82))
    draw("=", 626, ("M61 463H565 M61 247H565", 0.82))
    draw("−", 626, ("M61 355H565", 0.82))
    draw("×", 626, ("M125 543L501 167 M125 167L501 543", 0.82))
    draw("÷", 626, ("M61 355H565", 0.82))
    point(313, 568, 67)
    point(313, 142, 67)
    draw("<", 523, ("M426 608L134 355L426 102", 0.81))
    draw(">", 523)
    d.copy("<", 523, 0, -1)
    draw("^", 502, ("M69 450L251 657L433 450", 0.7))
    draw("`", 320, ("M82 704L239 549", 0.64))
    draw("~", 600, ("M73 317Q146 435 300 355T527 393", 0.75))
    draw("*", 519, ("M259 731V271 M55 613L463 389 M55 389L463 613", 0.62))
    draw("#", 709, ("M257 720L146 -10 M563 720L452 -10 M89 484H672 M37 226H620", 0.68))
    clone("$", "S")
    rail("M319 859V742 M319 -32V-149", 0.75)
    draw("€", 702, "M660 629H469C308 629 211 523 211 355S308 81 469 81H660")
    rail("M33 441H106 M33 269H106 M317 441H540 M317 269H540", 0.62)
    draw("%", 818, ("M630 715L188 -5", 0.74))
    d.ring(42, 413, 338, 709, 55, 55)
    d.ring(480, 1, 776, 297, 55, 55)
    draw(
        "&",
        797,
        (
            "M719 3L238 389C87 510 163 642 326 642C490 642 521 466 376 392L237 321C59 229 110 75 298 75C469 75 621 190 621 419",
            0.82,
        ),
    )
    draw(
        "@",
        853,
        (
            "M612 4H425C226 4 100 149 100 355S226 706 425 706C635 706 754 582 754 391C754 271 708 190 595 190H560V521H443C243 521 243 190 436 190H479",
            0.65,
        ),
    )
    draw("°", 399)
    d.ring(46, 416, 353, 723, 48, 48)
    d.ring(121, 491, 278, 648, 31, 31)
    draw("…", 684)
    for x in (123, 342, 561):
        point(x, 80)
    draw("·", 246)
    point(123, 350, 73)
    draw("•", 305)
    d.ring(44, 247, 261, 464, 61, 61)
    draw("→", 818, ("M32 355H523 M415 637L698 355L415 73", 0.79))
    draw("←", 818)
    d.copy("→", 818, 0, -1)
    draw("↑", 704, ("M352 0V455 M83 366L352 635L621 366", 0.79))
    draw("↓", 704)
    d.copy("↑", 704, 710, -1, -1)
    draw("«", 656, ("M299 539L106 347L299 155 M557 539L364 347L557 155", 0.70))
    draw("»", 656)
    d.copy("«", 656, 0, -1)
    for mark, y, delta in (
        ("“", 710, -152),
        ("”", 562, 152),
        ("„", 2, 152),
        ("‘", 710, -152),
        ("’", 562, 152),
        ("‚", 2, 152),
    ):
        count = 2 if mark in "“”„" else 1
        draw(mark, 182 * count + 34)
        for i in range(count):
            x = 79 + i * 182
            rail(f"M{x} {y}l61 {delta}", 0.61)

    # Currency and publishing marks.
    draw("¡", 246)
    d.copy("!", 246, 710, -1, -1)
    draw("¿", 624)
    d.copy("?", 624, 710, -1, -1)
    draw("£", 676, "M590 611C368 712 210 571 210 404V184", "M38 81H638")
    rail("M30 335H106 M313 335H541", 0.72)
    draw(
        "¢",
        638,
        ("M592 559H320C57 559 57 151 320 151H592", 0.85),
        ("M399 808V651 M399 58V-99", 0.74),
    )
    draw("¤", 646, ("M323 554C590 554 590 156 323 156C56 156 56 554 323 554Z", 0.68))
    rail("M129 550L65 614 M517 550L581 614 M129 160L65 96 M517 160L581 96", 0.63)
    draw("¥", 700, ("M73 740L350 409L627 740 M350 409V0", 0.86, (0, 0, 700, 710)))
    rail("M98 260H255 M445 260H602 M98 110H255 M445 110H602", 0.62)
    draw("¦", 239, ("M119 770V403 M119 307V-70", 0.76))
    draw(
        "§",
        580,
        (
            "M491 692H264C77 692 83 495 197 435L385 337C542 255 526 18 305 18H86 M148 472C52 380 92 295 182 242L355 148 M427 239C527 328 496 412 398 470L226 568",
            0.63,
        ),
    )
    draw("©", 782, (circle, 0.66), ("M490 485H402C218 485 218 225 402 225H490", 0.50))
    draw("®", 782, (circle, 0.66), ("M296 211V500H420C536 500 536 343 420 343H348", 0.47))
    rail("M390 281L469 199", 0.51)
    draw("¶", 693, "M558 629H273C65 629 65 323 273 323H316V520 M316 218V0 M558 523V0")
    draw("µ", 650, ("M115 682V-148 M211 95H301C449 95 534 201 534 332V682 M534 332V0", 0.84))
    draw("¬", 626, ("M61 389H525V177", 0.82))
    draw("±", 626, ("M61 450H565 M313 671V229 M61 75H565", 0.82))
    draw("‹", 408, ("M303 539L106 347L303 155", 0.70))
    draw("›", 408)
    d.copy("‹", 408, 0, -1)

    for c, base in (("ª", "A"), ("º", "O"), ("¹", "1"), ("²", "2"), ("³", "3")):
        draw(c, round(d.font[name(base)].width * 0.53) + 60)
        d.copy(base, 30, 331, 0.53, 0.53)
    for c, a, b in (("¼", "1", "4"), ("½", "1", "2"), ("¾", "3", "4")):
        draw(c, 820, ("M612 718L208 -8", 0.66))
        d.copy(a, 0, 397, 0.44, 0.44)
        d.copy(b, 507, 0, 0.44, 0.44)

    # Additional capitals follow the same spacing as the basic alphabet.
    slash = "M167 29L615 681"
    draw("Ø", 782, (circle, 1, None, slash), (slash, 0.65))
    upright("Ð", 804, "M233 629H411C571 629 693 520 693 355S571 81 411 81H233")
    rail("M233 355H448", 0.84)
    upright("Þ", 662, "M233 515H392C605 515 605 193 392 193H233")
    draw(
        "Æ",
        1048,
        "M126 0V420C126 550 211 629 354 629H1006 M582 629V81H1006",
        "M233 262H475 M689 355H950",
    )
    draw(
        "Œ",
        1048,
        "M1006 629H382C225 629 111 510 111 355S225 81 382 81H1006 M582 629V81",
        "M689 355H950",
    )
    draw("Ł", 667, "M207 710V206Q207 81 332 81H643")
    rail("M48 280L100 308 M314 404L476 477", 0.64)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÐÞŁŒ":
        clone(c.lower(), c)
    clone("ı", "I")
    clone("ȷ", "J")
    for c in "‐‑\u00ad":
        clone(c, "-")
    for c in "\u00a0\u2009\u202f":
        draw(c, 300 if c == "\u00a0" else 156)

    for c in "¨¯´ˆˇ˙˚˜¸":
        draw(c, 408)
        # Match the spacing accents to their corresponding capital marks.
        if c == "¨":
            point(98, 642, 74)
            point(310, 642, 74)
        elif c == "˙":
            point(204, 642, 74)
        elif c == "˚":
            d.ring(114, 554, 294, 734, 44, 44)
        elif c == "¯":
            rail("M52 645h304", 0.63)
        elif c == "¸":
            rail("M184 -29q120 -130 -72 -148", 0.50)
        elif c == "´":
            rail("M127 590L281 699", 0.61)
        elif c == "˜":
            rail("M63 599Q110 695 204 650T345 701", 0.49)
        else:
            y1, y2 = (586, 695) if c == "ˆ" else (695, 586)
            rail(f"M66 {y1}L204 {y2}L342 {y1}", 0.55)
    for code in range(0xC0, 0x180):
        char = chr(code)
        parts = decomposition(char).split()
        if len(parts) != 2 or parts[0].startswith("<"):
            continue
        base = chr(int(parts[0], 16)).upper()
        if base not in "ACEGILNORSUYZ" or parts[1] not in {
            "0300",
            "0301",
            "0302",
            "0303",
            "0304",
            "0307",
            "0308",
            "030A",
            "030C",
            "0327",
        }:
            continue
        if parts[1] == "0327" and base not in "CS":
            continue
        if base == "I":
            draw(char, 412)
            d.copy(base, 80)
        else:
            clone(char, base)
        x = d.g.width / 2
        if base == "L":
            x = 137
        if parts[1] == "0303":
            rail(f"M{x - 141} 799q47 96 141 51t141 51", 0.49)
        elif parts[1] == "0308":
            point(x - 106, 843, 74)
            point(x + 106, 843, 74)
        elif parts[1] == "0307":
            point(x, 843, 74)
        elif parts[1] == "030A":
            d.ring(x - 90, 754, x + 90, 934, 44, 44)
        elif parts[1] == "0304":
            rail(f"M{x - 152} 845h304", 0.63)
        elif base == "L" and parts[1] == "030C":
            rail("M364 718L298 541", 0.61)
        elif parts[1] == "0327":
            rail(f"M{x - 20} -29q120 -130 -72 -148", 0.50)
        elif parts[1] in ("0300", "0301"):
            dx = 77 if parts[1] == "0301" else -77
            rail(f"M{x - dx} 790L{x + dx} 899", 0.61)
        else:
            y1, y2 = (786, 895) if parts[1] == "0302" else (895, 786)
            rail(f"M{x - 138} {y1}L{x} {y2}L{x + 138} {y1}", 0.55)
    return d.font

"""Monospaced paths and curves for Ostsatz Typenrad."""

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

from draw import Drawing, name
from draw import master as wegweiser
from raster80 import BOX


def master():
    d = Drawing(0)
    stroke = 81

    def path(curve, width=stroke):
        source = pathops.Path()
        parse_path(curve, source.getPen())
        source.stroke(width, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 2)
        source.simplify(fix_winding=True, clockwise=False)
        source.draw(RoundingPen(d.g.getPen()))

    def letter(c, *parts):
        d.start(c, 600)
        for part in parts:
            if isinstance(part, str):
                path(part)
            else:
                path(*part)

    def rect(x, y, r, t):
        d.box(x, y, r, t)

    def dot(x, y, w=100):
        d.dot(x, y, w)

    def oval(x, y, r, t, w=stroke, h=74):
        # Flat sides with short, curved transitions into the diagonal shoulders.
        def bowl(left, bottom, right, top, radius, hole):
            a, b = radius, 0.27 * radius
            d.shape(
                (left + a, top),
                (right - a, top),
                (right - a + b, top, right, top - a + b, right, top - a),
                (right, bottom + a),
                (right, bottom + a - b, right - a + b, bottom, right - a, bottom),
                (left + a, bottom),
                (left + a - b, bottom, left, bottom + a - b, left, bottom + a),
                (left, top - a),
                (left, top - a + b, left + a - b, top, left + a, top),
                hole=hole,
            )

        radius = min((r - x) * 0.285, (t - y) * 0.30)
        bowl(x, y, r, t, radius, False)
        bowl(x + w, y + h, r - w, t - h, radius - 48, True)

    d.start(".notdef", 600)
    rect(87, 0, 513, 704)
    d.shape((154, 68), (154, 636), (446, 636), (446, 68), hole=True)
    path("M130 42L470 662", 54)
    letter(" ")
    letter("o")
    oval(65, -10, 535, 538)
    letter(
        "a",
        ("M112 415L191 490H403Q488 490 488 396V0", 79),
        ("M476 292H199L107 217V105L181 34H362L471 126", 75),
    )
    letter(
        "b",
        "M117 744V0",
        (
            "M119 403L219 491H387Q422 491 445 466L485 425Q505 405 505 364V165Q505 128 482 105L438 58Q415 34 381 34H218L119 115",
            79,
        ),
    )
    letter("d")
    d.copy("b", 600, 0, -1, 1)
    letter("p")
    d.copy("b", 0, 528, 1, -1)
    letter("q")
    d.copy("b", 600, 528, -1, -1)
    letter(
        "g",
        "M479 528V-66L369 -172H179L121 -115",
        ("M474 406L381 490H198L97 390V137L196 39H380L477 122", 77),
    )
    letter(
        "c",
        (
            "M495 395L398 490H218Q182 490 155 462L120 424Q98 402 98 363V163Q98 125 124 98L162 58Q187 33 218 33H397L494 122",
            79,
        ),
    )
    letter(
        "e",
        (
            "M491 122L398 34H211Q178 34 154 59L119 95Q97 118 97 155V372Q97 399 116 419L165 467Q188 491 217 491H399L500 399V273H100",
            77,
        ),
    )
    letter("f", "M229 0V619L317 705H470L522 655", ("M74 485H473", 74))
    shoulder = "M119 395L226 489H391Q421 489 443 466L470 438Q491 416 491 384V0"
    letter("h", "M119 744V0", shoulder)
    letter("n", "M119 528V0", shoulder)
    letter("u")
    d.copy("n", 600, 528, -1, -1)
    i_stem = ("M125 491H309V35 M120 37H497", 76)
    letter("i", i_stem)
    dot(308, 685, 105)
    letter("j", "M126 490H384V-45 Q384 -185 227 -185 H100")
    dot(383, 685, 105)
    letter("l", "M135 703H299V107L367 39H510")
    letter("k", "M119 744V0 M119 187L488 506 M260 311L503 22")
    letter(
        "m",
        (
            "M89 0 V528 M89 416 Q135 501 213 501 Q300 501 300 383 V0 M300 411 Q346 501 422 501 Q511 501 511 383 V0",
            72,
        ),
    )
    letter("r", "M179 35V488H399L510 389", ("M63 490H181 M60 37H393", 74))
    letter(
        "s",
        (
            "M476 461 Q395 502 290 502 C167 502 112 464 112 381 C112 309 169 288 290 269 C438 246 490 214 490 144 C490 62 420 27 291 27 Q169 27 93 73",
            76,
        ),
    )
    letter("t", "M215 695V118L292 34H407L497 122", ("M54 485H485", 74))
    letter("v", ("M80 516 L261 40 H339 L520 516", 80))
    letter("w", ("M60 523 L138 37H180 L292 386H308 L420 37 H462 L540 523", 72))
    letter("x", ("M99 516L501 13 M501 516L99 13", 79))
    letter("y", ("M79 517 L271 35 H323 M516 517 L292 -70 Q252 -181 144 -181 H79", 80))
    letter("z", ("M100 490H492V465L105 61V37H510", 74))

    letter("A", "M61 11L258 665H342L539 11", ("M120 210H480", 72))
    letter(
        "B",
        "M120 38 V663 H315 Q482 663 482 514 Q482 363 315 363 H120 M312 363 Q505 363 505 202 Q505 38 322 38 H120",
    )
    letter(
        "C",
        (
            "M511 633 Q436 675 327 675 C150 675 106 595 106 360 V340 C106 105 150 29 327 29 Q436 29 516 77",
            80,
        ),
    )
    letter("D", "M117 39V664 H274 C450 664 497 591 497 363V340 Q497 39 280 39Z")
    letter("E", ("M512 665H125 V37H522 M127 360H460", 77))
    letter("F", "M126 0V664H527", ("M129 355 H465", 74))
    letter(
        "G",
        (
            "M502 628 Q417 675 318 675 C149 675 100 588 100 355 C100 109 155 28 318 28 Q425 28 496 66 V321H302",
            80,
        ),
    )
    letter("H", "M111 0V702 M489 0V702", ("M111 356H489", 76))
    letter("I", "M300 37V665", ("M104 665H496 M104 37H496", 75))
    letter("J", "M149 662H451 V212 Q451 29 275 29 Q138 29 67 90")
    letter("K", "M106 0V702 M108 278L498 685 M252 422L516 16")
    letter("L", "M137 702V39H532")
    letter("M", ("M80 0V664H109L294 254H306L491 664H520V0", 77))
    letter("N", ("M109 0V664H136L464 38H491V702", 79))
    letter("O")
    oval(52, -11, 548, 713, 85, 76)
    letter("P", "M114 0V664H406L497 575V383L407 294H114")
    letter("Q")
    d.copy("O")
    path("M303 151L492 -83", 76)
    letter("R")
    d.copy("P")
    path("M320 299L506 18", 85)
    letter(
        "S",
        (
            "M494 626 Q408 675 302 675 C157 675 103 620 103 515 C103 419 162 391 300 354 C446 315 498 277 498 185 C498 77 425 28 288 28 Q175 28 89 83",
            80,
        ),
    )
    letter("T", "M300 0V663", ("M44 665H556", 76))
    letter("U", "M108 702V227 Q108 29 300 29 Q492 29 492 227V702")
    letter("V", "M68 692L265 40H335L532 692")
    letter("W", ("M59 698L136 38H173L292 435H308L427 38H464L541 698", 76))
    letter("X", "M83 684L517 18 M517 684L83 18")
    letter("Y", "M69 683 L300 347L531 683 M300 347V0")
    letter("Z", ("M83 664H511V636L90 67V37H525", 76))
    letter("0")
    oval(69, -11, 531, 713, 82, 75)
    path("M128 130L472 572", 63)
    letter("1", "M143 591L229 664H331V38", ("M104 38H522", 76))
    letter("2", "M97 589 Q204 677 312 677 Q490 677 490 516 Q490 416 372 306 L104 61 V39H519")
    letter(
        "3",
        (
            "M101 600Q175 674 298 674 Q480 674 480 523 Q480 371 306 371 H226 M303 371Q503 371 503 198 Q503 28 297 28 Q168 28 84 106",
            79,
        ),
    )
    letter("4", "M422 0 V318 M55 206H557 M89 207 V235 L338 690")
    letter("5", "M505 664H152L127 368Q196 389 296 389Q495 389 495 216Q495 29 300 29Q170 29 88 93")
    letter(
        "6",
        "M467 653Q418 676 335 676Q109 676 109 341V231Q109 28 308 28Q501 28 501 223Q501 406 322 406Q188 406 111 317",
    )
    letter("7", "M75 662H499V630L207 12")
    letter("8")
    oval(79, -10, 521, 390, 82, 73)
    oval(97, 317, 503, 713, 81, 73)
    letter("9")
    d.copy("6", 600, 702, -1, -1)
    letter("|", ("M300 -162V792", 72))
    letter("/", ("M86 -107L513 788", 74))
    letter("\\")
    d.copy("/", 600, 0, -1, 1)
    letter("_", ("M40 -125H560", 72))
    letter("(", ("M425 773 Q198 629 198 308 T425 -157", 79))
    letter(")")
    d.copy("(", 600, 0, -1, 1)
    letter("[", ("M437 741H227V-119H437", 77))
    letter("]")
    d.copy("[", 600, 0, -1, 1)
    letter(
        "{",
        (
            "M476 741H409 Q284 741 284 603 V438 Q284 317 115 308 Q284 299 284 178 V17 Q284 -117 409 -117H476",
            76,
        ),
    )
    letter("}")
    d.copy("{", 600, 0, -1, 1)
    letter("!", ("M300 702V211", 83))
    dot(300, 53, 114)
    letter(
        "?", ("M105 578Q157 674 308 674Q482 674 482 523Q482 438 369 360Q287 303 287 228V191", 78)
    )
    dot(287, 53, 114)
    letter(":")
    for h in [60, 458]:
        dot(300, h, 119)
    letter(".")
    dot(300, 60, 122)
    letter(",")
    d.shape((267, 114), (385, 114), (385, 47), (291, -148), (212, -148), (267, 34))
    letter(";")
    d.copy(",")
    dot(322, 457, 117)
    letter("+", ("M60 283H540 M300 43V523", 74))
    letter("-", ("M132 284 H468", 76))
    letter("=", ("M68 388H532 M68 180H532", 74))
    letter(">", ("M86 489L493 291V274L86 76", 76))
    letter("<")
    d.copy(">", 600, 0, -1, 1)
    letter("*", ("M300 236V704 M93 350L507 590 M93 590L507 350", 71))
    letter("~", ("M67 218C184 491 411 76 533 349", 73))
    letter("^", ("M97 380L293 666H307L503 380", 74))
    letter("'", ("M300 740V468", 87))
    letter('"', ("M198 740V468 M402 740V468", 84))
    letter("#", ("M58 226H520 M78 474H542 M135 -4L236 704 M364 -4L465 704", 66))
    letter("→", ("M47 287H536 M336 483L532 287L336 91", 70))
    letter("←")
    d.copy("→", 600, 0, -1, 1)
    letter("↑", ("M300 16V622 M104 438L300 634L496 438", 73))
    letter("↓")
    d.copy("↑", 0, 650, 1, -1)
    letter("✓", ("M71 289L236 100L525 608", 79))
    for c, base in zip("ÄÖÜäöü", "AOUaou", strict=True):
        letter(c)
        d.copy(base)
        for x in [186, 414]:
            dot(x, 842 if c.isupper() else 680, 100)
    for base, grave, acute in zip("aeiou", "àèìòù", "áéíóú", strict=True):
        for c, accent in ((grave, "M231 751L369 610"), (acute, "M369 751L231 610")):
            if base == "i":
                letter(c, i_stem)
            else:
                letter(c)
                d.copy(base)
            path(accent, 73)

    for c, lines in BOX.items():
        letter(c)
        if "l" in lines:
            rect(0, 260, 340, 340)
        if "r" in lines:
            rect(260, 260, 600, 340)
        if "u" in lines:
            rect(260, 260, 340, 900)
        if "d" in lines:
            rect(260, -300, 340, 340)
    for c, box in zip(
        "▀▄█▌▐",
        [
            (0, 300, 600, 900),
            (0, -300, 600, 300),
            (0, -300, 600, 900),
            (0, -300, 300, 900),
            (300, -300, 600, 900),
        ],
    ):
        letter(c)
        rect(*box)

    for c, base in (("≤", "<"), ("≥", ">")):
        letter(c)
        d.copy(base, 0, 65)
        path("M82 0 H518", 66)
    letter("≠")
    d.copy("=")
    path("M157 22L447 554", 66)

    # Fit complementary signs into the same cell as the drawn alphabet.
    source = wegweiser(0.11)
    for c in "$%&@`\xa0£§©«°±·»×ß÷ẞ–—‘’“”„•…€−":
        letter(c)
        g = source[name(c)]
        factor = min(1.0, 548 / g.width)
        g.draw(
            TransformPen(
                RoundingPen(d.g.getPen()), (factor, 0, 0, 1, (600 - factor * g.width) / 2, 0)
            )
        )
    return d.font

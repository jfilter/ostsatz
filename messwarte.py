"""Angular fixed-pitch lettering and process diagrams for Ostsatz Messwarte."""

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.svgLib.path import parse_path

from draw import Drawing
from raster80 import BOX

WIDTH = 640
TOP, BOTTOM = 950, -250
AXIS = 350


class Panel(Drawing):
    """Expand open paths into closed, square-cut strokes."""

    def stroke(self, line, thickness=84):
        path = pathops.Path()
        parse_path(line, path.getPen())
        path.stroke(thickness, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 2)
        path.simplify(fix_winding=True, clockwise=False)
        path.draw(RoundingPen(self.g.getPen()))

    def letter(self, char, *lines):
        self.start(char, WIDTH)
        for line in lines:
            if isinstance(line, tuple):
                self.stroke(*line)
            else:
                self.stroke(line)

    def square(self, x, y, size=110):
        h = size / 2
        self.box(x - h, y - h, x + h, y + h)


def capitals(d):
    letter = d.letter
    letter("A", "M124 0V494L288 658H352L516 494V0 M124 236H516")
    letter("B", "M124 42V658H418L506 570V452L407 353L522 238V142L422 42Z M124 353H407")
    letter("C", "M516 494V550L408 658H232L124 550V150L232 42H408L516 150V206")
    letter("D", "M124 42V658H374L516 516V184L374 42Z")
    letter("E", "M552 658H124V42H552 M124 363H466")
    letter("F", "M558 658H142V0 M142 353H473")
    letter("G", "M516 520V550L408 658H232L124 550V150L232 42H408L516 150V320H323")
    letter("H", "M124 0V700 M516 0V700 M124 352H516")
    letter("I", "M114 658H526 M320 658V42 M114 42H526")
    letter("J", "M218 658H484V158L368 42H232L116 158V242")
    letter("K", "M130 700V0 M130 288L516 675 M279 435L534 24")
    letter("L", "M148 700V42H571")
    letter("M", ("M98 0V658H124L320 350L516 658H542V0", 80))
    letter("N", ("M116 0V660H138L502 40H524V700", 80))
    letter("O", "M124 550L232 658H408L516 550V150L408 42H232L124 150Z")
    letter("P", "M124 0V658H415L516 557V411L415 310H124")
    letter("Q")
    d.copy("O")
    d.stroke("M334 210L564 -20", 80)
    letter("R", "M124 0V658H415L516 557V421L415 320H124 M330 320L535 22")
    letter(
        "S", "M518 534V566L426 658H214L124 568V454L221 357H419L516 260V138L420 42H212L118 136V168"
    )
    letter("T", "M57 658H583 M320 658V0")
    letter("U", "M124 700V148L230 42H410L516 148V700")
    letter("V", "M106 700V580L295 42H345L534 580V700")
    letter("W", ("M98 700V40H124L320 334L516 40H542V700", 80))
    letter("X", "M105 700V640L535 60V0 M535 700V640L105 60V0")
    letter("Y", "M103 700V603L320 310L537 603V700 M320 310V0")
    letter("Z", "M86 658H520V620L120 80V42H554")
    letter("ẞ", "M113 0V518L253 658H505V610L339 390L532 232V140L434 42H260")
    letter("Ø")
    d.copy("O")
    d.stroke("M89 -37L551 737", 67)


def lowercase(d):
    letter = d.letter
    letter("a", "M157 458H411L506 363V0 M506 258H208L125 175V118L201 42H403L506 145")
    letter("b", "M134 750V0 M134 361L231 458H419L510 367V133L419 42H231L134 139")
    letter("d")
    d.copy("b", WIDTH, 0, -1, 1)
    letter("p", "M134 -200V500 M134 361L231 458H419L510 367V133L419 42H231L134 139")
    letter("q")
    d.copy("p", WIDTH, 0, -1, 1)
    letter("c", "M516 337V363L421 458H219L124 363V137L219 42H421L516 137V163")
    letter("e", "M506 116L432 42H220L124 138V362L220 458H420L516 362V253H124")
    letter("f", "M440 708H324L228 612V0 M78 458H516")
    letter(
        "g", "M506 500V-62L410 -158H211L150 -97 M506 356L404 458H220L130 368V148L220 58H404L506 160"
    )
    shoulder = "M134 343L249 458H417L506 369V0"
    letter("h", "M134 750V0", shoulder)
    letter("n", "M134 500V0", shoulder)
    letter("u")
    d.copy("n", WIDTH, 500, -1, -1)
    stem = "M154 458H322V42 M141 42H502"
    letter("i", stem)
    d.square(322, 666)
    letter("j", "M159 458H396V-58L296 -158H153")
    d.square(396, 666)
    letter("k", "M136 750V0 M136 164L502 472 M280 285L521 27")
    letter("l", "M138 708H302V132L392 42H517")
    letter("m", ("M98 0V500 M98 360L198 460H250L320 390V0 M320 358L422 460H470L542 388V0", 80))
    letter("o", "M124 362L220 458H420L516 362V138L420 42H220L124 138Z")
    letter("r", "M165 500V0 M165 315L308 458H463L541 380V330")
    letter("s", ("M502 392L434 460H211L130 379V332L211 251H429L510 170V121L429 40H201L123 118", 80))
    letter("t", "M220 672V139L317 42H487L548 103 M69 458H507")
    letter("v", "M121 500V418L295 42H345L519 418V500")
    letter("w", ("M98 500V121L179 40H236L320 124V375 M320 124L404 40H461L542 121V500", 80))
    letter("x", "M118 500V470L522 30V0 M522 500V470L118 30V0")
    letter("y", "M114 482L292 42H348 M529 482L284 -91L217 -158H94")
    letter("z", "M104 458H506V434L134 66V42H536")
    letter("ß", "M127 0V600L235 708H389L480 617V541L352 413L518 247V139L421 42H267")
    letter("ø")
    d.copy("o")
    d.stroke("M90 -45L550 545", 66)
    for base, accented in zip("AOUaou", "ÄÖÜäöü", strict=True):
        letter(accented)
        d.copy(base)
        for x in (194, 446):
            d.square(x, 848 if base.isupper() else 648, 112)
    for base, left, right in zip("aeiouAEIOU", "àèìòùÀÈÌÒÙ", "áéíóúÁÉÍÓÚ", strict=True):
        height = 759 if base.isupper() else 568
        for char, dx in ((left, -162), (right, 162)):
            letter(char)
            if base == "i":
                d.stroke(stem)
            else:
                d.copy(base)
            d.shape(
                (264, height), (376, height), (376 + dx, height + 143), (264 + dx, height + 143)
            )


def numbers(d):
    letter = d.letter
    letter("0", "M137 541L254 658H386L503 541V159L386 42H254L137 159Z", ("M137 134L503 566", 70))
    letter("1", "M127 461L324 658H362V42 M110 42H554")
    letter("2", "M125 498V554L229 658H414L515 557V430L125 115V42H554")
    letter("3", "M105 658H509V622L294 388H418L517 289V143L416 42H214L116 140V166")
    letter("4", "M401 0V658H366L90 248V208H571")
    letter("5", "M529 658H151V396H411L516 291V144L414 42H214L116 140V164")
    letter("6", "M460 658H318L124 464V144L226 42H415L516 143V286L417 385H225L124 284")
    letter("7", "M89 658H531V613L252 167V0")
    letter(
        "8",
        "M216 356L127 445V566L219 658H421L513 566V445L424 356L522 258V142L422 42H218L118 142V258Z M216 356H424",
    )
    letter("9")
    d.copy("6", WIDTH, 700, -1, -1)
    letter(
        "№",
        ("M66 0V657L289 60V700 M394 300H606", 68),
        ("M428 602L473 647H531L576 602V479L531 434H473L428 479Z", 62),
    )


def punctuation(d):
    letter = d.letter
    letter("!")
    d.box(270, 218, 370, 700)
    d.square(320, 59, 118)
    letter('"', "M211 700V466 M429 700V466")
    letter("#", ("M260 700L171 0 M471 700L382 0 M82 489H582 M58 211H558", 74))
    letter(
        "$",
        (
            "M491 496L412 575H223L142 494V425L217 350H423L498 275V206L417 125H221L136 210 M320 740V-40",
            75,
        ),
    )
    letter(
        "%",
        (
            "M86 10L554 690 M111 620L156 665H218L263 620V530L218 485H156L111 530Z M377 170L422 215H484L529 170V80L484 35H422L377 80Z",
            65,
        ),
    )
    letter("&", ("M563 17L159 478V578L241 660H349L431 578V499L111 222V123L194 40H335L541 312", 80))
    letter("'", "M320 700V466")
    letter("(", "M429 762L248 581V53L429 -128")
    letter(")")
    d.copy("(", WIDTH, 0, -1, 1)
    letter("*", ("M320 623V111 M98 495L542 239 M98 239L542 495", 73))
    letter("+", "M89 323H551 M320 554V92")
    letter(",")
    d.shape((257, 114), (385, 114), (385, -28), (284, -142), (229, -142), (288, 0), (257, 0))
    letter("-", "M148 323H492")
    letter(".")
    d.square(320, 65, 130)
    letter("/", "M88 -94L552 775")
    letter("\\")
    d.copy("/", WIDTH, 0, -1, 1)
    letter(":")
    d.square(320, 65, 130)
    d.square(320, 435, 130)
    letter(";")
    d.copy(",")
    d.square(320, 435, 130)
    letter("<", "M510 559L120 324L510 89")
    letter(">")
    d.copy("<", WIDTH, 0, -1, 1)
    letter("=", "M87 438H553 M87 208H553")
    letter("?", "M118 527V562L214 658H418L516 560V462L320 288V207")
    d.square(320, 59, 118)
    letter(
        "@", ("M496 36H213L89 160V535L218 664H430L555 539V213H299L239 273V419L300 480H424V212", 68)
    )
    letter("[", "M452 736H234V-103H452")
    letter("]")
    d.copy("[", WIDTH, 0, -1, 1)
    letter("^", "M110 439L320 661L530 439")
    letter("_")
    d.box(0, -158, WIDTH, -80)
    letter("`")
    d.shape((180, 717), (302, 717), (443, 560), (321, 560))
    letter("{", "M481 736H407L325 654V413L231 319L325 225V-21L407 -103H481 M130 319H231")
    letter("}")
    d.copy("{", WIDTH, 0, -1, 1)
    letter("|", "M320 800V-166")
    letter("~", "M77 265L194 382H229L411 265H446L563 382")
    letter("–", "M53 323H587")
    letter("—", "M0 323H640")
    letter("‘")
    d.copy(",", 640, 582, -1, -1)
    letter("’")
    d.copy(",", 0, 586)
    letter("“")
    d.copy("‘", -112)
    d.copy("‘", 112)
    letter("”")
    d.copy("’", -112)
    d.copy("’", 112)
    letter("„")
    d.copy(",", -112)
    d.copy(",", 112)
    letter("…")
    for x in (110, 320, 530):
        d.square(x, 58, 116)
    letter("·")
    d.square(320, 323, 116)
    letter("•")
    d.oval(205, 208, 435, 438)
    letter("«", "M320 532L123 321L320 110 M556 532L359 321L556 110")
    letter("»")
    d.copy("«", WIDTH, 0, -1, 1)
    letter(
        "§",
        (
            "M482 569L411 640H225L154 569V472L486 227V130L415 59H229L158 130 M236 414L156 342V242L404 59 M404 287L484 359V459L236 640",
            70,
        ),
    )
    letter(
        "©",
        (
            "M65 495L181 611H459L575 495V205L459 89H181L65 205Z M409 455L367 497H279L229 447V253L279 203H367L409 245",
            62,
        ),
    )
    letter("£", "M504 538V567L413 658H277L186 567V160L98 42H555 M78 340H381")
    letter(
        "€", "M547 546L433 660H301L179 538V162L301 40H433L547 154", ("M67 431H453 M67 269H453", 68)
    )


def instruments(d):
    letter = d.letter
    letter("°", ("M184 590L257 663H383L456 590V484L383 411H257L184 484Z", 74))
    letter("±", "M109 420H531 M320 633V207 M109 42H531")
    letter("−", "M89 323H551")
    letter("×", "M142 501L498 145 M142 145L498 501")
    letter("÷")
    d.copy("−")
    d.square(320, 543)
    d.square(320, 103)
    letter("≠", "M87 438H553 M87 208H553", ("M443 656L197 -10", 70))
    letter("≤", "M501 653L124 445L501 237 M102 42H538")
    letter("≥")
    d.copy("≤", WIDTH, 0, -1, 1)
    letter("≈")
    d.copy("~", 0, 108)
    d.copy("~", 0, -108)
    letter("✓", "M65 326L239 127L569 589")
    letter("µ", "M130 500V-200 M130 137L225 42H388L506 160 M506 500V0")
    letter("μ")
    d.copy("µ")
    letter("Ω", ("M47 40H236V99L122 213V525L257 660H383L518 525V213L404 99V40H593", 80))
    letter("Δ", ("M84 40L297 660H343L556 40Z", 80))
    letter("√", ("M48 252H164L277 40H306L532 746H623", 78))
    letter(
        "∞",
        ("M318 338L212 459H141L74 392V271L141 204H212L428 459H499L566 392V271L499 204H428Z", 68),
    )
    letter("↔", ("M572 350H68 M241 522L69 350L241 178 M399 522L571 350L399 178", 68))
    letter("↕", ("M320 2V698 M130 508L320 698L510 508 M130 192L320 2L510 192", 70))
    letter("→", "M46 350H555 M346 572L568 350L346 128")
    letter("←")
    d.copy("→", WIDTH, 0, -1, 1)
    letter("↑", "M320 48V638 M104 431L320 647L536 431")
    letter("↓")
    d.copy("↑", 0, 700, 1, -1)
    letter("↗", "M103 133L532 562 M192 567H537V222")
    for char, dx, dy in (("↖", -1, 1), ("↘", 1, -1), ("↙", -1, -1)):
        letter(char)
        d.copy("↗", WIDTH if dx < 0 else 0, 700 if dy < 0 else 0, dx, dy)
    letter("↵", "M524 621V296H116 M290 481L105 296L290 111")
    letter("■")
    d.square(320, 350, 448)
    letter("□")
    d.square(320, 350, 448)
    d.shape((174, 204), (174, 496), (466, 496), (466, 204), hole=True)
    letter("●")
    d.oval(86, 116, 554, 584)
    letter("○")
    d.ring(86, 116, 554, 584, 78, 78)
    letter("◆")
    d.shape((320, 631), (601, 350), (320, 69), (39, 350))
    letter("◇", ("M320 586L556 350L320 114L84 350Z", 76))
    letter("◉")
    d.ring(64, 94, 576, 606, 62, 62)
    d.oval(218, 248, 422, 452)
    letter("⊗", "M173 203L467 497 M173 497L467 203")
    d.ring(51, 81, 589, 619, 72, 72)
    letter("⊕", "M320 111V589 M81 350H559")
    d.ring(51, 81, 589, 619, 72, 72)
    letter("▲")
    d.shape((320, 600), (570, 128), (70, 128))
    letter("▼")
    d.copy("▲", 0, 700, 1, -1)
    letter("▶")
    d.shape((110, 600), (580, 350), (110, 100))
    letter("◀")
    d.copy("▶", WIDTH, 0, -1, 1)
    letter("▷", ("M130 566L552 350L130 134Z", 70))
    letter("◁")
    d.copy("▷", WIDTH, 0, -1, 1)
    letter("△", ("M320 575L554 147H86Z", 70))
    letter("▽")
    d.copy("△", 0, 700, 1, -1)
    letter("⏚", "M320 704V282 M62 282H578 M149 140H491 M237 -2H403")
    letter("⋈", ("M70 550L570 150V550L70 150Z", 66))


def pipes(d):
    # All arms are centred on the same axis and meet at the edges of a 640 × 1200 cell.
    for series, radius in ((BOX, 33), ("━┃┏┓┗┛┣┫┳┻╋", 71)):
        for char, arms in zip(series, BOX.values(), strict=True):
            d.letter(char)
            l, r = 320 - radius, 320 + radius
            b, t = AXIS - radius, AXIS + radius
            if "l" in arms or "r" in arms:
                d.box(0 if "l" in arms else l, b, WIDTH if "r" in arms else r, t)
            if "u" in arms or "d" in arms:
                d.box(l, BOTTOM if "d" in arms else b, r, TOP if "u" in arms else t)
    for char, arms in zip("═║╔╗╚╝╠╣╦╩╬", BOX.values(), strict=True):
        d.letter(char)
        # Build each corner from the outer and inner rail separately.
        for dx in (-1, 1):
            for dy in (-1, 1):
                horizontal = ("r" if dx > 0 else "l") in arms
                vertical = ("u" if dy > 0 else "d") in arms
                x, y = 320 + dx * 82, AXIS + dy * 82
                if horizontal:
                    offset = 54 if vertical else (0 if "lr" in arms else -110)
                    left, right = sorted((320 + dx * offset, 320 + dx * 320))
                    d.box(left, y - 28, right, y + 28)
                if vertical:
                    offset = 54 if horizontal else (0 if "ud" in arms else -110)
                    bottom, top = sorted((AXIS + dy * offset, AXIS + dy * 600))
                    d.box(x - 28, bottom, x + 28, top)
    for char, left, bottom, right, top in (
        ("█", 0, BOTTOM, WIDTH, TOP),
        ("▀", 0, AXIS, WIDTH, TOP),
        ("▄", 0, BOTTOM, WIDTH, AXIS),
        ("▌", 0, BOTTOM, 320, TOP),
        ("▐", 320, BOTTOM, WIDTH, TOP),
    ):
        d.letter(char)
        d.box(left, bottom, right, top)


def master():
    d = Panel(0)
    d.letter(".notdef", ("M112 40V660H528V40Z M112 40L528 660", 64))
    d.letter(" ")
    d.letter("\u00a0")
    capitals(d)
    lowercase(d)
    numbers(d)
    punctuation(d)
    instruments(d)
    pipes(d)
    return d.font

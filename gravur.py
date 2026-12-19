"""Ostsatz Gravur. Three widths cut with the same round tool."""

from unicodedata import decomposition, normalize

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

from draw import Drawing, name
from draw import master as wegweiser

WIDTHS = {"Eng": 0.65, "Regular": 1, "Breit": 1.38}


class Skeleton(Drawing):
    """Expand a centre line only after its width and sidebearings have been set."""

    def __init__(self, ratio, stroke, rounded):
        super().__init__(0)
        self.ratio = ratio
        self.offset = 86 * (1 - ratio)
        self.stroke = stroke
        self.cap = pathops.LineCap.ROUND_CAP if rounded else pathops.LineCap.BUTT_CAP
        self.join = pathops.LineJoin.ROUND_JOIN if rounded else pathops.LineJoin.MITER_JOIN

    def path(self, curve, stroke=None):
        outline = pathops.Path()
        parse_path(curve, TransformPen(outline.getPen(), (self.ratio, 0, 0, 1, self.offset, 0)))
        outline.stroke(stroke or self.stroke, self.cap, self.join, 3)
        outline.convertConicsToQuads(0.35)
        outline.simplify(fix_winding=True, clockwise=False)
        outline.draw(RoundingPen(self.g.getPen()))

    def letter(self, char, width, curve="", stroke=None):
        self.start(char, width * self.ratio + 2 * self.offset)
        if curve:
            self.path(curve, stroke)

    def spot(self, x, y, size):
        x = self.ratio * x + self.offset
        r = size / 2
        self.oval(x - r, y - r, x + r, y + r, k=0.5523)

    def reflect(self, char, base, horizontal=True, height=None):
        width = self.font[name(base)].width
        self.start(char, width)
        self.copy(
            base,
            width if horizontal else 0,
            height or 0,
            -1 if horizontal else 1,
            -1 if height else 1,
        )

    def finish(self, weight, high, low):
        """Supplement the new alphabets with project signs and compose the accents."""
        source = wegweiser(weight)
        marks = {
            "0300": chr(96),
            "0301": "´",
            "0302": "ˆ",
            "0303": "˜",
            "0304": "¯",
            "0307": "˙",
            "0308": "¨",
            "030A": "˚",
            "030C": "ˇ",
            "0327": "¸",
        }
        for g in source:
            if g.name in self.font or (g.unicode and name(chr(g.unicode)) in self.font):
                continue
            c = chr(g.unicode) if g.unicode else g.name
            bits = decomposition(c).split() if g.unicode else []
            if len(bits) == 2 and bits[1] in marks:
                base = chr(int(bits[0], 16))
                accent = marks[bits[1]]
                width = self.font[base].width
                self.start(c, width)
                self.copy("dotlessi" if base == "i" else base)
                mark = self.font.get(name(accent)) or source[name(accent)]
                scale = min(1, (width - 22) / mark.width)
                center = width / 2
                if base in "Ll":
                    center = self.offset + 123 * self.ratio
                    scale = min(scale, 0.76)
                dy = 0 if accent == "¸" else high if base.isupper() or base == "l" else low
                mark.draw(
                    TransformPen(
                        RoundingPen(self.g.getPen()),
                        (scale, 0, 0, 1, center - scale * mark.width / 2, dy),
                    )
                )
            else:
                scale = 1 + (self.ratio - 1) * 0.63
                self.start(c, g.width * scale)
                g.draw(TransformPen(RoundingPen(self.g.getPen()), (scale, 0, 0, 1, 0, 0)))
        # Retain clearance for uncommon pairs of diacritics and punctuation.
        for g in self.font:
            bounds = g.getBounds(self.font.layers.defaultLayer)
            if bounds is None:
                continue
            left = max(0, 15 - int(bounds.xMin))
            right = max(0, 15 + round(bounds.xMax) - g.width)
            if left:
                g.move((left, 0))
            g.width += left + right

    def pairs(self, adjustments):
        forms = {}
        for g in self.font:
            if g.unicode:
                forms.setdefault(normalize("NFD", chr(g.unicode))[0], []).append(g.name)
        for lefts, rights, value in adjustments:
            for a in lefts:
                for b in rights:
                    for lkey in forms[a]:
                        for rkey in forms[b]:
                            self.font.kerning[lkey, rkey] = round(value * self.ratio)


def capitals(d):
    g = d.letter
    g("A", 614, "M72 37L307 673L542 37 M140 222H474")
    g(
        "B",
        612,
        "M116 37V673H336C445 673 502 624 502 520S445 366 336 366H116 M336 366C457 366 526 312 526 201S457 37 336 37H116",
    )
    g(
        "C",
        614,
        "M523 549C486 641 428 679 315 679Q94 679 94 433V277Q94 31 315 31C428 31 486 69 523 161",
    )
    g("D", 646, "M116 37V673H312Q552 673 552 425V285Q552 37 312 37Z")
    g("E", 577, "M498 673H116V37H498 M116 360H435")
    g("F", 553, "M116 37V673H482 M116 360H422")
    g(
        "G",
        650,
        "M534 552C497 642 431 679 323 679Q94 679 94 433V277Q94 31 323 31Q554 31 554 272V319H354",
    )
    g("H", 665, "M116 37V673M549 37V673M116 360H549")
    g("I", 348, "M89 673H259M174 673V37M89 37H259")
    g("J", 542, "M200 673H432V214Q432 31 249 31Q124 31 77 142")
    g("K", 615, "M116 37V673M116 236L520 673M270 401L539 37")
    g("L", 550, "M116 673V37H480")
    g("M", 774, "M116 37V673L387 211L658 673V37")
    g("N", 672, "M116 37V673L556 37V673")
    g("O", 652, "M94 433Q94 679 326 679T558 433V277Q558 31 326 31T94 277Z")
    g("P", 598, "M116 37V673H320Q514 673 514 485T320 297H116")
    g("Q", 652)
    d.copy("O")
    d.path("M387 182L571 -2")
    g("R", 615, "M116 37V673H330Q522 673 522 496T330 319H116M345 319L532 37")
    g(
        "S",
        594,
        "M490 592Q430 679 289 679C161 679 100 620 100 521C100 435 149 401 294 365C448 327 508 287 508 197Q508 31 296 31Q141 31 82 137",
    )
    g("T", 565, "M66 673H499M282 673V37")
    g("U", 654, "M109 673V256Q109 31 327 31T545 256V673")
    g("V", 601, "M69 673L300 37L532 673")
    g("W", 854, "M72 673L238 37L427 550L616 37L782 673")
    g("X", 596, "M78 673L518 37M518 673L78 37")
    g("Y", 591, "M68 673L295 343L523 673M295 343V37")
    g("Z", 574, "M85 673H489L85 37H489")
    g(
        "ẞ",
        649,
        "M116 37V453Q116 673 331 673H471L526 580L362 389C496 370 563 297 563 193Q563 37 373 37H286",
    )


def lowercase(d):
    g = d.letter
    bowl = "M455 291Q455 480 269 480Q91 480 91 291V219Q91 30 269 30Q455 30 455 219Z"
    g("a", 568, bowl + "M455 473V99Q455 37 496 37")
    g("d", 564, bowl + "M455 706V37")
    d.reflect("b", "d")
    d.reflect("p", "d", True, 510)
    d.reflect("q", "d", False, 510)
    g("c", 512, "M432 389Q391 480 271 480Q91 480 91 291V219Q91 30 271 30Q391 30 432 121")
    g("e", 542, "M435 99Q386 30 273 30Q91 30 91 217V293Q91 480 271 480Q451 480 451 293V264H91")
    g("f", 365, "M146 37V563Q146 706 288 706H309M65 473H295")
    g("g", 564, bowl + "M455 473V-14Q455 -182 270 -182Q163 -182 112 -119")
    arch = "M109 296Q109 480 290 480Q459 480 459 296V37"
    g("h", 568, "M109 706V37" + arch)
    g("n", 568, "M109 473V37" + arch)
    d.reflect("u", "n", True, 510)
    g("ı", 235, "M117 473V37")
    g("i", 235)
    d.copy("ı")
    d.spot(117, 670, 94)
    g("ȷ", 320, "M202 473V-33Q202 -182 63 -182")
    g("j", 320)
    d.copy("ȷ")
    d.spot(202, 670, 94)
    g("k", 528, "M109 706V37M109 170L436 473M245 296L455 37")
    g("l", 296, "M109 706V151Q109 37 222 37")
    g("m", 805, "M109 37V473M109 318Q109 480 256 480T402 318V37M402 318Q402 480 549 480T696 318V37")
    g("o", 546, bowl)
    g("r", 399, "M109 37V473M109 260Q109 480 300 480H335")
    g(
        "s",
        497,
        "M396 422Q345 480 243 480Q100 480 100 370Q100 291 246 261Q410 228 410 146Q410 30 249 30Q135 30 83 92",
    )
    g("t", 378, "M148 632V178Q148 37 289 37H313M64 473H298")
    g("v", 498, "M70 473L249 37L428 473")
    g("w", 704, "M69 473L205 37L352 408L499 37L635 473")
    g("x", 498, "M79 473L419 37M419 473L79 37")
    g("y", 503, "M70 473L259 37M433 473L231 -41Q176 -182 73 -182")
    g("z", 483, "M82 473H401L82 37H401")
    g(
        "ß",
        577,
        "M109 37V518Q109 706 287 706Q465 706 465 554C465 460 415 427 323 378C451 329 495 280 495 183Q495 32 319 32H258",
    )


def figures(d):
    # The zero has longer straight sides than O. The bowls of 6 and 9 share a tool path.
    def g(char, path):
        d.letter(char, 577, path)

    g("0", "M101 469Q101 679 289 679T476 469V241Q476 31 289 31T101 241Z")
    g("1", "M127 531L309 673V37M135 37H466")
    g("2", "M102 529Q131 679 290 679Q474 679 474 516C474 428 431 386 338 300L97 76V37H481")
    g("3", "M112 673H454L262 390H302Q480 390 480 214Q480 31 286 31Q139 31 92 158")
    g("4", "M341 673L73 207H504M399 430V37")
    g("5", "M462 673H151L126 378Q188 441 297 441Q479 441 479 237T289 31Q145 31 99 155")
    g("6", "M408 673Q102 467 102 241Q102 31 289 31Q477 31 477 227Q477 424 297 424Q151 424 108 303")
    d.reflect("9", "6", True, 710)
    g("7", "M89 673H488L196 37M189 368H446")
    g(
        "8",
        "M289 380Q116 380 116 530Q116 679 289 679Q461 679 461 530Q461 380 289 380Q98 380 98 206Q98 31 289 31Q479 31 479 206Q479 380 289 380Z",
    )


def extended(d):
    g = d.letter
    g("Æ", 835, "M71 37L413 673H758M413 673V37H758M413 360H709M168 218H413")
    g("Œ", 899, "M822 673H350Q94 673 94 425V285Q94 37 350 37H822M465 673V37M465 360H771")
    g("œ", 906)
    d.copy("o")
    d.copy("e", round(364 * d.ratio))
    g(
        "æ",
        906,
        "M114 414Q166 480 277 480Q455 480 455 291V264H262Q88 264 88 146Q88 30 255 30Q455 30 455 211",
    )
    d.copy("e", round(364 * d.ratio))
    for c, base, path in (
        ("Ø", "O", "M95 2L557 708"),
        ("ø", "o", "M83 -3L464 513"),
        ("Ð", "D", "M44 357H315"),
        ("Ł", "L", "M53 264L328 449"),
        ("ł", "l", "M48 279L218 431"),
        ("Ľ", "L", "M305 679L260 550"),
        ("ľ", "l", "M302 679L258 550"),
        ("þ", "b", "M109 51V-177"),
        ("µ", "u", "M109 206V-177"),
    ):
        d.start(c, d.font[base].width)
        d.copy(base)
        d.path(path, 62 if c in "ØøÐŁłĽľ" else d.stroke)
    g("Þ", 598, "M116 37V673M116 552H320Q514 552 514 363T320 174H116")
    g(
        "ð",
        546,
        "M169 706Q455 567 455 259Q455 30 277 30Q91 30 91 233Q91 433 272 433Q415 433 449 315M156 519L402 680",
    )


def signs(d):
    g = d.letter
    for char, width in ((" ", 273), ("\u00a0", 273), ("\u2009", 159), ("\u202f", 159)):
        g(char, width)
    for char, y in ((".", 49), ("·", 263), ("˙", 664), ("•", 260)):
        g(char, 248)
        d.spot(124, y, 178 if char == "•" else 94)
    g("…", 681)
    for x in (110, 340, 570):
        d.spot(x, 49, 94)
    g(",", 248, "M145 73L93 -67")
    g(":", 248)
    for y in (49, 430):
        d.spot(124, y, 94)
    g(";", 248, "M145 73L93 -67")
    d.spot(124, 430, 94)
    g("!", 248, "M124 673V224")
    d.spot(124, 49, 94)
    g("?", 519, "M84 532Q104 679 261 679Q436 679 436 527C436 383 258 402 258 233V221")
    d.spot(258, 49, 94)
    d.reflect("¡", "!", True, 510)
    d.reflect("¿", "?", True, 510)
    for char, width in (
        ("-", 397),
        ("‐", 397),
        ("‑", 397),
        ("\u00ad", 397),
        ("–", 575),
        ("—", 905),
        ("−", 586),
    ):
        g(char, width, f"M87 282H{width - 87}")
    g("±", 586, "M87 374H499M293 185V563M87 43H499")
    g("#", 645, "M251 673L146 37M499 673L394 37M98 477H569M76 233H547", 65)
    g("%", 786, "M138 37L648 673", 65)
    d.path(
        "M86 547Q86 680 194 680T302 547Q302 414 194 414T86 547Z M484 163Q484 296 592 296T700 163Q700 30 592 30T484 163Z",
        62,
    )
    g("€", 627, "M538 577Q482 679 350 679Q151 679 151 393V317Q151 31 350 31Q482 31 538 133")
    d.path("M62 434H419M62 276H394", 64)
    g("+", 586, "M87 282H499M293 76V488")
    g("=", 586, "M87 193H499M87 371H499")
    g("×", 586, "M132 121L454 443M132 443L454 121")
    g("÷", 586, "M87 282H499")
    for y in (106, 458):
        d.spot(293, y, 85)
    g("<", 586, "M487 481L95 282L487 83")
    d.reflect(">", "<")
    g("/", 432, "M62 -67L370 735")
    d.reflect("\\", "/")
    g("|", 249, "M124 -76V737")
    g("¦", 249, "M124 -76V215M124 446V737")
    g("_", 552, "M59 -120H493")
    g("(", 349, "M257 744Q98 594 98 304T257 -136")
    d.reflect(")", "(")
    g("[", 341, "M262 726H109V-118H262")
    d.reflect("]", "[")
    g("'", 226, "M113 673V516")
    g('"', 391, "M108 673V516M283 673V516")
    g("*", 479, "M239 665V387M117 456L361 596M117 596L361 456", 62)
    g("°", 377, "M83 572Q83 681 189 681Q294 681 294 572Q294 464 189 464Q83 464 83 572Z", 57)
    g("→", 796, "M88 313H708M483 538L708 313L483 88")
    d.reflect("←", "→")
    g("↑", 638, "M319 -2V694M94 469L319 694L544 469")
    d.reflect("↓", "↑", False, 692)
    g("¨", 356)
    for x in (89, 267):
        d.spot(x, 661, 91)
    g("´", 356, "M122 609L232 716", 69)
    d.reflect(chr(96), "´")
    g("¯", 356, "M62 660H294", 62)
    g("ˆ", 356, "M61 614L178 711L295 614", 62)
    d.reflect("ˇ", "ˆ", False, 1325)
    g("˜", 356, "M48 632C104 759 234 553 308 686", 58)


def master(style="Regular"):
    d = Skeleton(WIDTHS[style], 74, True)
    capitals(d)
    lowercase(d)
    figures(d)
    extended(d)
    signs(d)
    d.finish(0, 186, 0)
    d.pairs(
        [
            ("A", "VWY", -49),
            ("VWY", "A", -49),
            ("A", "T", -53),
            ("T", "A", -53),
            ("T", "aeogcq", -62),
            ("T", "rwuy", -31),
            ("VY", "aeogcq", -36),
            ("L", "TVWY", -61),
            ("PF", "A", -45),
            ("TFVWY", ".,", -67),
            ("A", "vyw", -21),
            ("rvyw", ".,", -29),
            ("K", "OCG", -21),
        ]
    )
    return d.font

"""Six display alphabets for record sleeves, dance halls and packaging."""

from math import radians, tan
from string import ascii_uppercase

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen

import gravur
import schlaghose
from draw import name
from kraftwerk import Poster
from schlaghose import Flare


def _stroke(shape, width):
    edge = shape.transform()
    edge.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 3)
    edge.convertConicsToQuads(0.35)
    edge.simplify(fix_winding=True, clockwise=False)
    return edge


def _ink(glyph):
    path = pathops.Path()
    glyph.draw(path.getPen())
    path.simplify(fix_winding=True, clockwise=False)
    return path


def _replace(glyph, body):
    glyph.clearContours()
    body.draw(RoundingPen(glyph.getPen()))


def _alternates(d):
    """Reuse each new alphabet's own outlines for its folded and crossed letters."""

    def width(c):
        return d.font[name(c)].width

    for c, left, right in (("æ", "a", "e"), ("œ", "o", "e"), ("Æ", "A", "E"), ("Œ", "O", "E")):
        x = round(width(left) * 0.83)
        d.start(c, x + round(width(right) * 0.9))
        d.copy(left, 0, 0, 0.91)
        d.copy(right, x, 0, 0.9)
    for c, base in (
        ("Ø", "O"),
        ("ø", "o"),
        ("Ł", "L"),
        ("ł", "l"),
        ("Ð", "D"),
        ("Ľ", "L"),
        ("ľ", "l"),
        ("µ", "u"),
        ("Þ", "P"),
        ("þ", "p"),
        ("ð", "d"),
    ):
        w = width(base)
        d.start(c, w)
        if c == "Þ":
            d.copy(base, 0, 98, 1, 0.70)
            d.path(f"M{round(w * 0.22)} 58V652", 116)
        else:
            d.copy(base)
            if c in "Øø":
                top = 735 if c == "Ø" else 566
                d.path(f"M61 -10L{w - 95} {top}", 62)
            if c in "Łł":
                d.path(f"M14 244L{round(w * 0.74)} 452", 79)
            if c == "Ð":
                d.path(f"M18 354H{round(w * 0.56)}", 68)
            if c in "Ľľ":
                xx = round(w * 0.78) if c == "Ľ" else w + 62
                d.path(f"M{xx + 35} 676L{xx} 530", 67)
            if c in "µþ":
                d.path(f"M{round(w * 0.22)} 182V{-144 if c == 'µ' else 661}", 119)
            if c == "ð":
                d.path(f"M{round(w * 0.44)} 551L{w - 37} 712", 68)


def _finish(d, x_height, digits, *, space=22, stretch=1, angle=0, caps=False):
    """Space in the upright plane so inclined letters can share the same overhang."""
    d.finish(0.92, 178, x_height - 510)
    slope = tan(radians(angle))
    for glyph in d.font:
        char = chr(glyph.unicode or 0)
        if not glyph.contours:
            glyph.width = 225 if glyph.width > 180 else 133
            continue
        path = _ink(glyph)
        left, _, right, _ = path.bounds
        width = right - left
        sx = stretch
        if char in "0123456789":
            sx = min(stretch, (digits - 2 * space) / width)
            glyph.width = digits
        else:
            pad = space if char.isalpha() else space + 12
            glyph.width = round(sx * width) + 2 * pad
        offset = (glyph.width - sx * width) / 2 - sx * left - 320 * slope
        glyph.clearContours()
        path.draw(TransformPen(RoundingPen(glyph.getPen()), (sx, 0, slope, 1, offset, 0)))
    if angle:
        d.font.info.italicAngle = -angle
        d.font.info.openTypeHheaCaretSlopeRise = 1000
        d.font.info.openTypeHheaCaretSlopeRun = round(1000 * slope)
    pairs = [
        ("A", "VWY", -53),
        ("VWY", "A", -53),
        ("A", "T", -48),
        ("T", "A", -48),
        ("L", "TVWY", -54),
        ("FP", "A", -29),
        ("K", "CGO", -22),
        ("T", "aeocgqs", -35),
        ("YVW", "aeocgqs", -23),
        ("FTVWYP", ".,", -52),
        ("rvyw", ".,", -27),
        ("A", "vwy", -17),
    ]
    if caps:
        pairs = [(a + a.lower(), b + b.lower(), k) for a, b, k in pairs[:7]]
    if isinstance(d, Slab):
        pairs.extend([("F", "aoecg", -38), ("J", "aoe", -12), ("P", "oae", -23)])
    if angle:
        pairs.extend([("T", "ru", -30), ("L", "o", -25), ("A", "n", -12)])
    d.pairs(pairs)
    # A caron occupies the space normally tucked beneath an overhanging T.
    for pair in list(d.font.kerning):
        if pair[0] in (name("Ľ"), name("ľ")):
            del d.font.kerning[pair]
    return d.font


class Slab(Flare):
    """A bracketed slab and a softer, wider cutting with bulbous serif ends."""

    def __init__(self, soft):
        super().__init__(1, 120, True)
        self.soft = soft
        self.stem = 184 if soft else 156
        self.thin = 94 if soft else 82

    def slab(self, x, y, top=False, half=154):
        sign = -1 if top else 1
        radius = self.stem // 2
        if self.soft:
            self.shape(
                (x - half, y + sign * 50),
                (x - half, y + sign * 11, x - 119, y, x - 36, y),
                (x + 51, y),
                (x + 130, y, x + half, y + sign * 16, x + half, y + sign * 50),
                (x + half, y + sign * 106, x + radius, y + sign * 71, x + radius, y + sign * 108),
                (x - radius, y + sign * 108),
                (x - radius, y + sign * 81, x - half, y + sign * 105, x - half, y + sign * 50),
            )
        else:
            self.box(x - half, min(y, y + sign * 102), x + half, max(y, y + sign * 102))
            if half != 154 or self.g.name in {"A", "N", "V", "W", "X", "Y"}:
                return
            for side in (-1, 1):
                a = x + side * radius
                self.shape(
                    (a, y + sign * 90),
                    (a, y + sign * 151),
                    (
                        a,
                        y + sign * 112,
                        a + side * 12,
                        y + sign * 102,
                        a + side * 47,
                        y + sign * 102,
                    ),
                    (a + side * 47, y + sign * 90),
                )

    def post(self, x, bot, top, at_base=True, at_head=True):
        self.box(
            x - self.stem // 2,
            bot + (46 if at_base else 0),
            x + self.stem // 2,
            top - (46 if at_head else 0),
        )
        if at_base:
            self.slab(x, bot)
        if at_head:
            self.slab(x, top, True)

    def bowl(self, l, b, r, t):
        self.oval(l, b, r, t, k=0.56 if self.soft else 0.63)
        self.oval(l + self.stem, b + self.thin, r - self.stem, t - self.thin, True, 0.54)

    def arm(self, x, y, right, high):
        y2 = y + high
        if self.soft:
            self.path(f"M{x} {y}H{right - 61} Q{right} {y} {right} {y2}", 111)
        else:
            self.box(x, y - 48, right + 66, y + 48)
            self.box(right - 55, min(y, y2) - 45, right + 66, max(y, y2) + 45)


def _slab_caps(d):
    s, g = d.start, d.form
    s("H", 764)
    d.post(165, 0, 710)
    d.post(599, 0, 710)
    d.box(165, 318, 599, 420)
    s("I", 380)
    d.post(190, 46, 664, False, False)
    for y, top in ((0, False), (710, True)):
        d.slab(190, y, top, 178)
    s("J", 622)
    d.post(416, 245, 664, False, False)
    d.slab(416, 710, True, 192)
    Poster.path(
        d,
        "M35 173C35 256 87 302 149 302C232 302 270 214 209 141"
        "C241 74 338 86 338 238V330H494V227C494 73 400 -14 251 -14"
        "C119 -14 35 56 35 173Z",
    )
    s("O", 728)
    d.bowl(26, -12, 702, 722)
    s("Q", 748)
    d.copy("O")
    Poster.path(d, "M305 105C393 37 526 57 699 -112Q596 -164 540 -146C421 -103 442 -12 274 30Z")
    for c in "EFL":
        s(c, 654)
        d.post(165, 0, 710)
        if c != "L":
            d.arm(165, 654 if d.soft else 662, 574, -123)
            d.box(165, 309, 442, 401)
            if d.soft:
                d.path("M442 272V441", 87)
            else:
                d.box(388, 222, 491, 498)
        if c != "F":
            d.arm(165, 56 if d.soft else 48, 577, 130)
    s("T", 690)
    d.post(345, 0, 669, True, False)
    d.arm(90, 654 if d.soft else 662, 598, -156)
    if d.soft:
        d.path("M92 495Q92 654 153 654", 111)
    else:
        d.box(26, 461, 147, 710)
    for c in "BPRD":
        s(c, 722)
        d.post(166, 0, 675, True, False)
        if c == "D":
            Poster.path(
                d,
                "M26 710H313C568 710 685 599 685 359C685 130 561 0 310 0"
                "H153V100H311Q503 100 503 353Q503 612 311 612H26Z",
            )
        else:
            Poster.path(
                d,
                "M26 710H397Q638 710 638 526Q638 306 363 306H156V399H350"
                "Q469 399 469 507Q469 614 351 614H26Z",
            )
            if c == "B":
                Poster.path(
                    d,
                    "M176 395H370Q673 395 673 202Q673 0 390 0H178V95H367"
                    "Q494 95 494 203Q494 310 366 310H176Z",
                )
            if c == "R":
                Poster.path(d, "M247 341Q482 398 536 258L606 92H694V0H459L378 243Q355 303 247 305Z")
    for c in "CG":
        g(
            c,
            705,
            "M501 656V708H637V439H504C483 560 427 639 345 639"
            "C229 639 203 494 203 352C203 125 308 76 386 76"
            "Q510 76 532 230L658 213Q613 -13 353 -13C153 -13 23 115 23 346"
            "C23 581 159 722 348 722Q432 722 501 656Z",
        )
        if c == "G":
            d.box(391, 272, 705, 365)
            d.box(503, 2, 657, 301)
    s("A", 774)
    Poster.path(d, "M77 62L303 710H482L707 62H508L355 563L205 62Z")
    for x in (136, 622):
        d.slab(x, 0, half=135)
    d.reflect("V", "A", True, 710)
    # Reflect the legs and feet before placing the crossbar.
    d.g = d.font["A"]
    d.box(196, 158, 571, 251)
    s("W", 1086)
    for x in (135, 543, 951):
        d.slab(x, 710, True, 132)
    Poster.path(
        d, "M53 654H234L334 191L475 654H640L771 191L885 654H1008L848 0H664L532 460L414 0H231Z"
    )
    s("U", 766)
    Poster.path(
        d, "M81 641H264V258Q264 94 409 94Q555 94 555 262V641H678V267Q678 -13 376 -13Q81 -13 81 267Z"
    )
    d.slab(172, 710, True)
    d.slab(617, 710, True, 128)
    s("Y", 756)
    Poster.path(d, "M42 656H238L400 388L550 656H692L462 283V70H280V290Z")
    d.slab(371, 0)
    for x in (153, 595):
        d.slab(x, 710, True, 143)
    s("X", 755)
    Poster.path(d, "M53 642H264L680 67H467Z")
    Poster.path(d, "M506 642H651L227 67H82Z")
    for x in (162, 585):
        d.slab(x, 0, half=146)
        d.slab(x, 710, True, 146)
    s("K", 766)
    d.post(165, 0, 710)
    Poster.path(d, "M158 279L530 657H683L444 410L681 62H465L317 289L158 142Z")
    d.slab(582, 0, half=146)
    d.slab(577, 710, True, 146)
    for c, w in (("M", 972), ("N", 782)):
        s(c, w)
        for x in (167, w - 167):
            d.post(x, 0, 710)
        if c == "M":
            Poster.path(d, "M131 710H307L501 258L668 710H817L536 25H413Z")
        else:
            Poster.path(d, "M112 710H253L685 114L677 0H534L102 565Z")
    s("Z", 681)
    d.arm(89, 55 if d.soft else 48, 590, 106)
    d.box(35, 605, 639, 710)
    d.box(35, 458, 160, 657)
    Poster.path(d, "M35 0V98L432 634L639 710V613L252 0Z")
    g(
        "S",
        634,
        "M448 657V711H567V478H446C403 652 204 678 204 570"
        "C204 453 604 480 604 221C604 80 517 -13 365 -13Q252 -13 168 48V0H39"
        "V258H167C204 56 434 42 434 170C434 292 37 267 37 509"
        "C37 638 122 722 266 722Q373 722 448 657Z",
    )
    g(
        "ẞ",
        732,
        "M81 0V476Q81 710 356 710H558L619 609L468 411"
        "Q693 379 693 198Q693 0 453 0H319V99H414Q520 99 520 206"
        "Q520 313 335 324V416L460 610H351Q246 610 246 482V0Z",
    )
    d.slab(158, 0, half=130)


def _slab_lower(d):
    # Draw against a 520-unit mean line. Solist lowers this line later.
    s, g = d.start, d.form
    s("o", 614)
    d.bowl(26, -11, 588, 531)
    for c in "bdpq":
        s(c, 661)
        inverted = c in "dq"
        post = 494 if inverted else 166
        left = 27 if inverted else 194
        d.oval(left, -11, left + 440, 531, k=0.56)
        d.oval(
            left + 165 if inverted else left + 31,
            81,
            left + 407 if inverted else left + 276,
            439,
            True,
        )
        d.box(
            post - d.stem // 2,
            -152 if c in "pq" else 0,
            post + d.stem // 2,
            685 if c in "bd" else 520,
        )
        if c in "pq":
            d.slab(post, -207)
        if c in "bd":
            d.slab(post, 743, True)
        if inverted:
            d.box(post, 0 if c == "d" else 420, post + 147, 100 if c == "d" else 520)
        elif c == "p":
            d.box(19, 420, post, 520)
    g(
        "a",
        623,
        "M336 309V366C336 474 196 468 178 429"
        "C248 397 200 307 129 307C67 307 38 344 38 394"
        "C38 487 159 531 288 531Q508 531 508 358V146Q508 94 575 95"
        "V18Q536 -9 469 -9Q375 -9 352 54Q301 -12 183 -12"
        "C79 -12 21 51 21 136Q21 283 336 309Z",
        "M339 237C240 220 204 194 204 138C204 55 339 67 339 166Z",
    )
    g(
        "c",
        553,
        "M492 152Q447 -12 273 -12C99 -12 19 96 19 256"
        "C19 430 129 531 296 531C439 531 507 448 507 363"
        "C507 304 468 265 409 265C319 265 283 362 348 430"
        "C275 487 202 417 202 264C202 74 344 38 422 184Z",
    )
    g(
        "e",
        584,
        "M198 229C198 77 400 55 483 165L536 112"
        "Q480 -11 296 -11C103 -11 20 101 20 255"
        "C20 429 122 531 291 531Q548 531 548 229Z",
        "M197 309H370Q370 450 284 450Q203 450 197 309Z",
    )
    g(
        "s",
        518,
        "M361 479V520H452V340H367C347 448 192 473 192 401"
        "C192 345 488 367 488 165Q488 -10 292 -10Q201 -10 132 35V0H39"
        "V184H136C160 63 326 58 326 126C326 202 33 154 33 365"
        "Q33 531 218 531Q304 531 361 479Z",
    )
    g(
        "g",
        627,
        "M362 459V520H597V429H535V39Q535 -214 256 -214"
        "Q26 -214 26 -90C26 30 217 22 196 -110Q356 -164 356 44"
        "Q294 0 220 0Q20 0 20 244C20 431 118 531 244 531Q310 531 362 459Z",
        "M192 254Q192 90 280 90Q363 90 363 248Q363 430 285 430Q192 430 192 254Z",
    )
    for c in "nhm":
        s(c, 1034 if c == "m" else 682)
        d.post(165, 0, 741 if c == "h" else 520)
        for x in [165, 515] if c == "m" else [165]:
            d.shape(
                (x, 293),
                (x, 450, x + 111, 532, x + 234, 532),
                (x + 375, 532, x + 350 + d.stem // 2, 455, x + 350 + d.stem // 2, 327),
                (x + 350 + d.stem // 2, 61),
                (x + 350 - d.stem // 2, 61),
                (x + 350 - d.stem // 2, 307),
                (x + 350 - d.stem // 2, 487, x + 62, 448, x + 62, 270),
            )
            d.slab(x + 350, 0)
    d.reflect("u", "n", True, 520)
    s("ı", 340)
    d.post(170, 0, 520)
    s("i", 340)
    d.copy("ı")
    d.oval(79, 579, 261, 741)
    s("ȷ", 422)
    Poster.path(
        d,
        "M221 459H391V31Q391 -223 160 -223"
        "C70 -223 14 -171 14 -116C14 -18 165 -9 169 -132"
        "Q221 -134 221 -13Z",
    )
    d.slab(306, 520, True)
    s("j", 422)
    d.copy("ȷ")
    d.oval(215, 579, 397, 741)
    s("l", 340)
    d.post(170, 0, 741)
    s("r", 525)
    d.post(166, 0, 520)
    Poster.path(
        d, "M155 239Q242 536 386 536C539 536 548 322 412 322Q339 322 328 391Q254 370 234 183Z"
    )
    s("k", 688)
    d.post(165, 0, 741)
    Poster.path(d, "M190 238L472 468H633L420 294L614 62H424L295 212L190 122Z")
    d.slab(502, 0, half=130)
    d.slab(512, 520, True, 132)
    s("f", 475)
    d.post(181, 0, 526, True, False)
    Poster.path(
        d,
        "M103 500Q103 746 326 746C505 746 509 558 390 558"
        "C324 558 304 610 324 666Q259 661 259 537V453H103Z",
    )
    if d.soft:
        d.path("M64 474H390", 93)
    else:
        d.box(15, 426, 424, 520)
    g(
        "t",
        475,
        "M93 420H18V520Q139 542 173 684H271V520H431V420H271V182"
        "C271 67 376 99 376 208H450Q450 -10 265 -10Q93 -10 93 164Z",
    )
    g(
        "ß",
        625,
        "M84 61V502Q84 744 338 744Q570 744 570 561"
        "Q570 448 463 382Q606 325 606 181Q606 -8 398 -8H321V88"
        "Q446 88 446 201Q446 287 329 330V425Q408 474 408 565"
        "C408 687 248 691 248 512V61Z",
    )
    d.slab(166, 0, half=133)
    for c, base in zip("vwxz", "VWXZ"):
        s(c, round(d.font[base].width * 0.86))
        d.copy(base, 0, 0, 0.86, 520 / 710)
    s("y", 637)
    Poster.path(
        d,
        "M32 464H214L352 163L488 464H599L358 -63"
        "Q293 -218 160 -218C-28 -218 -1 -43 91 -43"
        "Q168 -43 175 -138Q231 -138 261 -8Z",
    )
    d.slab(131, 520, True, 124)
    d.slab(529, 520, True, 107)


def _slab_figures(d):
    def g(c, body, *holes):
        d.form(c, 624, body, *holes)

    d.start("0", 624)
    d.bowl(30, -12, 594, 722)
    g("1", "M87 535V625Q229 641 286 710H416V62H237V535Z")
    d.slab(326, 0, half=214)
    g(
        "2",
        "M43 0V104C43 256 405 342 405 519C405 663 227 657 191 587"
        "C266 517 200 420 125 420C-21 420 1 723 316 723"
        "Q588 723 588 510C588 279 230 254 192 142H456L484 241H584L563 0Z",
    )
    g(
        "3",
        "M190 376Q411 414 390 546C377 646 221 648 193 578"
        "C256 501 154 427 83 472C-28 547 75 722 318 722"
        "Q561 722 561 553Q561 430 406 386Q591 353 591 214"
        "Q591 -12 289 -12C-38 -12 -24 288 133 288C221 288 247 195 199 128"
        "C264 47 406 95 406 212Q406 315 190 300Z",
    )
    g("4", "M35 162V271L319 710H493V268H580V162H493V78H332V162Z", "M160 268H332V547Z")
    d.slab(413, 0, half=161)
    g(
        "5",
        "M71 306L96 710H540V483H452L429 569H204L192 435"
        "Q249 466 332 466Q592 466 592 235Q592 -11 303 -11"
        "C59 -11 -37 179 78 250C162 302 248 200 198 127"
        "C260 67 403 91 403 232C403 408 246 411 149 306Z",
    )
    g(
        "6",
        "M210 377Q254 433 357 433Q587 433 587 227Q587 -12 315 -12"
        "Q34 -12 34 328C34 541 125 723 334 723C577 723 639 496 491 496"
        "C423 496 391 539 415 606Q235 693 210 377Z",
        "M212 208Q212 80 310 80T410 216Q410 348 314 348Q212 348 212 208Z",
    )
    d.reflect("9", "6", True, 710)
    g("7", "M34 455V710H581V609Q338 354 338 0H142Q170 311 441 577H166L142 455Z")
    g(
        "8",
        "M184 371Q61 411 61 536Q61 722 311 722Q556 722 556 553"
        "Q556 457 434 392Q586 327 586 195Q586 -12 310 -12"
        "Q33 -12 33 188Q33 309 184 371Z",
        "M239 328C166 269 130 74 312 74C453 74 482 224 239 328Z",
        "M373 427C457 537 425 640 312 640C173 640 182 503 373 427Z",
    )


def _soft_terminals(d):
    """Broad rounded swells replace square flags on Fanfare."""

    def form(c, w, body, *eyes):
        del d.font[name(c)]
        d.form(c, w, body, *eyes)

    form(
        "F",
        712,
        "M111 225V491C111 609 27 586 27 654Q27 710 141 710H548"
        "C671 710 736 414 618 414C541 414 531 622 370 617"
        "Q299 617 299 536V430Q299 396 337 396C411 396 403 478 447 478"
        "Q497 478 497 353C497 199 468 193 420 252Q354 346 299 291V214"
        "C299 87 416 124 416 55Q416 0 220 0Q15 0 15 57"
        "C15 104 111 88 111 225Z",
    )
    form(
        "J",
        632,
        "M325 548C325 599 195 580 195 655Q195 710 391 710"
        "Q609 710 609 651C609 585 523 635 523 503V234Q523 -13 263 -13"
        "C-29 -13 -14 271 117 271Q223 271 208 147Q208 58 292 94Q325 106 325 236Z",
    )
    form(
        "S",
        650,
        "M500 675C595 726 641 410 527 464C458 494 416 628 320 628"
        "C206 628 182 525 303 488C512 422 616 380 616 194"
        "C616 39 471 -46 204 10C80 -15 17 70 17 208C17 277 87 287 148 196"
        "C251 45 438 70 395 177C370 247 26 251 26 505C26 650 166 784 500 675Z",
    )
    form(
        "s",
        512,
        "M360 497C449 555 517 325 434 335C387 341 323 446 252 446"
        "C173 446 176 378 235 355Q488 297 488 163C488 29 382 -38 149 6"
        "C19 -2 -32 244 78 175C166 60 290 51 290 119Q290 146 228 162"
        "Q34 205 34 357C34 487 171 568 360 497Z",
    )
    form(
        "a",
        623,
        "M332 341C332 494 239 471 203 403"
        "C133 280 -11 354 70 447C182 578 508 559 508 371V163"
        "C508 99 593 135 593 87C593 16 442 -63 356 59"
        "C238 -54 22 -21 22 137Q22 268 279 305Q332 312 332 341Z",
        "M333 245C196 231 167 78 265 78C335 78 345 177 333 245Z",
    )
    for c, high in (("n", 505), ("h", 715)):
        form(
            c,
            695,
            f"M85 182V{high - 162}C85 {high - 77} 25 {high - 102} 25 {high - 62}"
            f"Q25 {high - 4} 204 {high + 10}Q259 {high + 19} 259 {high - 70}"
            "V412C371 590 607 554 607 341V177C607 104 670 104 670 51"
            "Q670 0 528 0Q393 0 393 44C393 84 431 84 431 183"
            "V301C431 477 258 464 258 291V186C258 99 306 88 306 54"
            "Q306 0 166 0Q24 0 24 48C24 82 85 105 85 182Z",
        )
    del d.font["u"]
    d.reflect("u", "n", True, 520)
    form(
        "g",
        627,
        "M448 487C519 549 637 514 581 426Q553 389 553 285V38"
        "C553 -101 465 -211 244 -211C78 -211 -60 -105 71 -47"
        "C172 -7 202 -168 312 -115Q377 -92 377 61"
        "C177 -71 30 55 30 251Q30 597 448 487Z",
        "M219 258C219 18 372 38 372 253C372 473 219 483 219 258Z",
    )
    form(
        "t",
        480,
        "M89 399Q15 404 15 445Q15 480 96 521"
        "C177 565 184 655 237 655Q279 655 279 522H369"
        "C448 522 449 402 371 402H279V178C279 98 345 73 396 141"
        "C455 199 480 104 407 45Q363 -11 257 -11Q89 -11 89 179Z",
    )
    form(
        "2",
        620,
        "M129 436C11 436 7 584 123 666C311 804 567 684 567 548"
        "C567 322 215 281 215 172Q325 218 430 183C495 146 513 295 565 249"
        "C609 215 564 0 488 0H63Q2 0 41 93C123 285 375 366 375 539"
        "C375 639 224 674 224 569Q231 436 129 436Z",
    )


def _slab(soft):
    d = Slab(soft)
    _slab_caps(d)
    _slab_lower(d)
    _slab_figures(d)
    if soft:
        _soft_terminals(d)
    _alternates(d)
    for glyph in d.font:
        char = chr(glyph.unicode)
        if soft:
            path = _ink(glyph)
            path = pathops.op(path, _stroke(path, 32), pathops.PathOp.UNION, clockwise=False)
            _replace(glyph, path)
            for contour in glyph:
                for p in contour:
                    p.y = round((p.y + 16) * 710 / 742)
                    if char.islower():
                        p.y = round(p.y * 520 / 528)
        elif char.islower():
            for contour in glyph:
                for p in contour:
                    p.y = round(p.y * 496 / 520)
    if soft:
        return _finish(d, 520, 650, space=17, stretch=1.04)
    return _finish(d, 496, 624, space=23, stretch=0.94)


def solist():
    """Bracketed slabs and a curled terminal on J."""
    return _slab(False)


def fanfare():
    """Large, pillowy serifs and bulbous tails."""
    return _slab(True)


def _dance_caps(d):
    """The central mass is drawn first. A single keyline runs around each union."""
    g = d.form
    g(
        "A",
        760,
        "M42 130C181 341 212 581 265 664C300 718 446 737 482 670"
        "C568 512 619 264 708 152C803 40 698 0 577 0C468 0 437 42 469 121"
        "C495 182 239 194 263 120C298 36 228 0 136 0Q-47 0 42 130Z",
        "M302 322Q341 491 374 491C408 491 451 330 431 308Q365 269 302 322Z",
    )
    g(
        "J",
        607,
        "M310 497C310 607 230 573 230 647C230 698 308 710 408 710"
        "C501 710 603 705 603 654C603 591 546 631 546 485V234"
        "C546 69 432 -15 280 -15C101 -15 11 72 11 177"
        "C11 356 247 350 218 192C274 137 310 198 310 265Z",
    )
    g(
        "U",
        791,
        "M78 503C78 592 16 595 16 645C16 695 99 710 190 710"
        "Q380 710 380 652C380 608 308 589 308 505V291"
        "C308 83 568 79 568 320V485C568 591 484 587 484 654"
        "Q484 710 631 710Q779 710 779 647C779 591 717 608 717 486V313"
        "Q717 -14 398 -14Q78 -14 78 312Z",
    )
    g(
        "C",
        708,
        "M487 675C607 753 728 403 575 431C482 448 481 555 363 555"
        "C177 555 216 163 406 163C515 163 591 279 656 217"
        "C710 167 610 -14 349 -14C162 -14 23 125 23 338C23 560 192 810 487 675Z",
    )
    g(
        "G",
        763,
        "M526 670C630 726 717 626 717 495C717 389 621 408 562 454"
        "C443 617 255 591 255 353C255 166 410 75 486 197"
        "C514 231 388 204 388 288C388 353 468 362 560 362"
        "C693 362 786 359 733 269Q697 224 696 129C454 -125 22 -21 22 357"
        "C22 619 231 803 526 670Z",
    )
    g(
        "E",
        658,
        "M82 483C82 581 17 572 17 643C17 736 299 688 510 710"
        "C644 722 655 436 567 464C523 469 450 583 343 554"
        "C294 540 286 414 349 414C419 414 454 483 480 448"
        "C509 415 510 273 478 254C428 222 319 386 317 225"
        "C317 75 497 171 569 253C663 339 655 0 536 0H120"
        "C10 0 -18 50 42 121C92 184 82 386 82 483Z",
    )
    g(
        "N",
        798,
        "M70 473C70 602 -46 710 149 710C260 710 289 635 556 362"
        "V493C556 584 481 596 481 645C481 689 518 710 637 710"
        "C719 710 776 703 776 658C776 598 719 606 719 488V106"
        "C719 -49 618 -31 527 68L235 377V187C235 117 313 103 313 60"
        "Q313 0 163 0C62 0 15 18 15 70C15 114 70 98 70 231Z",
    )
    g(
        "D",
        792,
        "M84 450C84 611 -31 603 38 679Q72 710 305 710"
        "C640 710 763 582 763 372C763 142 630 0 313 0"
        "C92 0 -16 6 28 93Q84 172 84 225Z",
        "M308 470Q308 562 353 562C471 562 519 478 519 349C519 233 454 147 363 147Q308 147 308 224Z",
    )
    g(
        "T",
        723,
        "M238 446C238 622 179 560 114 476C-7 347 -19 710 102 710H625"
        "C738 710 732 335 612 473C527 586 479 581 479 459V233"
        "C479 129 564 136 564 65Q564 0 357 0Q160 0 160 66"
        "C160 138 238 120 238 250Z",
    )
    g(
        "Z",
        670,
        "M87 710H548C691 710 628 588 578 522L312 158"
        "C480 118 534 264 602 264C689 264 646 0 566 0H109"
        "C37 0 -13 59 51 149L326 546C203 581 153 461 79 461"
        "C-2 461 -4 710 87 710Z",
    )
    g(
        "O",
        752,
        "M22 347C22 569 180 723 376 723C596 723 730 574 730 345"
        "C730 136 576 -13 376 -13C153 -13 22 135 22 347Z",
        "M253 394C253 502 287 566 349 566C464 566 499 431 499 319"
        "C499 209 462 144 402 144C296 144 253 265 253 394Z",
    )
    d.start("Q", 809)
    d.copy("O")
    d.path("M403 207Q600 -90 703 9", 154)
    g(
        "S",
        644,
        "M477 664C594 744 664 410 521 452C455 473 391 590 301 571"
        "C151 528 352 466 407 443C538 392 617 360 617 221"
        "C617 21 425 -59 178 14C61 -7 -53 316 120 241"
        "C202 195 268 94 373 141C508 199 26 236 26 492"
        "C26 668 220 786 477 664Z",
    )

    # Cap terminals spread under pressure like a flattened ball.
    def column(x):
        d.path(f"M{x} 115V595", 209)
        for y in [65, 645]:
            d.oval(x - 168, y - 65, x + 168, y + 65)

    d.start("I", 380)
    column(190)
    d.start("H", 828)
    column(190)
    column(638)
    d.path("M204 359Q415 400 638 353", 147)
    d.start("L", 650)
    column(190)
    d.path("M192 80H501Q547 80 547 191", 160)
    d.start("F", 635)
    column(190)
    d.path("M154 630H486Q530 630 530 536", 159)
    d.path("M204 345H418M418 315V395", 140)
    for c in "PBR":
        d.start(c, 716)
        column(190)
        d.path("M190 626H368C630 626 626 339 372 339H190", 168)
        if c == "R":
            d.path("M404 333Q471 129 598 99", 196)
        if c == "B":
            d.path("M227 348H401C666 348 668 83 401 83H170", 166)
    d.start("K", 760)
    column(185)
    d.path("M193 246L593 615M352 385L619 101", 185)
    for y in (66, 644):
        d.oval(433, y - 66, 742, y + 66)
    d.start("M", 971)
    d.path("M124 94L181 612L485 186L780 618L843 94", 183)
    for x in (157, 807):
        d.oval(x - 150, 0, x + 150, 131)
        d.oval(x - 131, 590, x + 131, 710)
    for c, w, curve, feet in (
        ("V", 747, "M162 611L376 99L581 611", (166, 583)),
        ("W", 1040, "M162 611L291 99L511 498L730 99L878 611", (169, 871)),
        ("X", 751, "M174 611L575 99M583 611L164 99", (165, 582)),
        ("Y", 745, "M161 611L376 344L584 611M376 344V99", (163, 582)),
    ):
        d.start(c, w)
        d.path(curve, 197)
        for x in feet:
            d.oval(x - 158, 581, x + 158, 710)
            if c == "X":
                d.oval(x - 158, 0, x + 158, 129)
        if c == "Y":
            d.oval(199, 0, 553, 129)
    d.letter("ẞ", 765, "M128 98V414Q128 610 313 610H482L557 551L398 386C701 314 683 98 386 98", 196)


def tanzabend():
    """Caps and small caps sharing the same contour thickness."""
    d = Flare(1, 111, True)
    _dance_caps(d)
    for c in ascii_uppercase + "ẞ":
        d.start(c.lower(), round(d.font[name(c)].width * 0.84))
        d.copy(c, 0, 0, 0.84, 0.80)
    schlaghose.figures(d)
    _alternates(d)
    schlaghose.marks(d)
    d.start("ı", 319)
    d.copy("i")
    d.start("ȷ", 448)
    d.copy("j")
    for glyph in d.font:
        char = chr(glyph.unicode)
        if char.isalpha() or char.isdigit() or char in "!?¨":
            path = _ink(glyph)
            edge = _stroke(path, 35)
            target = 568 if char.islower() else 710
            _replace(
                glyph,
                edge.transform(
                    scaleY=target / (target + 35), translateY=17.5 * target / (target + 35)
                ),
            )
    return _finish(d, 568, 672, space=17, caps=True)


def _running_caps(d):
    s, g = d.start, d.form
    g(
        "A",
        647,
        "M6 48C90 285 316 631 503 727L616 684Q520 409 609 30L476 -14"
        "Q433 277 466 591C340 505 182 269 115 -9Z",
    )
    Poster.path(d, "M19 322Q316 338 636 390L646 315Q316 248 42 233Z")
    g(
        "B",
        581,
        "M66 656C524 824 683 598 372 369C676 358 594 2 40 -16Z",
        "M177 426C481 518 464 714 182 602Z",
        "M162 85C518 124 533 374 171 309Z",
    )
    g(
        "C",
        587,
        "M436 458C471 799 149 582 149 236C149 36 274 -11 521 238"
        "L550 158C398 -40 16 -123 16 232C16 573 381 853 521 658Q565 601 537 496Z",
    )
    g("D", 626, "M54 674C770 876 756 49 40 -22Z", "M183 88C565 163 614 695 178 603Z")
    for c in "EF":
        s(c, 561)
        Poster.path(d, "M37 663L536 720L490 618L168 590Q138 303 188 18L56 -8Z")
        Poster.path(d, "M108 378L452 435L417 331L98 284Z")
        if c == "E":
            Poster.path(d, "M57 64L538 158L517 51L66 -8Z")
    s("G", 624)
    d.copy("C")
    Poster.path(d, "M264 293L600 371Q570 190 498 -8L412 17L466 258L292 204Z")
    g("H", 640, "M44 655L166 710L139 0L16 33Z")
    Poster.path(d, "M462 662L591 710L550 0L439 26Z")
    Poster.path(d, "M48 375Q380 367 598 439L578 338L66 268Z")
    g("I", 249, "M49 680L175 710Q100 295 215 27L97 -8Q-21 221 49 680Z")
    g(
        "J",
        455,
        "M257 640L376 709C460 163 379 -58 131 -13Q11 4 9 169L119 204C160 -94 337 126 257 640Z",
    )
    Poster.path(d, "M86 656L423 722L409 624L118 577Z")
    g(
        "K",
        601,
        "M53 678L176 721L141 417L494 735L549 663L198 340Q370 188 588 47"
        "L546 -46L139 230L158 0L29 37Z",
    )
    g("L", 525, "M48 673L173 717Q116 386 165 114L500 195L476 84L45 -8Z")
    g(
        "M",
        814,
        "M27 21L83 680L201 717L387 196L633 713L742 687L783 -3L666 37L636 493"
        "L389 13L319 43L160 479L137 -6Z",
    )
    g("N", 660, "M32 44L51 679L145 721L471 191L490 666L602 716L571 13L484 -13L151 472L142 -10Z")
    g(
        "O",
        629,
        "M33 237C33 479 192 724 405 724C730 724 599 -13 241 -13Q33 -13 33 237Z",
        "M166 235C166 -117 553 188 457 557C423 700 166 577 166 235Z",
    )
    s("Q", 655)
    d.copy("O")
    Poster.path(d, "M265 197L304 251L613 -4L583 -98Z")
    for c in "PR":
        g(
            c,
            616,
            "M49 659C646 912 746 335 169 239L165 23L45 -6Z",
            "M162 326C505 397 568 722 170 595Z",
        )
        if c == "R":
            Poster.path(d, "M159 250L229 342L614 16L546 -54Z")
    g(
        "S",
        576,
        "M426 456C529 759 63 579 222 463L423 333C751 102 278 -86 37 15"
        "L29 120C248 29 521 155 343 255L153 367C-201 568 468 886 537 632"
        "Q575 537 478 443Z",
    )
    g("T", 647, "M14 668L627 720L598 621L382 602L331 -8L211 21L250 592L65 555Z")
    g("U", 649, "M57 660L197 718C4 -240 489 -12 503 726L617 689C577 -94 -149 -354 57 660Z")
    g("V", 593, "M21 672L149 724Q180 337 253 161L496 717L573 662L272 -7L182 23Z")
    g(
        "W",
        850,
        "M16 669L145 722L202 145L375 580L463 615L572 178L714 724"
        "L817 680L594 -12L508 26L402 430L225 -14L137 27Z",
    )
    g("X", 596, "M12 677L130 710L570 37L460 0Z")
    Poster.path(d, "M12 63L482 710L563 668L97 -12Z")
    g("Y", 591, "M15 664L136 712L277 420L506 720L564 657L322 308L290 0L164 28L201 320Z")
    g("Z", 597, "M30 672L554 720L571 638L186 105L571 171L537 56L48 -7L21 58L389 601L15 567Z")
    g(
        "ẞ",
        655,
        "M58 593Q316 841 539 637Q565 583 380 385C716 372 673 4 271 -9L249 73"
        "C602 175 521 364 287 291L239 365L418 586Q295 669 175 557L149 32L39 -7Z",
    )


def _running_lower(d):
    """Brush rhythm with pointed returns, bowed stems and an overshooting t."""
    g, s = d.form, d.start
    g(
        "o",
        454,
        "M16 181C16 356 139 496 271 496C499 496 463 -15 165 -15Q16 -15 16 181Z",
        "M119 182C119 -77 371 197 289 403C239 446 119 312 119 182Z",
    )
    for c in "adgq":
        s(c, 518)
        d.copy("o")
        if c == "g":
            Poster.path(
                d,
                "M348 464L480 512C421 264 518 -224 234 -224"
                "C83 -224 -13 -109 124 -31L169 -78C198 -170 316 -222 328 118Z",
            )
        elif c == "q":
            Poster.path(d, "M331 464L454 498Q413 158 476 -211L357 -190Q303 27 331 464Z")
        else:
            top = 729 if c == "d" else 488
            Poster.path(
                d, f"M345 {top - 54}L460 {top}Q399 166 486 15L372 -9Q306 115 345 {top - 54}Z"
            )
    for c in "bp":
        s(c, 480)
        d.copy("o", 42)
        if c == "b":
            Poster.path(d, "M29 694L143 746Q81 474 149 31L49 -13Q7 225 29 694Z")
        else:
            Poster.path(d, "M19 492L146 431Q98 111 157 -217L39 -187Z")
    g(
        "c",
        415,
        "M294 286C306 507 123 387 123 185C123 53 187 9 349 199L393 151"
        "C232 -89 20 -53 20 191C20 404 237 573 341 464Q395 417 380 323Z",
    )
    g(
        "e",
        427,
        "M130 147Q140 -26 350 183L390 129C257 -59 17 -81 17 166"
        "C17 381 238 562 351 469C481 362 291 189 130 147Z",
        "M127 220C242 272 319 367 274 402Q164 393 127 220Z",
    )
    g(
        "f",
        398,
        "M96 -208Q40 171 105 534C149 771 345 827 365 661L301 574"
        "C295 745 199 610 187 434Q140 147 207 -177Z",
    )
    Poster.path(d, "M16 414L367 453L335 380L19 329Z")
    g(
        "n",
        515,
        "M36 456L146 491L128 315C341 632 440 488 434 306"
        "Q424 74 481 29L399 -15C246 87 447 678 194 255Q120 139 133 0L23 22Z",
    )
    s("h", 516)
    d.copy("n")
    Poster.path(d, "M36 441Q29 616 72 713L188 746Q137 553 138 403L31 321Z")
    s("m", 740)
    d.copy("n", 0, 0, 0.81, 1)
    d.copy("n", 288, 0, 0.85, 1)
    d.reflect("u", "n", True, 485)
    g("ı", 221, "M47 444L171 495Q113 149 179 28L79 -10Q8 87 47 444Z")
    s("i", 224)
    d.copy("ı")
    d.oval(57, 575, 193, 726, k=0.5)
    g(
        "ȷ",
        320,
        "M183 482L296 457Q343 -194 128 -220Q47 -231 9 -125L84 -81C174 -250 239 174 183 482Z",
    )
    s("j", 322)
    d.copy("ȷ")
    d.oval(173, 579, 315, 727, k=0.5)
    g(
        "k",
        490,
        "M62 705L187 748Q145 601 138 322L393 520L445 441L215 260"
        "Q312 134 475 22L421 -61Q223 72 140 196L159 0L43 31Q15 317 62 705Z",
    )
    g("l", 253, "M65 695L171 743Q94 192 221 30L137 -17Q-24 100 65 695Z")
    g("r", 395, "M31 473L144 503L133 327Q203 470 364 519L325 390Q106 332 163 19L44 -8Z")
    g(
        "s",
        390,
        "M288 289C381 514 34 365 179 289C505 142 267 -47 27 -8L5 81"
        "C158 53 328 122 163 182C-146 291 123 567 304 479Q408 420 340 297Z",
    )
    g("t", 339, "M92 631L208 695Q123 20 297 122L312 50C82 -129 43 118 92 631Z")
    Poster.path(d, "M9 420L332 439L301 371L21 336Z")
    g(
        "v",
        443,
        "M19 446L122 497Q139 208 210 116Q325 256 329 489L415 465Q406 186 223 -28Q54 31 19 446Z",
    )
    g(
        "w",
        643,
        "M15 466L129 499Q128 261 181 116Q241 158 277 408L379 453"
        "Q383 246 425 114Q519 216 516 503L618 472Q603 159 427 -16"
        "Q334 50 302 197Q265 70 164 -22Q30 132 15 466Z",
    )
    g("x", 450, "M14 452L120 485Q218 220 432 35L334 0Q122 206 14 452Z")
    Poster.path(d, "M22 40L349 485L419 439L108 0Z")
    g(
        "y",
        472,
        "M21 446L119 500C122 189 248 -159 333 485L439 462"
        "C432 26 352 -220 165 -220Q74 -220 31 -141L97 -90"
        "Q236 -225 302 69Q128 -144 21 446Z",
    )
    g(
        "z",
        458,
        "M20 463Q253 462 413 514L428 432L171 82Q306 91 434 136L409 34L56 -9L34 50L274 398L47 357Z",
    )
    g(
        "ß",
        526,
        "M45 697C311 869 588 647 286 353C536 355 600 48 235 -13L201 62"
        "C560 190 259 332 198 263L167 336C421 560 298 755 139 630L154 16L37 -9Z",
    )


def _brush_figures(d):
    def g(c, p, *holes):
        d.form(c, 525, p, *holes)

    g(
        "0",
        "M31 256C31 534 132 729 297 729C581 729 520 -16 194 -16Q31 -16 31 256Z",
        "M146 276C146 -112 355 135 355 449C355 804 146 604 146 276Z",
    )
    g("1", "M31 460L278 709L363 681Q281 391 338 -1L219 21Q189 270 218 521L59 389Z")
    g(
        "2",
        "M26 527C156 921 835 669 175 103L473 164L456 37L21 -13L5 65"
        "C144 200 436 454 319 589C264 652 153 614 106 492Z",
    )
    g(
        "3",
        "M42 527C233 924 626 663 331 397C614 312 419 -135 4 22L37 120"
        "C293 18 452 312 162 339L149 408C447 605 257 734 114 489Z",
    )
    g(
        "4",
        "M117 701L209 678L122 313L297 348L328 536L427 511L409 364L490 383"
        "L480 282L402 269L406 0L295 29L296 254L25 195L4 268Z",
    )
    g(
        "5",
        "M71 689L454 719L417 606L167 584L144 397"
        "C549 576 609 -150 19 13L46 115C408 34 428 413 120 287L29 307Z",
    )
    g(
        "6",
        "M334 726L399 665Q186 566 144 366C324 534 522 329 432 120"
        "C299 -142 -26 11 28 294Q62 560 334 726Z",
        "M138 222C138 37 333 52 333 220C333 402 138 335 138 222Z",
    )
    d.reflect("9", "6", True, 710)
    g("7", "M19 672L445 718L477 645Q285 373 216 -9L115 36Q149 295 316 593L51 548Z")
    Poster.path(d, "M81 381L403 416L391 336L66 297Z")
    g(
        "8",
        "M130 360C-91 622 335 857 430 656Q494 522 309 385C549 211 351 -91 121 3Q-93 99 130 360Z",
        "M188 307C48 189 177 4 300 130Q370 211 188 307Z",
        "M235 434C442 566 315 706 207 597Q149 534 235 434Z",
    )


def luftsprung():
    """An informal brush italic with angled cuts and brisk upstrokes."""
    d = Flare(1, 99, True)
    _running_lower(d)
    _running_caps(d)
    _brush_figures(d)
    _alternates(d)
    gravur.signs(d)
    return _finish(d, 485, 525, space=18, stretch=0.94, angle=14)


def _swing_caps(d):
    # The long strokes of the companion brush face take a much broader nib here.
    sketch = Flare(1, 105, True)
    _running_caps(sketch)
    for c in ascii_uppercase + "ẞ":
        if c in "ASHRJCLWTOZGQ":
            continue
        source = sketch.font[name(c)]
        path = _ink(source)
        path = pathops.op(path, _stroke(path, 106), pathops.PathOp.UNION, clockwise=False)
        d.start(c, source.width + 100)
        _replace(d.g, path.transform(scaleY=0.855, translateX=50, translateY=43))
    g = d.form
    g(
        "A",
        738,
        "M18 57C104 247 218 563 436 717Q591 725 655 603"
        "Q614 294 723 0L490 18L455 186L268 142L203 0Z",
        "M310 285L443 318L438 542Q358 456 310 285Z",
    )
    g(
        "S",
        674,
        "M399 407C540 593 170 697 367 434C484 295 551 240 544 158"
        "C529 -68 79 -80 16 195L144 336C178 174 394 58 263 260"
        "L161 418C64 596 227 729 408 729C654 729 775 471 483 370Z",
    )
    g(
        "R",
        719,
        "M17 628Q201 730 439 719C795 692 730 381 495 314L691 38"
        "Q484 -123 291 261L265 255L270 20L40 -6Q106 383 17 628Z",
        "M278 368C487 407 504 612 265 566Z",
    )
    g(
        "C",
        682,
        "M339 420C416 700 254 611 254 291C254 83 430 170 566 342L636 253"
        "C478 -109 18 -110 18 287C18 553 164 727 414 727C667 727 760 395 448 357Z",
    )
    d.start("G", 702)
    d.copy("C")
    Poster.path(d, "M410 277L674 347L644 0L484 31L500 148L421 152Z")
    g(
        "H",
        776,
        "M13 664Q136 739 237 682L256 430L482 450L478 661L705 710"
        "Q659 235 745 45L523 -6L486 267L264 237L271 0L40 42Q99 378 13 664Z",
    )
    g(
        "J",
        542,
        "M212 642Q348 732 482 694Q612 -13 226 -13Q49 -13 15 128L102 231C261 32 312 226 212 642Z",
    )
    g(
        "L",
        604,
        "M18 674Q122 744 264 702Q225 333 274 183L546 254Q598 103 493 -1"
        "Q195 62 42 -3Q96 436 18 674Z",
    )
    g(
        "T",
        686,
        "M16 649Q423 717 641 700L661 536L427 506Q394 234 463 30L210 -7Q171 229 206 473L48 455Z",
    )
    g(
        "W",
        976,
        "M18 629Q104 716 240 707Q216 365 305 201L382 616L594 664"
        "Q588 382 674 204Q794 421 736 649Q891 761 948 661Q963 235 679 -12"
        "Q514 -1 458 239L342 3Q69 -21 18 629Z",
    )
    g(
        "O",
        715,
        "M25 285C25 565 163 723 429 723C787 723 776 -14 283 -14Q25 -14 25 285Z",
        "M267 235C267 33 454 214 454 495C454 688 267 500 267 235Z",
    )
    d.start("Q", 772)
    d.copy("O")
    Poster.path(d, "M303 115L350 177L710 -33Q584 -173 303 115Z")
    g(
        "Z",
        655,
        "M23 657Q306 691 538 718L633 586L306 147Q499 196 613 218"
        "Q635 93 578 -7Q383 36 62 -8Q-12 68 64 191L328 536L44 465Z",
    )


def _swing_lower(d):
    """Short broad downstrokes with a hooked exit just above the baseline."""
    g, s = d.form, d.start
    g(
        "o",
        531,
        "M20 209C20 391 126 528 306 528C442 528 510 457 510 312"
        "C510 127 413 -12 230 -12Q20 -12 20 209Z",
        "M225 175C225 45 317 146 317 351C317 486 225 386 225 175Z",
    )
    g(
        "a",
        609,
        "M369 452Q413 529 561 506Q508 296 577 67Q433 -81 356 55"
        "C265 -46 23 -56 23 202C23 432 248 634 369 452Z",
        "M228 184C228 35 360 172 348 353C341 461 228 363 228 184Z",
    )
    g(
        "g",
        590,
        "M366 463Q432 519 565 515Q511 363 544 165C587 -84 442 -220 235 -220"
        "C112 -220 28 -174 12 -84L139 -27C196 -162 383 -83 339 51"
        "C233 -43 23 -33 23 209C23 442 218 636 366 463Z",
        "M218 202C218 52 344 161 341 351C340 467 218 373 218 202Z",
    )
    g(
        "c",
        497,
        "M452 169C397 65 337 -12 196 -12Q19 -12 19 185"
        "C19 386 150 528 307 528C408 528 475 477 475 387"
        "C475 256 304 217 307 359C307 455 220 360 220 218"
        "C220 72 351 147 411 221Z",
    )
    g(
        "e",
        491,
        "M229 155Q303 89 428 218L457 142Q378 -12 218 -12"
        "C69 -12 17 74 17 192C17 371 145 529 318 529"
        "C574 529 486 211 229 207Z",
        "M219 290Q335 347 323 415Q255 435 219 290Z",
    )
    g(
        "s",
        440,
        "M302 310C387 453 196 458 262 358L371 226C437 139 359 -15 186 -15"
        "C80 -15 27 33 8 108L103 213C123 89 232 76 189 160"
        "L93 288C20 399 131 530 277 530Q435 530 420 377Z",
    )
    g(
        "b",
        568,
        "M25 632Q46 740 192 745Q270 706 244 451"
        "C375 585 545 543 545 335C545 111 401 -12 224 -12"
        "C-29 -12 13 145 46 414Q62 567 25 632Z",
        "M220 192C220 16 354 192 345 341C341 448 220 362 220 192Z",
    )
    g(
        "d",
        590,
        "M334 477Q350 606 306 650Q387 747 537 751Q504 306 568 76"
        "Q456 -70 351 51C216 -75 18 -6 18 204C18 436 219 617 334 477Z",
        "M218 183C218 42 345 161 334 349C329 455 218 358 218 183Z",
    )
    g(
        "p",
        562,
        "M47 -211Q68 319 20 469Q203 579 222 458C371 603 544 508 544 308"
        "C544 104 371 -88 230 51Q266 -100 203 -193Z",
        "M239 158C259 54 364 228 341 365C319 454 207 304 239 158Z",
    )
    g(
        "q",
        569,
        "M340 473Q400 537 531 520Q498 213 551 -135Q521 -209 375 -217"
        "Q320 -159 333 52C204 -73 22 -21 22 207C22 410 197 610 340 473Z",
        "M213 171C213 57 350 165 338 346C330 459 213 343 213 171Z",
    )
    g(
        "n",
        599,
        "M22 477C116 545 213 548 235 446C364 613 554 503 547 334"
        "Q535 117 576 76Q503 -17 386 -10C307 2 383 384 302 377"
        "Q212 362 253 49L52 -9Q81 386 22 477Z",
    )
    s("h", 600)
    d.copy("n")
    Poster.path(d, "M4 668Q130 775 202 722Q258 638 241 369L61 313Q62 601 4 668Z")
    s("m", 922)
    d.copy("n", 0, 0, 0.91, 1)
    d.copy("n", 374, 0, 0.91, 1)
    d.reflect("u", "n", True, 515)
    g("ı", 292, "M38 451Q126 538 239 514Q206 256 271 53Q167 -35 91 0Q20 62 38 451Z")
    s("i", 292)
    d.copy("ı")
    d.oval(33, 570, 245, 749, k=0.51)
    g(
        "ȷ",
        406,
        "M130 481Q240 529 339 515C420 60 372 -218 154 -218"
        "Q59 -218 11 -131L44 -58C204 -136 170 273 130 481Z",
    )
    s("j", 406)
    d.copy("ȷ")
    d.oval(127, 578, 335, 753, k=0.55)
    g("l", 312, "M64 662Q151 756 268 751C200 490 230 234 286 89Q203 -11 85 -11Q-19 98 64 662Z")
    g(
        "r",
        490,
        "M15 455Q202 608 237 434C367 622 544 481 438 314"
        "Q377 226 319 226Q315 371 267 343Q209 307 267 52L68 -10Q86 199 15 455Z",
    )
    g(
        "f",
        405,
        "M55 -147C59 63 -55 746 267 746C438 746 454 551 305 557"
        "Q256 747 235 480L387 510L368 370L229 348L286 -169Q136 -275 55 -147Z",
    )
    g(
        "t",
        387,
        "M56 462L62 592Q132 684 272 691L244 476L368 506L354 365L236 349"
        "C230 147 253 111 342 185L368 106C258 -54 33 -83 54 319L9 312L14 449Z",
    )
    g(
        "k",
        622,
        "M27 700Q285 863 245 328Q380 574 553 505Q565 402 429 296"
        "Q488 165 602 82Q459 -113 302 173L248 132L259 18L50 -8Z",
    )
    g(
        "v",
        523,
        "M10 430Q122 540 241 514Q198 344 266 148"
        "Q386 312 319 448Q414 544 493 507Q573 240 250 -13Q44 -9 10 430Z",
    )
    g(
        "w",
        782,
        "M10 442Q132 541 227 504Q197 321 246 162Q314 259 300 434"
        "Q416 512 512 483Q478 342 527 155Q654 345 568 449Q658 559 745 505"
        "Q808 259 526 -12Q411 0 374 122Q279 3 214 -14Q32 17 10 442Z",
    )
    g(
        "x",
        578,
        "M21 436Q77 515 217 515L322 355Q372 472 495 515L560 426"
        "L399 238L563 53Q410 -59 278 142L104 0L17 83L181 264Z",
    )
    g(
        "y",
        574,
        "M21 429Q106 511 220 524C174 -43 371 88 340 463L537 518"
        "C565 72 498 -223 198 -223Q93 -223 31 -150L70 -60Q215 -147 311 56"
        "Q-1 -154 21 429Z",
    )
    g(
        "z",
        489,
        "M21 457Q157 542 366 509Q493 490 434 359L265 127"
        "Q420 146 460 185Q504 12 363 0Q173 35 57 -9Q-9 68 58 168L226 383"
        "Q77 361 44 322Z",
    )
    g(
        "ß",
        618,
        "M27 10Q83 105 53 375C-1 804 591 855 591 568Q591 432 460 354"
        "C722 108 479 -122 285 39L309 163C425 77 470 181 304 313V386"
        "C479 574 260 762 258 426Q260 253 255 40Z",
    )


def _swing_figures(d):
    sketch = Flare(1, 111, True)
    _brush_figures(sketch)
    for c in "345689":
        path = _ink(sketch.font[name(c)])
        path = pathops.op(path, _stroke(path, 69), pathops.PathOp.UNION, clockwise=False)
        d.start(c, 610)
        _replace(d.g, path.transform(scaleX=1.12, scaleY=0.913, translateX=32, translateY=33))
    d.form(
        "0",
        610,
        "M35 245C35 493 123 724 366 724C725 724 612 -12 246 -12Q35 -12 35 245Z",
        "M249 217C249 -55 422 401 353 570Q249 553 249 217Z",
    )
    d.form(
        "1",
        610,
        "M21 491Q237 606 265 710H433Q367 223 524 104L447 0H43"
        "Q34 74 105 145Q203 194 182 428L72 343Z",
    )
    d.form(
        "2",
        610,
        "M30 475C108 822 561 779 561 534C561 392 436 310 258 201"
        "Q438 142 530 240Q623 24 464 -9Q302 43 47 0Q-7 125 146 266"
        "Q420 519 316 543C245 556 150 309 30 475Z",
    )
    d.form(
        "7",
        610,
        "M11 676L321 686Q602 760 535 560Q307 317 332 88Q277 18 76 -14"
        "Q91 302 360 547Q22 402 11 676Z",
    )


def reigen():
    """A heavy, deeply inclined face with almost touching strokes."""
    d = Flare(1, 130, True)
    _swing_caps(d)
    _swing_lower(d)
    _swing_figures(d)
    _alternates(d)
    schlaghose.marks(d)
    return _finish(d, 515, 610, angle=23, space=12, stretch=0.98)


def _wave_caps(d):
    g, s = d.form, d.start
    g(
        "R",
        759,
        "M37 710C299 665 686 788 686 482Q686 323 480 306"
        "Q638 58 744 -101Q525 -74 412 9Q370 211 289 320Q246 204 311 57"
        "L6 -11Q145 280 37 710Z",
        "M270 578Q239 473 294 425Q539 512 270 578Z",
    )
    g(
        "A",
        738,
        "M11 -4Q272 413 211 661L529 735Q513 401 725 54L432 0L392 156L226 120L184 10Z",
        "M261 264L376 305L343 492Z",
    )
    g(
        "B",
        713,
        "M31 654C721 881 727 484 514 381C784 289 785 -66 12 14Q122 313 31 654Z",
        "M285 408Q481 504 279 568Z",
        "M280 299Q250 207 287 123C470 156 436 298 280 299Z",
    )
    g(
        "C",
        682,
        "M363 350C461 797 185 492 294 295Q374 135 659 321"
        "C643 125 529 -15 300 -15C102 -15 14 119 14 311"
        "C14 584 200 793 651 689Q580 373 363 350Z",
    )
    g(
        "D",
        739,
        "M21 656Q793 899 712 314Q664 -86 9 21Q143 335 21 656Z",
        "M284 559L280 158C514 297 480 510 284 559Z",
    )
    g(
        "E",
        632,
        "M18 685Q265 652 611 728L557 502L288 566L278 405L505 443L471 311"
        "L288 276L273 148L624 269L558 -12Q318 65 12 -6Q132 273 18 685Z",
    )
    g(
        "F",
        622,
        "M13 668L603 721L563 485L288 566L272 393L521 445L490 266"
        "L281 288Q272 146 340 -6L13 46Q101 284 13 668Z",
    )
    s("G", 708)
    d.copy("C")
    Poster.path(d, "M419 296L685 363Q589 133 665 -7L494 13Z")
    g(
        "H",
        765,
        "M26 665L316 710L270 438L494 491L431 649L745 710Q627 351 740 0"
        "L437 48L495 312L257 254L292 0L17 39Q139 346 26 665Z",
    )
    g("I", 402, "M12 659L369 716Q217 297 391 79L17 -10Q130 333 12 659Z")
    g("J", 576, "M201 709L570 654C407 455 649 -115 15 7L20 226Q349 109 201 709Z")
    g(
        "K",
        725,
        "M14 650L300 725L261 426Q409 539 414 674L702 728Q678 559 453 360"
        "Q552 178 720 -20L409 31L252 276L277 4L12 64Q120 421 14 650Z",
    )
    g("L", 610, "M13 715L354 659Q236 390 315 191L604 306L569 5Q304 33 12 -8Q138 401 13 715Z")
    g(
        "M",
        954,
        "M17 37Q120 344 44 703L340 658L477 305L645 685L897 721"
        "Q806 349 940 -6L622 54L667 421L467 0L286 379L289 59Z",
    )
    g(
        "N",
        788,
        "M11 -11Q130 270 40 710L243 659L509 321L497 669L770 717"
        "Q674 249 744 -21L492 49L232 369L291 27Z",
    )
    g(
        "O",
        756,
        "M19 291C19 552 205 722 435 722C877 722 826 -14 330 -14Q19 -14 19 291Z",
        "M306 121Q443 191 457 574Q263 490 306 121Z",
    )
    s("Q", 772)
    d.copy("O")
    Poster.path(d, "M336 114L672 -117L406 -85L297 85Z")
    g(
        "P",
        690,
        "M15 685C361 599 668 852 668 510Q668 249 256 266Q269 126 341 -10L13 28Q119 273 15 685Z",
        "M255 392Q459 456 268 564Z",
    )
    g(
        "S",
        628,
        "M384 485C410 619 175 573 311 486C481 382 610 321 610 183"
        "C610 13 312 -77 8 34L91 278C136 172 228 121 316 158"
        "C360 236 28 271 28 490C28 686 289 784 604 681L473 466Z",
    )
    g("T", 719, "M50 642L685 724L714 445L469 531Q434 241 541 22L190 -3Q273 220 207 490L9 394Z")
    g(
        "U",
        745,
        "M13 645L311 722C221 -36 521 -4 452 671L725 723"
        "C671 259 806 -12 343 -12C-62 -12 86 322 13 645Z",
    )
    g(
        "V",
        753,
        "M7 723L379 662Q253 459 378 156Q471 435 410 658L735 720Q698 264 352 -11Q37 151 7 723Z",
    )
    g(
        "W",
        1060,
        "M4 649L338 723Q215 342 342 177Q455 296 409 601L698 673"
        "Q614 307 739 185Q836 381 752 667L1043 723Q1019 230 665 -8"
        "Q521 36 485 181Q422 76 256 -13Q48 118 4 649Z",
    )
    g(
        "X",
        718,
        "M11 658L322 710L381 482L564 729L706 644L477 369L707 55"
        "L373 -4L299 225L149 -6L8 31L199 339Z",
    )
    g("Y", 728, "M8 634L338 733L337 431Q456 545 442 677L725 718L478 317L545 -21L186 51L255 314Z")
    g(
        "Z",
        703,
        "M70 718Q319 644 674 716Q619 441 308 168L683 276L603 -8"
        "Q373 35 17 -16Q64 272 369 514L18 437Z",
    )
    g(
        "ẞ",
        710,
        "M12 0C135 440 -82 718 348 718H551L630 591L452 397"
        "C723 410 808 9 351 8L300 133Q523 239 328 289L508 548"
        "Q210 678 287 72Z",
    )


def _wave_lower(d):
    """Undulating shoulders, tapering white channels and bifurcated spurs."""
    g, s = d.form, d.start
    g(
        "o",
        603,
        "M16 215C16 444 169 559 339 559C496 559 585 472 585 323"
        "C585 99 425 -12 258 -12C86 -12 16 81 16 215Z",
        "M249 138C323 127 419 311 335 436Q209 363 249 138Z",
    )
    g(
        "a",
        601,
        "M53 324C37 635 603 669 557 350Q509 108 594 7"
        "Q414 -4 364 52Q225 -65 95 18C-71 122 42 345 341 323"
        "Q312 505 53 324Z",
        "M339 237Q195 218 247 100Q339 123 339 237Z",
    )
    g(
        "b",
        618,
        "M27 693Q158 718 315 759Q223 563 254 446"
        "C417 683 603 531 603 323C603 88 371 -108 202 47L15 0Q133 277 27 693Z",
        "M245 119Q407 172 375 425Q214 348 245 119Z",
    )
    d.reflect("d", "b")
    d.reflect("p", "b", False, 555)
    d.reflect("q", "b", True, 555)
    g(
        "c",
        541,
        "M324 301C412 624 24 -7 528 241C543 72 399 -14 241 -14"
        "C93 -14 18 98 18 252C18 436 145 571 330 571C605 571 595 285 324 301Z",
    )
    g(
        "e",
        584,
        "M217 172Q350 90 560 248C501 -90 13 -120 13 224"
        "C13 409 124 567 349 567C536 567 600 413 514 272Q399 219 217 172Z",
        "M218 262Q412 314 345 444Q252 426 218 262Z",
    )
    g(
        "f",
        429,
        "M6 -202C227 135 -68 864 413 740L400 591Q285 659 283 469"
        "L423 524L358 358L270 331Q253 102 303 -167Z",
    )
    g(
        "g",
        604,
        "M372 468Q449 563 601 555C475 312 625 83 495 -104"
        "Q374 -231 45 -192L19 -27Q300 -134 338 92"
        "C127 -74 -26 110 34 336C84 524 270 651 372 468Z",
        "M225 164Q350 188 343 431Q221 381 225 164Z",
    )
    g(
        "h",
        622,
        "M37 709L339 749Q219 590 232 421C366 625 624 620 578 352"
        "Q523 138 601 -4L304 68C504 656 131 385 244 -20L19 49Q139 338 37 709Z",
    )
    g(
        "n",
        617,
        "M15 500L256 558L226 410C384 644 633 620 556 300"
        "Q502 132 599 15Q473 53 287 -7C454 568 177 426 255 33L16 0"
        "Q106 270 15 500Z",
    )
    s("m", 924)
    d.copy("n", 0, 0, 0.81, 1)
    d.copy("n", 373, 0, 0.87, 1)
    g(
        "u",
        625,
        "M12 563Q115 508 314 547C195 -5 419 133 353 545L607 562"
        "Q496 217 595 41L353 -9L380 112Q68 -162 55 146Q79 440 12 563Z",
    )
    g("ı", 321, "M15 506L292 564Q182 251 297 47L22 -8Q114 257 15 506Z")
    s("i", 318)
    d.copy("ı")
    d.oval(49, 595, 271, 766, k=0.56)
    g("ȷ", 406, "M81 554L392 494C239 157 497 -177 8 -221Q165 126 81 554Z")
    s("j", 408)
    d.copy("ȷ")
    d.oval(131, 594, 350, 770, k=0.56)
    g(
        "k",
        593,
        "M11 693L270 749Q202 553 227 332Q361 431 349 568L575 512Q521 363 387 279"
        "Q462 92 586 -20L353 9Q247 139 215 214L265 -16L5 47Q99 465 11 693Z",
    )
    g("l", 330, "M19 671L302 757Q184 354 308 29L15 -11Q114 343 19 671Z")
    g(
        "r",
        522,
        "M25 500L245 559L236 417C321 667 617 555 463 292"
        "C287 430 203 237 297 -7L9 31Q102 261 25 500Z",
    )
    g(
        "s",
        531,
        "M338 359Q352 477 251 443C206 387 507 385 501 203"
        "C493 -14 167 -67 15 43L68 223Q187 73 282 134"
        "C354 180 38 205 38 391Q38 625 503 547Z",
    )
    g(
        "t",
        438,
        "M16 470Q141 524 307 703L268 504L424 551L366 355L257 345"
        "Q207 116 419 258C257 -130 -11 -89 74 343L8 313Z",
    )
    g(
        "v",
        591,
        "M10 545Q173 497 297 564Q200 327 300 142Q378 344 321 507"
        "L581 560Q543 232 233 -12Q-8 113 10 545Z",
    )
    g(
        "w",
        868,
        "M7 511L282 566Q204 387 262 148Q345 236 319 469L583 527"
        "Q513 327 589 179Q653 361 591 552Q731 507 862 575"
        "Q825 213 524 -6Q412 18 392 138Q319 22 207 -8Q25 54 7 511Z",
    )
    g(
        "x",
        584,
        "M4 521L273 555L319 389L435 555L578 491L383 294L571 31L323 0L244 170L109 0L16 74L174 283Z",
    )
    g(
        "y",
        625,
        "M8 535L294 569C161 63 412 144 361 535L612 560"
        "C472 165 649 -183 38 -221L9 -28Q277 -106 362 118"
        "Q103 -34 59 176Q50 427 8 535Z",
    )
    g(
        "z",
        529,
        "M29 533Q219 478 517 567Q462 349 242 137L509 216L472 -6Q336 60 8 -17"
        "Q62 226 263 360L32 310Z",
    )
    g(
        "ß",
        632,
        "M11 1Q79 119 42 436C-13 888 586 844 586 588Q586 437 434 359"
        "C688 361 664 -13 302 12L261 151C445 156 449 308 265 279V385"
        "C451 514 199 836 238 428L260 48Z",
    )


def _wave_figures(d):
    def g(c, p, *holes):
        d.form(c, 620, p, *holes)

    g(
        "0",
        "M22 254C22 553 152 720 359 720C708 720 677 -11 267 -11Q22 -11 22 254Z",
        "M270 122Q385 208 347 577Q224 498 270 122Z",
    )
    g("1", "M12 447L327 715L484 668Q389 298 589 54L81 -8Q225 251 192 473Z")
    g(
        "2",
        "M28 433C21 823 594 782 594 536Q594 351 312 195L596 281L522 4"
        "Q241 42 21 -12Q62 200 237 373C439 583 243 626 28 433Z",
    )
    g(
        "3",
        "M54 717Q276 638 599 720L418 432C761 302 552 -146 18 43L97 269"
        "C456 3 481 416 124 329L273 515L35 474Z",
    )
    g(
        "4",
        "M19 150L54 349L296 686L556 712Q480 557 497 354L590 385L579 207"
        "L504 211L571 13L278 -13L301 204Z",
        "M185 302L329 334L340 546Z",
    )
    g(
        "5",
        "M69 710Q290 664 588 732L562 489L234 556L226 444"
        "C688 548 774 -138 25 13L85 240C392 21 547 373 41 273Z",
    )
    g(
        "6",
        "M451 734L582 599Q354 599 261 389C681 526 707 -11 298 -11C-90 -11 -74 649 451 734Z",
        "M244 299Q238 154 346 97Q407 245 244 299Z",
    )
    d.reflect("9", "6", True, 710)
    g("7", "M16 725Q278 664 596 714Q325 281 393 33L67 -4Q121 281 359 520L42 443Z")
    g(
        "8",
        "M148 371C-113 610 258 805 476 682Q674 563 470 372C852 59 283 -104 95 39Q-81 173 148 371Z",
        "M304 455Q391 504 345 602Q177 566 304 455Z",
        "M246 299Q140 160 341 102Q419 182 246 299Z",
    )


def welle():
    """A reverse flare with slightly different crests on each stem."""
    d = Flare(1, 118, True)
    _wave_caps(d)
    _wave_lower(d)
    _wave_figures(d)
    _alternates(d)
    schlaghose.marks(d)
    return _finish(d, 555, 620, space=14)

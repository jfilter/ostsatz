"""Lettering with bridges, segments, torn paper, bouncing bowls and brush strokes."""

from itertools import pairwise
from math import hypot, sin
from unicodedata import normalize

import pathops
from fontTools.misc.bezierTools import (
    cubicPointAtT,
    quadraticPointAtT,
    splitQuadraticAtT,
)
from fontTools.pens.basePen import BasePen

import dessau
import plattentanz
import schlaghose
import zuglauf
from dessau import Plate
from draw import name
from schaustuecke import _body, _curve, _difference, _extra, _replace, _stroke


def _bridge(body, letter):
    """Connect the unpainted counters to the outside of a stencil."""
    # The round sorts get two bridges. In a double bowl open the stem instead.
    for _ in range(8):
        hole = next((p for p in body.contours if p.clockwise), None)
        if not hole:
            return body
        l, b, r, t = hole.bounds
        x, y = (l + r) / 2, (b + t) / 2
        if not hole.contains((x, y)):
            x, y = next(((a, b) for a, b in hole.points), (x, y))
        w = min(36, max(21, round((t - b) * 0.31)))
        if b > 540 and letter in "Aa":
            l, b, r, t = x - 24, y, x + 24, 1050
        elif letter in "Oo0DQØøŒœ":
            l, b, r, t = x - 33, -75, x + 33, 760
        elif letter in "AÆe98" and y >= 300:
            l, b, r, t = x - 32, y, x + 32, 735 if letter != "e" else 539
        elif letter in "a68":
            l, b, r, t = x - 32, -20, x + 32, y
        elif letter in "BPbRpÞþẞ":
            l, b, r, t = -130, y - w, x, y + w
        elif letter in "dgq":
            l, b, r, t = x, y - w, 1550, y + w
        else:
            l, b, r, t = -130, y - w, 1550, y + w
        body = _difference(body, _curve(f"M{l} {b}H{r}V{t}H{l}Z"))
    raise ValueError(f"Uncut counter in {letter}")


def export():
    """Crate markings cut out of a reusable stencil."""
    d = Plate(1, 148, False)
    dessau.figures(d)
    dessau.capitals(d)
    dessau.lowercase(d)
    for c in "1O0EFPBRI":
        del d.font[name(c)]
    f = d.form
    f("1", 588, "M52 0V133H221V526L62 440V589L255 710H387V133H541V0Z")
    f("I", 325, "M39 0V99H83V610H39V710H286V610H242V99H286V0Z")
    f(
        "O",
        605,
        "M41 112V599L169 710H436L564 599V112L436 0H169Z",
        "M203 176V534L245 571H360L402 534V176L360 139H245Z",
    )
    f(
        "0",
        588,
        "M49 105V605L155 710H433L539 605V105L433 0H155Z",
        "M210 169V541L240 571H348L378 541V169L348 139H240Z",
    )
    f("E", 526, "M51 0V710H499V572H208V427H436V295H208V138H499V0Z")
    f("F", 501, "M51 0V710H482V572H208V409H425V269H208V0Z")
    eye = "M210 405H351L390 443V539L351 573H210Z"
    f("P", 571, "M51 0V710H433L546 608V368L444 269H210V0Z", eye)
    f("R", 592, "M51 0V710H433L546 608V371L445 272L576 0H397L282 269H210V0Z", eye)
    f(
        "B",
        592,
        "M51 0V710H437L538 615V429L468 365L552 294V99L447 0H51Z",
        "M210 419H355L383 448V547L354 576H210Z",
        "M210 134H362L398 167V256L364 288H210Z",
    )
    dessau.extended(d)
    dessau.signs(d)
    del d.font[name("€")]
    d.start("€", 605)
    d.copy("C", 32)
    for y in (231, 390):
        d.box(15, y, 353, y + 91)
    d.finish(1, 191, 0)
    d.pairs(
        [
            ("A", "TVY", -66),
            ("TVY", "A", -66),
            ("A", "W", -40),
            ("W", "A", -40),
            ("FP", "A", -44),
            ("L", "TVYW", -47),
            ("T", "aeogcsq", -25),
            ("VY", "aeogcsq", -32),
            ("KX", "OQCG", -19),
            ("KX", "oce", -18),
            ("TFPVWY", ".,", -62),
            ("rvwy", ".,", -34),
            ("F", "aoegc", -20),
        ]
    )
    font = d.font
    for g in font:
        if not g.contours:
            continue
        letter = normalize("NFD", chr(g.unicode or 0))[0]
        body = _body(g)
        if letter == "H":
            x = g.width / 2
            body = _difference(body, _curve(f"M{x - 31} 40H{x + 31}V740H{x - 31}Z"))
        _replace(g, _bridge(body, letter))
    return font


def _segment(d, start, end, size=86):
    """Emit the six sides of a single luminous bar, leaving the joins dark."""
    x, y = start
    X, Y = end
    length = hypot(X - x, Y - y)
    ux, uy = (X - x) / length, (Y - y) / length
    inset = 8 if not ux or not uy else 15
    shoulder = min(size / 2 + inset, length * 0.43)

    def pt(s, w=0):
        return x + s * ux - w * uy, y + s * uy + w * ux

    d.shape(
        pt(inset),
        pt(shoulder, size / 2),
        pt(length - shoulder, size / 2),
        pt(length - inset),
        pt(length - shoulder, -size / 2),
        pt(shoulder, -size / 2),
    )


def _readout(d):
    # A row of seven-segment digits shares all its electrodes, including the 1 on the right.
    bars = {
        "a": ((78, 667), (468, 667)),
        "b": ((468, 667), (468, 355)),
        "c": ((468, 355), (468, 43)),
        "d": ((78, 43), (468, 43)),
        "e": ((78, 43), (78, 355)),
        "f": ((78, 355), (78, 667)),
        "g": ((78, 355), (468, 355)),
    }
    for i, lit in enumerate(
        ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abcdfg")
    ):
        d.start(str(i), 546)
        for key in lit:
            _segment(d, *bars[key])
    for c, seq in ((".", [54]), (":", [162, 465]), (";", [54, 382]), (",", [54]), ("˙", [650])):
        d.start(c, 220)
        for y in seq:
            d.box(58, y - 52, 162, y + 52)
        if c in ";,":
            d.shape((54, -104), (111, -104), (162, 0), (94, 0))
    d.start("¨", 390)
    d.copy("˙", -27)
    d.copy("˙", 197)
    d.start("…", 616)
    for dx in (0, 198, 396):
        d.copy(".", dx)
    for c, w in (("-", 410), ("–", 575), ("—", 952), ("+", 530), ("=", 530)):
        d.start(c, w)
        if c == "+":
            for a, b in [
                ((39, 332), (265, 332)),
                ((265, 332), (491, 332)),
                ((265, 112), (265, 332)),
                ((265, 332), (265, 552)),
            ]:
                _segment(d, a, b)
        else:
            for y in [222, 428] if c == "=" else [290]:
                _segment(d, (24, y), (w - 24, y))


def _panel(d, lower):
    # Rows 123 / 456 / 789 are the display grid. The extensions outside it
    # serve ascenders, descenders, and the extra diagonals needed by letters.
    if lower:
        programs = {
            "a": "1369746",
            "b": "A147 13697",
            "c": "31479",
            "d": "C369 1479 13",
            "e": "9741364",
            "f": "BA147 46",
            "g": "31479 36 69FE",
            "h": "A147 1369",
            "i": "28",
            "j": "28DE",
            "k": "A147 3G9",
            "l": "B28 89",
            "m": "71239 28",
            "n": "7139",
            "o": "1369741",
            "p": "D7413697",
            "q": "F9631479",
            "r": "713",
            "s": "31469 97",
            "t": "B289 123",
            "u": "147963",
            "v": "183",
            "w": "17893 28",
            "x": "159 357",
            "y": "1479 369FD",
            "z": "13 GJ 79",
            "ı": "28",
            "ȷ": "28DE",
            "ß": "7AC5698",
        }
    else:
        programs = {
            "A": "74136 69 46",
            "B": "741 12 2G6 6J87 46",
            "C": "31479",
            "D": "7412GJ87",
            "E": "31479 45",
            "F": "3147 45",
            "G": "3147965",
            "H": "147 369 46",
            "I": "123 28 789",
            "J": "236974",
            "K": "147 3G9",
            "L": "1479",
            "M": "71539",
            "N": "71 19 93",
            "O": "1369741",
            "P": "741364",
            "Q": "1369741 5G",
            "R": "7413654 59",
            "S": "314697",
            "T": "123 28",
            "U": "147963",
            "V": "183",
            "W": "17593",
            "X": "159 357",
            "Y": "153 58",
            "Z": "13 GJ 79",
            "ẞ": "74135698",
        }
    for char, program in programs.items():
        w = 458 if lower else 548
        if char in "mWMw":
            w += 188
        if char in "OQ":
            w += 54
        if char in "Jsz":
            w -= 32
        if char in "rfI":
            w -= 100
        if char == "t":
            w = 382
        if char in "lıiȷj":
            w = 256
        if char in "jlȷ":
            w = 292
        l, m, r = 72, w // 2, w - 72
        hi, mid, lo = (470, 255, 40) if lower else (667, 355, 43)
        points = dict(
            zip("123456789ABCDEF", [(x, y) for y in (hi, mid, lo, 688, -155) for x in (l, m, r)])
        )
        if char in "ıi":
            points["2"] = (m, hi + 40)
            points["8"] = (m, 0)
        if char in "Vv":
            points["8"] = (m, -9)
        if char == "B":
            points.update(G=(r, 535), J=(r, 160))
        if char == "D":
            points.update(
                {"2": (r - 128, hi), "8": (r - 128, lo), "G": (r, hi - 121), "J": (r, lo + 121)}
            )
        if char == "Q":
            points["G"] = (w - 32, -49)
        if char in "Zz":
            points["G"] = (r - 44, hi - 50)
            points["J"] = (l + 44, lo + 50)
        if char in "Kk":
            points["G"] = (l + 26, mid)
        if char == "l":
            points["2"] = (l, hi)
            points["8"] = (l, lo)
            points["B"] = (l, 688)
        if char in "jȷ":
            points["D"] = (w - 77, -155)
            points["8"] = (w - 77, lo)
            points["2"] = (w - 77, hi + 38)
            points["E"] = (12, -155)
        if char == "g":
            points["E"] = (l, -155)
        if char == "f":
            points["B"] = (r, 688)
        if char == "t":
            points.update(
                {"B": (145, 690), "1": (8, 470), "2": (145, 470), "8": (145, 40), "9": (w - 25, 40)}
            )
        d.start(char, w)
        for row in program.split():
            for a, b in pairwise(row):
                _segment(d, points[a], points[b], 80 if lower else 86)
        if char in "ij":
            q = points["2"][0]
            d.box(q - 44, 599, q + 44, 687)
        if char in "MNQRVWXYxvkKßẞ":
            # Angles tighter than a right angle need a small dark separation.
            bars = pathops.Path()
            for contour in d.g:
                piece = pathops.Path()
                contour.draw(piece.getPen())
                if bars.area:
                    margin = _stroke(
                        bars, 18, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN
                    )
                    piece = _difference(piece, margin)
                    piece = _difference(piece, bars)
                bars.addPath(piece)
            _replace(d.g, bars)
        if char in "VvXxYyNFHrKkMRTmwnlWft":
            body = _body(d.g)
            _, b, _, t = body.bounds
            bottom = -196 if char == "y" else 0
            top = 728 if char in "fkl" else 671 if char == "t" else 510 if lower else 710
            sy = (top - bottom) / (t - b)
            _replace(d.g, body.transform(1, 0, 0, sy, 0, bottom - b * sy))


def messzahl():
    """Seven bars for each figure, extra electrodes for the alphabet."""
    d = Plate(1, 86, False)
    _readout(d)
    _panel(d, False)
    _panel(d, True)
    _extra(d)
    d.finish(0.17, 183, 0)
    d.pairs(
        [
            ("A", "VWY", -20),
            ("VY", "A", -20),
            ("L", "TVY", -41),
            ("T", "aoce", -32),
            ("VWY", "aoe", -23),
            ("TYV", ".,", -48),
        ]
    )
    return d.font


class _Paper(BasePen):
    """Sample each edge in its own local normal to make hand torn cuts."""

    def __init__(self, seed):
        super().__init__(None)
        self.seed = seed
        self.path = pathops.Path()
        self.out = self.path.getPen()

    def _moveTo(self, point):
        self.opening = point
        self.out.moveTo(point)

    def _edge(self, points, at):
        points = (self._getCurrentPoint(), *points)
        scale = sum(hypot(q[0] - p[0], q[1] - p[1]) for p, q in pairwise(points))
        samples = max(1, round(scale / 27))
        for i in range(1, samples):
            x, y = at(*points, i / samples)
            a, b = at(*points, (i + 0.12) / samples)
            self.seed += 1
            r = (6 * sin(33.7 * self.seed) + 3.5 * sin(5.3 * self.seed)) / max(
                1, hypot(a - x, b - y)
            )
            self.out.lineTo((x + r * (b - y), y - r * (a - x)))
        self.out.lineTo(points[-1])

    def _lineTo(self, p):
        def straight(a, b, t):
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])

        self._edge([p], straight)

    def _qCurveToOne(self, p, q):
        self._edge([p, q], quadraticPointAtT)

    def _curveToOne(self, p, q, r):
        self._edge([p, q, r], cubicPointAtT)

    def _closePath(self):
        if self._getCurrentPoint() != self.opening:
            self._lineTo(self.opening)
        self.out.closePath()


def _torn(body, c):
    center = (body.bounds[0] + body.bounds[2]) / 2
    if c in "BDGOSUQbdogpq06893":
        x = center
    elif c in "EFRPL":
        x = body.bounds[0] + 137
    elif c == "1":
        x = 174
    elif c == "2":
        x = center - 30
    else:
        x = None
    if x is not None:
        body = _difference(body, _curve(f"M{x - 33} -56L{x - 19} 793H{x + 28}L{x + 22} -56Z"))
    pen = _Paper(ord(c) * 17)
    body.draw(pen)
    pen.path.simplify(fix_winding=True, clockwise=False)
    return pen.path


class _Extrema(BasePen):
    """Split round terminals at their turning points to keep the metric box tight."""

    def __init__(self):
        super().__init__(None)
        self.path = pathops.Path()
        self.out = self.path.getPen()

    def _moveTo(self, point):
        self.out.moveTo(point)

    def _lineTo(self, point):
        self.out.lineTo(point)

    def _qCurveToOne(self, control, end):
        start = self._getCurrentPoint()
        turns = set()
        for a, b, c in zip(start, control, end):
            if (a - b) * (c - b) > 0:
                turns.add((a - b) / (a + c - 2 * b))
        for _, q, r in splitQuadraticAtT(start, control, end, *sorted(turns)):
            self.out.qCurveTo(q, r)

    def _curveToOne(self, p, q, r):
        self.out.curveTo(p, q, r)

    def _closePath(self):
        self.out.closePath()


def _bounce(d, *, punk):
    plattentanz._alternates(d)
    for g in d.font:
        c = chr(g.unicode)
        seed = ord(c)
        p = _body(g)
        if punk:
            p = _torn(p, c)
        tilt = (0.175 if c.isdigit() else 0.085) if punk else 0.16
        lean = tilt * sin(seed * 4.9)
        rise = tilt * sin(seed * 2.35)
        p = p.transform(1, rise, lean, 1)
        l, b, r, t = p.bounds
        asc = c in "bdfhijkltßþðłľȷ"
        top = 710 if c.isupper() or c.isdigit() else 735 if asc else 515 if punk else 535
        bottom = -195 if c in "gjpqyþµȷ" else -62 if c == "Q" else 0
        if c in "Øø":
            bottom -= 32
            top += 32
        if c not in "Hx":
            top += round((23 if punk else 39) * sin(seed * 2.52))
            bottom += round((22 if punk else 38) * sin(seed * 3.59))
        sy = (top - bottom) / (t - b)
        pad = 24 if punk else 21
        scale = 0.91 if punk else 1
        if c.isdigit():
            width = 560 if punk else 640
            scale = min(1, (width - pad * 2) / (r - l))
        else:
            width = round(scale * (r - l)) + pad * 2
        p = p.transform(scale, 0, 0, sy, (width - scale * (l + r)) / 2, bottom - b * sy)
        if not punk:
            pen = _Extrema()
            p.draw(pen)
            p = pen.path
        _replace(g, p)
        g.width = width
    for c, w, y in [(".", 232, 75), ("˙", 365, 652)]:
        d.start(c, w)
        x = w / 2
        if punk:
            d.shape((x - 86, y - 31), (x - 34, y + 75), (x + 89, y + 48), (x + 44, y - 67))
        else:
            d.oval(x - 75, y - 71, x + 75, y + 73)
    d.start("¨", 426)
    d.copy("˙", -74)
    d.copy("˙", 135)
    d.start("!", 259)
    d.copy(".", 14)
    if punk:
        d.shape((72, 219), (38, 735), (238, 699), (158, 202))
    else:
        d.path("M132 274Q103 433 146 647", 157)
    if not punk:
        d.letter("?", 526, "M99 514C194 759 649 550 318 354Q259 330 242 268", 144)
        d.copy(".", 119)
        d.start(",", 245)
        d.copy(".", 6)
        d.path("M155 88Q168 1 77 -53", 103)
        for c, base in [(":", "."), (";", ",")]:
            d.start(c, 245)
            d.copy(base)
            d.copy(".", 7, 318)
        for c, w in [("-", 379), ("–", 575), ("—", 905)]:
            d.letter(c, w, f"M94 245L{w - 91} 267", 140)
        d.letter("€", 627, "M516 552C409 761 165 603 179 318Q192 -46 540 142", 143)
        d.path("M70 291L400 304M70 434L433 451", 74)
    d.finish(0.82, 185, 20 if punk else 39)
    d.pairs(
        [
            ("A", "VWY", -51),
            ("VY", "A", -51),
            ("AW", "T", -21),
            ("T", "A", -55),
            ("A", "vwy", -24),
            ("KXk", "oce", -17),
            ("L", "TVWY", -49),
            ("FP", "A", -29),
            ("VYT", "aocegqs", -27),
            ("TFPVWY", ".,", -44),
            ("rvyw", ".,", -21),
        ]
    )
    for pair in list(d.font.kerning):
        if pair[0] == name("Ľ") or (pair[0] in "TVY" and d.font[pair[1]].unicode > 127):
            del d.font.kerning[pair]
    return d.font


def gegenstrom():
    """Tall cut capitals and torn numeral stencils for a gig poster."""
    d = zuglauf.Brush(1, 127, False)
    zuglauf.capitals(d)
    zuglauf.lowercase(d)
    zuglauf.numbers(d)
    for c in "AMONGSTFR1":
        del d.font[name(c)]
    p = d.paint
    p(
        "A",
        524,
        "M4 13L175 761L284 750L515 20L389 -6L338 183L162 154L121 -4Z",
        "M185 264L314 286L233 554Z",
    )
    d.contour("M0 217L519 289L501 217L27 142Z")
    p(
        "M",
        595,
        "M41 3L73 710L171 740L303 362L402 720L535 693L554 8L420 -15"
        "L436 487L323 128L255 131L158 462L178 6Z",
    )
    p("N", 492, "M53 -6L26 695L151 713L337 259L312 727L448 696L461 0L339 -12L153 424L174 15Z")
    p(
        "O",
        509,
        "M26 271L51 580L110 702L236 738L374 686L460 526L476 220L435 74L301 -10L188 1L83 75Z",
        "M156 227L172 493L210 608L277 615L344 533L350 191L321 119L239 91L184 152Z",
    )
    p(
        "G",
        526,
        "M362 478Q319 666 252 620Q131 589 168 209Q188 82 281 110L348 150"
        "L352 290L257 275L245 357L477 400L462 88Q365 -21 228 -4Q32 8 38 339"
        "Q18 688 206 720Q432 782 489 503Z",
    )
    p(
        "S",
        465,
        "M34 489Q6 680 178 721Q374 762 432 562L305 516Q274 657 190 597"
        "Q109 544 229 450L396 323Q492 194 386 54Q272 -53 132 6L17 132L101 226"
        "Q220 29 302 149Q355 224 155 352Z",
    )
    p("T", 471, "M6 572L37 718L455 695L465 597L274 591L318 37L157 -10L171 594Z")
    p("F", 425, "M57 -94L43 724L408 703L390 574L166 594L184 347L379 383L347 255L193 244L210 -88Z")
    p(
        "R",
        487,
        "M38 -4L56 712L289 717Q458 700 426 474Q415 341 316 311L495 27L340 -5L181 323L193 26Z",
        "M173 406L181 614Q314 625 297 497Q312 419 173 406Z",
    )
    p("1", 435, "M0 478L179 703L325 742L331 22L182 -6L198 540L67 422Z")
    return _bounce(d, punk=True)


def _puppets(d):
    # Round ends swell where the brush changes direction; arches dip at
    # different heights so the characters rock back and forth along a line.
    l = d.letter
    l(
        "a",
        545,
        "M401 329Q347 495 216 445C46 383 73 43 245 81Q377 116 400 320M413 441Q374 172 460 87",
        158,
    )
    l("b", 556, "M92 675Q182 622 142 122C398 -62 580 406 350 453Q242 472 156 291")
    l("c", 482, "M381 375C334 579 61 406 102 192Q131 -5 389 101")
    l("d", 558, "M455 680Q366 464 447 80M407 296C286 659 -22 259 144 106Q254 4 397 222")
    l("e", 518, "M127 269Q578 314 374 463C153 621 -8 146 202 73Q304 33 417 98", 136)
    d.spot(417, 98, 147)
    l("f", 398, "M167 74Q83 785 358 651M80 420Q194 396 317 439")
    l(
        "g",
        553,
        "M393 327C333 544 74 447 107 234Q126 46 341 167L405 240"
        "M428 452C370 317 613 -152 249 -136Q142 -126 108 -54",
        151,
    )
    l("h", 554, "M109 676Q182 494 115 83M130 218Q194 470 332 438Q456 409 442 74")
    l("ı", 279, "M121 434Q108 234 154 94")
    l("ȷ", 320, "M179 450Q266 -130 57 -139")
    for c, base, x in [("i", "ı", 132), ("j", "ȷ", 158)]:
        d.start(c, d.font[name(base)].width)
        d.copy(base)
        d.oval(x - 97, 595, x + 95, 762)
    l("k", 549, "M108 675Q145 516 118 88M419 458Q340 316 136 251M249 288Q311 144 458 91")
    l("l", 312, "M111 674Q186 566 151 356Q113 147 209 87", 181)
    d.spot(111, 674, 215)
    l("m", 771, "M95 450Q145 296 115 89M133 272Q386 697 384 85M386 258Q680 731 659 74", 149)
    l("n", 561, "M84 455Q160 383 121 83M136 254C232 544 452 533 443 95")
    d.spot(443, 91, 201)
    l("o", 535, "M266 452C72 444 26 90 253 83C438 78 513 463 266 452Z")
    l("p", 550, "M93 439Q172 235 123 -130M142 278C252 598 490 441 424 239Q367 63 156 115")
    l("q", 552, "M427 438C398 340 441 -73 465 -128M368 381C197 576 18 174 158 101Q232 48 376 183")
    l("r", 433, "M89 451Q146 317 113 91M139 245Q204 455 360 444")
    l("s", 440, "M359 427C234 562 8 400 183 309C497 140 270 -19 87 108", 145)
    l("t", 408, "M152 562Q102 27 329 89M79 380Q194 362 317 407", 154)
    l("u", 549, "M119 444C36 32 319 -21 401 264M437 451Q384 267 462 98", 156)
    l("v", 527, "M83 438Q131 202 242 86Q346 162 438 454")
    l("w", 735, "M77 448Q99 244 197 82Q287 157 344 341Q394 139 487 79Q584 141 665 459", 151)
    l("x", 508, "M117 453Q209 200 403 83M396 458Q290 247 103 85")
    l("y", 563, "M98 456Q130 238 297 103M457 449C391 189 326 -162 101 -119")
    l("z", 489, "M100 426Q236 486 389 441Q202 202 109 88Q268 63 399 116", 150)
    l("ß", 615, "M108 85Q71 631 267 655C456 712 486 517 352 399C595 368 593 56 323 97", 144)


def _marionettes(d):
    l = d.letter
    l("A", 648, "M93 78Q161 404 335 638Q481 419 570 94M158 244Q343 287 513 235")
    l("B", 612, "M137 595Q191 334 129 104C547 -36 670 389 281 349C609 428 477 742 137 595", 161)
    l("C", 587, "M478 542C335 826 -2 422 136 184Q257 -16 506 211")
    l("D", 638, "M115 632Q203 343 132 102C588 -11 738 661 115 632")
    l("E", 526, "M419 633Q252 597 120 617Q161 356 120 90Q250 65 443 110M162 349L366 372")
    l("F", 499, "M407 634Q245 651 114 604Q137 330 122 91M147 315L371 343")
    l("G", 650, "M500 529C361 836 -44 340 173 146Q247 64 392 102Q547 149 547 343L365 320")
    l("H", 641, "M111 642Q158 376 108 103M526 615Q495 363 534 88M148 364Q297 306 490 397")
    l("I", 325, "M136 622Q202 332 144 86", 192)
    d.spot(136, 622, 231)
    l("J", 526, "M374 639C365 507 551 148 275 89Q131 66 86 205")
    l("K", 607, "M140 615Q99 354 145 79M484 639Q401 475 144 297M268 360Q368 185 523 97")
    l("L", 493, "M108 618Q145 396 113 119Q249 42 423 104")
    l("M", 796, "M94 93Q111 400 158 618L394 267Q467 388 610 637Q696 395 690 86")
    l("N", 665, "M110 101Q173 354 106 614Q374 426 507 84Q565 403 536 642")
    l("O", 646, "M344 623C104 664 -17 115 291 87C577 48 634 570 344 623Z", 182)
    l("P", 584, "M127 623Q176 382 123 75M126 617C498 765 665 246 169 288")
    l("Q", 664, "M322 638C66 650 -6 109 278 97C587 76 633 595 322 638Z")
    d.path("M353 240Q454 79 581 10", 138)
    l("R", 604, "M104 607Q182 402 128 90M109 607C483 745 645 329 183 309M263 315Q420 119 518 91")
    l("S", 549, "M439 551C369 737 46 580 162 419C228 318 506 300 422 151Q272 0 94 174")
    d.spot(439, 551, 206)
    l("T", 592, "M79 579Q305 640 504 612M268 592Q339 409 313 98", 182)
    l("U", 654, "M120 603C-42 -136 664 -68 523 633")
    l("V", 617, "M86 621Q191 294 340 80Q480 285 531 640")
    l("W", 853, "M77 619Q103 250 257 98Q407 331 421 450Q487 197 578 85Q738 274 763 632")
    l("X", 600, "M132 610Q185 358 494 93M497 634Q353 374 96 107")
    l("Y", 607, "M87 628Q165 456 280 329Q411 450 518 617M279 325Q295 157 346 88")
    l("Z", 554, "M113 610Q253 656 450 604Q270 254 109 99Q276 66 481 96")
    l("ẞ", 655, "M128 81Q94 659 250 629L433 632L357 419C650 341 609 30 339 100", 153)


def trickfilm():
    """Rocking stems and springy, uneven arches for illustrated titles."""
    d = Plate(1, 167, True)
    _puppets(d)
    _marionettes(d)
    l = d.letter
    l("0", 630, "M333 607C145 671 80 125 287 87C488 50 565 557 333 607Z")
    l("1", 630, "M124 460L360 640Q334 243 385 97M166 90L535 99")
    l("2", 630, "M129 492C146 714 554 644 439 445Q380 286 138 106L507 92")
    l("3", 630, "M160 606L447 621L287 390C546 395 555 55 266 89Q161 95 114 182")
    l("4", 630, "M306 632Q155 453 102 263L531 299M416 479L449 81")
    l("5", 630, "M467 627L195 606L153 380C567 513 555 -62 127 129")
    l("6", 630, "M437 621C126 607 44 48 350 94C590 150 491 468 157 310", 151)
    l("7", 630, "M94 606Q300 657 523 613Q341 452 229 94")
    l(
        "8",
        630,
        "M321 375C48 454 203 631 326 622C493 608 491 441 321 375"
        "C52 262 135 100 298 89C521 65 554 287 321 375Z",
        144,
    )
    l("9", 630, "M242 83C540 123 594 679 261 611C40 577 103 223 452 397", 151)
    return _bounce(d, punk=False)


def _prices(d):
    # The figures carry a wider flat brush than the smaller product labels.
    def f(c, shape, *inside):
        d.form(c, 610, shape, *inside)

    f(
        "0",
        "M44 275Q33 726 322 726Q580 726 565 357Q551 -18 276 -18Q44 -18 44 275Z",
        "M225 325Q202 70 284 63Q364 58 386 376Q411 646 324 648Q246 650 225 325Z",
    )
    f("1", "M48 523Q221 565 319 712L457 694Q391 337 419 27L214 -8L261 537Q185 471 50 444Z")
    f(
        "2",
        "M50 536C93 832 590 755 549 503Q526 359 198 127L556 177L514 8"
        "Q279 34 29 -15L52 98C497 527 384 710 201 594L196 461Z",
    )
    f(
        "3",
        "M61 617C184 768 585 783 537 555Q516 453 355 376"
        "C680 404 591 -42 202 -13Q81 -4 32 92L133 187"
        "C156 -29 461 91 351 255Q301 320 158 282L181 369"
        "C501 470 332 765 91 534Z",
    )
    f(
        "4",
        "M329 727L475 669L178 270L312 280L328 424L484 455"
        "L469 294L567 313L545 206L467 202L464 21L274 -10L303 186L29 155L47 262Z",
    )
    f(
        "5",
        "M126 658L551 728L514 562L174 563L154 406C654 622 642 -7 232 -17"
        "Q105 -20 36 83L109 180C282 -138 504 507 95 295L61 347Z",
    )
    f(
        "6",
        "M544 540L402 495C500 709 260 702 232 348"
        "C451 542 650 289 506 88C369 -101 22 -21 47 275"
        "C86 820 611 819 544 540Z",
        "M227 278Q187 25 297 62Q406 112 368 289Q339 367 227 278Z",
    )
    d.reflect("9", "6", height=710)
    f("7", "M52 674L568 723L535 600Q329 262 325 31L111 -14Q211 309 419 573L17 516Z")
    f(
        "8",
        "M195 362C-63 545 169 803 442 710C589 661 562 460 409 398"
        "C698 217 454 -99 142 6Q-75 102 195 362Z",
        "M259 324C110 137 274 -10 361 103Q416 192 259 324Z",
        "M353 448C501 654 259 716 241 591Q231 527 353 448Z",
    )
    d.form(
        "€",
        624,
        "M585 455L457 441C478 754 273 689 259 310Q249 -34 575 211"
        "L581 116C322 -130 18 -15 79 354C140 749 641 892 585 455Z",
    )
    d.shape((19, 428), (430, 450), (423, 382), (7, 348))
    d.shape((10, 294), (386, 314), (367, 248), (-3, 218))
    d.form(
        "$",
        600,
        "M25 121L153 217C238 -80 569 112 293 278"
        "C-261 615 388 906 547 591L423 489C375 761 63 597 356 448"
        "C789 228 412 -207 25 121Z",
    )
    d.bar(254, -99, 332, 802, 66)
    d.start("%", 872)
    d.copy("0", 0, 317, 0.64, 0.57)
    d.copy("0", 475, -15, 0.64, 0.57)
    d.shape((93, -27), (614, 721), (739, 741), (219, -8))
    d.start(".", 254)
    d.oval(27, -6, 226, 194)
    d.form(",", 254, "M46 -96Q108 -59 128 8C-5 7 -8 188 130 192Q232 195 225 99Q214 -53 61 -151Z")
    for c, w, y in [("-", 420, 302), ("–", 573, 296), ("—", 905, 312)]:
        d.start(c, w)
        d.shape((28, y + 28), (w - 14, y + 64), (w - 56, y - 47), (9, y - 71))
    d.start("!", 267)
    d.shape((62, 249), (52, 679), (247, 729), (174, 246))
    d.copy(".", 9)


def _price_letters(d):
    plattentanz._running_caps(d)
    plattentanz._running_lower(d)
    for c in "AKMPRSTHBEFaeflmnuhkro":
        del d.font[name(c)]
    # Broad downstrokes with a contrasting, very light return.
    g = d.form
    g(
        "A",
        648,
        "M5 18L302 716L465 738Q504 305 625 32L439 -13L395 158L171 121L115 -3Z",
        "M209 214L383 240L327 539Z",
    )
    g(
        "K",
        626,
        "M54 674L224 726L199 306L483 725L607 695L357 397"
        "Q452 183 646 72L505 -36Q345 55 246 304L192 222L201 12L33 -1Z",
    )
    g(
        "M",
        760,
        "M17 0L86 697L265 724L398 236L540 707L703 732L724 31L548 -12"
        "L568 537L373 -6L289 22L172 556L116 23Z",
    )
    g(
        "P",
        609,
        "M30 -8Q82 276 64 638C799 968 742 196 218 272L205 19Z",
        "M220 355C445 334 494 738 226 607Z",
    )
    g(
        "R",
        644,
        "M32 17L74 682C740 907 698 408 363 331Q491 92 643 76L552 -27Q329 61 238 303L204 300L197 4Z",
        "M213 376C458 354 476 721 227 613Z",
    )
    g(
        "S",
        576,
        "M15 146L154 233C214 -88 566 97 268 265C-231 546 277 906 534 638"
        "L467 492C369 821 59 599 364 441C816 207 350 -270 15 146Z",
    )
    g("T", 607, "M49 680L604 727L558 604L362 604Q353 307 381 31L185 -12L207 578L2 539Z")
    g(
        "H",
        633,
        "M37 0L72 700L235 732L210 379L419 416L430 670L591 721L568 33L399 -1"
        "L416 332L204 299L211 21Z",
    )
    g(
        "B",
        626,
        "M39 7L78 682C695 910 671 421 396 390C736 348 610 -89 39 7Z",
        "M218 414C414 421 479 716 235 627Z",
        "M202 81C412 47 480 355 211 328Z",
    )
    for c in "EF":
        g(c, 546, "M82 672L525 729L492 615L233 608L211 387L451 415L434 320L206 308L197 11L33 -9Z")
        if c == "E":
            d.shape((117, 93), (528, 150), (504, 36), (38, -8))
    g(
        "o",
        506,
        "M29 207C31 549 487 654 472 316C478 -65 17 -148 29 207Z",
        "M168 151C170 -64 360 134 335 361C309 572 141 337 168 151Z",
    )
    d.start("a", 547)
    d.copy("o")
    d.shape((360, 461), (489, 516), (473, 126), (535, 45), (391, -3), (348, 97))
    g("l", 252, "M45 689L207 746Q150 281 218 24L80 -12Q6 164 45 689Z")
    g(
        "n",
        522,
        "M33 463L180 513L164 366C308 595 495 550 477 349"
        "Q451 183 501 36L351 -5Q309 49 342 338C361 499 138 343 174 24L20 4Z",
    )
    d.start("h", 523)
    d.copy("n")
    d.shape((33, 374), (51, 704), (202, 752), (165, 357))
    d.reflect("u", "n", height=515)
    d.start("m", 771)
    d.copy("n", 0, 0, 0.89)
    d.copy("n", 307, 0, 0.93)
    g(
        "e",
        473,
        "M167 161C190 30 314 77 434 184L423 80"
        "C280 -66 6 -68 28 208C55 618 557 583 402 328Q331 234 167 161Z",
        "M160 235C318 311 373 490 277 432Q193 390 160 235Z",
    )
    g(
        "f",
        397,
        "M59 -144Q41 434 129 619Q207 796 398 709L345 579"
        "Q241 742 215 453L366 472L326 381L207 370L192 -119Z",
    )
    d.shape((11, 422), (251, 457), (230, 377), (5, 345))
    g(
        "k",
        518,
        "M41 687L199 740L151 265L392 546L484 497L263 299"
        "Q358 121 526 76L433 -20Q285 37 181 246L160 195L181 18L23 1Z",
    )
    g("r", 395, "M47 452L181 522L154 333Q246 509 392 525L351 378Q150 355 183 26L37 -5Z")


def kaufhalle():
    """Hand-lettered price cards. The mark and the price share a broad pen."""
    d = schlaghose.Flare(1, 111, True)
    _price_letters(d)
    plattentanz._alternates(d)
    _prices(d)
    for g in d.font:
        c = chr(g.unicode)
        if not (c.isalpha() or c.isdecimal()):
            continue
        top = 710 if c.isupper() or c.isdigit() else 730 if c in "bdfhijkltßþðłľȷ" else 515
        bottom = -198 if c in "gjpqyþµȷ" else -136 if c == "f" else -63 if c == "Q" else 0
        if c in "oO03689CSes":
            bottom -= 9
            top += 10
        p = _body(g)
        _, b, _, t = p.bounds
        sy = (top - bottom) / (t - b)
        _replace(g, p.transform(1, 0, 0, sy, 0, bottom - b * sy))
    return plattentanz._finish(d, 515, 610, space=26, stretch=1.01, angle=10)

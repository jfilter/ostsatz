"""Ostsatz Vorschub. Single-width drawings for machine readouts."""

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

from draw import Drawing, name
from draw import master as wegweiser
from raster80 import BOX


class Panel(Drawing):
    """Expand centre lines at the final size to keep the stroke even."""

    def __init__(self, advance, weight):
        super().__init__(0)
        self.advance = advance
        self.weight = weight

    def begin(self, char):
        self.start(char, self.advance)

    def stroke(self, curve, width=None):
        path = pathops.Path()
        parse_path(curve, path.getPen())
        path.stroke(width or self.weight, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 2)
        path.convertConicsToQuads(0.25)
        path.simplify(fix_winding=True, clockwise=False)
        path.draw(RoundingPen(self.g.getPen()))

    def letter(self, char, curve, width=None):
        self.begin(char)
        self.stroke(curve, width)

    def accents(self, top, lower, distance, size):
        centre = self.advance // 2
        for char, base in zip("ÄÖÜäöü", "AOUaou", strict=True):
            self.begin(char)
            self.copy(base)
            for x in centre - distance, centre + distance:
                self.dot(x, top if char.isupper() else lower, size)
        for base, grave, acute in zip("aeıou", "àèìòù", "áéíóú", strict=True):
            for char, sign in ((grave, -1), (acute, 1)):
                self.begin(char)
                self.copy(base)
                dx = size * sign * 0.68
                self.bar(centre - dx, lower - 66, centre + dx, lower + 66, self.weight)

    def grid(self, top, bottom, stroke):
        w = self.advance
        x, y = w // 2, (top + bottom) // 2
        a = stroke // 2
        for char, lines in BOX.items():
            self.begin(char)
            if "l" in lines:
                self.box(0, y - a, x + a, y + a)
            if "r" in lines:
                self.box(x - a, y - a, w, y + a)
            if "u" in lines:
                self.box(x - a, y - a, x + a, top)
            if "d" in lines:
                self.box(x - a, bottom, x + a, y + a)
        for char, bounds in {
            "▀": (0, y, w, top),
            "▄": (0, bottom, w, y),
            "█": (0, bottom, w, top),
            "▌": (0, bottom, x, top),
            "▐": (x, bottom, w, top),
        }.items():
            self.begin(char)
            self.box(*bounds)


def signs(d):
    """Arithmetic, machine controls and punctuation, on the 520-unit dial."""
    glyph = d.letter
    d.begin(" ")
    d.begin("\xa0")
    glyph(".notdef", "M88 34V666H432V34ZM88 34L432 666", 62)
    d.begin(".")
    d.dot(260, 58, 118)
    d.begin("·")
    d.dot(260, 306, 118)
    glyph(",", "M284 116V10L196 -103", 94)
    d.begin("…")
    for x in 94, 260, 426:
        d.dot(x, 54, 102)
    for char, base in ((":", "."), (";", ",")):
        d.begin(char)
        d.copy(base)
        d.dot(260, 410, 118)
    glyph("!", "M260 700V218", 94)
    d.copy(".")
    glyph(
        "?",
        "M103 502V533Q103 660 231 660H289Q417 660 417 536"
        "V504Q417 437 364 399L288 342Q260 320 260 271V221",
    )
    d.copy(".")
    glyph("-", "M110 304H410")
    glyph("–", "M53 304H467")
    glyph("—", "M0 304H520")
    glyph("_", "M0 -108H520", 74)
    glyph("−", "M47 304H473")
    glyph("+", "M47 304H473M260 517V91")
    glyph("=", "M51 410H469M51 198H469", 82)
    glyph("±", "M51 410H469M260 620V200M51 44H469", 82)
    glyph("≠", "M51 410H469M51 198H469M118 24L402 584", 78)
    glyph("×", "M100 144L420 464M100 464L420 144")
    glyph("÷", "M47 304H473")
    for y in 102, 506:
        d.dot(260, y, 104)
    glyph("≈", "M55 365C167 574 354 246 465 455M55 153C167 362 354 34 465 243", 72)
    glyph("<", "M447 541L80 304L447 67", 82)
    glyph(">", "M73 541L440 304L73 67", 82)
    for char, base in (("≤", "<"), ("≥", ">")):
        d.begin(char)
        d.copy(base, 0, 139, 1, 0.86)
        d.box(58, 0, 462, 77)
    glyph("*", "M260 701V239M62 588L458 352M62 352L458 588", 74)
    glyph("#", "M46 220H453M67 480H474M114 0L212 700M308 0L406 700", 72)
    glyph("/", "M65 -97L455 745", 78)
    glyph("\\", "M455 -97L65 745", 78)
    glyph("|", "M260 -160V747")
    glyph("[", "M382 -115H168V705H382", 78)
    glyph("(", "M366 -137L240 -4Q180 56 180 158V431Q180 533 240 593L366 726", 82)
    glyph(
        "{",
        "M395 701H334Q241 701 241 598V405Q241 295 114 295Q241 295 241 185V-8Q241 -111 334 -111H395",
        78,
    )
    for base, char in zip("[({", "])}", strict=True):
        d.begin(char)
        d.copy(base, 520, 0, -1)
    glyph("~", "M55 248C167 489 354 119 465 360", 78)
    glyph("^", "M76 384L260 669L444 384", 78)
    glyph("'", "M260 713V482")
    glyph('"', "M162 713V482M358 713V482")
    glyph("\x60", "M173 726L332 576", 86)
    glyph("→", "M26 304H455M267 503L462 304L267 105", 77)
    glyph("↑", "M260 0V603M66 419L260 610L454 419", 77)
    for char, base, x, y, sx, sy in (("←", "→", 520, 0, -1, 1), ("↓", "↑", 0, 610, 1, -1)):
        d.begin(char)
        d.copy(base, x, y, sx, sy)
    glyph("✓", "M58 303L211 93L460 585", 86)
    glyph("∆", "M66 46L254 655H266L454 46Z", 82)
    glyph("µ", "M96 -185V500M96 191Q96 44 227 44H302L424 161M424 500V0")
    glyph(
        "Ω", "M29 43H172V145L87 289V520Q87 658 225 658H295Q433 658 433 520V289L348 145V43H491", 83
    )
    d.begin("°")
    d.ring(114, 416, 406, 708, 75, 75)
    d.begin("⌀")
    d.ring(38, 83, 482, 525, 71, 71)
    d.bar(58, 0, 462, 608, 64)
    d.begin("•")
    d.oval(134, 177, 386, 431)

    # Supplementary book and currency signs from the collection.
    source = wegweiser(0.24)
    for char in "$%&@£§©«»‘’“”„€":
        d.begin(char)
        g = source[name(char)]
        sx = min(1, 484 / g.width)
        g.draw(TransformPen(RoundingPen(d.g.getPen()), (sx, 0, 0, 0.96, 260 - g.width * sx / 2, 0)))


def master():
    d = Panel(520, 88)
    signs(d)
    glyph = d.letter
    # The zero has long straight sides and a finer, integrated diagonal.
    glyph("0", "M90 208V492Q90 660 246 660H274Q430 660 430 492V208Q430 40 274 40H246Q90 40 90 208Z")
    d.bar(109, 120, 411, 580, 68)
    glyph("1", "M85 506L264 656H290V44M87 44H469")
    glyph("2", "M91 504V542Q91 657 207 657H308Q429 657 429 533V484Q429 426 378 373L89 75V44H454")
    glyph("3", "M82 656H422V631L225 379H289Q432 379 432 234V185Q432 40 289 40H223Q85 40 85 176")
    glyph("4", "M351 0V700M351 658H299L56 236V210H483", 84)
    glyph("5", "M425 656H114L93 373H284Q431 373 431 234V178Q431 40 297 40H222Q87 40 87 173")
    glyph(
        "6",
        "M397 660H306Q239 660 195 603L138 528Q90 461 90 364V186"
        "Q90 40 227 40H293Q430 40 430 186V237Q430 376 292 376H228Q127 376 90 284",
    )
    glyph("7", "M64 524V656H450V618L193 -12")
    glyph(
        "8",
        "M227 363Q99 363 99 495V536Q99 660 227 660H293Q421 660 421 536V495Q421 363 293 363"
        "ZM227 363Q86 363 86 220V183Q86 40 227 40H293Q434 40 434 183V220Q434 363 293 363Z",
        84,
    )
    d.begin("9")
    d.copy("6", 520, 700, -1, -1)
    glyph("A", "M60 0V62L223 656H297L460 62V0M102 223H418", 84)
    glyph(
        "B",
        "M100 0V656H284Q415 656 415 528V495Q415 369 284 369"
        "H100M284 369Q435 369 435 226V185Q435 44 284 44H100",
    )
    glyph(
        "C",
        "M432 488V517Q432 660 289 660H236Q89 660 89 508V192Q89 40 236 40H289Q432 40 432 183V212",
    )
    glyph("D", "M100 44V656H247Q429 656 429 459V241Q429 44 247 44Z")
    glyph("E", "M444 656H107V44H448M107 362H391")
    glyph("F", "M450 656H117V0M117 362H402")
    glyph(
        "G",
        "M430 497V515Q430 660 286 660H235Q89 660 89 510"
        "V190Q89 40 235 40H290Q430 40 430 186V330H267",
    )
    glyph("H", "M96 700V0M424 700V0M96 361H424")
    glyph("I", "M88 656H432M260 656V44M88 44H432")
    glyph("J", "M147 656H418V186Q418 40 278 40H218Q82 40 82 182V253")
    glyph("K", "M101 700V0M101 279L414 673V700M238 449L440 29V0")
    glyph("L", "M119 700V44H453")
    glyph("M", "M74 0V658H95L260 278L425 658H446V0", 82)
    glyph("N", "M92 0V656H109L411 44H428V700", 86)
    glyph("O", "M90 195V505Q90 660 239 660H281Q430 660 430 505V195Q430 40 281 40H239Q90 40 90 195Z")
    glyph("P", "M101 0V656H291Q430 656 430 512V432Q430 288 291 288H101")
    d.begin("Q")
    d.copy("O")
    d.bar(271, 228, 459, -53, 80)
    d.begin("R")
    d.copy("P")
    d.stroke("M299 288L443 25V0")
    glyph(
        "S",
        "M426 505V534Q426 660 298 660H226Q94 660 94 530V506Q94 413 195 376"
        "L326 328Q432 289 432 187V174Q432 40 294 40H224Q88 40 88 175V202",
    )
    glyph("T", "M38 656H482M260 656V0")
    glyph("U", "M92 700V186Q92 40 231 40H289Q428 40 428 186V700")
    glyph("V", "M70 700V644L234 44H286L450 644V700")
    glyph("W", "M70 700V363L124 41H151L260 384L369 41H396L450 363V700", 80)
    glyph("X", "M80 700V669L440 31V0M440 700V669L80 31V0")
    glyph("Y", "M63 700V667L260 303L457 667V700M260 303V0")
    glyph("Z", "M73 656H434V628L86 72V44H447")
    glyph(
        "ẞ",
        "M83 0V524Q83 660 223 660H342L419 580L246 365H292Q437 365 437 221V184Q437 44 302 44H213",
        84,
    )
    glyph(
        "a",
        "M110 396Q140 459 241 459H308Q419 459 419 341"
        "V0M419 262H208Q89 262 89 153Q89 40 208 40H309L420 132",
        82,
    )
    glyph("b", "M100 700V0M100 362L209 460H288Q427 460 427 323V177Q427 40 288 40H209L100 138")
    for char, x, y, sx, sy in (("d", 520, 0, -1, 1), ("p", 0, 500, 1, -1), ("q", 520, 500, -1, -1)):
        d.begin(char)
        d.copy("b", x, y, sx, sy)
    glyph("c", "M430 329Q417 460 286 460H235Q90 460 90 311V189Q90 40 235 40H286Q417 40 430 171")
    glyph(
        "e",
        "M424 113Q386 40 290 40H235Q90 40 90 189V311Q90 460 235 460H286Q430 460 430 311V259H90",
        82,
    )
    glyph("f", "M222 0V529Q222 661 356 661H450M62 406H431")
    glyph(
        "g",
        "M421 500V-20Q421 -149 296 -149H218Q148 -149 103 -102"
        "M421 362L311 460H232Q93 460 93 323V177Q93 40 232 40H311L421 138",
    )
    glyph("h", "M100 700V0M100 347L220 460H286Q420 460 420 319V0")
    glyph("ı", "M115 456H270V44M93 44H447")
    d.begin("i")
    d.copy("ı")
    d.dot(270, 656, 112)
    glyph("j", "M123 456H331V-34Q331 -150 206 -150H94")
    d.dot(331, 656, 112)
    glyph("k", "M103 700V0M103 192L405 479M252 333L437 22V0")
    glyph("l", "M101 656H233V159Q233 44 345 44H435")
    glyph("m", "M78 500V0M78 370L165 461Q260 461 260 360V0M260 370L347 461Q442 461 442 360V0", 78)
    glyph("n", "M100 500V0M100 347L220 460H286Q420 460 420 319V0")
    glyph("o", "M90 189V311Q90 460 235 460H285Q430 460 430 311V189Q430 40 285 40H235Q90 40 90 189Z")
    glyph("r", "M132 500V0M132 322L273 456H441")
    glyph(
        "s",
        "M412 377Q381 461 287 461H207Q103 461 103 368Q103 291 198 272"
        "L323 245Q422 225 422 142Q422 39 311 39H223Q122 39 93 129",
        82,
    )
    glyph("t", "M197 655V163Q197 44 308 44H443M53 456H435")
    d.begin("u")
    d.copy("n", 520, 500, -1, -1)
    glyph("v", "M67 500V454L240 44H280L453 454V500")
    glyph("w", "M65 500V338L136 40H158L260 318L362 40H384L455 338V500", 78)
    glyph("x", "M88 500V472L432 28V0M432 500V472L88 28V0", 86)
    glyph("y", "M69 500V464L248 58H297M449 500V464L240 -63Q206 -149 113 -149H67", 86)
    glyph("z", "M82 456H422V441L95 59V44H435")
    glyph(
        "ß",
        "M95 0V516Q95 661 234 661H262Q392 661 392 543V522"
        "Q392 467 344 425L255 344L369 257Q426 213 426 147Q426 44 323 44H214",
        84,
    )
    d.accents(830, 664, 105, 106)
    d.grid(900, -200, 84)
    return d.font

"""Ostsatz Stellwerk. A square type and track diagram tile, set solid."""

from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen

from vorschub import Panel, signs


def punctuation(d):
    # Reuse the instrument signs with extra space around each label.
    source = Panel(520, 99)
    signs(source)
    for g in source.font:
        char = chr(g.unicode) if g.unicode else ".notdef"
        if char in "—_•·":
            continue
        d.begin(char)
        g.draw(TransformPen(RoundingPen(d.g.getPen()), (1.42, 0, 0, 0.94, 131, 0)))
    d.letter("_", "M0 -112H1000", 74)
    d.letter("—", "M0 300H1000")
    d.begin("•")
    d.oval(354, 154, 646, 446)
    d.begin("·")
    d.oval(415, 215, 585, 385)


def tracks(d):
    # Tile centres are (500,300). Outer edges coincide with adjacent tiles.
    d.grid(800, -200, 84)
    for char, rect in {
        "╴": (0, 258, 500, 342),
        "╶": (500, 258, 1000, 342),
        "╷": (458, -200, 542, 300),
        "╵": (458, 300, 542, 800),
        "━": (0, 222, 1000, 378),
        "┃": (422, -200, 578, 800),
        "■": (190, -10, 810, 610),
    }.items():
        d.begin(char)
        d.box(*rect)
    # A 59-unit side overhang joins the entire diagonal across the row boundary.
    d.begin("╱")
    d.shape((-59, -200), (59, -200), (1059, 800), (941, 800))
    d.begin("╲")
    d.copy("╱", 1000, 0, -1)
    d.begin("╳")
    d.copy("╱")
    d.copy("╲")
    # Four diverging tracks, starting with the north-east branch.
    d.begin("\ue000")
    d.copy("─")
    d.shape((441, 300), (559, 300), (1059, 800), (941, 800))
    for code, x, y, sx, sy in ((1, 1000, 0, -1, 1), (2, 0, 600, 1, -1), (3, 1000, 600, -1, -1)):
        d.begin(chr(0xE000 + code))
        d.copy("\ue000", x, y, sx, sy)
    for char in "○●◎⊕":
        d.begin(char)
        if char == "●":
            d.oval(180, -20, 820, 620)
        else:
            d.ring(180, -20, 820, 620, 84, 84)
        if char == "◎":
            d.oval(380, 180, 620, 420)
        if char == "⊕":
            d.copy("┼")
    d.begin("□")
    d.box(190, -10, 810, 610)
    d.shape((274, 74), (726, 74), (726, 526), (274, 526), hole=True)
    for char, xc, base in (("◀", 0, 720), ("▶", 1000, 280)):
        d.begin(char)
        d.shape((xc, 300), (base, 620), (base, -20))
    for n, char in enumerate("⓪①②③④⑤⑥⑦⑧⑨"):
        d.begin(char)
        d.ring(65, -135, 935, 735, 65, 65)
        d.copy(str(n), 200, 102, 0.6, 0.6)


def master():
    d = Panel(1000, 112)
    punctuation(d)
    glyph = d.letter
    # Short diagonal shoulders keep the labels open in a dense diagram.
    glyph("0", "M246 193V467L382 604H618L754 467V193L618 56H382Z")
    d.oval(429, 259, 571, 401)
    glyph("1", "M232 422L516 604H546V56M226 56H819")
    glyph("2", "M230 456L378 604H666L764 506V410L654 300H365L231 166V56H793")
    glyph("3", "M227 604H662L758 508V446L655 343H409M655 343L778 220V159L675 56H338L219 175", 106)
    glyph("4", "M694 0V660M491 624L181 277V214H838")
    glyph("5", "M755 604H263V352H661L775 238V171L660 56H331L216 171", 108)
    glyph("6", "M723 604H417L239 426V158L341 56H657L759 158V242L657 344H239", 108)
    glyph("7", "M184 604H812L367 27")
    glyph(
        "8",
        "M367 344L261 450V512L353 604H647L739 512V450L633 344"
        "ZM367 344L235 212V150L329 56H671L765 150V212L633 344Z",
        104,
    )
    d.begin("9")
    d.copy("6", 1000, 660, -1, -1)
    glyph("A", "M134 27L457 604H543L866 27M273 232H727")
    glyph("B", "M205 0V604H662L760 506V443L654 337H205M654 337L790 201V156L690 56H205", 108)
    glyph("C", "M802 466L664 604H340L200 464V196L340 56H664L802 194")
    glyph("D", "M205 56V604H607L795 416V244L607 56Z")
    glyph("E", "M805 604H212V56H805M212 334H701")
    glyph("F", "M818 604H228V0M228 327H710")
    glyph("G", "M794 497L687 604H340L195 459V201L340 56H681L805 180V313H512")
    glyph("H", "M200 660V0M800 660V0M200 334H800")
    glyph("I", "M223 604H777M500 604V56M223 56H777")
    glyph("J", "M323 604H766V202L620 56H338L192 202V285")
    glyph("K", "M205 660V0M205 178L772 622M452 376L819 38")
    glyph("L", "M228 660V56H822")
    glyph("M", "M171 0V604H195L500 273L805 604H829V0")
    glyph("N", "M198 0V604L802 56V660")
    glyph("O", "M181 210V450L335 604H665L819 450V210L665 56H335Z")
    glyph("P", "M212 0V604H682L799 487V391L682 274H212")
    d.begin("Q")
    d.copy("O")
    d.bar(547, 263, 843, -33, 105)
    d.begin("R")
    d.copy("P")
    d.bar(541, 274, 807, 39, 112)
    glyph("S", "M793 496L685 604H330L216 490V444L330 330H670L784 216V170L670 56H315L207 164", 109)
    glyph("T", "M126 604H874M500 604V0")
    glyph("U", "M197 660V214L355 56H645L803 214V660")
    glyph("V", "M139 633L460 56H540L861 633")
    glyph("W", "M114 642L313 56H342L500 411L658 56H687L886 642", 108)
    glyph("X", "M182 620L818 40M818 620L182 40")
    glyph("Y", "M143 621L500 317L857 621M500 317V0")
    glyph("Z", "M182 604H799L201 56H818")
    glyph("ẞ", "M194 0V478L320 604H662L757 509L558 310H700L808 202V145L719 56H416", 107)
    glyph("a", "M789 480V0M789 310L672 427H331L210 306V174L331 53H672L789 170", 106)
    glyph("b", "M211 660V0M211 310L328 427H669L790 306V174L669 53H328L211 170", 106)
    d.begin("d")
    d.copy("b", 1000, 0, -1)
    for char, x, sx in (("p", 0, 1), ("q", 1000, -1)):
        d.begin(char)
        d.copy("b", x, 480, sx, -1)
    glyph("c", "M793 332L698 427H335L206 298V182L335 53H698L793 148", 106)
    glyph("e", "M788 134L701 47H314L203 158V316L322 435H681L797 319V249H203", 91)
    glyph("f", "M367 0V479L492 604H796M168 339H737")
    glyph("g", "M789 480V-37L682 -144H250M789 309L672 426H331L210 305V174L331 53H672L789 170", 106)
    glyph("h", "M210 660V0M210 268L366 424H670L790 304V0")
    glyph("ı", "M252 424H516V56M240 56H775")
    d.begin("i")
    d.copy("ı")
    d.oval(445, 525, 587, 667)
    glyph("j", "M294 424H632V-11L501 -142H220")
    d.oval(561, 525, 703, 667)
    glyph("k", "M226 660V0M226 132L752 436M458 266L816 45", 106)
    glyph("l", "M237 604H426V184L554 56H782")
    glyph("m", "M163 480V0M163 319L272 428H417L500 345V0M500 320L608 428H745L837 336V0", 104)
    glyph("n", "M210 480V0M210 268L366 424H670L790 304V0")
    glyph("o", "M210 175V305L332 427H668L790 305V175L668 53H332Z", 106)
    glyph("r", "M251 480V0M251 238L437 424H785")
    glyph("s", "M761 373L699 435H289L225 371V305L289 241H710L775 176V110L710 45H300L221 124", 92)
    glyph("t", "M355 645V173L475 53H769M147 418H785", 106)
    d.begin("u")
    d.copy("n", 1000, 480, -1, -1)
    glyph("v", "M174 449L454 53H546L826 449", 106)
    glyph("w", "M114 458L303 53H338L500 329L662 53H697L886 458", 105)
    glyph("x", "M211 435L789 45M789 435L211 45", 108)
    glyph("y", "M172 447L465 82H536M819 449L424 -39L307 -145H139", 106)
    glyph("z", "M216 426H770L230 54H784", 105)
    glyph("ß", "M212 0V470L348 606H608L727 487L584 354L786 199V146L694 54H404", 106)
    d.accents(748, 609, 154, 93)
    tracks(d)
    return d.font

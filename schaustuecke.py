"""Six display faces with contrasting uses of the space inside a stroke."""

from math import ceil, floor, hypot

import pathops
from fontTools.pens.roundingPen import RoundingPen
from fontTools.svgLib.path import parse_path

import blitzlicht
import gravur
from dessau import Plate, slot
from draw import name


def _curve(commands):
    p = pathops.Path()
    parse_path(commands, p.getPen())
    return p


def _body(glyph):
    path = pathops.Path()
    glyph.draw(path.getPen())
    path.simplify(fix_winding=True, clockwise=False)
    return path


def _replace(glyph, path):
    glyph.clearContours()
    # Discard sub-pixel cusps left by intersecting the two sides of a bevel.
    pen = RoundingPen(glyph.getPen())
    for loop in path.contours:
        if loop.area > 66:
            loop.draw(pen)


def _difference(face, holes):
    return pathops.op(face, holes, pathops.PathOp.DIFFERENCE, clockwise=False)


def _stroke(path, width, cap, join):
    result = path.transform()
    result.stroke(width, cap, join, 2.2)
    result.convertConicsToQuads(0.35)
    result.simplify(fix_winding=True, clockwise=False)
    return result


def _inside(path, margin, join=pathops.LineJoin.ROUND_JOIN):
    return _difference(path, _stroke(path, 2 * margin, pathops.LineCap.BUTT_CAP, join))


def _marks(d, effect, broken):
    def dot(c, w, x, y):
        d.start(c, w)
        if broken or effect is _glint:
            d.shape((x - 86, y - 24), (x + 18, y + 83), (x + 85, y + 27), (x - 22, y - 83))
        elif effect is _sugar:
            d.spot(x, y, 148)
        elif effect is _screen:
            d.box(x - 96, y - 74, x + 96, y + 74)
        elif effect is _relief:
            d.box(x - 75, y - 75, x + 75, y + 75)
        else:
            d.shape(
                (x - 72, y - 37),
                (x - 72, y + 37),
                (x - 40, y + 72),
                (x + 40, y + 72),
                (x + 72, y + 37),
                (x + 72, y - 37),
                (x + 40, y - 72),
                (x - 40, y - 72),
            )
        if effect:
            _replace(d.g, effect(_body(d.g)))

    dot(".", 260, 130, 83)
    dot("˙", 338, 169, 655)
    d.start("¨", 426)
    d.copy("˙", -64)
    d.copy("˙", 152)
    d.start("…", 740)
    for x in range(0, 481, 240):
        d.copy(".", x)
    d.start(",", 260)
    d.copy(".")
    d.shape((117, 42), (185, 23), (126, -116), (42, -142))
    for c, base in ((":", "."), (";", ",")):
        d.start(c, 260)
        d.copy(base)
        d.copy(".", 0, 358)
    for c, w in (("-", 428), ("–", 606), ("—", 932)):
        d.start(c, w)
        if broken:
            d.shape((26, 216), (105, 328), (w - 26, 372), (w - 102, 266))
        elif effect is _sugar:
            d.path(f"M91 278H{w - 91}", 121)
        else:
            d.box(35, 213, w - 35, 345)
        if effect:
            _replace(d.g, effect(_body(d.g)))
        elif not broken:
            d.shape((91, 264), (91, 293), (w - 91, 293), (w - 91, 264), hole=True)


def _finish(d, xheight, digits, spread, bearing, effect, kern, *, broken=False):
    # Set the fit of each base letter before positioning accents.
    for glyph in d.font:
        char = chr(glyph.unicode)
        shape = _body(glyph)
        left, bottom, right, top = shape.bounds
        if char.isdecimal():
            width = digits
            scale = min(spread, (digits - 2 * bearing) / (right - left))
        else:
            scale = spread
            width = round(scale * (right - left)) + 2 * bearing
        high = 710 if char.isupper() or char.isdecimal() else xheight
        if char in "bdfhijkltßþðłľȷ":
            high = 738
        low = -196 if char in "gjpqyþµȷ" else -55 if char == "Q" else 0
        if broken and char in "fhß":
            low = -162 if char != "h" else -134
        if char in "OoCGQS03689ces":
            low -= 6
            high += 6
        if char in "Øø":
            low -= 35
            high += 35
        sy = (high - low) / (top - bottom)
        dx = (width - scale * (left + right)) / 2
        path = shape.transform(scale, 0, 0, sy, dx, low - bottom * sy)
        if effect:
            path = effect(path)
        _replace(glyph, path)
        glyph.width = width
    _marks(d, effect, broken)
    d.finish(0.78, 188, max(4, xheight - 511))
    d.pairs(
        [
            ("A", "VY", -kern),
            ("VY", "A", -kern),
            ("A", "W", -12),
            ("A", "T", -kern),
            ("T", "A", -kern),
            ("FP", "A", -kern // 2),
            ("A", "vwy", -kern // 2),
            ("KX", "OQCG", -13),
            ("KXk", "oce", -12),
            ("T", "aocegqs", -kern // 2),
            ("VYW", "aoceg", -kern // 2),
            ("L", "TVWY", -kern),
            ("TFPVWY", ".,", -kern),
            ("rvyw", ".,", -kern // 2),
        ]
    )
    return d.font


def _extra(d):
    # Join the bowls of the ligatures and keep the joins clear of their counters.
    for c, first, second, overlap in (
        ("æ", "a", "e", 115),
        ("œ", "o", "e", 126),
        ("Æ", "A", "E", 114),
        ("Œ", "O", "E", 135),
    ):
        dx = d.font[first].width - overlap
        d.start(c, dx + d.font[second].width)
        d.copy(first)
        d.copy(second, dx)
    for c, base, x1, y1, x2, y2 in (
        ("Ø", "O", 61, -39, d.font["O"].width - 63, 748),
        ("ø", "o", 57, -35, d.font["o"].width - 56, 555),
        ("Ð", "D", 6, 349, 302, 349),
        ("Ł", "L", 20, 260, 305, 455),
        ("ł", "l", 16, 260, 259, 427),
        ("Ľ", "L", 325, 720, 276, 550),
        ("ľ", "l", 275, 731, 239, 560),
    ):
        d.start(c, d.font[base].width)
        d.copy(base)
        d.bar(x1, y1, x2, y2, 76)
    for c, base in (("µ", "u"), ("þ", "b")):
        d.start(c, d.font[base].width)
        d.copy(base)
        d.box(48, -195, 166, 210)
    d.start("Þ", d.font["P"].width)
    d.copy("P", 0, -6, 1, 0.84)
    d.box(48, 0, 167, 710)
    d.start("ð", d.font["o"].width)
    d.copy("o")
    d.bar(135, 702, d.g.width - 95, 388, 129)
    d.bar(145, 528, d.g.width - 88, 710, 64)


def _broken_lowercase(d):
    p = d.form
    bowl = "M26 92V393L239 508L445 414V98L241 -8Z"
    inside = "M161 128L311 56V374L161 443Z"
    p("o", 471, bowl, inside)
    p(
        "a",
        488,
        "M20 88V395L223 507L440 431V100L483 66L396 -7L315 48L222 -8Z",
        "M154 127L306 63V385L154 439Z",
    )
    p(
        "b",
        482,
        "M36 94V635L12 662L169 748V443L264 506L455 409V103L253 -8Z",
        "M169 129L319 56V370L169 440Z",
    )
    p(
        "d",
        485,
        "M25 92V395L218 496L320 446L153 641L275 735L456 503V104L245 -8Z",
        "M159 128L321 54V385L159 451Z",
    )
    p("c", 412, "M24 96V391L234 509L391 443L306 341L155 440V132L317 67L386 117L405 93L244 -9Z")
    p(
        "e",
        445,
        "M24 96V390L252 506L429 324L157 181V135L312 69L390 120L408 98L247 -8Z",
        "M157 224L299 303L157 450Z",
    )
    p(
        "f",
        347,
        "M22 382V444H82V633L219 741L342 693L286 592L210 658V445H322L277 382H210"
        "V12L103 -206L82 -187V382Z",
    )
    p(
        "g",
        496,
        "M25 94V394L206 502L342 451L446 506L476 474L439 416V-79L235 -204L23 -132L119 -41"
        "L307 -137V60L213 1Z",
        "M158 129L307 62V386L158 441Z",
    )
    p(
        "n",
        499,
        "M19 435L104 506L197 431L309 509L465 417V82L496 50L390 -7L331 46V365"
        "L194 435V91L235 59L132 -7L59 52V395Z",
    )
    p(
        "h",
        504,
        "M42 54V626L12 657L177 742V427L299 510L465 412V39L372 -139L336 -120V368"
        "L177 440V91L217 59L117 -7Z",
    )
    p(
        "u",
        492,
        "M19 445L119 510L187 451V132L306 66V407L270 439L372 510L439 457V105"
        "L483 67L388 -5L307 56L211 -5L54 77V412Z",
    )
    p("ı", 256, "M15 439L119 508L190 450V105L238 57L140 -7L59 52V402Z")
    p("ȷ", 257, "M17 434L116 501L195 450V-53L59 -198L18 -174L62 -75V397Z")
    for c, base in (("i", "ı"), ("j", "ȷ")):
        d.start(c, 256)
        d.copy(base)
        d.shape((41, 614), (130, 719), (221, 658), (135, 554))
    p(
        "k",
        493,
        "M38 52V631L12 661L173 743V385L321 510L461 395L335 285L443 97L490 62L378 -9L240 239"
        "L173 191V95L211 64L113 -9Z",
        "M173 234L318 349L245 408L173 342Z",
    )
    p("l", 252, "M41 54V631L11 661L174 743V110L231 61L125 -7Z")
    p(
        "m",
        719,
        "M17 435L99 506L189 431L299 507L419 434L533 507L686 417V82L717 50L612 -7L558 46V365"
        "L435 436V85L467 58L375 -7L306 50V367L185 436V90L219 59L125 -7L55 52V395Z",
    )
    p(
        "p",
        493,
        "M57 -206V395L15 437L106 511L184 448L285 511L464 416V106L261 -4L189 38V-92Z",
        "M189 125L330 59V373L189 441Z",
    )
    d.reflect("q", "p")
    p(
        "r",
        395,
        "M16 434L106 510L189 422L292 512L386 451L309 342L193 417V115L271 53L165 -7L59 51V394Z",
    )
    p(
        "s",
        435,
        "M12 52L103 150L267 51V208L32 257V397L240 508L405 461L313 361L162 453V306"
        "L399 252V111L188 -8Z",
    )
    p("t", 339, "M10 392L196 666V506H326L264 436H196V126L320 63L205 -9L62 66V392Z")
    p(
        "v",
        479,
        "M17 439L113 508L188 446V124L314 57V383L269 431L367 508L448 428V153L246 -8L56 80V394Z",
    )
    p(
        "w",
        697,
        "M17 439L111 508L184 446V124L299 64V391L257 426L361 508L424 439V121L541 58V383L496 431"
        "L592 508L670 428V142L482 -8L339 53L222 -8L56 80V394Z",
    )
    p(
        "x",
        474,
        "M16 41L185 244L45 423L22 424L125 509L246 334L358 509L453 464L284 268L455 69"
        "L352 -9L221 182L109 -9Z",
    )
    p(
        "y",
        486,
        "M13 436L111 507L182 450V138L311 68V401L272 436L375 507L444 450V-71L234 -204"
        "L24 -132L125 -43L311 -138V56L218 -4L51 76V395Z",
    )
    p("z", 435, "M28 393L172 506L413 459L191 98L401 145L413 73L248 -11L13 34L245 398Z")
    p(
        "ß",
        503,
        "M40 -193V598L241 734L450 623L308 411L473 325V120L292 0L191 57L248 132L340 80"
        "V303L218 373L304 571L172 654V-75Z",
    )


def _broken_capitals(d):
    p = d.form
    p(
        "A",
        614,
        "M15 595L193 705H405L559 616V97L596 62L516 -16L393 81V260H279V75L141 -103V261H25"
        "L94 340H141V595Z",
        "M279 340H393V561L279 619Z",
    )
    p(
        "B",
        614,
        "M13 613L162 710H442L574 609V473L456 390L584 312V96L431 -7H49L119 76V613Z",
        "M278 417L422 463V557L278 624Z",
        "M278 125L426 60V302L278 380Z",
    )
    p(
        "C",
        583,
        "M38 124V522L289 717L548 626L422 507L251 642V176L448 69L542 150L564 119L386 -7H242Z",
    )
    p(
        "D",
        630,
        "M8 617L167 710H382L597 578V138L394 0H44L108 75V617Z",
        "M270 151L435 72V536L270 634Z",
    )
    p(
        "E",
        553,
        "M28 127V531L237 712H522L428 568L197 645V393L427 441L342 314H197V154L431 77L519 144"
        "L540 111L389 -7H233Z",
    )
    p(
        "F",
        545,
        "M13 611L174 710H533L446 577L268 629V389L478 436L405 312H268V128L310 91L162 -8L109 50"
        "V312H12L77 389H109V611Z",
    )
    p(
        "G",
        619,
        "M38 125V527L264 713L551 643L446 510L235 647V166L404 67V311H278L346 414H576V120"
        "L361 -6H253Z",
    )
    p(
        "H",
        641,
        "M19 640L156 718L221 656V388L420 430V634L390 671L557 728V100L618 60L506 -6L421 52V322"
        "L221 284V91L260 60L138 -8L64 57V611Z",
    )
    p("I", 346, "M13 601L156 712L334 668L244 588V117L314 61L159 -8L31 52L85 103V601Z")
    p("J", 458, "M18 604L179 710H447L366 613V117L181 -8L9 63L100 161L208 60V604Z")
    p(
        "K",
        648,
        "M15 620L176 721L224 661V431L458 715L618 565L390 363L546 115L634 64L476 -12"
        "L268 300L223 262V93L274 52L146 -8L66 59V586Z",
        "M224 332L444 541L375 571L224 391Z",
    )
    p("L", 543, "M13 606L173 713L322 647L229 575V168L407 74L495 154L524 113L370 -6H208L68 93V605Z")
    p(
        "M",
        811,
        "M22 616L141 715L233 651L406 349L565 646L696 714L742 635V106L797 64L681 -9L592 55"
        "V533L380 173L228 496V97L267 60L139 -7L68 56V588Z",
    )
    p(
        "N",
        635,
        "M22 606L151 717L243 659L438 295V629L397 656L546 724L587 676V83L469 -7L217 460V95L254 63"
        "L132 -7L65 56V585Z",
    )
    p("O", 642, "M34 140V532L280 718L604 595V151L364 -8Z", "M210 192L430 65V527L210 643Z")
    p(
        "P",
        601,
        "M12 617L171 710H408L576 599V335L358 205L266 237V105L303 69L195 -9L108 56V616Z",
        "M266 334L420 264V542L266 627Z",
    )
    d.start("Q", 660)
    d.copy("O")
    d.shape((280, 184), (373, 266), (632, -16), (534, -81))
    d.start("R", 646)
    d.copy("P")
    d.shape((303, 264), (436, 322), (571, 109), (636, 62), (490, -11))
    p(
        "S",
        566,
        "M19 89L143 216L355 59V258L44 395V561L241 714H489L535 627L418 533L215 653V475"
        "L524 340V130L303 -6H123Z",
    )
    p("T", 579, "M16 571L178 710H568L487 581L350 637V119L419 61L263 -9L189 46V625Z")
    p(
        "U",
        620,
        "M20 645L166 715L223 657V184L398 63V622L357 659L519 719L571 678V130L341 -6H229L68 90V609Z",
    )
    p(
        "V",
        592,
        "M13 648L166 715L223 652L313 112L426 580L377 641L492 718L575 653L391 78L204 -6L56 598Z",
    )
    p(
        "W",
        803,
        "M9 650L156 716L208 656L252 139L364 555L455 597L534 128L619 602L582 644L701 718L786 654"
        "L628 88L472 -6L391 343L313 74L141 -6L49 609Z",
    )
    p(
        "X",
        615,
        "M14 37L212 341L31 606L17 617L142 709L311 458L466 713L582 664L385 379L591 83"
        "L453 -6L269 274L109 -6Z",
    )
    p(
        "Y",
        593,
        "M11 637L156 716L212 658L320 365L422 590L382 646L489 718L581 652L360 271V107L428 58"
        "L279 -8L203 53V270L50 602Z",
    )
    p("Z", 566, "M19 573L194 712H552L243 127L441 164L544 89L406 -8L15 40L323 602Z")
    p(
        "ẞ",
        635,
        "M40 40V524L277 716L580 605L406 365L599 280V104L411 -7H257L326 91L431 56V238"
        "L288 311L401 537L200 642V93L240 69L110 -7Z",
    )
    # Split stems and crossing hairlines echo a broad pen lifted at the joint.
    for char, x, low, high in (
        ("A", 177, 16, 613),
        ("B", 155, 74, 599),
        ("D", 145, 72, 600),
        ("F", 147, 85, 595),
        ("H", 103, 78, 610),
        ("I", 127, 100, 610),
        ("J", 248, 113, 588),
        ("K", 106, 78, 583),
        ("L", 108, 116, 590),
        ("M", 109, 85, 591),
        ("N", 101, 89, 578),
        ("P", 148, 78, 603),
        ("R", 148, 78, 603),
        ("T", 232, 97, 621),
        ("U", 106, 122, 614),
        ("ẞ", 78, 80, 503),
    ):
        d.g = d.font[name(char)]
        d.shape((x, low), (x + 18, low + 40), (x + 18, high), (x, high - 34), hole=True)


def klause():
    d = Plate(1, 120, False)
    _broken_lowercase(d)
    _broken_capitals(d)
    p = d.form
    p("0", 554, "M44 111V534L254 719L513 602V173L305 -9Z", "M195 174L359 63V527L195 646Z")
    p("1", 554, "M89 524L299 713L358 673V143L446 88L336 -7H66L165 92H197V560Z")
    p(
        "2",
        554,
        "M18 45L340 407V570L193 637L184 485L48 528V582L226 718L490 605V440"
        "L161 117L413 174L527 88L396 -8Z",
    )
    p(
        "3",
        554,
        "M18 85L124 196L333 68V274L144 331L317 576L152 552L38 628L157 719H505"
        "L303 416L493 340V130L283 -9Z",
    )
    p(
        "4",
        554,
        "M25 151L277 702L374 609L132 211H292V348L440 431V244L525 271L490 160H440V62L290 -8V160Z",
    )
    p(
        "5",
        554,
        "M22 78L115 193L339 61V297L226 354L69 296V629L194 710H519L419 578H135"
        "V395L284 478L493 391V141L294 -9Z",
    )
    p(
        "6",
        554,
        "M37 114V470L303 716L494 660L399 552L269 637L187 539V356L307 430L510 348V132L303 -6Z",
        "M187 149L360 62V282L187 342Z",
    )
    p("7", 554, "M80 577L191 708H521L271 106L94 -9L322 591L144 526Z")
    p(
        "8",
        554,
        "M38 115V266L196 372L56 448V599L261 713L500 597V470L359 374L519 287V121L298 -6Z",
        "M192 491L350 400V559L192 650Z",
        "M191 151L366 66V254L191 351Z",
    )
    d.reflect("9", "6", height=710)
    _extra(d)
    return _finish(d, 500, 554, 0.95, 24, None, 22, broken=True)


def _lane(d, c, width, curve, pen, inline):
    path = _curve(curve)
    # Only extend free terminals. A square cap at a join would pierce the stem.
    sticks = list(path.contours)
    body = pathops.Path()
    for i, stick in enumerate(sticks):
        points = list(stick.points)
        closed = list(stick.verbs)[-1] == pathops.PathVerb.CLOSE
        if not closed:
            for index, other in ((0, 1), (-1, -2)):
                x, y = points[index]
                if not any(
                    j != i
                    and _stroke(
                        s, pen, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN
                    ).contains((x, y))
                    for j, s in enumerate(sticks)
                ):
                    dx, dy = x - points[other][0], y - points[other][1]
                    k = pen / 2 / hypot(dx, dy)
                    points[index] = x + dx * k, y + dy * k
        body.moveTo(*points[0])
        for pt in points[1:]:
            body.lineTo(*pt)
        if closed:
            body.close()
    outline = _stroke(body, pen, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN)
    if inline:
        line = _stroke(path, 29, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN)
        outline = _difference(outline, line)
    d.start(c, width)
    _replace(d.g, outline)


def _octagonal_numbers(d, pen, inline):
    for char, curve in enumerate(
        (
            "M109 159V551L217 632H390L498 551V159L390 78H217Z",
            "M142 486L313 632H362V78M174 78H499",
            "M111 514V550L199 632H409L494 550V434L112 178V78H495",
            "M105 539L202 632H403L493 549V443L408 362H246M408 362L501 275V165L413 78H207L105 163",
            "M304 630L96 262H519M396 462V78",
            "M491 632H122V386L209 416H406L493 342V158L403 78H202L106 143",
            "M446 632H239L111 525V305M111 305V167L210 78H401L494 166V302L407 385H225Z",
            "M108 557V632H510V557L255 85",
            "M220 359L118 441V558L210 632H397L488 558V441L387 359H220ZM220 359L106 276V164L201 78H406L502 164V276L387 359Z",
        )
    ):
        _lane(d, str(char), 608, curve, pen, inline)
    d.reflect("9", "6", height=710)


def _block_letters(d, inline):
    def g(c, width, curve, stroke=146):
        _lane(d, c, width, curve, stroke, inline)

    g("A", 646, "M102 91L270 635H369L544 91M146 233H498")
    g("B", 605, "M111 77V633H408L489 551V441L403 367H115M403 367L505 281V160L420 77H111")
    g("C", 613, "M504 508V556L409 633H218L108 542V168L218 77H409L504 154V202")
    g("D", 623, "M111 77V633H387L518 518V192L387 77Z")
    g("E", 552, "M457 633H111V77H457M111 359H398")
    g("F", 541, "M111 77V633H453M111 360H397")
    g("G", 619, "M491 526L389 633H222L108 528V174L222 77H414L511 166V333H346")
    g("H", 622, "M111 633V77M511 633V77M111 370H511")
    g("I", 353, "M97 633H256M176 633V77M97 77H256")
    g("J", 523, "M413 633V169L313 77H193L94 165")
    g("K", 606, "M111 633V77M115 286L473 628M293 432L492 91")
    g("L", 503, "M111 633V77H420")
    g("M", 788, "M111 77V633H150L395 256L637 633H677V77")
    g("N", 651, "M111 77V633H138L510 77H540V633")
    g("O", 657, "M108 189V521L238 633H419L549 521V189L419 77H238Z")
    g("P", 586, "M111 77V633H406L489 547V402L401 314H111")
    g("Q", 664, "M108 189V521L238 633H419L549 521V189L419 77H238ZM379 245L554 8")
    g("R", 613, "M111 77V633H410L497 548V418L411 333H111M342 333L494 91")
    g("S", 592, "M470 551L389 633H200L105 549V433L186 370L404 334L488 257V162L398 77H195L103 160")
    g("T", 544, "M92 633H452M272 633V77")
    g("U", 620, "M111 633V173L213 77H407L509 173V633")
    g("V", 618, "M106 618L266 77H352L512 618")
    g("W", 860, "M105 618L207 77H269L431 487L584 77H650L755 618")
    g("X", 609, "M120 618L486 92M489 618L122 92")
    g("Y", 593, "M124 618L297 349L469 618M297 349V77")
    g("Z", 566, "M111 633H457V570L106 140V77H460")
    g("ẞ", 629, "M111 77V528L225 633H397L489 537L331 365L518 258V163L418 77H331")
    bowl = "M407 357L326 452H194L100 371V151L189 74H321L407 151Z"
    g("a", 517, bowl + "M413 452V50", 127)
    g("b", 517, bowl + "M100 672V74", 127)
    d.reflect("d", "b")
    g("p", 517, bowl + "M100 452V-132", 127)
    d.reflect("q", "p")
    g("c", 483, "M387 371L305 452H192L100 371V151L188 74H306L387 146", 127)
    g("e", 511, "M387 120L335 74H187L100 154V371L190 452H321L410 381V274H100", 120)
    g("f", 365, "M141 74V597L218 672H295M48 450H286", 127)
    g("g", 517, bowl + "M407 452V-61L316 -133H174L113 -79", 127)
    g("h", 528, "M102 672V74M102 370L190 452H338L427 367V74", 127)
    g("n", 528, "M102 452V74M102 348L190 452H338L427 367V74", 127)
    d.reflect("u", "n", height=526)
    g("ı", 210, "M105 452V74", 127)
    g("ȷ", 267, "M171 452V-57L92 -130", 127)
    for c, base, x in (("i", "ı", 105), ("j", "ȷ", 171)):
        d.start(c, d.font[name(base)].width)
        d.copy(base)
        d.box(x - 63, 603, x + 63, 731)
    g("k", 508, "M102 672V74M103 186L379 432M247 308L404 85", 127)
    g("l", 283, "M102 672V147L179 74H207", 127)
    g("m", 771, "M102 452V74M102 348L189 452H296L386 370V74M386 369L475 452H580L669 369V74", 127)
    g("o", 519, "M100 153V371L190 452H330L419 371V153L330 74H190Z", 127)
    g("r", 383, "M102 452V74M102 291L239 452H304", 127)
    g(
        "s",
        468,
        "M357 407L314 452H153L95 399V325L149 282L318 246L374 198V126L316 74H147L97 118",
        108,
    )
    g("t", 372, "M143 597V146L218 74H297M46 452H292", 127)
    g("v", 498, "M93 442L216 74H280L403 442", 127)
    g("w", 712, "M93 442L180 74H220L354 321L488 74H532L619 442", 123)
    g("x", 483, "M104 442L377 84M377 442L104 84", 127)
    g("y", 503, "M101 441L239 91H276M404 439L245 -48L163 -132H95", 127)
    g("z", 455, "M96 452H357V402L95 123V74H360", 127)
    g("ß", 534, "M102 74V594L185 672H321L405 592V489L313 393L440 278V144L358 74H295", 127)


def rennbahn():
    d = Plate(1, 146, False)
    _block_letters(d, True)
    _octagonal_numbers(d, 146, True)
    _extra(d)
    return _finish(d, 520, 628, 1, 31, None, 45)


def _relief(path):
    # Connect each polygon edge to its shadow to form the side of the block.
    left, bottom, right, top = path.bounds
    height = top - bottom
    dx = min(47, (right - left) * 0.23, height * 0.069)
    dy = min(43, height * 0.068)
    sx = 1 - dx / (right - left)
    sy = 1 - dy / height
    front = path.transform(sx, 0, 0, sy, left * (1 - sx), top * (1 - sy))
    shell = front.transform()
    shell.addPath(front.transform(translateX=dx, translateY=-dy))
    for loop in front.contours:
        vertices = list(loop.points)
        for (x, y), (xx, yy) in zip(vertices, vertices[1:] + vertices[:1]):
            side = pathops.Path()
            side.moveTo(x, y)
            side.lineTo(xx, yy)
            side.lineTo(xx + dx, yy - dy)
            side.lineTo(x + dx, y - dy)
            side.close()
            side.clockwise = False
            shell.addPath(side)
    shell.simplify(fix_winding=True, clockwise=False)
    return _difference(shell, _inside(front, 26, pathops.LineJoin.MITER_JOIN))


def kiste():
    d = Plate(1, 151, False)
    _block_letters(d, False)
    _octagonal_numbers(d, 149, False)
    # Wide boxing, splayed terminals and a raised central bar for bottle labels.
    for char, width, curve in (
        ("C", 642, "M523 494L467 596L233 631L116 559V154L231 79L468 114L522 216"),
        ("L", 526, "M116 633V78H427V137"),
        ("U", 645, "M113 633V149L319 76L531 149V633"),
        ("O", 632, "M112 147V563L317 638L517 563V147L317 75Z"),
        ("S", 594, "M476 528L393 632L106 563V417L493 285V148L202 78L115 175"),
        ("K", 625, "M111 632V78M116 274L358 632H455M270 465L500 85"),
        ("E", 566, "M458 632H111V78H458M111 391H354"),
        ("F", 566, "M458 632H111V78M111 391H354"),
        ("T", 614, "M108 572V632H503V572M306 632V78"),
        ("0", 608, "M120 144V560L302 641L488 560V144L302 69Z"),
        ("5", 608, "M482 631H124V402H399L490 334V145L214 76L110 124"),
        ("c", 486, "M354 386L197 452L102 402V129L204 74L354 130"),
        ("o", 503, "M101 134V394L250 453L401 394V134L250 73Z"),
        ("u", 516, "M101 452V140L220 74L414 135M414 452V74"),
    ):
        del d.font[name(char)]
        _lane(d, char, width, curve, 167 if char.isupper() or char.isdecimal() else 143, False)
    for c in "ABe4":
        del d.font[name(c)]
    d.form(
        "A",
        649,
        "M19 48L179 710H465L630 48L441 -5L409 150H234L198 -5Z",
        "M252 290H388L349 554H294Z",
    )
    d.form(
        "B",
        638,
        "M29 0V710H451L599 629V439L510 381L610 319V94L470 0Z",
        "M202 445H382L423 470V548L382 575H202Z",
        "M202 135H387L435 163V276L389 303H202Z",
    )
    d.form(
        "e",
        518,
        "M22 95V432L143 520H376L497 432V202H171V131L218 97H319L363 136V156H497V93L377 0H142Z",
        "M171 298H350V387L301 418H219L171 387Z",
    )
    d.form("4", 604, "M18 137V253L211 710H372L185 278H337V412L486 470V278H580V137H486V0H337V137Z")
    _extra(d)
    return _finish(d, 520, 604, 0.91, 26, _relief, 42)


class _Rounded(Plate):
    """Expand common centre lines, with individual curves for each face."""

    def __init__(self, rounded):
        super().__init__(1, 148 if rounded else 137, rounded)
        if not rounded:
            self.cap = pathops.LineCap.SQUARE_CAP
            self.join = pathops.LineJoin.BEVEL_JOIN

    def path(self, curve, stroke=None):
        char = chr(self.g.unicode)
        width = self.stroke if char.isupper() or char.isdecimal() else self.stroke - 21
        if char in "esmß8":
            width -= 14
        _stroke(_curve(curve), stroke or width, self.cap, self.join).draw(self.g.getPen())

    def draw(self, drawings):
        gravur.capitals(self)
        gravur.lowercase(self)
        gravur.figures(self)
        for char, width, path in drawings:
            del self.font[name(char)]
            self.letter(char, width, path)
        for c, base, x in (("i", "ı", 117), ("j", "ȷ", 202)):
            del self.font[c]
            self.start(c, self.font[name(base)].width)
            self.copy(base)
            if self.cap == pathops.LineCap.ROUND_CAP:
                self.spot(x, 683, 137)
            else:
                self.shape((x - 89, 664), (x + 34, 759), (x + 89, 698), (x - 34, 607))
        _extra(self)


def _glint(path):
    core = _inside(path, 21)
    # A narrow highlight follows the upper and left-facing facets only.
    gleam = _difference(core, core.transform(translateX=26, translateY=-30))
    return _difference(path, gleam)


def glanz():
    d = _Rounded(False)
    d.draw(
        [
            ("A", 655, "M79 54L322 667L576 54M156 201H496"),
            (
                "B",
                589,
                "M103 37V673H297C522 673 536 444 305 444H103M305 444C585 444 604 37 317 37H103",
            ),
            ("C", 696, "M608 572C457 760 91 711 91 356C91 125 303 -41 523 62"),
            ("D", 672, "M105 37V673H184C682 673 724 37 184 37Z"),
            ("E", 540, "M452 674H91V290Q91 37 359 37H448M91 438H368"),
            ("F", 544, "M92 37V673H465M92 438H369"),
            ("G", 721, "M591 572C464 760 91 711 91 356C91 -61 631 -45 631 268V305H392"),
            ("H", 636, "M109 673V37M527 673V37M109 435H527"),
            ("I", 239, "M118 673V37"),
            ("J", 440, "M333 673V305Q333 37 77 37"),
            ("K", 611, "M104 673V37M138 451L459 669M234 516L493 51"),
            ("M", 820, "M85 45L201 669L412 365L616 669L734 45"),
            ("N", 651, "M105 37V673L545 37V673"),
            (
                "O",
                817,
                "M411 677C592 677 735 535 735 355C735 175 592 33 411 33C230 33 87 175 87 355C87 535 230 677 411 677Z",
            ),
            ("P", 583, "M103 37V673H301C576 673 561 360 321 360H194"),
            (
                "Q",
                822,
                "M411 677C592 677 735 535 735 355C735 175 592 33 411 33C230 33 87 175 87 355C87 535 230 677 411 677ZM449 229L714 -34",
            ),
            ("R", 611, "M103 37V673H301C576 673 561 360 321 360H213L498 43"),
            ("S", 489, "M414 673C149 673 327 37 76 37"),
            ("T", 605, "M83 673H522M303 673V37"),
            ("W", 891, "M96 668L261 37L444 384L628 37L795 668"),
            ("Z", 596, "M99 673H499L95 37H507"),
            (
                "a",
                541,
                "M123 387Q175 471 283 471Q446 471 446 290V37M446 281H245C23 281 29 37 245 37H321",
            ),
            ("c", 506, "M423 387C317 563 87 470 87 258C87 99 230 -18 388 62"),
            ("e", 559, "M445 77C264 -34 93 83 93 260C93 487 366 575 464 365L114 210"),
            ("k", 538, "M103 710V37M103 270L409 473M221 356L441 51"),
            ("m", 810, "M100 37V473L402 224L710 473V37"),
            (
                "o",
                630,
                "M93 254C93 378 190 477 312 477S534 378 534 254S436 31 312 31S93 130 93 254Z",
            ),
            ("r", 410, "M103 37V473M103 304Q129 474 339 474"),
            (
                "s",
                432,
                "M348 448C204 524 85 436 116 339C145 249 347 290 354 160C356 69 230 1 77 63",
            ),
            ("t", 431, "M161 675V202Q161 37 334 37M73 473H333"),
            ("1", 577, "M154 552L327 673V37"),
            ("2", 577, "M101 558C130 766 612 689 424 419L99 37H495"),
            ("4", 577, "M336 662L87 219H500M397 377V37"),
            (
                "6",
                577,
                "M418 666Q103 466 103 230Q103 31 290 31Q479 31 479 230Q479 426 298 426Q206 426 149 361",
            ),
            (
                "9",
                577,
                "M159 44Q474 244 474 480Q474 679 287 679Q98 679 98 480Q98 284 279 284Q371 284 428 349",
            ),
            ("7", 577, "M86 673H495L209 37"),
        ]
    )
    return _finish(d, 510, 596, 0.97, 37, _glint, 51)


def _sugar(path):
    return _difference(path, _inside(path, 33))


def konfekt():
    d = _Rounded(True)
    d.draw(
        [
            ("A", 716, "M82 40L357 673L634 40M157 220H553"),
            (
                "B",
                669,
                "M99 37V673H361C601 673 604 362 361 362H99M361 362C648 362 653 37 361 37H99",
            ),
            ("C", 707, "M567 625C345 777 87 617 87 355S345 -67 567 85"),
            ("D", 697, "M101 37V673H263C704 673 704 37 263 37Z"),
            ("E", 581, "M486 673H104V37H486M104 355H401"),
            ("F", 579, "M104 37V673H478M105 352H405"),
            ("G", 731, "M578 621C330 786 87 617 87 355C87 -58 654 -50 654 320H437"),
            ("I", 245, "M122 673V37"),
            ("J", 527, "M417 673V264Q417 37 200 37H79"),
            ("K", 634, "M109 673V37M112 305L528 673M239 416L548 37"),
            ("M", 876, "M102 37V673L438 243L774 673V37"),
            (
                "O",
                811,
                "M404 679C573 679 708 534 708 355S573 31 404 31S100 176 100 355S235 679 404 679Z",
            ),
            (
                "Q",
                811,
                "M404 679C583 679 728 534 728 355S583 31 404 31S80 176 80 355S225 679 404 679ZM510 218L728 3",
            ),
            (
                "S",
                561,
                "M439 614C291 755 89 639 89 521C89 404 164 390 279 353C404 313 463 277 463 193C463 22 230 -17 99 100",
            ),
            ("U", 705, "M103 673V275C103 -45 602 -45 602 275V673"),
            ("W", 904, "M81 673L237 37L452 443L667 37L823 673"),
            (
                "a",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM525 472V37",
            ),
            (
                "b",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM86 701V37",
            ),
            (
                "d",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM525 701V37",
            ),
            (
                "p",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM86 473V-180",
            ),
            (
                "q",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM525 473V-180",
            ),
            ("c", 533, "M427 438C268 551 85 425 85 255S268 -41 427 72"),
            ("e", 608, "M441 77C281 -41 85 71 85 255C85 539 511 573 511 274H87"),
            ("f", 409, "M138 37V559Q138 704 284 704H346M66 474H330"),
            (
                "g",
                616,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255ZM525 473V21Q525 -186 305 -186Q166 -186 120 -113",
            ),
            ("k", 540, "M109 710V37M109 217L430 473M226 312L460 37"),
            (
                "m",
                825,
                "M107 37V473M107 310C107 537 412 537 412 310V37M412 310C412 537 718 537 718 310V37",
            ),
            (
                "o",
                611,
                "M525 255C525 379 426 480 306 480S86 379 86 255S184 30 306 30S525 131 525 255Z",
            ),
            ("s", 481, "M384 431C311 504 98 495 98 375C98 242 392 290 392 144C392 21 191 -6 89 79"),
            ("t", 410, "M131 666V199Q131 35 299 35H335M61 473H325"),
            ("u", 594, "M103 473V220C103 -29 491 -29 491 220V473"),
            ("0", 577, "M99 448C99 764 478 764 478 448V259C478 -56 99 -56 99 259Z"),
            ("1", 577, "M102 519L298 673V37M123 37H470"),
            (
                "3",
                577,
                "M132 610C236 734 466 668 466 526Q466 372 276 372Q482 372 482 206C482 39 230 -36 104 117",
            ),
            ("7", 577, "M86 673H495L209 37"),
        ]
    )
    return _finish(d, 530, 650, 0.954, 32, _sugar, 58)


def _screen(path):
    # A staggered grid of eight-sided holes stops short of the counters and edges.
    core = _inside(path, 52)
    left, bottom, right, top = path.bounds
    result = path.transform()
    for row in range(ceil(bottom / 53), floor(top / 53) + 1):
        y = row * 53 + 7
        offset = round((left + right) / 2) + 37 * (row % 2)
        for i in range(ceil((left - offset) / 74), floor((right - offset) / 74) + 1):
            x = offset + 74 * i
            if core.contains((x, y)):
                result.moveTo(x - 9, y + 22)
                for dx, dy in (
                    (9, 22),
                    (22, 9),
                    (22, -9),
                    (9, -22),
                    (-9, -22),
                    (-22, -9),
                    (-22, 9),
                ):
                    result.lineTo(x + dx, y + dy)
                result.close()
    return result


def elfmeter():
    d = Plate(1, 182, False)
    blitzlicht.capitals(d)
    blitzlicht.lowercase(d)
    blitzlicht.numbers(d)
    p = d.form
    # Deep rectangular counters and the flat shoulders of a sports masthead.
    for char in "fuwnomhicdbrtWUFEOH0":
        del d.font[name(char)]
    p("f", 475, "M35 0V610Q35 747 192 747H455V584H339Q289 584 289 547V498H424V340H289V0Z")
    p(
        "u",
        617,
        "M25 550H261V229Q261 174 308 174Q356 174 356 229V550H592V0H376L367 59"
        "Q318 -8 204 -8Q25 -8 25 161Z",
    )
    d.reflect("n", "u", height=550)
    d.start("h", 617)
    d.copy("n")
    d.box(25, 479, 261, 741)
    p("w", 886, "M10 550H243L280 250L339 550H549L606 250L645 550H876L752 0H529L441 236L361 0H132Z")
    p("o", 630, slot(20, -8, 610, 558, 205), slot(259, 124, 371, 426, 55))
    p(
        "m",
        856,
        "M25 0V550H228L242 489Q279 558 385 558Q470 558 512 492Q551 558 667 558"
        "Q831 558 831 374V0H621V336Q621 389 581 389Q535 389 535 336V0H324V336"
        "Q324 389 282 389Q239 389 239 336V0Z",
    )
    p("i", 303, "M25 0V550H278V0Z")
    d.box(25, 590, 278, 755)
    p(
        "c",
        597,
        "M579 325H348V369Q348 423 304 423Q253 423 253 369V183Q253 128 304 128"
        "Q348 128 348 183V229H579Q579 -8 365 -8H221Q20 -8 20 191V352Q20 558 228 558H364"
        "Q579 558 579 325Z",
    )
    p(
        "b",
        628,
        "M25 0V748H260V507Q313 558 421 558Q607 558 607 377V170Q607 -8 430 -8Q302 -8 251 54L243 0Z",
        slot(260, 143, 373, 408, 53),
    )
    d.reflect("d", "b")
    p("r", 441, "M25 0V550H241L254 457Q293 558 420 558V330H346Q260 330 260 231V0Z")
    p(
        "t",
        480,
        "M79 682H310V550H451V393H310V230Q310 169 373 169H451V0H252Q79 0 79 175V393H16V550H79Z",
    )
    p("W", 947, "M15 710H265L310 287L385 710H569L639 287L690 710H932L797 0H554L475 339L390 0H146Z")
    p(
        "U",
        686,
        "M25 710H270V244Q270 172 343 172Q416 172 416 244V710H661V214Q661 -6 424 -6H262"
        "Q25 -6 25 214Z",
    )
    p("F", 596, "M27 0V710H569V527H276V394H517V227H276V0Z")
    p("E", 615, "M27 0V710H589V537H272V430H540V279H272V173H589V0Z")
    p("O", 702, slot(20, -8, 682, 718, 240), slot(273, 159, 429, 551, 73))
    p("H", 687, "M28 0V710H275V463H412V710H659V0H412V281H275V0Z")
    p("0", 630, slot(25, -8, 605, 718, 195), slot(254, 129, 376, 581, 58))
    _extra(d)
    return _finish(d, 550, 698, 1.15, 20, _screen, 54)

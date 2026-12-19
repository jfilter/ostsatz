"""An ultra-black poster face with arch-shaped capitals and short, open cuts."""

import unicodedata

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

from draw import Drawing, name
from draw import master as wegweiser


class Poster(Drawing):
    """Every path describes a single closed contour in font coordinates."""

    def path(self, curve, hole=False):
        recording = RecordingPen()
        parse_path(curve, recording)
        area = AreaPen()
        recording.replay(area)
        pen = RoundingPen(self.g.getPen())
        recording.replay(ReverseContourPen(pen) if (area.value < 0) != hole else pen)

    def form(self, c, advance, outside, *counters):
        self.start(c, advance)
        self.path(outside)
        for counter in counters:
            self.path(counter, hole=True)

    def slit(self, x, low, high, width=48):
        self.oval(x - width / 2, low, x + width / 2, high, True, 0.83)

    def lower(self):
        make = self.form
        # Round bodies keep a small vertical glint of light.
        self.start("o", 580)
        self.oval(12, -10, 568, 554, k=0.59)
        self.slit(290, 178, 366, 54)
        make(
            "a",
            581,
            "M562 544V0H316L307 60C281 12 249 -10 198 -10C87 -10 12 91 12 249C12 444 116 544 300 544Z",
        )
        self.slit(284, 165, 354, 53)
        make(
            "b",
            583,
            "M20 742H278V498C299 537 338 554 384 554C503 554 571 438 571 281C571 102 469 -9 295 -9C112 -9 20 85 20 253Z",
        )
        self.slit(302, 169, 362, 52)
        self.start("d", 583)
        self.copy("b", 583, 0, -1, 1)
        self.start("p", 583)
        self.copy("b", 0, 544, 1, -1)
        self.start("q", 583)
        self.copy("b", 583, 544, -1, -1)
        make(
            "c",
            520,
            "M512 291H300V327C300 350 293 365 277 365C256 365 248 348 248 273C248 196 256 178 277 178C293 178 300 193 300 216V246H512C510 79 422 -10 268 -10C100 -10 12 96 12 271C12 456 107 554 271 554C430 554 512 455 512 291Z",
        )
        make(
            "e",
            561,
            "M549 234H251V204C251 163 257 145 280 145C297 145 306 157 307 191H546C532 59 432 -10 277 -10C113 -10 12 89 12 267C12 446 112 554 286 554C451 554 549 446 549 274Z",
            "M250 315H310C310 377 303 398 280 398C257 398 250 377 250 315Z",
        )
        make(
            "g",
            580,
            "M560 544V68C560 -123 468 -211 274 -211C114 -211 35 -140 17 -16H258C262 -42 270 -57 288 -57C308 -57 314 -41 314 -7V81C287 39 254 18 204 18C83 18 12 123 12 267C12 446 114 544 298 544Z",
        )
        self.slit(285, 177, 362, 52)
        make(
            "n",
            580,
            "M20 0V544H267L274 483C296 527 345 554 399 554C506 554 560 485 560 371V0H314V306C314 338 310 352 290 352C271 352 267 338 267 306V0Z",
        )
        self.start("h", 580)
        self.copy("n")
        self.box(20, 501, 267, 742)
        self.start("u", 580)
        self.copy("n", 580, 544, -1, -1)
        make(
            "m",
            845,
            "M20 0V544H250L257 481C282 527 320 554 377 554C440 554 479 528 503 480C532 531 577 554 636 554C753 554 825 493 825 364V0H585V304C585 338 579 352 562 352C545 352 539 338 539 304V0H306V304C306 338 300 352 283 352C266 352 260 338 260 304V0Z",
        )
        make(
            "r",
            441,
            "M20 0V544H257L264 447C285 521 335 554 431 554V292H365C301 292 273 265 273 196V0Z",
        )
        make(
            "f",
            397,
            "M54 0V334H6V544H54C59 680 143 747 307 747H392V588H342C316 588 305 578 305 555V544H392V334H305V0Z",
        )
        make(
            "t",
            417,
            "M57 685H304V544H406V334H304V264C304 223 318 207 362 207H405V0H291C125 0 57 74 57 229V334H7V544H57Z",
        )
        self.start("l", 296)
        self.box(20, 0, 276, 742)
        self.start("dotlessi", 296)
        self.g.unicode = ord("ı")
        self.box(20, 0, 276, 544)
        self.start("i", 296)
        self.copy("dotlessi")
        self.oval(20, 579, 276, 750, k=0.78)
        self.start("dotlessj", 341)
        self.g.unicode = ord("ȷ")
        self.path("M65 544H321V30C321 -143 239 -203 66 -203H4V-9H21C53 -9 65 4 65 38Z")
        self.start("j", 341)
        self.copy("dotlessj")
        self.oval(65, 579, 321, 750, k=0.78)
        make("k", 578, "M20 0V742H259V331L318 544H570L452 294L575 0H319L259 230V0Z")
        make(
            "s",
            493,
            "M29 0V182H181C197 182 203 186 203 197C203 215 160 219 117 237C47 267 13 311 13 387C13 486 82 544 231 544H456V368H314C299 368 294 364 294 354C294 337 335 333 384 309C449 278 481 240 481 167C481 50 402 0 272 0Z",
        )
        make("v", 571, "M3 544H252L285 188L318 544H568L464 0H107Z")
        make(
            "w",
            808,
            "M4 544H238L258 189L282 544H526L550 189L570 544H804L734 0H440L404 266L368 0H74Z",
        )
        make(
            "x",
            578,
            "M3 544H262L289 389L316 544H575L462 281L576 0H314L289 166L264 0H2L116 281Z",
        )
        make(
            "y",
            581,
            "M18 544H264V235C264 206 272 195 289 195C307 195 313 207 313 235V544H561V76C561 -144 456 -203 280 -203H44V-41H235C293 -41 313 -22 313 20V72C283 21 242 0 178 0C70 0 18 67 18 192Z",
        )
        make("z", 511, "M16 544H496V386L341 194H497V0H13V161L169 351H16Z")

    def caps(self):
        make = self.form
        make(
            "A",
            664,
            "M20 0V407C20 616 131 722 332 722C533 722 644 616 644 407V0H361V151H303V0Z",
            "M303 332H361V458C361 495 354 510 332 510C310 510 303 495 303 458Z",
        )
        make(
            "B",
            648,
            "M23 710H398C553 710 622 652 622 532C622 443 584 397 502 373C598 359 636 300 636 202C636 75 555 0 408 0H23Z",
            "M293 537V416H305C341 416 353 438 353 475C353 516 341 537 305 537Z",
            "M293 295V170H310C346 170 359 193 359 233C359 274 344 295 310 295Z",
        )
        make(
            "C",
            643,
            "M631 386H349V448C349 487 341 505 320 505C293 505 288 473 288 355C288 234 293 204 320 204C341 204 349 221 349 264V329H631C631 106 529 -12 323 -12C118 -12 12 113 12 355C12 596 117 722 325 722C520 722 631 621 631 386Z",
        )
        make(
            "D",
            666,
            "M23 710H298C535 710 654 604 654 363C654 117 544 0 313 0H23Z",
            "M300 498V212H310C354 212 367 235 367 355C367 473 354 498 310 498Z",
        )
        make("E", 564, "M23 710H546V496H297V448H526V264H297V214H550V0H23Z")
        make("F", 562, "M23 710H549V479H305V424H519V204H305V0H23Z")
        make(
            "G",
            672,
            "M656 419H355V461C355 493 348 513 326 513C297 513 291 483 291 354C291 219 297 186 328 186C349 186 359 206 359 238V252H323V367H655V0H406L397 62C369 16 314 -12 246 -12C106 -12 12 117 12 341C12 592 132 722 338 722C553 722 653 609 656 419Z",
        )
        make("H", 659, "M23 0V710H299V474H360V710H636V0H360V234H299V0Z")
        self.start("I", 332)
        self.box(22, 0, 310, 710)
        make(
            "J",
            526,
            "M12 246H129C207 246 220 261 220 344V710H505V283C505 82 405 0 209 0H12Z",
        )
        make("K", 669, "M23 0V710H292V425L382 710H665L515 388L667 0H375L292 312V0Z")
        make("L", 535, "M23 710H310V240H525V0H23Z")
        make("M", 909, "M23 0V710H386L454 380L523 710H886V0H638V398L563 0H345L271 398V0Z")
        make("N", 678, "M23 0V710H276L408 380V710H655V0H402L270 331V0Z")
        self.start("O", 676)
        self.oval(12, -12, 664, 722, k=0.67)
        self.slit(338, 196, 514, 65)
        make(
            "P",
            637,
            "M23 0V710H337C535 710 626 636 626 458C626 289 533 207 336 207H305V0Z",
            "M295 522V396H309C343 396 361 410 361 461C361 509 343 522 309 522Z",
        )
        self.start("Q", 686)
        self.copy("O")
        self.path("M313 200H541L684 -78H383Z")
        make(
            "R",
            665,
            "M23 0V710H353C546 710 625 644 625 482C625 385 590 323 520 293L662 0H366L299 243V0Z",
            "M294 527V390H307C343 390 362 404 362 460C362 509 343 527 307 527Z",
        )
        make(
            "S",
            576,
            "M32 0V230H209C231 230 239 236 239 250C239 270 212 270 131 308C48 349 13 410 13 499C13 638 111 710 270 710H541V484H378C355 484 349 478 349 465C349 441 412 429 459 403C531 365 564 309 564 218C564 64 458 0 319 0Z",
        )
        make("T", 590, "M9 710H581V458H437V0H153V458H9Z")
        make(
            "U",
            664,
            "M20 710H302V274C302 229 309 213 332 213C355 213 362 229 362 274V710H644V298C644 91 538 -12 332 -12C126 -12 20 91 20 298Z",
        )
        make("V", 659, "M2 710H288L330 260L371 710H657L525 0H134Z")
        make(
            "W",
            953,
            "M2 710H274L300 262L336 710H617L653 262L679 710H951L851 0H522L476 312L431 0H102Z",
        )
        make(
            "X",
            665,
            "M5 710H298L332 511L367 710H660L528 366L662 0H364L332 213L301 0H3L137 366Z",
        )
        make("Y", 644, "M2 710H288L322 441L357 710H642L466 247V0H178V247Z")
        make("Z", 602, "M17 710H584V511L370 228H588V0H14V198L226 484H17Z")
        make(
            "ß",
            632,
            "M20 0V472C20 652 124 749 317 749C499 749 591 671 591 528C591 449 559 396 500 368C583 339 620 288 620 196C620 63 545 0 411 0H304V185H319C348 185 360 199 360 227C360 258 348 272 319 272H304V444H315C337 444 347 467 347 502C347 550 337 566 312 566C286 566 278 547 278 504V0Z",
        )
        make(
            "ẞ",
            718,
            "M22 0V439C22 623 119 710 314 710H566L686 539L562 383C665 350 704 287 704 202C704 73 624 0 485 0H349V190H371C400 190 420 203 420 228C420 259 400 277 371 277H349V392L419 501H357C317 501 300 484 300 437V0Z",
        )

    def figures(self):
        make = self.form
        self.start("0", 620)
        self.oval(13, -11, 607, 721, k=0.73)
        self.slit(310, 169, 541, 65)
        make("1", 620, "M62 404V615L237 710H497V213H582V0H39V213H208V452Z")
        make(
            "2",
            620,
            "M23 0V198L266 411C296 438 310 458 310 482C310 506 299 519 278 519H39V710H365C520 710 601 642 601 514C601 415 551 339 382 227H600V0Z",
        )
        make(
            "3",
            620,
            "M32 0V197H257C291 197 306 208 306 231C306 256 290 266 258 266H95V444H257C291 444 300 455 300 478C300 500 288 514 254 514H37V710H347C524 710 589 654 589 531C589 449 558 390 473 369C560 352 604 288 604 199C604 70 516 0 367 0Z",
        )
        make(
            "4",
            620,
            "M9 115V297L132 710H405L260 322H302L362 472H559V322H611V115H559V0H296V115Z",
        )
        make(
            "5",
            620,
            "M32 0V206H269C304 206 322 216 322 244C322 269 304 280 269 280H23V710H577V506H265V461H334C525 461 603 383 603 238C603 88 521 0 348 0Z",
        )
        make(
            "6",
            620,
            "M565 710V496H386C304 496 278 476 278 418V409C303 441 344 460 402 460C531 460 607 384 607 242C607 84 505 -12 309 -12C99 -12 13 94 13 304C13 612 124 710 359 710Z",
        )
        self.slit(309, 149, 300, 63)
        make("7", 620, "M19 710H602V529L408 0H107L311 482H19Z")
        make(
            "8",
            620,
            "M17 204C17 293 57 350 132 368C70 390 39 438 39 515C39 644 136 722 310 722C484 722 581 644 581 515C581 438 550 390 488 368C563 350 603 293 603 204C603 61 492 -12 310 -12C128 -12 17 61 17 204Z",
        )
        self.slit(310, 431, 554, 61)
        self.slit(310, 153, 287, 65)
        self.start("9", 620)
        self.copy("6", 620, 710, -1, -1)

    def punctuation(self):
        self.start(".", 279)
        self.oval(15, -7, 264, 224, k=0.67)
        self.form(
            ",",
            279,
            "M21 -129L88 8C35 24 15 62 15 114C15 185 63 224 140 224C225 224 264 178 264 94C264 33 233 -54 172 -129Z",
        )
        for char, base in ((":", "."), (";", ",")):
            self.start(char, 279)
            self.copy(base)
            self.copy(".", 0, 320)
        self.form("!", 312, "M14 710H298L259 262H53Z")
        self.copy(".", 16)
        self.form(
            "?",
            524,
            "M80 262V372L203 465C222 479 218 505 194 505H24V710H318C451 710 512 646 512 537C512 430 422 389 366 330L343 262Z",
        )
        self.copy(".", 70)
        for char, base in (("¡", "!"), ("¿", "?")):
            width = self.font[name(base)].width
            self.start(char, width)
            self.copy(base, width, 546, -1, -1)
        for char, width in (
            ("-", 394),
            ("‐", 394),
            ("‑", 394),
            ("\u00ad", 394),
            ("–", 549),
            ("—", 908),
            ("−", 586),
        ):
            self.start(char, width)
            self.box(22, 195, width - 22, 380)
        self.start("…", 821)
        for x in (0, 271, 542):
            self.copy(".", x)
        self.start("·", 281)
        self.copy(".", 1, 163)
        self.start("•", 398)
        self.oval(18, 103, 380, 465)
        self.start("+", 570)
        self.box(16, 190, 554, 358)
        self.box(196, 5, 374, 543)
        self.start("=", 573)
        self.box(19, 311, 554, 458)
        self.box(19, 97, 554, 244)
        self.form("'", 206, "M12 710H194L173 434H33Z")
        self.start('"', 405)
        self.copy("'")
        self.copy("'", 199)
        self.form(
            "’",
            237,
            "M22 376L67 511C27 529 14 557 14 612C14 679 49 719 119 719C194 719 223 680 223 617C223 540 192 452 145 376Z",
        )
        self.start("‘", 237)
        self.copy("’", 237, 1095, -1, -1)
        self.start("‚", 237)
        self.copy("’", 0, -487)
        for char, base in (("„", "‚"), ("“", "‘"), ("”", "’")):
            self.start(char, 462)
            self.copy(base)
            self.copy(base, 225)
        self.form(
            "€",
            659,
            "M645 711V495H458C416 495 391 484 378 454H547V377H368V331H547V254H378C389 224 415 213 458 213H645V0H419C237 0 136 72 105 254H11V331H97V377H11V454H105C132 626 249 711 419 711Z",
        )

    def signs(self):
        self.start("_", 555)
        self.box(9, -175, 546, -30)
        self.form(
            "~",
            600,
            "M18 127C29 302 82 403 185 403C260 403 340 333 379 333C402 333 417 357 421 410H581C571 208 514 131 421 131C350 131 270 202 220 202C200 202 183 182 181 127Z",
        )
        self.form("/", 496, "M7 -90L255 757H489L240 -90Z")
        self.start("\\", 496)
        self.copy("/", 496, 0, -1, 1)
        self.start("|", 270)
        self.box(39, -117, 231, 767)
        self.form(
            "(",
            407,
            "M406 809C308 621 270 474 270 306C270 126 316 5 406 -191H165C64 -52 14 92 14 306C14 525 64 663 165 809Z",
        )
        self.form("[", 415, "M29 810H397V607H284V8H397V-190H29Z")
        self.form("<", 556, "M23 171V388L534 568V345L285 279L534 211V-9Z")
        for char, base, width in ((")", "(", 407), ("]", "[", 415), (">", "<", 556)):
            self.start(char, width)
            self.copy(base, width, 0, -1, 1)
        self.form(
            "*",
            504,
            "M180 729H324L312 588L442 646L486 512L345 482L443 381L325 299L252 416L179 299L61 381L159 482L18 512L62 646L192 588Z",
        )
        self.start("#", 738)
        for x in (94, 358):
            self.path(f"M{x} 0H{x + 142}L{x + 265} 710H{x + 123}Z")
        self.box(47, 405, 726, 541)
        self.box(12, 173, 691, 309)
        self.form(
            "&",
            678,
            "M664 0H424L398 33C364 8 302 -11 226 -11C97 -11 12 58 12 184C12 266 48 324 122 365C75 418 58 455 58 517C58 650 158 721 310 721C456 721 548 659 548 549C548 474 516 427 433 378L493 306L540 398H675L594 172Z",
            "M278 243C248 219 246 178 269 153C293 126 329 131 344 152Z",
            "M327 482C369 517 355 570 318 570C284 570 271 532 327 482Z",
        )
        self.start("%", 810)
        self.path("M160 0L502 710H650L308 0Z")
        for x, y in ((191, 535), (619, 175)):
            self.oval(x - 174, y - 186, x + 174, y + 186, k=0.63)
            self.slit(x, y - 79, y + 79, 48)
        self.start("$", 576)
        self.copy("S")
        self.box(239, 593, 346, 802)
        self.box(239, -92, 346, 102)
        self.start("×", 608)
        self.bar(101, 475, 507, 69, 178)
        self.bar(101, 69, 507, 475, 178)
        self.start("÷", 570)
        self.box(16, 190, 554, 358)
        for y in (57, 491):
            self.dot(285, y, 174)
        self.form("→", 863, "M21 379H409L298 589H544L849 279L544 -31H298L409 176H21Z")
        self.start("←", 863)
        self.copy("→", 863, 0, -1, 1)
        self.form("↑", 693, "M243 -43V334L36 224V461L347 763L657 461V224L448 334V-43Z")
        self.start("↓", 693)
        self.copy("↑", 0, 720, 1, -1)

    def extra_letters(self):
        for char, base, width in (("ø", "o", 580), ("Ø", "O", 676)):
            self.start(char, width)
            self.copy(base)
            self.bar(64, -24, width - 64, 568 if char == "ø" else 733, 52)
        self.start("Ð", 762)
        self.copy("D", 96)
        self.box(15, 299, 425, 411)
        self.start("þ", 583)
        self.copy("b")
        self.box(20, -189, 278, 245)
        self.start("Þ", 637)
        self.copy("P", 0, -103)
        self.box(23, 0, 305, 710)
        for contour in self.g.contours[:1]:
            for point in contour:
                point.y = max(point.y, 0)
        self.start("ð", 580)
        self.copy("o")
        self.path("M85 694L249 752C471 633 568 483 568 273H402C402 442 252 588 85 694Z")
        self.bar(176, 556, 438, 758, 77)
        for char, base, width in (
            ("Œ", "O", 941),
            ("Æ", "A", 932),
            ("æ", "a", 859),
            ("œ", "o", 856),
        ):
            self.start(char, width)
            self.copy(base)
            self.copy("E" if char.isupper() else "e", width - (564 if char.isupper() else 561))
        self.start("Ł", 593)
        self.copy("L", 58)
        self.bar(28, 281, 429, 509, 109)
        self.start("ł", 382)
        self.copy("l", 43)
        self.bar(26, 281, 356, 483, 93)

    def finish(self):
        source = wegweiser(1)
        for char, width in (
            (" ", 211),
            ("\u00a0", 211),
            ("\u2009", 133),
            ("\u202f", 133),
        ):
            self.start(char, width)
        self.start("¨", 376)
        for x in (94, 282):
            self.oval(x - 72, 591, x + 72, 733, k=0.76)
        marks = {
            "0300": "`",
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
        for glyph in source:
            if glyph.name in self.font:
                continue
            c = chr(glyph.unicode) if glyph.unicode else glyph.name
            bits = unicodedata.decomposition(c).split() if glyph.unicode else []
            if len(bits) != 2 or bits[1] not in marks:
                self.font.addGlyph(glyph)
                continue
            base = chr(int(bits[0], 16))
            accent = marks[bits[1]]
            if c in "Ľľ":
                width = self.font[base].width
                self.start(c, width + (152 if c == "ľ" else 0))
                self.copy(base)
                left = 308 if c == "ľ" else 350
                self.shape((left, 742), (left + 133, 742), (left + 91, 550), (left + 4, 550))
                continue
            width = self.font[base].width
            self.start(c, width)
            self.copy("dotlessi" if base == "i" else base)
            mark = self.font[name(accent)] if accent == "¨" else source[name(accent)]
            high = base.isupper() or base == "l"
            center = 166 if base == "L" else width / 2
            scale = min(1, (width - 16) / mark.width)
            if base == "L":
                scale = min(scale, 0.84)
            dy = 0 if accent == "¸" else 191 if high else 17
            mark.draw(
                TransformPen(
                    RoundingPen(self.g.getPen()),
                    (scale, 0, 0, 1, center - scale * mark.width / 2, dy),
                )
            )

    def spacing(self):
        # Leave a fine seam even where two pointed corners meet.
        for glyph in self.font:
            bounds = glyph.getBounds(self.font.layers.defaultLayer)
            if not bounds or glyph.unicode in range(48, 58):
                continue
            left = max(0, 15 - int(bounds.xMin))
            right = max(0, 15 + round(bounds.xMax) - glyph.width)
            if left:
                glyph.move((left, 0))
            glyph.width += left + right
        pairs = [
            ("T", "aoceg", -39),
            ("T", "qp", -29),
            ("V", ".,", -35),
            ("VWY", "oec", -22),
            ("YT", ".,", -80),
            ("L", "TVWY", -61),
            ("L", "vw", -36),
            ("FP", ".,", -62),
            ("F", "oce", -11),
            ("r", ".,", -48),
            ("vw", ".,", -38),
        ]
        for lefts, rights, value in pairs:
            for a in lefts:
                for b in rights:
                    self.font.kerning[name(a), name(b)] = value


def master():
    poster = Poster(1)
    poster.lower()
    poster.caps()
    poster.figures()
    poster.punctuation()
    poster.signs()
    poster.extra_letters()
    poster.finish()
    poster.spacing()
    return poster.font

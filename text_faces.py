"""Two text designs sharing punctuation, accents and drawing tools with Wegweiser."""

from draw import Drawing, name, populate


class TextDrawing(Drawing):
    def redraw(self, char, width):
        self.g = self.font[name(char)]
        self.g.clearContours()
        self.g.width = width


class Register(TextDrawing):
    """High lowercase, diagonal joins and narrow, tabular figures."""

    def __init__(self):
        super().__init__(0.32)
        self.w = 104
        self.h = 74

    def dot(self, x, y, size):
        self.oval(x - size / 2, y - size * 0.42, x + size / 2, y + size * 0.42, k=0.93)

    def ring(self, l, b, r, a, w, h):
        self.oval(l, b, r, a, k=0.724)
        self.oval(l + w, b + h, r - w, a - h, True, 0.682)

    def lower(self):
        super().lower()
        p = self.shape
        self.redraw("a", 518)
        p(
            (58, 403),
            (118, 496, 201, 522, 297, 522),
            (401, 522, 456, 469, 456, 354),
            (456, 0),
            (360, 0),
            (355, 63),
            (314, 18, 262, -10, 194, -10),
            (95, -10, 34, 41, 34, 134),
            (34, 217, 72, 261, 175, 292),
            (353, 348),
            (353, 360),
            (353, 419, 329, 446, 273, 446),
            (199, 446, 155, 426, 110, 374),
        )
        p(
            (353, 275),
            (209, 228),
            (154, 210, 137, 186, 137, 143),
            (137, 91, 165, 65, 215, 65),
            (265, 65, 314, 93, 353, 136),
            hole=True,
        )
        self.redraw("e", 504)
        p(
            (465, 261),
            (139, 191),
            (146, 96, 185, 63, 269, 63),
            (332, 63, 385, 90, 423, 117),
            (456, 54),
            (403, 11, 330, -10, 257, -10),
            (103, -10, 34, 68, 34, 251),
            (34, 438, 100, 522, 256, 522),
            (414, 522, 465, 447, 465, 287),
        )
        p(
            (137, 262),
            (366, 311),
            (365, 410, 336, 451, 256, 451),
            (169, 451, 137, 396, 137, 262),
            hole=True,
        )
        self.redraw("g", 533)
        p(
            (374, 510),
            (472, 510),
            (472, -38),
            (472, -158, 417, -213, 256, -213),
            (174, -213, 101, -195, 58, -164),
            (90, -97),
            (140, -123, 197, -140, 252, -140),
            (342, -140, 369, -111, 369, -40),
            (369, 83),
            (315, 34, 270, 18, 205, 18),
            (82, 18, 35, 103, 35, 262),
            (35, 428, 86, 522, 219, 522),
            (281, 522, 324, 508, 369, 466),
        )
        p(
            (369, 387),
            (342, 417, 301, 447, 247, 447),
            (166, 447, 139, 407, 139, 268),
            (139, 131, 164, 97, 240, 97),
            (281, 97, 325, 121, 369, 168),
            hole=True,
        )
        self.redraw("r", 351)
        p(
            (65, 0),
            (65, 510),
            (157, 510),
            (164, 418),
            (211, 480, 264, 514, 339, 524),
            (339, 419),
            (262, 414, 205, 380, 169, 326),
            (169, 0),
        )
        self.redraw("l", 259)
        p(
            (65, 735),
            (169, 735),
            (169, 129),
            (169, 82, 188, 71, 235, 71),
            (235, 0),
            (111, -14, 65, 12, 65, 119),
        )
        self.redraw("t", 350)
        p(
            (98, 618),
            (202, 662),
            (202, 510),
            (326, 510),
            (326, 437),
            (202, 437),
            (202, 134),
            (202, 74, 225, 60, 322, 82),
            (322, 9),
            (175, -36, 98, -2, 98, 129),
            (98, 437),
            (16, 437),
            (16, 510),
            (98, 510),
        )

    def caps(self):
        super().caps()
        self.redraw("I", 365)
        self.box(126, 0, 238, 710)
        self.box(40, 0, 324, 79)
        self.box(40, 631, 324, 710)
        self.redraw("O", 688)
        self.ring(47, -11, 641, 721, 112, 80)
        self.redraw("Q", 688)
        self.copy("O")
        self.bar(357, 182, 655, -64, 85)
        self.redraw("J", 468)
        self.shape(
            (70, 710),
            (393, 710),
            (393, 180),
            (393, 50, 341, -12, 201, -12),
            (134, -12, 76, 1, 29, 25),
            (55, 101),
            (97, 80, 138, 69, 183, 69),
            (258, 69, 281, 93, 281, 173),
            (281, 631),
            (70, 631),
        )

    def numbers(self):
        super().numbers()
        self.redraw("0", 568)
        self.ring(47, -11, 521, 721, 105, 78)
        self.redraw("1", 568)
        self.shape(
            (63, 565),
            (300, 710),
            (376, 710),
            (376, 80),
            (519, 80),
            (519, 0),
            (74, 0),
            (74, 80),
            (268, 80),
            (268, 594),
            (63, 471),
        )
        self.redraw("4", 568)
        self.shape(
            (25, 169),
            (25, 245),
            (265, 710),
            (379, 710),
            (132, 249),
            (357, 249),
            (357, 425),
            (461, 425),
            (461, 249),
            (546, 249),
            (546, 169),
            (461, 169),
            (461, 0),
            (357, 0),
            (357, 169),
        )


def register():
    font = populate(Register())

    # Raise the lowercase independently of the caps and diacritics.
    def lift(y):
        if y < 0:
            return y * 0.92
        if y <= 521:
            return y * 1.075
        if y <= 765:
            return y + 39 - (y - 521) * 0.10
        return y + (965 - y) * 0.073

    for glyph in font:
        width = glyph.width
        char = chr(glyph.unicode) if glyph.unicode is not None else ""
        scale = 0.8 if width >= 340 else 0.89
        if char in "0123456789":
            scale = 0.78
        if char in " \u00a0":
            scale = 0.92
        glyph.width = round(width * scale)
        for contour in glyph:
            for pt in contour:
                pt.x = round(pt.x * scale)
                if char.islower() or char in "¨´ˆˇ¯˙˜˚":
                    pt.y = round(lift(pt.y))
    # The tall f and the underscore reach just beyond their advances.
    backslash = font[name("\\")]
    backslash.move((16, 0))
    backslash.width += 32
    return font


class Lesesaal(TextDrawing):
    """Moderate contrast, a tilted stress axis and flared stems."""

    def __init__(self):
        super().__init__(0.10)
        self.w = 86
        self.h = 49

    def dot(self, x, y, size):
        self.oval(x - size / 2, y - size / 2, x + size / 2, y + size / 2, k=0.554)

    def ring(self, l, b, r, a, w, h):
        self.oval(l, b, r, a, k=0.546)
        # Shift the top and bottom extrema of the counter to the left and right.
        left, right, bottom, top = l + w, r - w, b + h, a - h
        mid = (left + right) / 2
        y = (top + bottom) / 2
        dx = (right - left) * 0.10
        dy = (top - bottom) * 0.27
        self.shape(
            (left, y + dy * 0.31),
            (left, y - dy, mid - 2 * dx, bottom, mid + dx, bottom),
            (right - dx, bottom, right, y - dy, right, y - dy * 0.31),
            (right, y + dy, mid + 2 * dx, top, mid - dx, top),
            (left + dx, top, left, y + dy, left, y + dy * 0.31),
            hole=True,
        )

    def stem(self, x, y, w, high):
        self.shape(
            (x - 13, y),
            (x - 4, y + 29, x, y + 65, x, y + 114),
            (x, high - 106),
            (x, high - 65, x - 3, high - 31, x - 12, high - 16),
            (x + w + 5, high + 5),
            (x + w, high - 81),
            (x + w, y + 120),
            (x + w, y + 60, x + w + 3, y + 26, x + w + 13, y),
        )

    def lower(self):
        super().lower()
        p = self.shape
        self.redraw("a", 510)
        p(
            (54, 417),
            (106, 472, 182, 521, 271, 521),
            (368, 521, 428, 471, 428, 361),
            (425, 144),
            (424, 60, 441, 40, 486, 43),
            (487, 15),
            (428, -21, 366, -18, 347, 65),
            (290, 14, 244, -11, 181, -11),
            (95, -11, 36, 49, 36, 133),
            (36, 233, 128, 265, 231, 297),
            (344, 332),
            (344, 427, 310, 458, 240, 458),
            (177, 458, 131, 422, 92, 370),
        )
        p(
            (344, 284),
            (274, 261),
            (181, 231, 125, 203, 125, 145),
            (125, 84, 160, 52, 216, 52),
            (263, 52, 307, 76, 342, 112),
            hole=True,
        )

        self.redraw("e", 501)
        p(
            (127, 238),
            (135, 120, 196, 56, 293, 56),
            (349, 56, 405, 81, 439, 120),
            (464, 87),
            (417, 28, 345, -11, 257, -11),
            (132, -11, 39, 82, 39, 236),
            (39, 405, 147, 521, 274, 521),
            (397, 521, 463, 435, 463, 276),
        )
        p(
            (125, 283),
            (372, 313),
            (372, 413, 330, 476, 262, 476),
            (185, 476, 130, 389, 125, 283),
            hole=True,
        )
        self.redraw("c", 468)
        p(
            (432, 482),
            (418, 402),
            (379, 439, 329, 467, 265, 467),
            (186, 467, 128, 386, 128, 276),
            (128, 141, 196, 58, 286, 58),
            (339, 58, 390, 82, 425, 119),
            (447, 81),
            (401, 26, 336, -11, 253, -11),
            (136, -11, 39, 78, 39, 237),
            (39, 398, 146, 521, 289, 521),
            (338, 521, 390, 508, 432, 482),
        )

        self.redraw("g", 524)
        self.ring(51, 160, 438, 521, 82, 42)
        p((314, 504), (369, 490, 426, 496, 506, 521), (497, 453), (365, 454))
        p(
            (157, 192),
            (96, 164, 71, 133, 71, 97),
            (71, 61, 92, 40, 127, 24),
            (68, -16, 32, -50, 32, -101),
            (32, -175, 112, -224, 225, -224),
            (384, -224, 491, -141, 491, -38),
            (491, 56, 418, 81, 301, 81),
            (210, 81),
            (158, 81, 137, 97, 137, 121),
            (137, 142, 161, 156, 201, 171),
        )
        p(
            (181, 14),
            (293, 14),
            (379, 14, 412, 0, 412, -55),
            (412, -126, 350, -181, 246, -181),
            (168, -181, 110, -143, 110, -83),
            (110, -43, 139, -9, 181, 14),
            hole=True,
        )

        def arch(x, width):
            r = x + width
            p(
                (x, 366),
                (x + 50, 458, x + width * 0.43, 521, r - 146, 521),
                (r - 54, 521, r, 463, r, 348),
                (r, 107),
                (r, 60, r + 2, 26, r + 12, 0),
                (r - 98, 0),
                (r - 88, 28, r - 86, 62, r - 86, 113),
                (r - 86, 324),
                (r - 86, 417, r - 122, 455, r - 185, 455),
                (x + width * 0.41, 455, x + 42, 403, x, 318),
            )

        for c, high in (("n", 510), ("h", 735)):
            self.redraw(c, 548)
            self.stem(72, 0, 86, high)
            arch(140, 337)
        self.redraw("m", 844)
        self.stem(72, 0, 86, 510)
        arch(140, 316)
        arch(438, 335)
        self.redraw("u", 548)
        self.copy("n", 548, 510, -1, -1)
        self.redraw("r", 371)
        self.stem(72, 0, 86, 510)
        p((141, 372), (202, 470, 261, 535, 350, 516), (339, 423), (260, 457, 209, 409, 143, 308))
        for c, high in (("l", 735), ("dotlessi", 510)):
            self.redraw(c, 230)
            self.stem(72, 0, 86, high)
        self.redraw("i", 230)
        self.copy("dotlessi")
        self.dot(115, 667, 109)
        self.redraw("t", 339)
        p(
            (15, 469),
            (109, 545, 140, 600, 154, 631),
            (178, 631),
            (178, 510),
            (322, 510),
            (308, 453),
            (178, 453),
            (178, 150),
            (178, 70, 201, 54, 248, 54),
            (272, 54, 294, 63, 317, 76),
            (330, 39),
            (292, 11, 245, -10, 198, -10),
            (121, -10, 92, 40, 92, 121),
            (92, 453),
            (15, 453),
        )

    def caps(self):
        super().caps()
        for c, width, positions in [("H", 732, (87, 551)), ("I", 276, (91,))]:
            self.redraw(c, width)
            for x in positions:
                self.stem(x, 0, 94, 710)
            if c == "H":
                self.box(123, 337, 606, 395)
        for c in "EF":
            self.redraw(c, 594 if c == "E" else 566)
            self.stem(87, 0, 94, 710)
            end = self.g.width - 45
            self.shape(
                (109, 710),
                (end, 710),
                (end - 5, 637),
                (end - 42, 651, end - 91, 655, end - 152, 655),
                (109, 655),
            )
            self.shape((124, 385), (489, 385), (482, 321), (366, 331), (124, 331))
            if c == "E":
                self.shape((106, 0), (538, 0), (554, 79), (508, 59, 435, 55, 359, 55), (106, 55))


def lesesaal():
    return populate(Lesesaal())

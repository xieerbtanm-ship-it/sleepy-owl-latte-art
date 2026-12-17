#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista pouring a crooked latte heart.

Pure stdlib raster art. Drawn at 2x and box-downscaled to 1024x1024.
Writes /output/entry.png (mode 0644), creating /output if needed.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS


def C(hexstr):
    h = hexstr.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# palette -- warm morning cafe
CREAM = C("fff3d6")
PEACH = C("ffd9a0")
WALL_LO = C("f7b267")
WOOD = C("8a4b2a")
WOOD_D = C("5f3018")
WOOD_L = C("b06a35")
BROWN = C("7a4a21")
BROWN_D = C("4e2c12")
BROWN_L = C("a06a33")
FACE = C("ffe8bd")
BELLY = C("ffedcb")
INK = C("2b1a0e")
WHITE = C("ffffff")
ORANGE = C("f59e0b")
CORAL = C("e4572e")
CORAL_D = C("b93a1a")
TEAL = C("177e70")
TEAL_D = C("0d5c52")
COFFEE = C("4a2410")
COFFEE_L = C("6f3a1a")
FOAM = C("fff7e0")
SILVER = C("c9d2d8")
SILVER_D = C("7e8b94")
SILVER_L = C("eef4f7")
PINK = C("ffb3a0")
SUN = C("ffe9a8")
LEAF = C("4c956c")


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def span(self, y, x0, x1, col):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        row = y * self.w * 3
        self.px[row + x0 * 3: row + (x1 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, col):
        for yy in range(int(y), int(y + h)):
            self.span(yy, x, x + w - 1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(max(0.0, 1 - t * t))
            self.span(yy, cx - dx, cx + dx, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(yy, nodes[i], nodes[i + 1], col)

    def line(self, x1, y1, x2, y2, width, col):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(2, int(dist / max(1.0, width * 0.25)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        steps = max(12, int(abs(a1 - a0) * max(rx, ry) / max(1.0, width * 0.3)))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, col)

    def curve(self, p0, p1, p2, width, col):
        # quadratic bezier thick stroke
        steps = 60
        prev = p0
        for i in range(1, steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.line(prev[0], prev[1], x, y, width, col)
            prev = (x, y)

    def rrect(self, x, y, w, h, r, col):
        self.rect(x + r, y, w - 2 * r, h, col)
        self.rect(x, y + r, w, h - 2 * r, col)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, col)


def S(v):
    return v * SS


def draw():
    cv = Canvas(CW, CH)

    def rect(x, y, w, h, col): cv.rect(S(x), S(y), S(w), S(h), col)
    def ell(cx, cy, rx, ry, col): cv.ellipse(S(cx), S(cy), S(rx), S(ry), col)
    def cir(cx, cy, r, col): cv.circle(S(cx), S(cy), S(r), col)
    def poly(pts, col): cv.poly([(S(x), S(y)) for x, y in pts], col)
    def line(x1, y1, x2, y2, wd, col): cv.line(S(x1), S(y1), S(x2), S(y2), S(wd), col)
    def arc(cx, cy, rx, ry, a0, a1, wd, col): cv.arc(S(cx), S(cy), S(rx), S(ry), a0, a1, S(wd), col)
    def curve(p0, p1, p2, wd, col):
        cv.curve((S(p0[0]), S(p0[1])), (S(p1[0]), S(p1[1])), (S(p2[0]), S(p2[1])), S(wd), col)
    def rrect(x, y, w, h, r, col): cv.rrect(S(x), S(y), S(w), S(h), S(r), col)

    # ---- warm wall gradient ----
    for y in range(H):
        t = y / H
        col = tuple(int(CREAM[i] + (WALL_LO[i] - CREAM[i]) * t) for i in range(3))
        rect(0, y, W, 1, col)

    # sun rays from upper left
    for ang, ln in ((-0.2, 620), (0.25, 700), (0.7, 640)):
        x2 = 150 + ln * math.cos(ang); y2 = 130 + ln * math.sin(ang)
        line(150, 130, x2, y2, 46, C("ffe3ae"))

    # ---- arched window, left ----
    rrect(52, 58, 300, 410, 130, WOOD_D)
    rrect(72, 78, 260, 370, 112, SUN)
    cir(150, 165, 52, C("ffd166"))
    ell(255, 150, 56, 24, WHITE); ell(228, 162, 42, 20, WHITE)
    ell(150, 312, 66, 28, C("f4a261")); ell(262, 336, 54, 24, C("e76f51"))
    rect(192, 78, 16, 370, WOOD_D)
    rect(72, 252, 260, 14, WOOD_D)
    # plant on sill
    poly([(96, 468), (156, 468), (144, 522), (108, 522)], CORAL)
    for dx, dy in ((-26, -46), (0, -62), (28, -44), (-12, -30), (16, -28)):
        ell(126 + dx, 468 + dy, 15, 30, LEAF)

    # ---- shelves + cups, right ----
    for sy in (150, 262):
        rect(726, sy + 74, 262, 16, WOOD)
        rect(726, sy + 90, 262, 8, WOOD_D)
    cup_cols = [TEAL, CORAL, ORANGE, C("7c5cbf"), LEAF, CORAL]
    for i, col in enumerate(cup_cols):
        x = 742 + (i % 3) * 84; y = 150 + (i // 3) * 112
        rrect(x, y + 22, 58, 52, 10, col)
        arc(x + 62, y + 48, 16, 18, -1.2, 1.2, 9, col)
        rect(x + 8, y + 14, 42, 12, WHITE)
    # hanging lamps
    for lx in (600, 790, 940):
        line(lx, 0, lx, 66, 7, INK)
        poly([(lx - 52, 118), (lx + 52, 118), (lx + 24, 62), (lx - 24, 62)], TEAL_D)
        cir(lx, 126, 20, C("ffd166"))
        ell(lx, 150, 58, 16, C("ffe3ae"))

    # bunting across top centre
    curve((360, 40), (540, 105), (720, 38), 6, BROWN_D)
    bunt = [CORAL, ORANGE, TEAL, C("ffd166"), CORAL, TEAL]
    for i, col in enumerate(bunt):
        t = 0.12 + i * 0.15
        x = (1 - t) ** 2 * 360 + 2 * (1 - t) * t * 540 + t * t * 720
        y = (1 - t) ** 2 * 40 + 2 * (1 - t) * t * 105 + t * t * 38
        poly([(x - 24, y), (x + 24, y), (x, y + 52)], col)

    # ---- counter ----
    rect(0, 812, W, 212, WOOD)
    rect(0, 812, W, 26, WOOD_L)
    rect(0, 838, W, 8, WOOD_D)
    for x in range(60, W, 150):
        line(x, 860, x - 26, 1010, 7, WOOD_D)
    ell(640, 962, 320, 42, C("6e3a1c"))  # saucer shadow / saucer base

    # ================= OWL =================
    # tail / feet peeking behind counter later; body first
    # ear tufts (ruffled), tucked into the head silhouette
    poly([(228, 268), (206, 168), (308, 208)], BROWN_D)
    poly([(508, 258), (540, 164), (434, 202)], BROWN_D)
    poly([(248, 248), (240, 190), (306, 218)], BROWN)
    poly([(488, 240), (508, 186), (438, 214)], BROWN)
    # ruffled side feathers: small zigzag triangles hugging the body
    for i in range(5):
        y = 330 + i * 66
        poly([(190, y), (152, y + 30), (194, y + 58)], BROWN_D if i % 2 else BROWN_L)
        poly([(546, y), (582, y + 28), (542, y + 56)], BROWN_L if i % 2 else BROWN_D)
    # body
    ell(368, 500, 196, 288, BROWN)
    ell(368, 500, 196, 288, BROWN)
    # head-top ruffle tufts
    for dx, dy, r in ((-96, -238, 34), (-36, -262, 40), (34, -260, 36), (96, -232, 32)):
        cir(368 + dx, 500 + dy, r, BROWN)
    poly([(322, 232), (352, 162), (384, 228)], BROWN_D)
    poly([(384, 228), (424, 168), (438, 240)], BROWN_L)
    # belly
    ell(368, 628, 116, 176, BELLY)
    # face discs
    ell(292, 382, 94, 102, FACE)
    ell(448, 382, 94, 102, FACE)
    ell(370, 452, 74, 62, FACE)

    # left eye: wide open (viewer left)
    cir(292, 378, 56, WHITE)
    cir(300, 386, 34, INK)
    cir(312, 372, 12, WHITE)
    cir(288, 398, 6, WHITE)
    arc(292, 378, 58, 58, math.pi * 1.08, math.pi * 1.92, 11, BROWN_D)
    # right eye: half-shut -- lid is face-coloured, only its heavy
    # curved edge and drooping lashes show, pupil peeking underneath
    cir(448, 378, 56, WHITE)
    cir(448, 398, 28, INK)
    cir(458, 390, 9, WHITE)
    rect(388, 316, 120, 62, FACE)          # lid covering top half
    ell(448, 378, 58, 30, FACE)            # lid bulging down over the eye
    arc(448, 378, 56, 32, math.pi * 0.06, math.pi * 0.94, 13, BROWN_D)
    for dx in (-40, -15, 12, 38):
        line(448 + dx, 402, 448 + dx - 5, 424, 8, INK)
    # sleepy brow lines
    arc(292, 306, 52, 26, math.pi * 1.15, math.pi * 1.8, 10, BROWN_D)
    arc(448, 312, 54, 24, math.pi * 1.1, math.pi * 1.85, 10, BROWN_D)

    # beak: small orange diamond, slightly open yawn
    poly([(370, 438), (404, 466), (370, 500), (336, 466)], ORANGE)
    poly([(352, 472), (388, 472), (370, 500)], CORAL_D)
    # blush
    ell(222, 462, 36, 20, PINK)
    ell(518, 462, 36, 20, PINK)

    # ---- apron ----
    poly([(252, 560), (486, 560), (516, 830), (220, 830)], TEAL)
    poly([(252, 560), (486, 560), (496, 640), (242, 640)], TEAL_D)
    line(292, 560, 322, 486, 20, TEAL_D)   # straps
    line(444, 560, 414, 486, 20, TEAL_D)
    cir(322, 486, 13, ORANGE); cir(414, 486, 13, ORANGE)
    rrect(306, 700, 124, 92, 16, TEAL_D)   # pocket
    rrect(306, 700, 124, 22, 10, C("0a4a42"))
    # tiny heart on pocket
    cir(350, 752, 17, PINK); cir(386, 752, 17, PINK)
    poly([(334, 758), (402, 758), (368, 792)], PINK)
    # apron bow at side
    poly([(222, 648), (158, 612), (166, 690)], TEAL_D)
    poly([(222, 648), (160, 692), (150, 624)], TEAL)

    # left wing resting, holding a cloth
    ell(196, 640, 58, 128, BROWN_D)
    ell(206, 628, 42, 104, BROWN_L)
    poly([(168, 726), (248, 706), (262, 800), (190, 822)], WHITE)
    line(190, 740, 244, 724, 7, SILVER_D)
    line(196, 776, 252, 758, 7, SILVER_D)

    # right wing reaching out to grip the pitcher handle (before pitcher)
    curve((490, 600), (645, 582), (792, 534), 58, BROWN_D)
    curve((490, 600), (645, 582), (792, 534), 40, BROWN)
    ell(796, 532, 40, 34, BROWN_D)

    # Zzz drifting from head (small, clear of the lamps)
    for (zx, zy, s) in ((578, 252, 15), (616, 208, 20), (662, 158, 26)):
        line(zx - s, zy - s, zx + s, zy - s, 11, TEAL_D)
        line(zx + s, zy - s, zx - s, zy + s, 11, TEAL_D)
        line(zx - s, zy + s, zx + s, zy + s, 11, TEAL_D)

    # ================= MUG (foreground) =================
    # handle behind body right
    arc(884, 800, 86, 104, -1.35, 1.35, 44, CORAL_D)
    arc(884, 800, 86, 104, -1.35, 1.35, 30, CORAL)
    # saucer
    ell(648, 958, 308, 46, C("f2e3c6"))
    ell(648, 948, 308, 46, WHITE)
    ell(648, 948, 238, 32, C("e8d9b8"))
    # mug body: tapered, rounded bottom
    poly([(404, 686), (892, 686), (862, 908), (434, 908)], CORAL)
    ell(648, 908, 214, 52, CORAL)
    poly([(404, 686), (892, 686), (884, 762), (412, 762)], CORAL_D)
    # mug shine + stripe
    rrect(452, 786, 44, 118, 22, C("ff8a66"))
    rect(424, 846, 448, 20, C("ffd166"))
    # little owl-face doodle on mug front
    cir(612, 812, 13, WHITE); cir(684, 812, 13, WHITE)
    cir(612, 814, 6, INK); cir(684, 814, 6, INK)
    poly([(648, 826), (664, 840), (648, 854), (632, 840)], C("ffd166"))

    # coffee surface
    ell(648, 690, 244, 84, CORAL_D)
    ell(648, 686, 232, 76, COFFEE)
    ell(648, 682, 206, 62, COFFEE_L)

    # ---- BIG crooked foam heart: tilted, unequal lobes ----
    # Parametric heart, deliberately mangled: left half stretched 1.3x,
    # right half shrunk 0.72x and dropped, whole thing rotated -16 deg
    # and squashed to sit on the coffee surface. Hilariously lopsided,
    # but the two lobes + point stay unmistakable at thumbnail size.
    def crooked_heart(cx, cy, scale, col):
        pts = []
        rot = math.radians(-11)
        for i in range(90):
            t = 2 * math.pi * i / 90
            hx = 16 * math.sin(t) ** 3
            hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            if hx < 0:
                hx *= 1.18            # big left lobe
            else:
                hx *= 0.78            # small right lobe
                hy -= 2.2             # ...sagging lower
            x = hx * scale
            y = -hy * scale * 0.62    # squash onto coffee ellipse
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                        cy + x * math.sin(rot) + y * math.cos(rot)))
        poly(pts, col)

    crooked_heart(652, 690, 9.4, FOAM)            # foam halo
    crooked_heart(652, 690, 8.2, C("fffdf4"))     # crisp inner heart
    cir(500, 712, 11, FOAM)                       # stray foam dots
    cir(798, 706, 9, FOAM)


    # ================= PITCHER + MILK =================
    # milk stream first (behind pitcher spout, in front of coffee edge)
    curve((586, 528), (592, 596), (606, 656), 20, WHITE)
    curve((586, 528), (592, 596), (606, 656), 10, C("fffdf4"))
    cir(606, 660, 14, WHITE)
    for dx, dy, r in ((-34, -16, 9), (36, -22, 8), (8, -38, 7)):
        cir(606 + dx, 660 + dy, r, WHITE)

    # pitcher body, tilted toward mug: spout low-left, base high-right
    poly([(560, 508), (640, 408), (770, 446), (726, 588), (612, 584)], SILVER)
    poly([(560, 508), (640, 408), (700, 428), (640, 584), (612, 584)], SILVER_L)
    poly([(700, 428), (770, 446), (726, 588), (664, 586)], SILVER_D)
    # pitcher mouth (milk inside)
    ell(706, 434, 72, 30, SILVER_D)
    ell(706, 432, 60, 22, WHITE)
    # spout lip
    poly([(560, 508), (596, 472), (632, 506), (592, 534)], SILVER_D)
    # handle arc on right, gripped by wing tips
    arc(770, 508, 58, 72, -1.25, 1.25, 26, SILVER_D)
    arc(770, 508, 58, 72, -1.25, 1.25, 14, SILVER)
    # shine stripe
    line(650, 452, 628, 552, 18, WHITE)

    # coffee beans scattered on counter
    for bx, by, ang in ((150, 918, 0.4), (220, 952, -0.5), (920, 940, 0.7), (860, 976, -0.3)):
        ell(bx, by, 30, 20, COFFEE)
        line(bx - 20 * math.cos(ang), by - 20 * math.sin(ang),
             bx + 20 * math.cos(ang), by + 20 * math.sin(ang), 6, COFFEE_L)
    # small croissant on a plate, left foreground
    ell(196, 862, 108, 28, WHITE)
    ell(196, 856, 108, 28, C("f2e3c6"))
    arc(196, 838, 74, 44, math.pi * 1.05, math.pi * 1.95, 44, C("d98a3d"))
    arc(196, 838, 74, 44, math.pi * 1.05, math.pi * 1.95, 26, C("edb16a"))
    for dx in (-44, 0, 44):
        line(196 + dx, 806, 196 + dx, 838, 8, C("b96f2a"))

    return cv


def downscale(cv):
    out = bytearray(W * H * 3)
    src, sw = cv.px, cv.w
    for y in range(H):
        for x in range(W):
            i00 = ((2 * y) * sw + 2 * x) * 3
            i01 = i00 + 3
            i10 = i00 + sw * 3
            i11 = i10 + 3
            o = (y * W + x) * 3
            for ch in range(3):
                out[o + ch] = (src[i00 + ch] + src[i01 + ch] +
                               src[i10 + ch] + src[i11 + ch] + 2) // 4
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    os.makedirs("/output", exist_ok=True)
    rgb = downscale(draw())
    write_png("/output/entry.png", rgb)
    print("wrote /output/entry.png", os.path.getsize("/output/entry.png"), "bytes")


if __name__ == "__main__":
    main()

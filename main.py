#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Draws one 1024x1024 PNG with a pure-Python rasterizer (no third-party
deps, so it runs identically in the grader sandbox): a guilty orange
cat frozen beside a toppled coffee mug, one paw still raised, coffee
paw-prints trailing straight to it, and a speech bubble insisting
"WASN'T ME!". Deterministic: same bytes on every run.
"""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SS = 2                      # supersampling factor for anti-aliasing
SIZE = 1024
W = SIZE * SS

# palette (r, g, b)
INK = (51, 32, 15)
WALL_TOP = (250, 223, 176)
WALL_BOT = (243, 190, 139)
TABLE_TOP = (172, 114, 64)
TABLE_BOT = (138, 86, 40)
PLANK = (122, 74, 33)
SHADOW = (126, 80, 40)
FUR = (245, 158, 66)
FUR_DARK = (217, 123, 43)
CREAM = (255, 227, 194)
PINK = (247, 168, 184)
NOSE = (229, 107, 127)
WHITE = (255, 255, 255)
COFFEE = (74, 36, 16)
COFFEE_LT = (138, 90, 51)
MUG = (30, 158, 154)
MUG_LT = (94, 205, 198)
SWEAT = (126, 200, 247)
BLUSH = (250, 190, 160)


class Canvas:
    def __init__(self):
        self.rows = [bytearray(W * 3) for _ in range(W)]

    def _px(self, x, y, c):
        if 0 <= x < W and 0 <= y < W:
            r = self.rows[y]
            i = x * 3
            r[i] = c[0]
            r[i + 1] = c[1]
            r[i + 2] = c[2]

    def _span(self, y, x0, x1, c):
        if y < 0 or y >= W:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        row = self.rows[y]
        seg = bytes(c) * (x1 - x0 + 1)
        row[x0 * 3:(x1 + 1) * 3] = seg

    def rect(self, x0, y0, x1, y1, c):
        xa, xb = int(x0 * SS), int(x1 * SS)
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            self._span(y, xa, xb, c)

    def vgrad(self, y0, y1, c0, c1):
        ya, yb = int(y0 * SS), int(y1 * SS)
        span = max(1, yb - ya)
        for y in range(ya, yb + 1):
            t = (y - ya) / span
            c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
            self._span(y, 0, W - 1, c)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        cr, sr = math.cos(rot), math.sin(rot)
        ext = math.sqrt(rx * rx + ry * ry)
        y0, y1 = int(cy - ext), int(cy + ext)
        for y in range(y0, y1 + 1):
            dy = y - cy
            # solve (dx*cr + dy*sr)^2/rx^2 + (-dx*sr + dy*cr)^2/ry^2 <= 1
            a = (cr / rx) ** 2 + (sr / ry) ** 2
            b = 2 * dy * (cr * sr / (rx * rx) - sr * cr / (ry * ry))
            cc = (dy * sr / rx) ** 2 + (dy * cr / ry) ** 2 - 1
            disc = b * b - 4 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            xa = int(cx + (-b - sq) / (2 * a))
            xb = int(cx + (-b + sq) / (2 * a))
            self._span(y, xa, xb, c)

    def ellipse_o(self, cx, cy, rx, ry, c, o=6, rot=0.0):
        self.ellipse(cx, cy, rx + o, ry + o, INK, rot)
        self.ellipse(cx, cy, rx, ry, c, rot)

    def ellipse_ring(self, cx, cy, rx, ry, thick, c, rot=0.0):
        cx, cy, rx, ry, thick = cx * SS, cy * SS, rx * SS, ry * SS, thick * SS
        cr, sr = math.cos(rot), math.sin(rot)
        ext = math.sqrt(rx * rx + ry * ry) + thick
        for y in range(int(cy - ext), int(cy + ext) + 1):
            for x in range(int(cx - ext), int(cx + ext) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * cr + dy * sr) / rx
                v = (-dx * sr + dy * cr) / ry
                d = math.sqrt(u * u + v * v)
                if abs(d - 1.0) * min(rx, ry) <= thick / 2:
                    self._px(x, y, c)

    def poly(self, pts, c):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(y, int(nodes[i]), int(nodes[i + 1]), c)

    def poly_o(self, pts, c, o=5):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        big = []
        for x, y in pts:
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) or 1
            big.append((x + dx / d * o, y + dy / d * o))
        self.poly(big, INK)
        self.poly(pts, c)

    def capsule(self, x0, y0, x1, y1, r, c):
        x0, y0, x1, y1, r = x0 * SS, y0 * SS, x1 * SS, y1 * SS, r * SS
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy or 1
        for y in range(int(min(y0, y1) - r), int(max(y0, y1) + r) + 1):
            for x in range(int(min(x0, x1) - r), int(max(x0, x1) + r) + 1):
                t = ((x - x0) * dx + (y - y0) * dy) / l2
                t = max(0.0, min(1.0, t))
                px, py = x0 + t * dx, y0 + t * dy
                if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                    self._px(x, y, c)

    def capsule_o(self, x0, y0, x1, y1, r, c, o=6):
        self.capsule(x0, y0, x1, y1, r + o, INK)
        self.capsule(x0, y0, x1, y1, r, c)

    def stroke(self, pts, r, c):
        for i in range(len(pts) - 1):
            self.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, c)

    def bezier(self, p0, p1, p2, p3, r, c, steps=24):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
            pts.append((x, y))
        self.stroke(pts, r, c)
        return pts


# stroke font: char -> list of polylines in a unit box (y down)
FONT = {
    "W": [[(0, 0), (0.25, 1), (0.5, 0.3), (0.75, 1), (1, 0)]],
    "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.24, 0.64), (0.76, 0.64)]],
    "S": [[(0.85, 0.16), (0.52, 0.02), (0.18, 0.14), (0.16, 0.38),
           (0.5, 0.52), (0.84, 0.64), (0.84, 0.86), (0.5, 0.99), (0.16, 0.86)]],
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "'": [[(0.55, 0.02), (0.42, 0.3)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "M": [[(0, 1), (0, 0), (0.5, 0.55), (1, 0), (1, 1)]],
    "E": [[(0.95, 0.02), (0.05, 0.02), (0.05, 0.98), (0.95, 0.98)],
          [(0.05, 0.5), (0.72, 0.5)]],
    "!": [[(0.5, 0.02), (0.5, 0.68)]],
}


def draw_text(cv, text, cx, y_top, height, c):
    cw = height * 0.72
    gap = height * 0.22
    total = len(text) * cw + (len(text) - 1) * gap
    x = cx - total / 2
    r = height * 0.085
    for ch in text:
        if ch == "!":
            cv.stroke([(x + cw * 0.5, y_top + height * 0.02),
                       (x + cw * 0.5, y_top + height * 0.68)], r, c)
            cv.ellipse(x + cw * 0.5, y_top + height * 0.92, r * 1.15, r * 1.15, c)
        elif ch in FONT:
            for line in FONT[ch]:
                pts = [(x + px * cw, y_top + py * height) for px, py in line]
                cv.stroke(pts, r, c)
        x += cw + gap


def paw_print(cv, cx, cy, s, rot):
    cr, sr = math.cos(rot), math.sin(rot)

    def place(dx, dy):
        return (cx + dx * cr - dy * sr, cy + dx * sr + dy * cr)

    mx, my = place(0, 6 * s)
    cv.ellipse(mx, my, 15 * s, 11 * s, COFFEE, rot)
    for dx, dy in ((-16, -8), (0, -13), (16, -8)):
        tx, ty = place(dx * s, dy * s)
        cv.ellipse(tx, ty, 6.5 * s, 8 * s, COFFEE, rot)


def sweat_drop(cv, cx, cy, s):
    cv.poly([(cx, cy - 26 * s), (cx - 13 * s, cy + 6 * s), (cx + 13 * s, cy + 6 * s)], SWEAT)
    cv.ellipse(cx, cy + 6 * s, 13 * s, 12 * s, SWEAT)
    cv.ellipse(cx - 4 * s, cy + 2 * s, 4 * s, 5 * s, WHITE)


def draw():
    cv = Canvas()

    # room: wall + table
    cv.vgrad(0, 652, WALL_TOP, WALL_BOT)
    cv.vgrad(652, SIZE, TABLE_TOP, TABLE_BOT)
    for y in (736, 818, 900):
        cv.capsule(0, y, SIZE, y, 3, PLANK)
    cv.rect(0, 962, SIZE, SIZE, (110, 66, 31))

    # crooked picture frame, knocked askew
    cv.poly_o([(96, 104), (262, 84), (278, 214), (112, 234)], (146, 96, 52), 5)
    cv.poly([(116, 118), (250, 102), (262, 202), (128, 218)], (255, 243, 214))
    cv.ellipse(178, 160, 34, 15, FUR, -0.08)                    # little fish
    cv.poly([(208, 160), (238, 144), (238, 178)], FUR_DARK)
    cv.ellipse(156, 156, 4, 4, INK)

    # shadows
    cv.ellipse(405, 908, 235, 30, SHADOW)
    cv.ellipse(740, 818, 150, 24, SHADOW)

    # coffee pool in the foreground, spreading from the mug toward the cat
    cv.ellipse(705, 852, 215, 62, COFFEE)
    cv.ellipse(545, 872, 120, 40, COFFEE)
    cv.ellipse(835, 872, 130, 44, COFFEE)
    cv.ellipse(650, 834, 84, 15, COFFEE_LT)
    cv.ellipse(770, 856, 54, 11, COFFEE_LT)
    cv.ellipse(520, 860, 34, 8, COFFEE_LT)

    # tail curling round, tip dipped in the coffee
    cv.bezier((560, 830), (660, 880), (700, 800), (648, 812), 27, INK)
    cv.bezier((560, 830), (660, 880), (700, 800), (648, 812), 20, FUR)
    cv.capsule(668, 818, 648, 812, 20, COFFEE)
    cv.capsule(622, 852, 640, 838, 7, FUR_DARK)

    # body
    cv.ellipse_o(400, 705, 192, 212, FUR, 7)
    cv.ellipse(400, 728, 112, 142, CREAM)
    cv.capsule(228, 640, 252, 700, 8, FUR_DARK)
    cv.capsule(224, 720, 250, 772, 8, FUR_DARK)
    cv.capsule(578, 640, 554, 700, 8, FUR_DARK)

    # hind paws
    cv.ellipse_o(298, 888, 72, 33, FUR, 6)
    cv.ellipse_o(508, 888, 72, 33, FUR, 6)
    cv.capsule(278, 874, 278, 896, 3.5, INK)
    cv.capsule(308, 874, 308, 896, 3.5, INK)
    cv.capsule(488, 874, 488, 896, 3.5, INK)
    cv.capsule(518, 874, 518, 896, 3.5, INK)

    # damning paw-prints in the foreground, pool -> cat's feet
    paw_print(cv, 640, 922, 1.15, -0.4)
    paw_print(cv, 572, 948, 1.1, 0.3)
    paw_print(cv, 505, 928, 1.0, -0.15)

    # left paw tucked tight on the belly (pointedly innocent)
    cv.capsule_o(322, 648, 352, 758, 31, FUR, 6)
    cv.ellipse_o(356, 772, 36, 26, FUR, 5)

    # right paw still raised mid-air, pads to camera: caught in the act
    cv.capsule_o(548, 632, 628, 556, 32, FUR, 6)
    cv.ellipse_o(642, 540, 47, 47, FUR, 6)
    cv.ellipse(642, 554, 18, 14, PINK)
    for dx, dy in ((-24, -16), (0, -24), (24, -16)):
        cv.ellipse(642 + dx, 540 + dy, 8.5, 10, PINK)
    # coffee on the paw itself: caught red-handed, literally
    cv.ellipse(652, 560, 12, 9, COFFEE)
    cv.ellipse(666, 524, 7, 8, COFFEE)
    cv.ellipse(648, 600, 6, 9, COFFEE)
    cv.ellipse(642, 628, 4.5, 6, COFFEE)

    # flattened airplane ears
    cv.poly_o([(230, 288), (100, 344), (214, 398)], FUR, 6)
    cv.poly_o([(570, 288), (704, 340), (590, 398)], FUR, 6)
    cv.poly([(216, 314), (138, 344), (208, 372)], PINK)
    cv.poly([(586, 312), (666, 340), (596, 372)], PINK)

    # head
    cv.ellipse_o(400, 372, 216, 186, FUR, 7)
    cv.capsule(352, 206, 352, 242, 8, FUR_DARK)
    cv.capsule(400, 198, 400, 238, 8, FUR_DARK)
    cv.capsule(448, 206, 448, 242, 8, FUR_DARK)
    cv.capsule(196, 420, 226, 438, 7, FUR_DARK)
    cv.capsule(604, 420, 574, 438, 7, FUR_DARK)
    cv.ellipse(268, 468, 34, 20, BLUSH)
    cv.ellipse(532, 468, 34, 20, BLUSH)

    # worried raised brows, inner ends up
    cv.capsule(268, 308, 356, 284, 10, INK)
    cv.capsule(444, 284, 532, 308, 10, INK)

    # huge eyes, pupils darted hard away from the mug
    for ex in (324, 476):
        cv.ellipse_o(ex, 378, 53, 63, WHITE, 5)
        cv.ellipse(ex - 28, 374, 19, 26, INK)
        cv.ellipse(ex - 34, 362, 7, 9, WHITE)
        cv.stroke([(ex - 52, 344), (ex - 20, 326), (ex + 24, 324), (ex + 52, 340)], 7, INK)

    # nose + tiny flat guilty mouth
    cv.capsule(400, 456, 400, 470, 4, INK)
    cv.ellipse_o(400, 446, 17, 12, NOSE, 4)
    cv.stroke([(358, 476), (382, 484), (400, 476), (418, 484), (442, 476)], 5, INK)

    # drooping whiskers
    for sgn in (-1, 1):
        bx = 400 + sgn * 120
        cv.capsule(bx, 448, bx + sgn * 110, 436, 3.5, (255, 240, 214))
        cv.capsule(bx, 466, bx + sgn * 112, 470, 3.5, (255, 240, 214))
        cv.capsule(bx, 484, bx + sgn * 104, 502, 3.5, (255, 240, 214))

    sweat_drop(cv, 648, 292, 1.0)
    sweat_drop(cv, 676, 362, 0.7)

    # toppled mug: handle first (body covers its lower half)
    cv.ellipse_ring(772, 664, 56, 42, 17, INK, -0.35)
    cv.ellipse_ring(772, 664, 56, 42, 11, MUG, -0.35)
    cv.capsule_o(668, 700, 818, 768, 63, MUG, 7)
    cv.ellipse(818, 768, 20, 60, MUG_LT, 0.42)
    cv.capsule(700, 716, 790, 762, 10, MUG_LT)
    # mouth: rim ring + dark coffee inside
    cv.ellipse(660, 698, 34, 62, INK, 0.42)
    cv.ellipse(660, 698, 29, 57, MUG_LT, 0.42)
    cv.ellipse(658, 700, 21, 46, COFFEE, 0.42)

    # fresh spill: stream, frozen splash crown, motion ticks
    cv.capsule(642, 726, 612, 800, 13, COFFEE)
    for x, y, r in ((612, 688, 9), (588, 712, 7), (626, 656, 6),
                    (566, 748, 6), (596, 772, 5), (648, 640, 5),
                    (584, 796, 7), (640, 792, 6), (612, 776, 5)):
        cv.ellipse(x, y, r, r, COFFEE)
    cv.capsule(596, 640, 620, 664, 5, INK)
    cv.capsule(566, 676, 592, 692, 5, INK)
    cv.capsule(856, 664, 836, 690, 5, INK)
    # the mug is still rocking: two little arcs by its base
    cv.stroke([(884, 724), (902, 756), (900, 792)], 5, INK)
    cv.stroke([(910, 712), (934, 754), (930, 800)], 5, INK)

    # speech bubble: the whole defence
    cv.poly_o([(700, 196), (560, 300), (736, 238)], WHITE, 5)
    cv.ellipse_o(818, 148, 192, 104, WHITE, 6)
    cv.poly([(712, 200), (592, 288), (726, 232)], WHITE)
    draw_text(cv, "WASN'T", 818, 84, 56, INK)
    draw_text(cv, "ME!", 818, 152, 64, INK)

    return cv


def downsample(cv):
    out = []
    for y in range(SIZE):
        r0 = cv.rows[2 * y]
        r1 = cv.rows[2 * y + 1]
        row = bytearray(SIZE * 3)
        for x in range(SIZE):
            i = x * 6
            o = x * 3
            for k in range(3):
                row[o + k] = (r0[i + k] + r0[i + 3 + k] + r1[i + k] + r1[i + 3 + k] + 2) // 4
        out.append(bytes(row))
    return out


def _filter_row(ftype, row, prev):
    n = len(row)
    out = bytearray(n)
    for i in range(n):
        a = row[i - 3] if i >= 3 else 0
        b = prev[i] if prev else 0
        c = prev[i - 3] if (prev and i >= 3) else 0
        if ftype == 0:
            pred = 0
        elif ftype == 1:
            pred = a
        elif ftype == 2:
            pred = b
        elif ftype == 3:
            pred = (a + b) // 2
        else:
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
        out[i] = (row[i] - pred) & 0xFF
    return out


def encode_png(rows):
    raw = bytearray()
    prev = None
    for row in rows:
        best, best_score = None, None
        for ftype in (1, 2, 4, 0, 3):
            f = _filter_row(ftype, row, prev)
            score = sum(b if b < 128 else 256 - b for b in f)
            if best_score is None or score < best_score:
                best, best_score, best_type = f, score, ftype
        raw.append(best_type)
        raw.extend(best)
        prev = row
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    cv = draw()
    png = encode_png(downsample(cv))
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()

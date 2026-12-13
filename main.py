"""One Image: The Cat Is Innocent.

A prim orange cat sits with chin raised, eyes half closed and one paw
pressed to its chest in a solemn oath of innocence -- while its other
front paw is stuck inside the empty tuna can it just raided.
Pure standard library: a tiny scanline rasteriser + zlib PNG writer,
so the grader needs no third-party packages.
"""
import math
import os
import struct
import zlib

S = 2                 # supersampling factor
W = H = 1024
SW, SH = W * S, H * S
px = bytearray(SW * SH * 3)

# palette
WALL = (178, 231, 214)
WALL_D = (150, 214, 196)
FLOOR = (246, 205, 155)
RUG = (238, 111, 96)
RUG_D = (214, 84, 72)
INK = (43, 38, 54)
ORANGE = (244, 145, 52)
ORANGE_D = (214, 106, 32)
CREAM = (255, 240, 214)
PINK = (250, 160, 168)
GOLD = (250, 195, 46)
SILVER = (203, 213, 225)
SILVER_D = (140, 154, 172)
RED = (214, 48, 60)
WHITE = (255, 255, 255)


def _row(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _row(y, int(x0 * S), int(x1 * S), col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(yy, int((cx - dx) * S), int((cx + dx) * S), col)


def poly(points, col):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _row(yy, int(nodes[i] * S), int(nodes[i + 1] * S), col)


def disc(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def thick_line(points, width, col):
    r = width / 2
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for k in range(steps + 1):
            t = k / steps
            disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col)


def arc(cx, cy, rx, ry, a0, a1, width, col):
    pts = []
    steps = max(8, int(abs(a1 - a0) * 40))
    for k in range(steps + 1):
        a = a0 + (a1 - a0) * k / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    thick_line(pts, width, col)


def outlined_ellipse(cx, cy, rx, ry, fill, line, lw=9):
    ellipse(cx, cy, rx, ry, line)
    ellipse(cx, cy, rx - lw, ry - lw, fill)


def draw():
    # room: mint wall, warm floor, coral rug
    rect(0, 0, W, 770, WALL)
    rect(0, 770, W, H, FLOOR)
    rect(0, 758, W, 776, WALL_D)
    ellipse(512, 905, 455, 105, RUG_D)
    ellipse(512, 895, 440, 98, RUG)
    ellipse(512, 890, 360, 74, (244, 130, 112))
    # soft shadow under the sitter
    ellipse(500, 905, 300, 52, (206, 74, 64))

    # tail curled neatly around the left side, tip tucked in
    arc(430, 800, 285, 105, math.radians(95), math.radians(265), 62, INK)
    arc(430, 800, 285, 105, math.radians(95), math.radians(265), 46, ORANGE)
    for a in (120, 155, 190, 225):
        x = 430 + 285 * math.cos(math.radians(a))
        y = 800 + 105 * math.sin(math.radians(a))
        disc(x, y, 17, ORANGE_D)
    disc(430 + 285 * math.cos(math.radians(262)),
         800 + 105 * math.sin(math.radians(262)), 30, CREAM)

    # sitting body: wide haunches, upright chest
    outlined_ellipse(465, 700, 235, 215, ORANGE, INK, 10)
    ellipse(465, 720, 150, 175, CREAM)          # cream belly bib
    # haunch paws peeking out at the base
    outlined_ellipse(285, 875, 78, 40, CREAM, INK, 8)
    outlined_ellipse(655, 878, 78, 40, CREAM, INK, 8)
    for x in (262, 292, 322):
        thick_line([(x, 855), (x, 882)], 7, INK)
    # body stripes
    for (x, y) in ((300, 640), (285, 705), (640, 640), (655, 705)):
        arc(x, y, 42, 26, math.radians(200), math.radians(340), 13, ORANGE_D)

    # ears
    poly([(318, 300), (300, 118), (462, 205)], INK)
    poly([(330, 285), (320, 148), (445, 212)], ORANGE)
    poly([(338, 262), (334, 182), (408, 222)], PINK)
    poly([(612, 300), (632, 118), (470, 205)], INK)
    poly([(600, 285), (612, 148), (488, 212)], ORANGE)
    poly([(594, 262), (598, 182), (524, 222)], PINK)

    # head, chin up, face turned a touch away from the evidence
    outlined_ellipse(466, 368, 205, 182, ORANGE, INK, 10)
    ellipse(466, 452, 118, 82, CREAM)           # muzzle / chin patch
    for dx in (-52, 0, 52):                     # forehead stripes
        thick_line([(466 + dx, 205), (466 + dx, 252)], 15, ORANGE_D)
    for (x, y, a0, a1) in ((292, 400, -50, 55), (640, 400, 125, 230)):
        arc(x, y, 40, 58, math.radians(a0), math.radians(a1), 13, ORANGE_D)

    # half-lidded eyes sliding sideways, away from the can
    for cx in (388, 540):
        ellipse(cx, 368, 44, 34, WHITE)
        disc(cx - 20, 376, 15, INK)             # pupil pinned far left
        disc(cx - 25, 370, 5, WHITE)
        arc(cx, 362, 46, 36, math.radians(185), math.radians(355), 17, ORANGE)
        arc(cx, 366, 47, 34, math.radians(190), math.radians(350), 9, INK)
    # serene raised brows
    arc(388, 322, 42, 20, math.radians(200), math.radians(340), 9, INK)
    arc(540, 322, 42, 20, math.radians(200), math.radians(340), 9, INK)

    # tiny nose and a puckered innocent whistle
    poly([(448, 438), (484, 438), (466, 462)], PINK)
    outlined_ellipse(466, 492, 17, 14, (150, 60, 60), INK, 6)
    # whiskers, perfectly symmetrical and unbothered
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -14), (4, 0), (24, 16)):
            thick_line([(466 + sgn * 78, 452 + dy),
                        (466 + sgn * 215, 452 + dy + tilt)], 7, INK)
    # blush of pure virtue
    ellipse(322, 452, 34, 20, (248, 170, 140))
    ellipse(610, 452, 34, 20, (248, 170, 140))

    # halo, floating level, absolutely earned
    arc(466, 96, 118, 30, 0, 2 * math.pi, 17, INK)
    arc(466, 96, 118, 30, 0, 2 * math.pi, 11, GOLD)
    for (x, y) in ((300, 120), (640, 105), (668, 205), (262, 230)):
        poly([(x, y - 22), (x + 7, y - 7), (x + 22, y), (x + 7, y + 7),
              (x, y + 22), (x - 7, y + 7), (x - 22, y), (x - 7, y - 7)], GOLD)

    # right foreleg reaching down -- straight into the tuna can
    thick_line([(585, 610), (662, 740), (702, 802)], 82, INK)
    thick_line([(585, 610), (662, 740), (702, 802)], 62, ORANGE)
    arc(622, 682, 34, 24, math.radians(20), math.radians(170), 12, ORANGE_D)

    # paw pressed to chest: the solemn oath
    thick_line([(360, 600), (398, 668)], 74, INK)
    thick_line([(360, 600), (398, 668)], 54, ORANGE)
    outlined_ellipse(408, 682, 46, 58, CREAM, INK, 8)
    for dy in (-22, 2, 26):
        thick_line([(382, 682 + dy), (406, 682 + dy)], 7, INK)

    # THE EVIDENCE: empty tuna can worn as a shoe
    cx0, cx1, top, bot = 598, 822, 782, 936
    poly([(cx0, top), (cx1, top), (cx1 - 14, bot), (cx0 + 14, bot)], INK)
    poly([(cx0 + 9, top + 6), (cx1 - 9, top + 6),
          (cx1 - 22, bot - 8), (cx0 + 22, bot - 8)], SILVER)
    # red label with a white fish
    poly([(cx0 + 9, 838), (cx1 - 9, 838), (cx1 - 17, 912), (cx0 + 17, 912)], RED)
    ellipse(695, 875, 62, 30, WHITE)
    poly([(748, 875), (792, 845), (792, 905)], WHITE)
    disc(662, 868, 8, RED)
    arc(700, 875, 34, 26, math.radians(-70), math.radians(70), 7, RED)
    # ridged rim and the peeled-back lid, still attached
    ellipse(710, top + 4, 112, 30, INK)
    ellipse(710, top + 4, 102, 23, SILVER_D)
    ellipse(710, top + 4, 84, 16, (96, 110, 128))
    poly([(800, 768), (905, 700), (928, 742), (828, 806)], INK)
    poly([(802, 772), (898, 712), (916, 740), (828, 798)], SILVER)
    disc(862, 752, 13, SILVER_D)
    # the guilty paw, visible inside the rim, toes curled over the edge
    outlined_ellipse(700, 788, 56, 34, CREAM, INK, 8)
    for x in (672, 700, 728):
        thick_line([(x, 772), (x, 798)], 7, INK)
    # a stray flake of tuna clinging to one whisker, unnoticed
    poly([(596, 478), (626, 466), (632, 490), (604, 500)], INK)
    poly([(600, 479), (622, 471), (626, 487), (605, 494)], (240, 150, 140))


def write_png(path):
    # box-downsample the supersampled buffer
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((2 * y) * SW + 2 * x) * 3
            j = (y * W + x) * 3
            for c in range(3):
                out[j + c] = (px[i + c] + px[i + 3 + c] +
                              px[i + SW * 3 + c] + px[i + SW * 3 + 3 + c]) // 4
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    draw()
    write_png("/output/entry.png")

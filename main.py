#!/usr/bin/env python3
"""Caught Red-Pawed: The Guilty Dog Christmas Picture Contest.

Draws one funny picture procedurally (standard library only) and writes it
as a PNG to /output/entry.png (1024x1024, well under 1 MiB).

Scene: a guilty golden dog sits beside a ruined Christmas dinner -- an
overturned roast platter, a tipped gravy boat, scattered food and crumbs --
under a Christmas tree, wearing a crooked Santa hat and doing its best
"It wasn't me" face. Caption banner across the top: IT WASN'T ME!
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (250, 238, 214)
CREAM_D = (238, 220, 186)
WALL = (196, 120, 92)          # warm terracotta wall
WALL_D = (178, 104, 78)
FLOOR = (146, 96, 58)          # wooden floor
FLOOR_D = (126, 80, 46)
FLOOR_L = (168, 114, 72)
TREE = (34, 110, 58)
TREE_D = (24, 88, 44)
TREE_L = (52, 138, 76)
GOLD = (212, 160, 48)
RED = (178, 34, 34)
RED_D = (140, 22, 22)
GREEN = (46, 125, 60)
WHITE = (255, 255, 255)
OFFWHITE = (244, 240, 228)
FUR = (216, 158, 94)          # golden dog
FUR_D = (186, 128, 66)
FUR_L = (238, 196, 138)
MUZZLE = (244, 214, 170)
EAR = (150, 96, 48)
NOSE = (40, 24, 18)
EYE_W = (255, 255, 255)
PUPIL = (30, 20, 16)
TURKEY = (146, 82, 32)
TURKEY_L = (176, 108, 48)
GRAVY = (122, 72, 28)
PLATE = (245, 244, 238)
PLATE_D = (214, 210, 198)
CRUMB = (120, 74, 30)
BERRY = (168, 32, 48)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        for x in range(x0, x1):
            buf[i], buf[i + 1], buf[i + 2] = c
            i += 3


def hline(x0, x1, y, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W, x1)
    for x in range(x0, x1):
        px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        if t < 0:
            continue
        dx = int(rx * (t ** 0.5))
        hline(cx - dx, cx + dx + 1, cy + dy, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            hline(int(xs[k]), int(xs[k + 1]) + 1, y, c)


def thick_line(x0, y0, x1, y1, r, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)


def ring(cx, cy, r, t, c):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if (r - t) ** 2 <= d2 <= r * r:
                px(cx + dx, cy + dy, c)


def ellipse_ring(cx, cy, rx, ry, t, c):
    """Thin outline of a flattened ellipse, matching a plate's rim."""
    import math
    steps = 720
    for i in range(steps):
        a = 2 * math.pi * i / steps
        for k in range(t):
            x = int(cx + (rx - k) * math.cos(a))
            y = int(cy + (ry - k) * math.sin(a))
            px(x, y, c)


# ------------------------------------------------------------- tiny font
# 5x7 glyphs for the caption.
FONT = {
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def draw_text(text, x, y, scale, c):
    cx = x
    for ch in text:
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row][col] == "1":
                    rect(cx + col * scale, y + row * scale,
                         cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- scene
def background():
    rect(0, 0, W, 640, WALL)
    # subtle wall stripes
    for x in range(0, W, 128):
        rect(x, 0, x + 4, 640, WALL_D)
    # wainscot line
    rect(0, 632, W, 644, CREAM_D)
    # floor
    rect(0, 644, W, H, FLOOR)
    for y in range(680, H, 72):
        rect(0, y, W, y + 4, FLOOR_D)
    for x in range(0, W, 170):
        rect(x, 644, x + 3, H, FLOOR_D)
    # rug under the mess
    ellipse(560, 880, 420, 110, (150, 46, 46))
    ellipse(560, 880, 390, 92, (178, 60, 52))


def christmas_tree():
    # left background tree
    poly([(150, 180), (60, 420), (240, 420)], TREE)
    poly([(160, 320), (50, 560), (270, 560)], TREE_D)
    poly([(150, 470), (40, 700), (280, 700)], TREE)
    # trunk
    rect(132, 690, 168, 760, (110, 70, 36))
    # star
    poly([(150, 128), (162, 158), (194, 160), (170, 180), (178, 212),
          (150, 194), (122, 212), (130, 180), (106, 160), (138, 158)], GOLD)
    # ornaments
    for (ox, oy, oc) in [(110, 300, RED), (185, 340, GOLD), (140, 420, BERRY),
                         (205, 470, RED), (95, 520, GOLD), (160, 560, BERRY),
                         (120, 640, RED), (210, 610, GOLD)]:
        circle(ox, oy, 14, oc)
        circle(ox - 4, oy - 4, 4, WHITE)
    # lights
    for i, (lx, ly) in enumerate([(120, 260), (170, 290), (100, 380), (190, 400),
                                 (140, 480), (210, 520), (90, 600), (180, 640)]):
        circle(lx, ly, 6, GOLD if i % 2 == 0 else (255, 220, 120))
    # garland swag across the top right
    thick_line(330, 120, 700, 200, 8, GREEN)
    thick_line(700, 200, 980, 110, 8, GREEN)
    for gx, gy in [(400, 140), (520, 175), (640, 195), (770, 185), (900, 140)]:
        circle(gx, gy, 10, RED)
        circle(gx, gy + 16, 8, GOLD)


def ruined_dinner():
    # --- overturned roast platter (right side, tipped on its side) ---
    ellipse(760, 800, 150, 46, PLATE_D)          # shadow / rim
    ellipse(745, 782, 150, 46, PLATE)
    # turkey spilled out of the platter, upside down
    ellipse(700, 730, 95, 52, TURKEY)
    ellipse(700, 716, 80, 40, TURKEY_L)
    # drumsticks, angled down-out from the bird
    thick_line(625, 720, 565, 745, 12, TURKEY)
    circle(560, 748, 16, OFFWHITE)
    thick_line(775, 720, 835, 745, 12, TURKEY)
    circle(840, 748, 16, OFFWHITE)
    # stuffing / roast potatoes scattered
    for (sx, sy, sr) in [(600, 790, 16), (640, 830, 13), (880, 800, 15),
                         (900, 850, 12), (560, 840, 12), (830, 880, 14)]:
        circle(sx, sy, sr, (196, 140, 70))
        circle(sx - 4, sy - 4, sr // 3, (222, 168, 92))
    # --- tipped gravy boat, gravy puddle ---
    ellipse(880, 905, 115, 26, GRAVY)           # puddle
    ellipse(850, 908, 60, 16, (104, 60, 22))
    poly([(880, 850), (950, 830), (962, 872), (905, 895)], OFFWHITE)  # hull
    poly([(950, 830), (978, 814), (962, 852)], OFFWHITE)              # spout
    ellipse(920, 852, 30, 12, PLATE_D)          # rim
    # --- empty plate (the dog ate everything), clear of the dog ---
    ellipse(610, 935, 90, 26, PLATE)
    ellipse(610, 930, 74, 19, OFFWHITE)
    ellipse_ring(610, 930, 74, 19, 3, PLATE_D)
    # fork beside it, bent
    thick_line(722, 905, 760, 948, 4, (190, 190, 190))
    thick_line(722, 905, 712, 878, 4, (190, 190, 190))
    thick_line(733, 898, 724, 872, 4, (190, 190, 190))
    thick_line(744, 891, 736, 866, 4, (190, 190, 190))
    # --- crumbs trail from platter to the dog ---
    for (cx, cy, cr) in [(660, 960, 7), (620, 970, 6), (575, 955, 7),
                         (530, 970, 6), (480, 950, 7), (440, 970, 6)]:
        circle(cx, cy, cr, CRUMB)
    # --- torn wrapping paper + bauble + candy cane ---
    poly([(880, 700), (930, 690), (915, 730), (872, 725)], RED)
    poly([(905, 720), (950, 730), (920, 760)], GOLD)
    circle(950, 930, 18, BERRY)
    circle(944, 924, 5, WHITE)
    thick_line(120, 900, 90, 800, 9, WHITE)
    for i in range(5):
        t = i / 4.0
        x = int(120 + (90 - 120) * t)
        y = int(900 + (800 - 900) * t)
        circle(x, y, 9, RED)
    # sprig of holly on the floor
    ellipse(300, 930, 26, 12, GREEN)
    ellipse(320, 945, 26, 12, TREE_L)
    for bx, by in [(306, 922), (322, 936), (312, 946)]:
        circle(bx, by, 7, BERRY)


def dog():
    # tail (behind body, left side, mostly tucked)
    thick_line(240, 830, 175, 755, 15, FUR_D)
    circle(172, 752, 16, FUR_L)
    # body, sitting
    ellipse(360, 800, 150, 140, FUR)
    ellipse(360, 830, 105, 105, FUR_L)          # chest
    # back haunch
    ellipse(250, 850, 80, 70, FUR_D)
    # ears, slightly back (the "caught" look)
    poly([(255, 560), (215, 450), (305, 475)], EAR)
    poly([(465, 560), (510, 450), (420, 470)], EAR)
    # head -- overlapping the body, no floating gap
    circle(360, 600, 125, FUR)
    # Santa hat, crooked
    poly([(255, 535), (335, 390), (430, 470), (360, 555)], RED)
    poly([(255, 535), (360, 555), (465, 530), (430, 470)], RED_D)
    ellipse(360, 540, 112, 24, WHITE)           # brim
    circle(335, 388, 25, WHITE)                 # pompom
    # muzzle
    ellipse(360, 665, 75, 50, MUZZLE)
    # nose
    ellipse(360, 635, 29, 19, NOSE)
    circle(352, 628, 6, (120, 120, 120))
    # mouth: small nervous wobble
    thick_line(360, 662, 332, 682, 5, NOSE)
    thick_line(360, 662, 390, 680, 5, NOSE)
    # gravy smear on the cheek -- the evidence
    ellipse(438, 670, 25, 11, GRAVY)
    ellipse(446, 663, 11, 6, (104, 60, 22))
    # big round innocent eyes, pupils shifted sideways (shifty glance)
    circle(302, 570, 40, EYE_W)
    circle(418, 570, 40, EYE_W)
    circle(318, 574, 15, PUPIL)                # looking to the side
    circle(434, 574, 15, PUPIL)
    circle(324, 568, 5, WHITE)
    circle(440, 568, 5, WHITE)
    # raised eyebrows, just under the hat brim
    thick_line(266, 516, 318, 505, 6, (120, 80, 40))
    thick_line(402, 505, 454, 516, 6, (120, 80, 40))
    # front legs and paws
    ellipse(300, 880, 42, 60, FUR)
    ellipse(420, 880, 42, 60, FUR)
    ellipse(300, 936, 46, 22, FUR_L)
    ellipse(420, 936, 46, 22, FUR_L)
    # one paw lifted, hovering over a crumb -- caught mid-crime
    ellipse(478, 895, 44, 20, FUR_L)
    circle(500, 912, 8, CRUMB)


def caption():
    # banner across the top
    rect(232, 28, 792, 108, RED)
    rect(232, 28, 792, 38, RED_D)
    rect(232, 98, 792, 108, RED_D)
    text = "IT WASN'T ME!"
    tw = text_width(text, 6)
    draw_text(text, (W - tw) // 2, 48, 6, WHITE)


def scene():
    background()
    christmas_tree()
    ruined_dinner()
    dog()
    caption()


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png"
    try:
        size = write_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "output", "entry.png")
        size = write_png(out)
    print("wrote %s %dx%d %d bytes" % (out, W, H, size))


if __name__ == "__main__":
    main()

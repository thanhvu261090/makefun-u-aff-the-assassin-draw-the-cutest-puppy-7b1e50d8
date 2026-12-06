#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun bounty u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.

Stdlib-only (os, struct, zlib, math). Draws one cute puppy with vector
shapes onto a 1024x1024 canvas and hand-encodes the PNG.
No network, no clock, no randomness: two runs are byte-identical.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024
buf = bytearray(W * H * 3)


def set_px(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def blend_px(x, y, r, g, b, a):
    """Blend colour over the pixel with coverage/alpha a in [0, 1]."""
    if 0 <= x < W and 0 <= y < H and a > 0.0:
        if a >= 1.0:
            set_px(x, y, r, g, b)
            return
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1.0 - a) + r * a + 0.5)
        buf[i + 1] = int(buf[i + 1] * (1.0 - a) + g * a + 0.5)
        buf[i + 2] = int(buf[i + 2] * (1.0 - a) + b * a + 0.5)


def hline(x0, x1, y, r, g, b, a=1.0):
    """Fill a horizontal span [x0, x1] on row y (floats ok, edges antialiased)."""
    if y < 0 or y >= H:
        return
    lo = max(0.0, x0)
    hi = min(float(W - 1), x1)
    if hi < lo:
        return
    xi0 = int(math.ceil(lo))
    xi1 = int(math.floor(hi))
    if xi0 <= xi1:
        if a >= 1.0:
            i = (y * W + xi0) * 3
            n = xi1 - xi0 + 1
            buf[i:i + n * 3] = bytes((r, g, b)) * n
        else:
            for x in range(xi0, xi1 + 1):
                blend_px(x, y, r, g, b, a)
    # antialiased edge pixels
    if xi0 > 0 and lo < xi0:
        blend_px(xi0 - 1, y, r, g, b, a * (xi0 - lo))
    if xi1 < W - 1 and hi > xi1:
        blend_px(xi1 + 1, y, r, g, b, a * (hi - xi1))


def fill_ellipse(cx, cy, rx, ry, color, a=1.0):
    r, g, b = color
    y0 = int(math.floor(cy - ry))
    y1 = int(math.ceil(cy + ry))
    for y in range(max(0, y0), min(H - 1, y1) + 1):
        dy = (y - cy) / ry
        if abs(dy) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        hline(cx - dx, cx + dx, y, r, g, b, a)


def fill_circle(cx, cy, radius, color, a=1.0):
    fill_ellipse(cx, cy, radius, radius, color, a)


def fill_rot_ellipse(cx, cy, rx, ry, angle_deg, color, a=1.0):
    """Rotated ellipse, antialiased by a 1px soft edge."""
    r, g, b = color
    th = math.radians(angle_deg)
    co, si = math.cos(th), math.sin(th)
    ext = max(rx, ry)
    x0 = int(math.floor(cx - ext))
    x1 = int(math.ceil(cx + ext))
    y0 = int(math.floor(cy - ext))
    y1 = int(math.ceil(cy + ext))
    for y in range(max(0, y0), min(H - 1, y1) + 1):
        for x in range(max(0, x0), min(W - 1, x1) + 1):
            dx, dy = x - cx, y - cy
            # inverse-rotate the point into the ellipse frame
            u = (dx * co + dy * si) / rx
            v = (-dx * si + dy * co) / ry
            d = u * u + v * v
            if d <= 0.81:
                blend_px(x, y, r, g, b, a)
            elif d < 1.21:
                edge = (1.1 - math.sqrt(d)) / 0.2
                blend_px(x, y, r, g, b, a * max(0.0, min(1.0, edge)))


def fill_polygon(points, color, a=1.0):
    """Scanline polygon fill (points: list of (x, y))."""
    r, g, b = color
    ys = [p[1] for p in points]
    y0 = int(math.floor(min(ys)))
    y1 = int(math.ceil(max(ys)))
    n = len(points)
    for y in range(max(0, y0), min(H - 1, y1) + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                t = (yc - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            hline(xs[k], xs[k + 1], y, r, g, b, a)


def thick_line(x0, y0, x1, y1, width, color, a=1.0):
    """A line drawn as a chain of small circles (round caps)."""
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / (width * 0.4)))
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2.0, color, a)


def quad_bezier(x0, y0, cx, cy, x1, y1, width, color, a=1.0):
    """Thick quadratic bezier curve, drawn as a chain of circles."""
    steps = 48
    px, py = x0, y0
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * x0 + 2 * mt * t * cx + t * t * x1
        y = mt * mt * y0 + 2 * mt * t * cy + t * t * y1
        thick_line(px, py, x, y, width, color, a)
        px, py = x, y


def sparkle(cx, cy, size, color, a=1.0):
    """A four-point star sparkle."""
    s = size
    fill_polygon([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28),
                  (cx + s, cy), (cx + s * 0.28, cy + s * 0.28),
                  (cx, cy + s), (cx - s * 0.28, cy + s * 0.28),
                  (cx - s, cy), (cx - s * 0.28, cy - s * 0.28)], color, a)


def heart(cx, cy, s, color, a=1.0):
    """A small heart centred near (cx, cy)."""
    fill_circle(cx - s * 0.45, cy - s * 0.25, s * 0.5, color, a)
    fill_circle(cx + s * 0.45, cy - s * 0.25, s * 0.5, color, a)
    fill_polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
                  (cx, cy + s * 0.95)], color, a)


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 246, 230)
CREAM_BOT = (255, 223, 192)
DOT = (251, 227, 200)
SHADOW = (196, 150, 105)
HEAD = (242, 193, 132)
HEAD_LIGHT = (248, 211, 158)
EAR = (156, 107, 63)
EAR_INNER = (192, 138, 82)
MUZZLE = (255, 248, 236)
BODY = (246, 217, 160)
CHEST = (255, 243, 220)
DARK = (42, 26, 16)
WHITE = (255, 255, 255)
NOSE = (222, 95, 115)
TONGUE = (242, 139, 155)
TONGUE_LINE = (214, 110, 128)
BLUSH = (240, 160, 168)
BOW = (232, 93, 106)
BOW_DARK = (201, 68, 84)
TOE = (200, 154, 94)
SPARK = (255, 214, 120)
HEART_C = (244, 150, 158)


def draw():
    # ---- background: warm vertical gradient
    for y in range(H):
        t = y / (H - 1)
        r = int(CREAM_TOP[0] + (CREAM_BOT[0] - CREAM_TOP[0]) * t)
        g = int(CREAM_TOP[1] + (CREAM_BOT[1] - CREAM_TOP[1]) * t)
        b = int(CREAM_TOP[2] + (CREAM_BOT[2] - CREAM_TOP[2]) * t)
        i = y * W * 3
        buf[i:i + W * 3] = bytes((r, g, b)) * W

    # ---- soft background dots
    for (x, y, rad) in [(110, 130, 34), (920, 110, 28), (880, 880, 40),
                        (120, 860, 30), (930, 520, 22), (90, 470, 24),
                        (700, 120, 20), (330, 90, 18)]:
        fill_circle(x, y, rad, DOT, 0.55)

    # ---- tiny background hearts and sparkles
    heart(150, 250, 22, HEART_C, 0.45)
    heart(880, 250, 18, HEART_C, 0.45)
    heart(905, 700, 20, HEART_C, 0.4)
    heart(130, 690, 18, HEART_C, 0.4)
    sparkle(220, 180, 16, SPARK, 0.8)
    sparkle(820, 170, 14, SPARK, 0.8)
    sparkle(860, 780, 15, SPARK, 0.7)
    sparkle(170, 780, 13, SPARK, 0.7)

    # ---- ground shadow
    fill_ellipse(512, 905, 330, 42, SHADOW, 0.35)

    # ---- tail (behind body, right side)
    fill_rot_ellipse(775, 795, 92, 52, -35, HEAD, 1.0)
    fill_rot_ellipse(812, 765, 48, 30, -35, HEAD_LIGHT, 1.0)

    # ---- body (sitting)
    fill_ellipse(512, 800, 265, 175, BODY, 1.0)
    # chest patch
    fill_ellipse(512, 810, 165, 130, CHEST, 1.0)

    # ---- ears (big floppy, behind the head)
    fill_rot_ellipse(298, 500, 92, 175, 18, EAR, 1.0)
    fill_rot_ellipse(726, 500, 92, 175, -18, EAR, 1.0)
    # inner ears
    fill_rot_ellipse(312, 505, 52, 120, 18, EAR_INNER, 1.0)
    fill_rot_ellipse(712, 505, 52, 120, -18, EAR_INNER, 1.0)

    # ---- head
    fill_circle(512, 470, 235, HEAD, 1.0)
    # forehead tuft (three little spikes, centre-top)
    fill_polygon([(486, 248), (512, 198), (538, 248), (526, 262), (512, 238),
                  (498, 262)], HEAD_LIGHT, 1.0)
    # light patch on top of head
    fill_ellipse(512, 300, 120, 55, HEAD_LIGHT, 0.55)

    # ---- muzzle
    fill_ellipse(512, 565, 155, 100, MUZZLE, 1.0)

    # ---- eyes: big, dark, glossy
    for ex in (415, 609):
        fill_circle(ex, 435, 46, DARK, 1.0)
        fill_circle(ex - 15, 418, 16, WHITE, 1.0)
        fill_circle(ex + 14, 452, 7, WHITE, 0.9)
    # happy eye arcs (upper lash lines)
    quad_bezier(372, 400, 415, 372, 458, 400, 7, DARK, 1.0)
    quad_bezier(566, 400, 609, 372, 652, 400, 7, DARK, 1.0)

    # ---- blush cheeks
    fill_ellipse(360, 540, 48, 30, BLUSH, 0.55)
    fill_ellipse(664, 540, 48, 30, BLUSH, 0.55)

    # ---- nose
    fill_ellipse(512, 515, 46, 30, NOSE, 1.0)
    fill_polygon([(472, 522), (552, 522), (512, 552)], NOSE, 1.0)
    fill_ellipse(496, 505, 12, 7, (255, 255, 255), 0.75)

    # ---- mouth: two curves down from the nose, with a happy tongue
    quad_bezier(512, 552, 478, 585, 452, 588, 7, DARK, 1.0)
    quad_bezier(512, 552, 546, 585, 572, 588, 7, DARK, 1.0)
    # tongue sticking out
    fill_ellipse(512, 628, 34, 48, TONGUE, 1.0)
    thick_line(512, 600, 512, 668, 5, TONGUE_LINE, 1.0)

    # ---- front paws
    for px in (395, 629):
        fill_ellipse(px, 905, 82, 58, BODY, 1.0)
        fill_ellipse(px, 895, 60, 40, CHEST, 1.0)
        # toe lines
        thick_line(px - 26, 878, px - 26, 928, 5, TOE, 1.0)
        thick_line(px + 26, 878, px + 26, 928, 5, TOE, 1.0)

    # ---- little red bow on the left side of the head (soft looped bow)
    fill_rot_ellipse(318, 302, 58, 32, -28, BOW, 1.0)
    fill_rot_ellipse(402, 302, 58, 32, 28, BOW, 1.0)
    fill_circle(360, 302, 22, BOW_DARK, 1.0)
    fill_circle(353, 295, 7, WHITE, 0.8)

    # ---- final sparkles near the puppy
    sparkle(250, 330, 14, SPARK, 0.9)
    sparkle(790, 330, 12, SPARK, 0.9)
    sparkle(512, 130, 15, SPARK, 0.9)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    comp = zlib.compress(raw, 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    draw()
    path = os.path.join(outdir, "entry.png")
    write_png(path)
    print(path)


if __name__ == "__main__":
    main()

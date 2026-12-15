"""Shared drawing helpers for the episode scenes: labels, arrows, landscape."""
import math

from PIL import ImageDraw

import flat2d as F
from flat2d import (INK, WHITE, W, H, U, P, L, font, clamp, ease_out, smooth,
                    lerp, shade, line, circle, ellipse, rrect, poly)

TAG_FILL = (255, 249, 238)


def tag(d, x, y, text, size=34, fill=INK, anchor="mm", bg=TAG_FILL, pad=14, bw=5):
    """Label with a solid backing plate so it stays readable over any art."""
    f = font(size)
    tw = d.textlength(text, font=f) / U
    w, h = tw + 2 * pad, size + 2 * pad
    if anchor == "lm":
        x = x + w / 2
    elif anchor == "rm":
        x = x - w / 2
    rrect(d, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), 16, bg, INK, bw)
    d.text(P(x, y - 1), text, font=f, fill=fill, anchor="mm")


def arrow(d, p0, p1, col=INK, w=6, head=22, u=1.0, dash=None):
    """Arrow from p0 to p1; u trims the drawn part so it can animate."""
    if u <= 0.01:
        return
    x0, y0 = p0
    x1, y1 = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
    ang = math.atan2(y1 - y0, x1 - x0)
    hx, hy = x1 - math.cos(ang) * head * 0.75, y1 - math.sin(ang) * head * 0.75
    if dash:
        steps = max(2, int(math.hypot(hx - x0, hy - y0) / dash))
        for i in range(0, steps, 2):
            a0 = i / steps
            a1 = min(1.0, (i + 1) / steps)
            line(d, [(lerp(x0, hx, a0), lerp(y0, hy, a0)), (lerp(x0, hx, a1), lerp(y0, hy, a1))], col, w)
    else:
        line(d, [(x0, y0), (hx, hy)], col, w)
    poly(d, [(x1, y1),
             (x1 - math.cos(ang - 0.42) * head, y1 - math.sin(ang - 0.42) * head),
             (x1 - math.cos(ang + 0.42) * head, y1 - math.sin(ang + 0.42) * head)], col, col, 2)


def dim_line(d, p0, p1, text, col=INK, size=28, off=0.0, u=1.0):
    """Dimension line with ticks and a centred label."""
    x0, y0 = p0
    x1, y1 = p1
    arrow(d, (x0, y0), (x1, y1), col, 4, 16, u)
    arrow(d, (x1, y1), (x0, y0), col, 4, 16, u)
    if u > 0.95:
        tag(d, (x0 + x1) / 2, (y0 + y1) / 2 + off, text, size, col)


def stars(d, t, n=90, col=(238, 242, 250), w=1500, h=2500):
    for i in range(n):
        sx = (i * 197 + 60) % w
        sy = (i * 263 + 40) % h
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        circle(d, (sx, sy), (2 + (i % 3) * 1.6) * tw, col, None, 0)


def sky_band(d, y0, y1, col, w=1500):
    d.rectangle([0, int(y0 * U), int(w * U), int(y1 * U)], fill=col)


def hills(d, ground, col, col2=None, seed=0, amp=90, step=210):
    """Two flat layers of hills behind the ground line."""
    for k, (c, a, o) in enumerate(((col2 or shade(col, 0.9), amp * 1.5, -120), (col, amp, 0))):
        pts = [(0, ground + o)]
        x = 0
        i = 0
        while x <= 1560:
            hh = a * (0.55 + 0.45 * math.sin(i * 1.7 + seed + k * 2.1))
            pts.append((x, ground + o - hh))
            x += step
            i += 1
        pts += [(1560, ground + o), (1560, 2600), (0, 2600)]
        poly(d, pts, c, INK, 6)


def ground_plane(d, y, col, line_col=INK, hatch=None, w=1500):
    d.rectangle([0, int(y * U), int(w * U), int(2600 * U)], fill=col)
    line(d, [(0, y), (w, y)], line_col, 7)
    if hatch:
        for i in range(26):
            x = i * 60
            line(d, [(x, y), (x - 46, y + 46)], hatch, 3)


def water(d, y, col, line_col=INK, amp=10, step=90, t=0.0, w=1500, bottom=2600):
    d.rectangle([0, int(y * U), int(w * U), int(bottom * U)], fill=col)
    pts = [(x, y + amp * math.sin(x / 130.0 + t * 1.6)) for x in range(0, int(w) + step, step)]
    line(d, pts, line_col, 6)


def panel(d, box, r=26, fill=(255, 250, 240), bw=6, shadow=10):
    F.plate(d, box, r=r, fill=fill, bw=bw, shadow=shadow)


def doc(d, x, y, s=1.0, rot_=0.0, lines=4, fill=WHITE):
    """Sheet of paper with a few text lines — treaties, orders, reports."""
    w, h = 220 * s, 280 * s
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    if rot_:
        pts = [F.rot(p, rot_, (x, y)) for p in pts]
    poly(d, pts, fill, INK, 6)
    for i in range(lines):
        yy = y - h / 2 + 54 * s + i * 44 * s
        line(d, [(x - w / 2 + 34 * s, yy), (x + w / 2 - 34 * s - (40 * s if i == lines - 1 else 0), yy)],
             shade(INK, 1.6), 5)


def question(d, x, y, s=1.0, col=(224, 122, 95)):
    f = font(int(300 * s))
    d.text(P(x, y), "?", font=f, fill=col, anchor="mm")


def tree(d, x, y, s=1.0, col=(96, 142, 110), col2=(74, 112, 88)):
    line(d, [(x, y), (x, y - 70 * s)], shade(INK, 1.8), 8)
    poly(d, [(x - 40 * s, y - 62 * s), (x, y - 150 * s), (x + 40 * s, y - 62 * s)], col, INK, 5)
    poly(d, [(x - 30 * s, y - 110 * s), (x, y - 176 * s), (x + 30 * s, y - 110 * s)], col2, INK, 5)


def house(d, x, y, s=1.0, col=(236, 214, 178), roof=(224, 122, 95)):
    rrect(d, (x - 60 * s, y - 96 * s, x + 60 * s, y), 8, col, INK, 6)
    poly(d, [(x - 76 * s, y - 96 * s), (x, y - 160 * s), (x + 76 * s, y - 96 * s)], roof, INK, 6)
    rrect(d, (x - 20 * s, y - 52 * s, x + 20 * s, y), 4, shade(col, 0.85), INK, 4)


def cloud(d, x, y, s=1.0, col=(255, 251, 244)):
    for (dx, dy, r) in ((-34, 0, 30), (0, -14, 38), (36, 2, 28)):
        circle(d, (x + dx * s, y + dy * s), r * s, col, INK, 5)


def bolt(d, x, y, s=1.0, col=(226, 87, 43)):
    poly(d, [(x, y - 46 * s), (x - 26 * s, y + 6 * s), (x - 4 * s, y + 6 * s),
             (x - 12 * s, y + 46 * s), (x + 26 * s, y - 10 * s), (x + 4 * s, y - 10 * s)], col, INK, 5)


def check(d, x, y, s=1.0, col=(129, 178, 154)):
    circle(d, (x, y), 34 * s, col, INK, 6)
    line(d, [(x - 16 * s, y + 2 * s), (x - 3 * s, y + 16 * s), (x + 18 * s, y - 14 * s)], INK, 7)


def cross(d, x, y, s=1.0, col=(224, 122, 95)):
    circle(d, (x, y), 34 * s, col, INK, 6)
    line(d, [(x - 14 * s, y - 14 * s), (x + 14 * s, y + 14 * s)], INK, 7)
    line(d, [(x - 14 * s, y + 14 * s), (x + 14 * s, y - 14 * s)], INK, 7)


def leader(d, p0, p1, col=INK, w=4):
    """Thin leader line from an object to its label."""
    line(d, [p0, p1], col, w)
    circle(d, p0, 7, col, None, 0)

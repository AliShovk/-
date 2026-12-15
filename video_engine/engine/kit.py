"""Reusable scene kit: backgrounds, framed diagrams, hooks and finales."""
import math

import flat2d as F
import props as PR
from flat2d import (INK, WHITE, W, H, U, P, L, font, clamp, ease_out, back_out, lerp,
                    shade, line, circle, ellipse, rrect, poly)

PAPER = (247, 242, 231)
GRID = (236, 228, 213)


def bg_paper(d, grid=True, w=1500, h=2500):
    d.rectangle([0, 0, int(w * U), int(h * U)], fill=PAPER)
    if grid:
        for i in range(0, w + 1, 150):
            line(d, [(i, 0), (i, h)], GRID, 3)
        for i in range(0, h + 1, 150):
            line(d, [(0, i), (w, i)], GRID, 3)


def bg_horizon(d, sky, ground, horizon=1420, w=1500, h=2500, sun=True):
    d.rectangle([0, 0, int(w * U), int(h * U)], fill=ground)
    d.rectangle([0, 0, int(w * U), int(horizon * U)], fill=sky)
    line(d, [(0, horizon), (w, horizon)], INK, 7)
    if sun:
        circle(d, (1180, 420), 96, (255, 236, 190), INK, 6)


def bg_night(d, t, sky=(26, 32, 44), stars=70, col=(150, 162, 186)):
    d.rectangle([0, 0, int(1500 * U), int(2500 * U)], fill=sky)
    PR.stars(d, t, stars, col)


def bg_water(d, t, top=760, water=(52, 96, 122), deep=(26, 52, 72)):
    d.rectangle([0, 0, int(1500 * U), int(2500 * U)], fill=deep)
    d.rectangle([0, int(top * U), int(1500 * U), int(2500 * U)], fill=water)
    pts = [(x, top + 9 * math.sin(x / 120.0 + t * 1.4)) for x in range(0, 1560, 90)]
    line(d, pts, (168, 214, 232), 6)


def frame_panel(d, box, title=None, fill=(255, 252, 244), bw=7, tab=None):
    """Diagram window with an optional title tab on top."""
    x0, y0, x1, y1 = box
    F.plate(d, box, r=26, fill=fill, bw=bw, shadow=10)
    if title:
        f = font(32)
        tw = d.textlength(title, font=f) / U + 48
        rrect(d, (x0 + 34, y0 - 34, x0 + 34 + tw, y0 + 34), 18, tab or (226, 87, 43), INK, 5)
        d.text(P(x0 + 34 + tw / 2, y0 - 1), title, font=f, fill=WHITE, anchor="mm")


def hook_title(d, t, p, lines, y=430, size=104, col=None):
    """Big headline that slams in, line by line."""
    col = col or INK
    for i, text in enumerate(lines):
        u = back_out(clamp((p - 0.06 * i) / 0.22))
        if u <= 0:
            continue
        f = font(max(8, size * (0.72 + 0.28 * u)))
        d.text(P(750, y + i * (size + 14)), text, font=f, fill=col, anchor="mm")


def finale_question(d, t, p, text, y=1180, size=64):
    """Question card that pops in at the end of a scene."""
    if p < 0.12:
        return
    u = back_out(clamp((p - 0.12) / 0.25))
    f = font(size)
    tw = d.textlength(text, font=f) / U
    w = tw + 110
    rrect(d, (750 - w / 2, y - 70, 750 + w / 2, y + 70), 34, (255, 249, 238), INK, 7)
    d.text(P(750, y - 2), text, font=f, fill=INK, anchor="mm")


def scale_bar(d, x, y, w, label, col=INK, ticks=4, size=26):
    """Horizontal scale with ticks — reads as a measured drawing."""
    line(d, [(x, y), (x + w, y)], col, 5)
    for i in range(ticks + 1):
        xx = x + w * i / ticks
        line(d, [(xx, y - 16), (xx, y + 16)], col, 5)
    PR.tag(d, x + w / 2, y + 54, label, size, col)

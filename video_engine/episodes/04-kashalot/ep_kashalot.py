"""Episode 04: «Зачем кашалоту 2 тонны воска в голове» — flat 2D."""
import math
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "engine")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import settings as S  # noqa: E402
import flat2d as F  # noqa: E402
import props as PR  # noqa: E402
import kit as K  # noqa: E402
from episode import Cam  # noqa: E402
from flat2d import (INK, CORAL, MUSTARD, WHITE, W, H, U,
                    DUR, T, SCENES, clamp, ease_out, back_out, lerp, P, L, font,
                    line, circle, ellipse, rrect, poly, shade)

DEEP = (18, 40, 62)
MID = (26, 62, 92)
WHALE = (74, 92, 108)
WHALE_D = (54, 70, 84)
WAX = (238, 206, 128)
WAX_D = (206, 170, 96)


def prog(i, t):
    a, b = SCENES[i]
    return clamp((t - a) / max(0.001, b - a))


def whale(d, x, y, s=1.0, ang=0.0, flip=False, body=WHALE):
    """Sperm whale profile: blunt head on the left, fluke on the right."""
    sgn = -1 if flip else 1

    def T(px, py):
        p = F.rot((px * s, py * s), ang, (0, 0))
        return (x + p[0] * sgn, y + p[1])

    upper = [(-340, -80), (-320, -140), (-230, -160), (-110, -140), (40, -95), (180, -50), (300, -6)]
    lower = [(300, 30), (170, 66), (30, 88), (-110, 96), (-250, 88), (-330, 50)]
    poly(d, [T(px, py) for (px, py) in upper + lower], body, INK, 7)
    # jaw line
    poly(d, [T(-340, 20), T(-330, 50), T(-120, 96), T(-120, 62)], shade(body, 0.9), INK, 5)
    # tail fluke
    poly(d, [T(300, -8), T(430, -110), T(392, -8), T(430, 70), T(300, 26)], body, INK, 6)
    # fin
    poly(d, [T(-20, 84), T(50, 168), T(96, 76)], shade(body, 0.86), INK, 5)
    # eye
    circle(d, T(-150, -30), 9 * s, WHITE, INK, 3)
    circle(d, T(-148, -30), 4 * s, INK, None, 0)
    return T


def squid(d, x, y, s=1.0, ang=0.0):
    def T(px, py):
        p = F.rot((px * s, py * s), ang, (0, 0))
        return (x + p[0], y + p[1])
    ellipse(d, T(0, 0), 46 * s, 30 * s, (196, 120, 128), INK, 5)
    for i in range(5):
        a = -26 + i * 13
        line(d, [T(40 * s, 0), T((110 + 20 * (i % 3)) * s, math.sin(math.radians(a)) * 70 * s)],
             (196, 120, 128), 8)
    for sgn in (-1, 1):
        poly(d, [T(-10 * s, -26 * s * sgn), T(-70 * s, -60 * s * sgn), T(-20 * s, -6 * s * sgn)],
             (168, 96, 108), INK, 4)


def scene0(d, t):
    """Hook: two kilometres down, on a breath."""
    p = prog(0, t)
    d.rectangle([0, 0, int(1500 * U), int(2500 * U)], fill=DEEP)
    d.rectangle([0, 0, int(1500 * U), int(700 * U)], fill=(40, 104, 132))
    for i in range(9):
        yy = 700 + i * 190
        line(d, [(0, yy), (1500, yy)], (30, 74, 104), 4)
    whale(d, 700, 900 + 40 * math.sin(t * 0.8), 1.15, ang=14)
    # depth ruler
    line(d, [(1230, 380), (1230, 1700)], (150, 190, 210), 6)
    for i in range(5):
        yy = 380 + i * 330
        line(d, [(1180, yy), (1280, yy)], (150, 190, 210), 5)
        d.text(P(1320, yy), f"{i * 500}", font=font(30), fill=(170, 200, 216), anchor="lm")
    d.text(P(1320, 240), "м", font=font(28), fill=(170, 200, 216), anchor="lm")
    squid(d, 420, 1560, 1.0, 20)
    K.hook_title(d, t, p, ["2 км", "вниз"], y=520, size=96, col=(240, 226, 190))


def scene1(d, t):
    """The head is full of wax: a zoomed cutaway next to the animal."""
    p = prog(1, t)
    K.bg_night(d, t, (24, 56, 82), 30, (120, 160, 180))
    whale(d, 640, 980, 0.9, ang=0)
    K.frame_panel(d, (300, 1300, 1200, 1700), "разрез головы", fill=(250, 250, 246))
    # skull inside the head
    poly(d, [(420, 1620), (520, 1380), (760, 1370), (860, 1500), (700, 1640), (500, 1650)],
         (198, 204, 206), INK, 6)
    if p > 0.2:
        u = ease_out(clamp((p - 0.2) / 0.5))
        ellipse(d, (600, 1460), 118 * u, 74 * u, WAX, INK, 6)
        ellipse(d, (600, 1580), 92 * u, 28 * u, (150, 186, 200), INK, 5)
        PR.tag(d, 930, 1470, "воск", 26, (60, 44, 30))
        PR.tag(d, 930, 1580, "воздух", 26, (40, 70, 90))
    PR.tag(d, 750, 1800, "в голове до 2 тонн воска", 30, (240, 226, 190))


def scene2(d, t):
    """Cold wax is dense; warm wax expands."""
    p = prog(2, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 520, 1280, 1500), "воск и плавучесть")
    # two states side by side
    for i, (cx, hot) in enumerate(((470, False), (980, True))):
        u = ease_out(clamp((p - i * 0.12) / 0.4))
        r = (86 + 26 * u) if hot else 86
        circle(d, (cx, 900), r, WAX if hot else WAX_D, INK, 7)
        for k in range(7):
            a = k * 51 + t * 20 * (1 if hot else 0.3)
            line(d, [(cx + math.cos(math.radians(a)) * (r + 12),
                      cy := 900 + math.sin(math.radians(a)) * (r + 12)),
                     (cx + math.cos(math.radians(a)) * (r + 46),
                      900 + math.sin(math.radians(a)) * (r + 46))],
                 CORAL if hot else (120, 150, 170), 5)
        PR.tag(d, cx, 1120, "тёплый" if hot else "холодный", 30, CORAL if hot else (90, 120, 140))
    PR.arrow(d, (600, 900), (860, 900), INK, 6, 20, clamp((p - 0.3) / 0.4))
    d.text(P(750, 780), "кровь греет", font=font(30), fill=shade(INK, 1.5), anchor="mm")
    d.text(P(750, 1350), "объём растёт — плотность падает", font=font(32), fill=INK, anchor="mm")
    d.text(P(750, 1420), "кит идёт вниз без взмаха хвостом", font=font(30), fill=CORAL, anchor="mm")


def scene3(d, t):
    """Dive: the whale drops like a stone."""
    p = prog(3, t)
    d.rectangle([0, 0, int(1500 * U), int(2500 * U)], fill=MID)
    for i in range(12):
        yy = 400 + i * 160
        line(d, [(0, yy), (1500, yy)], (34, 76, 106), 4)
    u = ease_out(clamp(p / 0.8))
    wy = lerp(700, 1420, u)
    whale(d, 700, wy, 1.2, ang=62)
    for i in range(6):
        sx = 380 + i * 130
        line(d, [(sx, wy - 260 - 90 * u), (sx, wy - 200 - 90 * u)], (150, 196, 216), 6)
    squid(d, 500, 1720, 1.1, -30)
    PR.tag(d, 1050, 1250, "без взмаха", 30, (240, 226, 190))
    PR.arrow(d, (1050, 1350), (1050, 1600), (240, 226, 190), 6, 20, clamp((p - 0.4) / 0.4))


def scene4(d, t):
    """The same wax is an acoustic lens."""
    p = prog(4, t)
    K.bg_night(d, t, (20, 48, 72), 30, (110, 150, 172))
    whale(d, 600, 1120, 1.05, ang=6, flip=True)
    # clicks fan out of the melon and focus into a beam
    if p > 0.15:
        g = clamp((p - 0.15) / 0.5)
        for i in range(9):
            a = -34 + i * 8.5
            x0 = 1160 + 20 * math.cos(math.radians(a))
            y0 = 1050 + 20 * math.sin(math.radians(a))
            x1 = x0 + 120 * math.cos(math.radians(a)) * g
            y1 = y0 + 120 * math.sin(math.radians(a)) * g
            line(d, [(x0, y0), (x1, y1)], (200, 232, 244), 5)
        for k in range(4):
            r = 40 + k * 60
            d.arc([P(1160 - r, 1050 - r), P(1160 + r, 1050 + r)], -60, 60, fill=(200, 232, 244), width=L(5))
        PR.arrow(d, (1140, 1050), (1300 + 40 * g, 1050), (200, 232, 244), 7, 22, g)
        PR.tag(d, 900, 830, "луч эхолокации", 28, (200, 232, 244))
    squid(d, 1210, 1330, 0.85, 190)


def scene5(d, t):
    """Sucker scars on the head — the squid fights back."""
    p = prog(5, t)
    K.bg_night(d, t, (22, 52, 78), 26, (110, 150, 172))
    whale(d, 690, 1240, 1.55, ang=0)
    if p > 0.2:
        g = clamp((p - 0.2) / 0.4)
        for i in range(11):
            cx = 430 + (i * 83) % 400
            cy = 1090 + (i * 61) % 190
            circle(d, (cx, cy), 15, (208, 150, 140, int(220 * g)), INK, 3)
            circle(d, (cx, cy), 6, (170, 110, 104, int(220 * g)), None, 0)
        PR.tag(d, 640, 780, "следы щупалец", 30, (240, 200, 180))
    F.hero(d, 1140, 1620, 220, {"front_arm": (-60, 30), "head": 6, "look": 3, "mouth": "o", "brow": 5}, flip=True)


def scene6(d, t):
    """Question."""
    p = prog(6, t)
    K.bg_night(d, t, (18, 44, 66), 30, (100, 140, 164))
    whale(d, 750, 1180, 1.1, ang=6)
    PR.question(d, 750, 760, 1.0, (240, 226, 190))
    K.finale_question(d, t, p, "кто сильнее?", 1100, 56)
    F.hero(d, 300, 1300, 240, {"front_arm": (-70, 30), "head": 8, "look": 4, "mouth": "o", "brow": 5})


SCENE_FN = [scene0, scene1, scene2, scene3, scene4, scene5, scene6]
CAMS = [Cam(750, 1150, 1.02), Cam(750, 1100, 1.02), Cam(750, 1050, 1.02),
        Cam(750, 1150, 1.02), Cam(750, 1100, 1.04), Cam(750, 1150, 1.06),
        Cam(750, 1050, 1.04)]
CAPS = [
    (0, "два километра на одном вдохе"),
    (1, "в голове — две тонны воска"),
    (2, "воск меняет плотность"),
    (3, "вниз без взмаха хвостом"),
    (4, "та же масса — акустическая линза"),
    (5, "шрамы от щупалец"),
    (6, "кто сильнее?"),
]
STICK = {
    1: ("2 ТОННЫ", 0.45, CORAL),
    3: ("БЕЗ ВЗМАХА", 0.5, (240, 226, 190)),
}

if __name__ == "__main__":
    import episode as EP

    EP.main(SCENE_FN, CAMS, CAPS, STICK,
            endcard=("ПОДПИШИСЬ", "океан, о котором не рассказывают", "СОХРАНИ, ЧТОБЫ НЕ ПОТЕРЯТЬ"),
            shake={3: 3}, bg=DEEP)

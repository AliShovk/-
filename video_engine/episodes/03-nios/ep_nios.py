"""Episode 03: «Озеро, убившее 1700 человек» — flat 2D."""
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

NIGHT = (20, 28, 40)
DEEP = (18, 34, 50)
WATER = (46, 90, 114)
WATER_L = (92, 150, 176)
GAS = (216, 226, 206)
HUT = (120, 104, 84)
HUT_R = (168, 132, 96)


def prog(i, t):
    a, b = SCENES[i]
    return clamp((t - a) / max(0.001, b - a))


def hut(d, x, y, s=1.0, col=HUT):
    rrect(d, (x - 70 * s, y - 110 * s, x + 70 * s, y), 10, col, INK, 6)
    poly(d, [(x - 88 * s, y - 110 * s), (x, y - 186 * s), (x + 88 * s, y - 110 * s)], HUT_R, INK, 6)
    rrect(d, (x - 22 * s, y - 62 * s, x + 22 * s, y), 4, (60, 50, 44), INK, 4)


def fallen(d, x, y, s=1.0, col=(198, 190, 176), flip=False):
    sgn = -1 if flip else 1
    ellipse(d, (x, y), 74 * s, 20 * s, col, INK, 4)
    circle(d, (x + 78 * s * sgn, y - 4 * s), 17 * s, col, INK, 4)
    line(d, [(x - 40 * s * sgn, y + 4 * s), (x - 74 * s * sgn, y + 16 * s)], col, 10)


def cow(d, x, y, s=1.0, col=(150, 142, 128)):
    ellipse(d, (x, y), 86 * s, 34 * s, col, INK, 5)
    circle(d, (x + 92 * s, y - 6 * s), 22 * s, col, INK, 4)
    for dx in (-50, -10, 40):
        line(d, [(x + dx * s, y + 18 * s), (x + dx * s, y + 40 * s)], INK, 6)


def gas_band(d, pts, thick=90, col=GAS, alpha=120):
    top = [(x, y - thick) for (x, y) in pts]
    d.polygon([P(*q) for q in top] + [P(*q) for q in pts[::-1]], fill=(*col, alpha))


def lake(d, t, y=1200, col=WATER):
    d.rectangle([0, int(y * U), int(1500 * U), int(2500 * U)], fill=col)
    pts = [(x, y + 8 * math.sin(x / 140.0 + t * 1.5)) for x in range(0, 1560, 80)]
    line(d, pts, WATER_L, 6)


def scene0(d, t):
    """Hook: the village that did not wake up."""
    p = prog(0, t)
    K.bg_night(d, t, NIGHT, 50, (90, 104, 130))
    d.rectangle([0, 0, int(1500 * U), int(620 * U)], fill=(14, 20, 30))
    circle(d, (1120, 520), 84, (236, 238, 226), None, 0)
    circle(d, (1088, 496), 70, (14, 20, 30), None, 0)
    d.polygon([P(0, 1080), P(420, 900), P(900, 1040), P(1500, 960), P(1500, 1240), P(0, 1240)],
              fill=(38, 46, 58), outline=INK, width=L(6))
    lake(d, t, 1240, (40, 78, 100))
    d.rectangle([0, int(1620 * U), int(1500 * U), int(2500 * U)], fill=(64, 62, 54))
    line(d, [(0, 1620), (1500, 1620)], INK, 6)
    for (hx, hs) in ((330, 1.0), (760, 0.85), (1180, 0.95)):
        hut(d, hx, 1620, hs)
    for (bx, by, fl) in ((500, 1760, False), (940, 1740, True), (1260, 1790, False)):
        fallen(d, bx, by, 1.0, (198, 190, 176), fl)
    cow(d, 700, 1850, 0.9)
    if p > 0.3:
        g = ease_out(clamp((p - 0.3) / 0.5))
        pts = [(0, 1640), (400, 1650), (900, 1640), (1500, 1660)]
        gas_band(d, pts, 150 * g, GAS, 150)
        PR.tag(d, 400, 1470, "невидимое облако", 30, MUSTARD)


def scene1(d, t):
    """Number: 1700 people, 3500 animals."""
    p = prog(1, t)
    K.bg_night(d, t, (16, 22, 32), 40, (80, 94, 120))
    lake(d, t, 1500, (34, 66, 86))
    d.text(P(750, 620), "1986", font=font(120), fill=(226, 232, 236), anchor="mm")
    d.text(P(750, 760), "озеро Ниос, Камерун", font=font(40), fill=(168, 180, 196), anchor="mm")
    if p > 0.2:
        u = back_out(clamp((p - 0.2) / 0.3))
        d.text(P(750, 1000), "1 700", font=font(int(190 * (0.7 + 0.3 * u))), fill=MUSTARD, anchor="mm")
        d.text(P(750, 1130), "человек за одну ночь", font=font(42), fill=(214, 222, 230), anchor="mm")
    if p > 0.55:
        PR.tag(d, 750, 1300, "и 3 500 голов скота", 34, MUSTARD)


def scene2(d, t):
    """Cross-section: the gas sits at the bottom under pressure."""
    p = prog(2, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 520, 1280, 1580), "разрез озера")
    rrect(d, (300, 600, 1200, 1420), 10, (196, 222, 232), INK, 6)
    rrect(d, (300, 980, 1200, 1420), 0, (120, 172, 196), INK, 5)
    rrect(d, (300, 1180, 1200, 1420), 0, (74, 128, 156), INK, 5)
    poly(d, [(300, 1420), (470, 1300), (620, 1360), (760, 1280), (900, 1350), (1060, 1290), (1200, 1420)],
         (86, 70, 62), INK, 6)
    for i in range(46):
        gx = 330 + (i * 137) % 840
        gy = 1200 + (i * 61) % 190
        circle(d, (gx, gy), 9, MUSTARD, INK, 3)
    PR.tag(d, 750, 1340, "CO2 растворён в воде", 30, MUSTARD)
    for i in range(4):
        x = 420 + i * 200
        PR.arrow(d, (x, 700), (x, 960), (74, 128, 156), 5, 16, ease_out(clamp(p / 0.4)))
    PR.tag(d, 750, 660, "давление воды", 28, (60, 110, 140))


def scene3(d, t):
    """Trigger: a landslide lifts the deep water."""
    p = prog(3, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 520, 1280, 1560), "оползень")
    rrect(d, (300, 600, 1200, 1400), 10, (188, 216, 228), INK, 6)
    rrect(d, (300, 1150, 1200, 1400), 0, (74, 128, 156), INK, 5)
    u = ease_out(clamp(p / 0.55))
    poly(d, [(300, 700), (300 + 40 * u, 700), (420 + 260 * u, 1180), (300, 1180)], (120, 96, 76), INK, 6)
    for i in range(7):
        cx = 300 + 60 + i * 22 * u
        cy = 760 + i * 58 * u
        circle(d, (cx, cy), 16, (150, 124, 96), INK, 4)
    if p > 0.35:
        g = clamp((p - 0.35) / 0.5)
        for i in range(26):
            bx = 400 + (i * 149) % 760
            by = 1380 - ((t * 260 + i * 130) % 700) * g
            circle(d, (bx, by), 11 + (i % 3) * 4, (226, 232, 214, 210), INK, 3)
        PR.arrow(d, (750, 1160), (750, 780), CORAL, 7, 24, g)
        PR.tag(d, 980, 820, "вода поднялась", 28, CORAL)


def scene4(d, t):
    """The cloud flows downhill and suffocates everything for 25 km."""
    p = prog(4, t)
    K.bg_night(d, t, (26, 30, 34), 30, (70, 80, 96))
    surf = [(0, 900), (300, 980), (600, 1120), (900, 1290), (1200, 1440), (1500, 1560)]
    poly(d, surf + [(1500, 2400), (0, 2400)], (48, 52, 48), INK, 6)
    for (tx, ty, ts) in ((420, 1040, 0.9), (700, 1180, 0.8), (980, 1340, 0.85)):
        PR.tree(d, tx, ty, ts, (86, 104, 84), (66, 84, 68))
    if p > 0.1:
        g = ease_out(clamp((p - 0.1) / 0.6))
        cut = lerp(150, 1500, g)
        pts = [(x, y) for (x, y) in surf if x <= cut]
        if len(pts) > 1:
            gas_band(d, pts, 170, GAS, 160)
            PR.tag(d, 900, 1120, "CO2 тяжелее воздуха", 30, MUSTARD)
    PR.arrow(d, (420, 1780), (1240, 1780), MUSTARD, 7, 24, clamp((p - 0.4) / 0.4))
    PR.tag(d, 830, 1690, "25 км от берега", 32, MUSTARD)


def scene5(d, t):
    """Fix: the degassing pipe."""
    p = prog(5, t)
    K.bg_night(d, t, (20, 28, 40), 40, (86, 100, 126))
    lake(d, t, 1080, (44, 88, 112))
    rrect(d, (700, 500, 800, 1560), 8, (198, 204, 200), INK, 7)
    for i in range(5):
        yy = 640 + i * 190
        line(d, [(706, yy), (794, yy)], shade((198, 204, 200), 0.85), 6)
    if p > 0.2:
        g = clamp((p - 0.2) / 0.5)
        for i in range(16):
            fy = 500 - ((t * 300 + i * 90) % 460) * g
            fx = 750 + 40 * math.sin(i * 1.7 + t * 2)
            circle(d, (fx, fy), 14 + (i % 3) * 5, (226, 232, 214, 170), None, 0)
        PR.arrow(d, (880, 640), (880, 340), (200, 214, 220), 6, 20, g)
        PR.tag(d, 1050, 480, "газ уходит вверх", 28, (200, 214, 220))
    PR.tag(d, 750, 1640, "труба-дегазатор", 32, MUSTARD)
    d.text(P(750, 1720), "газ выпускают понемногу, каждый день", font=font(30), fill=(176, 190, 204), anchor="mm")


def scene6(d, t):
    """Question."""
    p = prog(6, t)
    K.bg_night(d, t, (18, 24, 34), 40, (80, 94, 120))
    lake(d, t, 1300, (40, 80, 104))
    PR.question(d, 750, 700, 1.1, MUSTARD)
    K.finale_question(d, t, p, "а если труб не хватит?", 1050, 54)
    F.hero(d, 290, 1180, 250, {"front_arm": (-70, 30), "head": 8, "look": 4, "mouth": "o", "brow": 5})


SCENE_FN = [scene0, scene1, scene2, scene3, scene4, scene5, scene6]
CAMS = [Cam(750, 1300, 1.02), Cam(750, 1150, 1.02), Cam(750, 1100, 1.02),
        Cam(750, 1080, 1.02), Cam(750, 1250, 1.02), Cam(750, 1150, 1.02),
        Cam(750, 1050, 1.04)]
CAPS = [
    (0, "озеро убило деревню за ночь"),
    (1, "1 700 человек, 3 500 животных"),
    (2, "газ копился на дне тысячи лет"),
    (3, "оползень поднял глубинную воду"),
    (4, "облако стекло по склонам"),
    (5, "трубы выпускают газ понемногу"),
    (6, "а если не хватит?"),
]
STICK = {
    1: ("БЕЗ ОГНЯ", 0.62, MUSTARD),
    4: ("1,5× ТЯЖЕЛЕЕ", 0.55, CORAL),
}

if __name__ == "__main__":
    import episode as EP

    EP.main(SCENE_FN, CAMS, CAPS, STICK,
            endcard=("ПОДПИШИСЬ", "катастрофы, о которых молчат", "СОХРАНИ, ЧТОБЫ НЕ ПОТЕРЯТЬ"),
            shake={3: 4, 4: 3})

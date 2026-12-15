"""Episode 05: «Реактор под трибунами стадиона» — flat 2D."""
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
from flat2d import (INK, CREAM, CORAL, MUSTARD, TEAL, TEAL_D, WHITE, SAND, W, H, U,
                    DUR, T, SCENES, clamp, ease_out, back_out, lerp, P, L, font,
                    line, circle, ellipse, rrect, poly, shade)

NAVY = (44, 58, 78)
BRICK = (66, 70, 76)
BRICK_L = (92, 96, 102)
URAN = (86, 120, 168)
GROUND = 1830.0


def prog(i, t):
    a, b = SCENES[i]
    return clamp((t - a) / max(0.001, b - a))


def stadium(d, x, y, s=1.0, cut=False):
    """Side view of the west stand; cut=True opens the space underneath."""
    rrect(d, (x - 420 * s, y - 250 * s, x + 420 * s, y), 16 * s, (206, 196, 176), INK, 7)
    for i in range(7):
        xx = x - 380 * s + i * 118 * s
        rrect(d, (xx, y - 300 * s, xx + 96 * s, y - 240 * s), 6 * s, (188, 176, 156), INK, 5)
    if cut:
        rrect(d, (x - 250 * s, y - 190 * s, x + 250 * s, y - 20 * s), 10 * s, (250, 246, 236), INK, 5)
    return y - 190 * s


def pile(d, x, y, s=1.0, layers=6, cols=7, glow=0.0):
    """Stack of graphite bricks with uranium cubes inside."""
    bw, bh = 52 * s, 40 * s
    for row in range(layers):
        for col in range(cols):
            if (row + col) % 5 == 0:
                continue
            bx = x + (col - cols / 2) * bw
            by = y - row * bh
            rrect(d, (bx, by - bh, bx + bw - 4 * s, by), 3 * s, BRICK, INK, 3)
            line(d, [(bx + 6 * s, by - bh + 8 * s), (bx + bw - 10 * s, by - bh + 8 * s)], BRICK_L, 2)
    for row in range(1, layers - 1, 2):
        for col in range(1, cols - 1, 2):
            bx = x + (col - cols / 2) * bw
            by = y - row * bh
            rrect(d, (bx + 8 * s, by - bh + 10 * s, bx + bw - 12 * s, by - 6 * s), 3 * s,
                  URAN if glow < 0.5 else shade(URAN, 1.25), INK, 3)


def neutron(d, x, y, r=8, col=CORAL, alpha=255):
    circle(d, (x, y), r, (*col, alpha) if alpha < 255 else col, None, 0)


def scene0(d, t):
    """Hook: the reactor sat under the west stand."""
    p = prog(0, t)
    K.bg_paper(d)
    d.rectangle([0, int(1700 * U), int(1500 * U), int(2500 * U)], fill=(206, 196, 176))
    line(d, [(0, 1700), (1500, 1700)], INK, 6)
    stadium(d, 750, 1780, 1.25, cut=True)
    pile(d, 750, 1720, 0.7, 4, 5, 0.0)
    PR.tag(d, 750, 1400, "реактор под трибунами", 32, CORAL)
    d.text(P(750, 640), "первый в мире", font=font(46), fill=shade(INK, 1.5), anchor="mm")
    PR.arrow(d, (750, 760), (750, 1180), CORAL, 7, 24, ease_out(clamp(p / 0.4)))


def scene1(d, t):
    """Title: Chicago, 1942, the pile under the west stand."""
    p = prog(1, t)
    K.bg_paper(d)
    stadium(d, 750, 1820, 1.25, cut=True)
    pile(d, 750, 1760, 0.7, 4, 5, 0.0)
    PR.tag(d, 750, 1440, "западная трибуна", 28, CORAL)
    d.text(P(750, 620), "ЧИКАГО", font=font(86), fill=INK, anchor="mm")
    d.text(P(750, 740), "1942", font=font(130), fill=CORAL, anchor="mm")
    d.text(P(750, 860), "«Чикагская поленница»", font=font(40), fill=TEAL_D, anchor="mm")


def scene2(d, t):
    """6 tonnes of uranium, 45 000 graphite blocks."""
    p = prog(2, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 520, 1280, 1520), "из чего собрали")
    pile(d, 700, 1420, 1.1, 6, 7, clamp((p - 0.3) * 2))
    PR.leader(d, (700, 1180), (960, 1080), CORAL, 4)
    PR.tag(d, 1040, 1050, "уран", 28, CORAL)
    PR.leader(d, (560, 1300), (400, 1180), (60, 90, 110), 4)
    PR.tag(d, 340, 1150, "графит", 28, TEAL_D)
    K.scale_bar(d, 320, 1560, 660, "6 т урана · 45 000 блоков", INK, 6, 26)


def scene3(d, t):
    """Graphite slows the neutrons and the chain reaction runs."""
    p = prog(3, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 560, 1280, 1480), "цепная реакция")
    pile(d, 640, 1420, 0.95, 4, 5, 1.0)
    g = clamp((p - 0.1) / 0.5)
    for i in range(20):
        a = i * 2.399
        r = 50 + (i % 6) * 66 * (0.4 + g)
        neutron(d, 620 + math.cos(a) * r, 1180 + math.sin(a) * r * 0.7, 7 + (i % 3) * 2,
                 CORAL, int(235 * g))
    PR.tag(d, 620, 700, "каждый нейтрон рождает новые", 26, CORAL)
    PR.tag(d, 1000, 980, "графит замедляет", 26, TEAL_D)


def scene4(d, t):
    """The cadmium rod eats the neutrons and stops it."""
    p = prog(4, t)
    K.bg_paper(d)
    K.frame_panel(d, (220, 560, 1280, 1480), "ручное управление")
    pile(d, 640, 1420, 0.95, 4, 5, 1.0)
    u = ease_out(clamp((p - 0.15) / 0.45))
    rod_y = lerp(520, 940, u)
    rrect(d, (980, rod_y - 220, 1044, rod_y + 180), 8, (150, 152, 158), INK, 6)
    PR.tag(d, 1130, rod_y + 60, "кадмий", 28, (90, 96, 104))
    PR.arrow(d, (1012, rod_y - 300), (1012, rod_y - 240), (90, 96, 104), 5, 16, clamp(u * 2))
    if u > 0.6:
        for i in range(6):
            PR.cross(d, 760 + (i % 3) * 90, 1120 + (i // 3) * 90, 0.4, (150, 152, 158))
        PR.tag(d, 620, 900, "реакция погашена", 30, TEAL_D)
    F.hero(d, 330, 1520, 300, {"front_arm": (-58, 30), "head": 4, "look": 3, "mouth": "flat"})


def scene5(d, t):
    """28 minutes on the console."""
    p = prog(5, t)
    K.bg_paper(d)
    d.rectangle([0, int(1620 * U), int(1500 * U), int(2500 * U)], fill=(214, 202, 180))
    line(d, [(0, 1620), (1500, 1620)], INK, 6)
    rrect(d, (330, 1280, 1170, 1620), 16, (150, 152, 158), INK, 8)
    for i in range(4):
        circle(d, (420 + i * 90, 1360), 16, MUSTARD if i % 2 else (120, 180, 160), INK, 4)
    rrect(d, (600, 1420, 900, 1500), 8, (60, 70, 80), INK, 5)
    on = p > 0.4
    circle(d, (1040, 1240), 34, (255, 226, 140) if on else (120, 118, 112), INK, 6)
    if on:
        circle(d, (1040, 1240), 58, (255, 226, 140, 70), None, 0)
        PR.tag(d, 750, 940, "28 минут реакции", 36, CORAL)
    d.text(P(750, 820), "2 декабря 1942", font=font(38), fill=shade(INK, 1.5), anchor="mm")
    F.hero(d, 470, 1620, 360, {"front_arm": (-46 - 6 * math.sin(t * 2), 34), "back_arm": (8, 12),
                               "head": 6, "look": 3, "mouth": "o" if on else "flat", "brow": 3})


def scene6(d, t):
    """The city around it, and the question."""
    p = prog(6, t)
    K.bg_paper(d, grid=False)
    d.rectangle([0, 0, int(1500 * U), int(2500 * U)], fill=(232, 226, 210))
    for i in range(9):
        line(d, [(i * 190, 400), (i * 190, 1800)], (218, 210, 192), 10)
    for i in range(6):
        line(d, [(200, 500 + i * 240), (1300, 500 + i * 240)], (218, 210, 192), 10)
    rrect(d, (620, 940, 880, 1140), 10, (206, 196, 176), INK, 6)
    if p > 0.1:
        u = ease_out(clamp((p - 0.1) / 0.5))
        circle(d, (750, 1040), 110 + 380 * u, (200, 60, 44, 40), CORAL, 6)
    PR.question(d, 750, 700, 0.9, CORAL)
    K.finale_question(d, t, p, "чем рисковали?", 1330, 54)
    F.hero(d, 300, 1240, 250, {"front_arm": (-70, 30), "head": 8, "look": 4, "mouth": "o", "brow": 5})


SCENE_FN = [scene0, scene1, scene2, scene3, scene4, scene5, scene6]
CAMS = [Cam(750, 1150, 1.02), Cam(750, 1200, 1.02), Cam(750, 1050, 1.02),
        Cam(750, 1050, 1.02), Cam(750, 1050, 1.02), Cam(750, 1250, 1.04),
        Cam(750, 1080, 1.02)]
CAPS = [
    (0, "реактор под трибунами стадиона"),
    (1, "Чикаго, 1942 год"),
    (2, "6 т урана и 45 000 блоков"),
    (3, "графит замедлял нейтроны"),
    (4, "стержни гасили реакцию вручную"),
    (5, "28 минут на критическом режиме"),
    (6, "чем рисковали физики?"),
]
STICK = {
    0: ("БЕЗ ЗАЩИТЫ", 0.5, CORAL),
    5: ("28 МИНУТ", 0.6, MUSTARD),
}

if __name__ == "__main__":
    import episode as EP

    EP.main(SCENE_FN, CAMS, CAPS, STICK,
            endcard=("ПОДПИШИСЬ", "история науки без глянца", "СОХРАНИ, ЧТОБЫ НЕ ПОТЕРЯТЬ"),
            shake={2: 3})

"""Episode 02: «Наклонная броня: почему снаряд рикошетит» — flat 2D."""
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

STEEL = (141, 150, 157)
STEEL_D = (104, 113, 120)
ARMOR = (120, 130, 136)
GROUND = 1830.0


def prog(i, t):
    a, b = SCENES[i]
    return clamp((t - a) / max(0.001, b - a))


def shell(d, x, y, ang=0, s=1.0, col=CORAL):
    """AP shell: pointed body with a tracer, drawn along `ang` degrees."""
    body = [(-70 * s, -18 * s), (30 * s, -18 * s), (70 * s, 0), (30 * s, 18 * s), (-70 * s, 18 * s)]
    pts = [F.rot((x + px, y + py), ang, (x, y)) for (px, py) in body]
    poly(d, pts, col, INK, 5)
    tail = [F.rot((x - 70 * s, y - 18 * s), ang, (x, y)), F.rot((x - 104 * s, y - 34 * s), ang, (x, y)),
            F.rot((x - 104 * s, y + 34 * s), ang, (x, y)), F.rot((x - 70 * s, y + 18 * s), ang, (x, y))]
    poly(d, tail, shade(col, 0.8), INK, 4)


def plate(d, x, y, w, h, ang=0, col=ARMOR, hole=None, label=None):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = [F.rot((x + px, y + py), ang, (x, y)) for (px, py) in pts]
    poly(d, pts, col, INK, 7)
    for i in range(3):
        off = -w / 2 + w * (i + 1) / 4
        p0 = F.rot((x + off, y - h / 2 + 10), ang, (x, y))
        p1 = F.rot((x + off, y + h / 2 - 10), ang, (x, y))
        line(d, [p0, p1], shade(col, 0.88), 4)
    if hole:
        circle(d, (x, y), hole, (40, 40, 42), INK, 4)
    if label:
        PR.tag(d, x, y - h / 2 - 44, label, 30)


def tank_hull(d, x, y, w=760, h=250, glacis=46, flip=False):
    """Side silhouette of a hull with a sloped front plate."""
    sgn = -1 if flip else 1
    body = [(x - w / 2 * sgn, y), (x + w / 2 * sgn, y), (x + w / 2 * sgn, y - h),
            (x - (w / 2 - 150) * sgn, y - h), (x - w / 2 * sgn, y - h + 90)]
    poly(d, body, STEEL, INK, 8)
    rrect(d, (x - w / 2 + 60, y - h - 60, x + w / 2 - 200, y - h + 10), 16, shade(STEEL, 0.86), INK, 7)
    line(d, [(x + 90 * sgn, y - h - 150), (x + 90 * sgn, y - h - 60)], STEEL_D, 16)
    for bx in (x - w / 2 + 130, x + w / 2 - 130):
        circle(d, (bx, y + 4), 54, shade(INK, 1.5), INK, 6)
        circle(d, (bx, y + 4), 20, STEEL, INK, 4)
    return body


def scene0(d, t):
    """Hook: the thick plate is pierced, the thin slanted one holds."""
    p = prog(0, t)
    K.bg_paper(d)
    d.text(P(750, 300), "одна и та же пушка", font=font(38), fill=shade(INK, 1.5), anchor="mm")
    # left: 100 mm vertical plate, pierced
    plate(d, 520, 1180, 90, 620, 0, ARMOR, hole=42, label="100 мм")
    u = ease_out(clamp(p / 0.35))
    shell(d, lerp(300, 640, u), 1180, 0, 1.0, CORAL)
    if p > 0.4:
        shell(d, 700, 1180, 8, 0.9, shade(CORAL, 0.9))
    PR.tag(d, 520, 1560, "пробита", 34, CORAL)
    # right: 50 mm plate at 60°, holds and deflects
    plate(d, 1000, 1150, 70, 480, -52, ARMOR, label="50 мм")
    if p > 0.2:
        v = ease_out(clamp((p - 0.2) / 0.3))
        shell(d, lerp(830, 940, v), lerp(1290, 1180, v), -12, 1.0, CORAL)
    if p > 0.5:
        w = ease_out(clamp((p - 0.5) / 0.3))
        PR.arrow(d, (1000, 1100), (1000 + 250 * w, 1100 - 210 * w), CORAL, 7, 24, w)
        PR.tag(d, 1090, 800, "рикошет", 32, CORAL)
    PR.tag(d, 1000, 1560, "выдержала", 34, TEAL_D)
    K.hook_title(d, t, p, ["50 мм", "крепче 100"], y=480, size=92, col=CORAL)


def scene1(d, t):
    """Why: the path inside the metal gets longer."""
    p = prog(1, t)
    K.bg_paper(d)
    K.frame_panel(d, (240, 620, 1260, 1500), "разрез сверху")
    # straight hit
    rrect(d, (520, 760, 640, 1080), 6, ARMOR, INK, 6)
    line(d, [(300, 920), (580, 920)], shade(INK, 1.5), 5)
    PR.arrow(d, (300, 920), (700, 920), CORAL, 6, 20, ease_out(clamp(p / 0.3)))
    if p > 0.25:
        line(d, [(522, 920), (638, 920)], CORAL, 12)
    PR.tag(d, 580, 1120, "путь 100 мм", 28, CORAL)
    # slanted hit
    pts = [F.rot((900 + px, 900 + py), -34, (900, 900)) for (px, py) in
           [(-46, -170), (46, -170), (46, 170), (-46, 170)]]
    poly(d, pts, ARMOR, INK, 6)
    if p > 0.35:
        PR.arrow(d, (700, 1180), (960, 940), shade(INK, 1.4), 5, 18, 1.0, dash=18)
        PR.tag(d, 1010, 1150, "путь ×2,5", 28, CORAL)
        line(d, [(886, 812), (944, 946)], CORAL, 12)
    d.text(P(750, 1430), "тот же лист, но под углом", font=font(30), fill=shade(INK, 1.6), anchor="mm")


def scene2(d, t):
    """Ricochet: the sloped plate turns the shell away."""
    p = prog(2, t)
    K.bg_horizon(d, (206, 226, 232), (222, 214, 196), 1420, sun=False)
    tank_hull(d, 760, 1500, 820, 260)
    poly(d, [(340, 1410), (490, 1240), (560, 1240), (410, 1410)], shade(ARMOR, 0.9), INK, 6)
    u = ease_out(clamp(p / 0.4))
    sx = lerp(210, 470, u)
    sy = lerp(1600, 1250, u)
    shell(d, sx, sy, -42, 1.0, CORAL)
    if p > 0.45:
        w = ease_out(clamp((p - 0.45) / 0.35))
        PR.arrow(d, (520, 1230), (520 + 300 * w, 1230 - 380 * w), CORAL, 7, 24, w)
        PR.tag(d, 900, 900, "энергия ушла вверх", 30, CORAL)
    F.hero(d, 1000, 1500, 210, {"front_arm": (-30, 40), "mouth": "o", "brow": 4}, flip=True)


def scene3(d, t):
    """Vertical plate: fragments go inside."""
    p = prog(3, t)
    K.bg_paper(d)
    K.frame_panel(d, (240, 560, 1260, 1520), "вертикальная плита")
    rrect(d, (760, 700, 830, 1400), 6, ARMOR, INK, 6)
    PR.tag(d, 795, 1460, "плита", 28)
    u = ease_out(clamp(p / 0.35))
    shell(d, lerp(300, 760, u), 1050, 0, 1.0, CORAL)
    if p > 0.35:
        PR.arrow(d, (760, 1050), (1000, 1050), CORAL, 6, 20, ease_out(clamp((p - 0.35) / 0.25)))
    # fragments inside
    if p > 0.45:
        g = clamp((p - 0.45) / 0.4)
        for i in range(9):
            fx = 860 + (i * 47) % 330
            fy = 900 + (i * 91) % 380
            s = 12 * g
            poly(d, [(fx, fy - s), (fx + s, fy), (fx, fy + s * 0.8), (fx - s * 0.7, fy)],
                 CORAL, INK, 3)
        PR.tag(d, 1010, 1350, "осколки внутри", 30, CORAL)
    F.hero(d, 1030, 1240, 250, {"front_arm": (-70, 50), "back_arm": (-40, 40), "mouth": "o", "brow": 6})


def scene4(d, t):
    """Modern armour: sloped plates and a layered sandwich."""
    p = prog(4, t)
    K.bg_paper(d)
    # sandwich
    layers = [(880, (206, 212, 216), "сталь"), (960, (150, 160, 166), "керамика"),
              (1040, (206, 212, 216), "сталь"), (1120, (232, 226, 212), "подбой")]
    for i, (y, col, name) in enumerate(layers):
        u = ease_out(clamp((p - i * 0.08) / 0.3))
        if u <= 0:
            continue
        w = 600 * u
        rrect(d, (330, y, 330 + w, y + 66), 8, col, INK, 5)
        if u > 0.9:
            PR.tag(d, 1060, y + 33, name, 28)
    PR.tag(d, 710, 800, "слоёная броня", 34, TEAL_D)
    # pike nose
    if p > 0.45:
        u = back_out(clamp((p - 0.45) / 0.3))
        poly(d, [(750, 1260 - 120 * u), (1030, 1520), (750, 1440)], shade(STEEL, 1.02), INK, 7)
        poly(d, [(750, 1260 - 120 * u), (470, 1520), (750, 1440)], STEEL, INK, 7)
        for bx in (560, 940):
            circle(d, (bx, 1540), 44, shade(INK, 1.5), INK, 5)
        PR.tag(d, 750, 1620, "«щучий нос»", 32, TEAL_D)


def scene5(d, t):
    """Weak spot: the roof."""
    p = prog(5, t)
    K.bg_horizon(d, (196, 210, 224), (206, 198, 180), 1420, sun=False)
    # tank seen from the front, roof highlighted
    poly(d, [(430, 1500), (1070, 1500), (1010, 1240), (490, 1240)], STEEL, INK, 8)
    poly(d, [(490, 1240), (1010, 1240), (980, 1180), (520, 1180)], shade(STEEL, 0.82), INK, 7)
    PR.tag(d, 750, 1140, "крыша: 30–40 мм", 30, CORAL)
    # missile from above
    if p > 0.2:
        u = ease_out(clamp((p - 0.2) / 0.45))
        my = lerp(300, 1000, u)
        rrect(d, (730, my - 90, 770, my), 10, WHITE, INK, 5)
        poly(d, [(730, my), (750, my + 46), (770, my)], CORAL, INK, 5)
        PR.arrow(d, (750, my + 70), (750, my + 170), CORAL, 6, 20, clamp(u * 2))
    F.hero(d, 300, 1500, 240, {"front_arm": (-60, 40), "look": 4, "mouth": "o", "brow": 5})


def scene6(d, t):
    """Question."""
    p = prog(6, t)
    K.bg_paper(d, grid=False)
    poly(d, [(520, 1180), (980, 1180), (940, 1050), (560, 1050)], STEEL, INK, 8)
    PR.question(d, 750, 800, 1.05, CORAL)
    K.finale_question(d, t, p, "а сверху?", 1250, 58)
    F.hero(d, 290, 1240, 240, {"front_arm": (-70, 30), "head": 8, "look": 3, "mouth": "o", "brow": 5})


SCENE_FN = [scene0, scene1, scene2, scene3, scene4, scene5, scene6]
CAMS = [Cam(750, 1200, 1.02), Cam(750, 1150, 1.04), Cam(750, 1250, 1.04),
        Cam(750, 1150, 1.02), Cam(750, 1200, 1.02), Cam(750, 1250, 1.06),
        Cam(750, 1080, 1.06)]
CAPS = [
    (0, "тонкая крепче толстой"),
    (1, "путь внутри металла длиннее"),
    (2, "угол разворачивает снаряд"),
    (3, "вертикальная плита не спасает"),
    (4, "наклон плюс слои"),
    (5, "крыша — слабое место"),
    (6, "чем это грозит?"),
]
STICK = {
    3: ("ОСКОЛКИ", 0.55, CORAL),
    5: ("30 ММ", 0.62, MUSTARD),
}

if __name__ == "__main__":
    import episode as EP

    EP.main(SCENE_FN, CAMS, CAPS, STICK,
            endcard=("ПОДПИШИСЬ", "разборы техники без воды", "СОХРАНИ, ЧТОБЫ НЕ ПОТЕРЯТЬ"),
            shake={3: 4})

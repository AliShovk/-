"""Episode 01: «Секретный ядерный поезд СССР» — flat 2D."""
import json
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
from episode import Cam  # noqa: E402
from flat2d import (INK, CREAM, CREAM_D, FLOOR, CORAL, MUSTARD, TEAL, TEAL_D, SKY, WHITE,
                    BLUE, SAND, GREEN, W, H, U, CW, CH, FPS, DUR, T, SCENES,
                    clamp, smooth, ease_out, ease_in, back_out, lerp, P, L, font,
                    line, circle, ellipse, rrect, poly, shade)

SC_W, SC_H = 1500, 2500
GROUND = 1830.0
SW, SH = int(SC_W * U), int(SC_H * U)
CAP_Y = 1692

NIGHT = (26, 30, 34)
TUNNEL = (46, 52, 58)
TUNNEL_D = (34, 39, 44)
STEEL = (141, 150, 157)
STEEL_D = (104, 113, 120)
RAIL = (168, 176, 182)
SILO = (72, 80, 88)


def prog(i, t):
    a, b = SCENES[i]
    return clamp((t - a) / max(0.001, b - a))


def bg_night(d, t):
    d.rectangle([0, 0, SW, SH], fill=NIGHT)
    for i in range(7):
        d.arc([P(250 - i * 26, 380 - i * 26), P(1250 + i * 26, 1830 + i * 26)], 180, 360,
              fill=TUNNEL if i % 2 == 0 else TUNNEL_D, width=L(10))


def rails(d, y_near=1830, y_far=980, x_near=420, x_far=110, col=RAIL):
    """Two rails in perspective with sleepers, vanishing toward the tunnel."""
    for sgn in (-1, 1):
        line(d, [(750 + sgn * x_near, y_near), (750 + sgn * x_far, y_far)], col, 8)
    n = 9
    for i in range(n):
        u = i / (n - 1)
        y = lerp(y_near, y_far, u ** 0.85)
        half = lerp(x_near, x_far, u ** 0.85) + 26
        line(d, [(750 - half, y), (750 + half, y)], shade(TUNNEL, 1.35), 12)


def missile(d, x, y, s=1.0, up=0.0, col=WHITE):
    """ICBM standing on its tail at (x, y); up shifts it for launch."""
    y -= up
    rrect(d, (x - 26 * s, y - 250 * s, x + 26 * s, y), 12 * s, col, INK, 5)
    poly(d, [(x - 26 * s, y - 250 * s), (x, y - 330 * s), (x + 26 * s, y - 250 * s)], CORAL, INK, 5)
    for sgn in (-1, 1):
        poly(d, [(x + sgn * 24 * s, y - 40 * s), (x + sgn * 56 * s, y - 6 * s),
                 (x + sgn * 24 * s, y - 4 * s)], STEEL_D, INK, 4)


def wagon(d, x, y, w=430, h=250, cut=False, fill=STEEL, label=None):
    """Side view of one rail car; cut=True opens the roof to show the inside."""
    rrect(d, (x, y - h, x + w, y), 14, fill, INK, 7)
    if cut:
        rrect(d, (x + 18, y - h + 26, x + w - 18, y - 22), 10, (250, 246, 236), INK, 5)
    else:
        for i in range(3):
            rrect(d, (x + 26 + i * (w - 52) / 3, y - h + 34, x + 26 + i * (w - 52) / 3 + 46,
                      y - h + 96), 6, shade(fill, 0.86), INK, 4)
    # bogies
    for bx in (x + 74, x + w - 74):
        circle(d, (bx, y + 26), 26, shade(INK, 1.5), INK, 5)
        circle(d, (bx, y + 26), 9, STEEL, INK, 3)
    return x + w


def flatcar(d, x, y, w=460, h=90):
    rrect(d, (x, y - h, x + w, y), 8, STEEL_D, INK, 7)
    for bx in (x + 80, x + w - 80):
        circle(d, (bx, y + 24), 24, shade(INK, 1.5), INK, 5)


def rocket_cradle(d, x, y, s=1.0, tilt=-7):
    """Missile lying on two cradle blocks, nose to the right."""
    cx, cy = x, y - 40 * s
    for dx in (-170, 130):
        poly(d, [(cx + (dx - 26) * s, cy), (cx + (dx + 26) * s, cy),
                 (cx + (dx + 16) * s, cy - 52 * s), (cx + (dx - 16) * s, cy - 52 * s)],
             shade(STEEL, 0.78), INK, 5)
    L0, R0 = cx - 240 * s, cx + 150 * s
    body = [F.rot(p_, tilt, (cx, cy - 90 * s)) for p_ in
            [(L0, cy - 58 * s), (R0, cy - 58 * s), (R0, cy - 132 * s), (L0, cy - 132 * s)]]
    poly(d, body, (247, 243, 233), INK, 6)
    poly(d, [F.rot(p_, tilt, (cx, cy - 90 * s)) for p_ in
             [(R0, cy - 132 * s), (R0 + 92 * s, cy - 95 * s), (R0, cy - 58 * s)]], CORAL, INK, 6)
    poly(d, [F.rot(p_, tilt, (cx, cy - 90 * s)) for p_ in
             [(L0, cy - 132 * s), (L0 - 62 * s, cy - 150 * s), (L0 - 48 * s, cy - 62 * s), (L0, cy - 58 * s)]],
         STEEL_D, INK, 5)
    for dx in (-70, 30):
        p0 = F.rot((cx + dx * s, cy - 132 * s), tilt, (cx, cy - 90 * s))
        p1 = F.rot((cx + dx * s, cy - 58 * s), tilt, (cx, cy - 90 * s))
        line(d, [p0, p1], (206, 200, 190), 7)


def smoke(d, x, y, t, n=5, s=1.0, col=(226, 222, 214)):
    for i in range(n):
        k = (t * 0.9 + i / n) % 1.0
        r = (18 + 44 * k) * s
        a = int(120 * (1 - k))
        circle(d, (x + 26 * math.sin(i * 2.1 + t) * s, y - 60 * k * s), r, (*col, a), None, 0)


# ------------------------------------------------------------------ scenes
def scene0(d, t):
    """Hook: the train rolls out of the tunnel, missile on the flatcar."""
    p = prog(0, t)
    d.rectangle([0, 0, SW, SH], fill=NIGHT)
    # night sky above the ridge
    d.rectangle([0, 0, SW, int(700 * U)], fill=(24, 28, 36))
    PR.stars(d, t, 40, (150, 160, 180))
    # ridge with the tunnel portal on the left
    d.polygon([P(0, 1180), P(300, 980), P(760, 1120), P(1500, 1040), P(1500, 1830), P(0, 1830)],
              fill=(46, 52, 58), outline=INK, width=L(7))
    rrect(d, (250, 940, 660, 1470), 110, (22, 26, 30), INK, 8)
    d.ellipse([P(250, 940), P(660, 1380)], fill=(18, 22, 26))
    d.rectangle([P(250, 1160), P(660, 1470)], fill=(18, 22, 26))
    # rails coming out to the right
    line(d, [(60, 1470), (1500, 1470)], RAIL, 9)
    line(d, [(60, 1502), (1500, 1502)], RAIL, 9)
    for i in range(11):
        x = 120 + i * 130
        line(d, [(x, 1452), (x, 1520)], shade(STEEL, 0.6), 10)
    # loco
    rrect(d, (600, 1180, 890, 1470), 22, STEEL, INK, 8)
    rrect(d, (628, 1216, 780, 1310), 10, (58, 68, 76), INK, 5)
    rrect(d, (630, 1350, 858, 1420), 8, shade(STEEL, 0.8), INK, 5)
    for bx in (664, 828):
        circle(d, (bx, 1470), 26, shade(INK, 1.5), INK, 5)
        circle(d, (bx, 1470), 9, STEEL, INK, 3)
    # headlight beam
    d.polygon([P(890, 1300), P(915, 1300), P(1240, 1460), P(1240, 1150)], fill=(255, 240, 200, 46))
    # flatcar with the missile
    flatcar(d, 920, 1470, 350, 70)
    rocket_cradle(d, 1095, 1424, 0.86, tilt=-4)
    smoke(d, 800, 1180, t, 4, 1.0, (200, 198, 190))
    # engineer watching
    F.hero(d, 330, 1980, 330, {"front_arm": (-50, 24), "back_arm": (10, 16), "look": 4,
                               "mouth": "o", "brow": 3})
    F.circle(d, (452, 1760), 22, (255, 236, 170), INK, 5)
    F.circle(d, (452, 1760), 40, (255, 236, 170, 56), None, 0)


def scene1(d, t):
    """Design bureau: the blueprint on an easel."""
    p = prog(1, t)
    d.rectangle([0, 0, SW, SH], fill=CREAM)
    PR.sky_band(d, 0, 980, (250, 240, 224))
    d.rectangle([0, int(GROUND * U), SW, SH], fill=FLOOR)
    line(d, [(0, GROUND), (SC_W, GROUND)], INK, 7)
    rrect(d, (960, 360, 1330, 760), 18, SKY, INK, 8)
    line(d, [(1145, 368), (1145, 752)], INK, 6)
    line(d, [(968, 560), (1322, 560)], INK, 6)
    # poster with the project name
    rrect(d, (140, 330, 620, 560), 20, WHITE, INK, 8)
    d.text(P(380, 400), "«МОЛОДЕЦ»", font=font(56), fill=CORAL, anchor="mm")
    d.text(P(380, 462), "1984 — 1991", font=font(32), fill=INK, anchor="mm")
    d.text(P(380, 512), "РАКЕТНЫЙ ПОЕЗД", font=font(26), fill=TEAL_D, anchor="mm")
    # easel with the blueprint
    line(d, [(760, 1420), (700, 1800)], shade(SAND, 0.75), 14)
    line(d, [(760, 1420), (830, 1800)], shade(SAND, 0.75), 14)
    PR.panel(d, (430, 830, 1130, 1430), r=14, fill=(226, 238, 240), bw=6, shadow=8)
    # blueprint: side view of the train
    for i in range(4):
        rrect(d, (470 + i * 165, 940, 600 + i * 165, 1040), 8, (250, 252, 252), (110, 130, 140), 4)
        circle(d, (500 + i * 165, 1058), 14, (250, 252, 252), (110, 130, 140), 4)
        circle(d, (566 + i * 165, 1058), 14, (250, 252, 252), (110, 130, 140), 4)
    line(d, [(470, 1100), (1090, 1100)], (110, 130, 140), 4)
    d.text(P(780, 1160), "проект 2 100 т", font=font(34), fill=(90, 110, 120), anchor="mm")
    for i in range(3):
        line(d, [(520 + i * 220, 1200), (700 + i * 220, 1200)], (150, 170, 180), 4)
        line(d, [(520 + i * 220, 1250), (660 + i * 220, 1250)], (150, 170, 180), 4)
    # heroes: one points at the board, one holds a pencil
    F.hero(d, 300, 1830, 380, {"front_arm": (-72 - 8 * math.sin(t * 3), 26), "back_arm": (14, 16),
                               "head": 8, "look": 4, "mouth": "o", "brow": 3})
    F.hero(d, 1180, 1830, 370, {"front_arm": (-24, 40), "back_arm": (10, 14), "head": -6,
                                "look": -4, "mouth": "smile"}, flip=True)


def scene2(d, t):
    """Sectional train: what is inside the cruiser."""
    p = prog(2, t)
    d.rectangle([0, 0, SW, SH], fill=(247, 242, 231))
    for i in range(9):
        line(d, [(i * 190, 300), (i * 190, 2200)], (236, 228, 213), 4)
    # rails
    line(d, [(0, 1478), (1500, 1478)], RAIL, 9)
    line(d, [(0, 1506), (1500, 1506)], RAIL, 9)
    # cars
    x = 90
    wagon(d, x, 1420, 400, 250, cut=False)
    PR.tag(d, x + 200, 1780, "локомотив", 30)
    x += 420
    wagon(d, x, 1420, 420, 260, cut=True)
    F.hero(d, x + 120, 1398, 150, {"front_arm": (-40, 20), "mouth": "flat"}, flip=True)
    rrect(d, (x + 250, 1230, x + 390, 1398), 8, STEEL_D, INK, 5)
    PR.tag(d, x + 210, 1780, "вагон управления", 30)
    x += 440
    wagon(d, x, 1420, 460, 270, cut=True)
    for i in range(3):
        mx = x + 100 + i * 130
        rrect(d, (mx - 46, 1180, mx + 46, 1400), 8, SILO, INK, 5)
        missile(d, mx, 1396, 0.5, up=40 + 14 * math.sin(t * 2 + i))
    PR.tag(d, x + 230, 1850, "три ракеты", 30, CORAL)
    x += 480
    wagon(d, x - 20, 1420, 330, 240, cut=False)
    PR.tag(d, x + 145, 1780, "прикрытие", 30)
    # dimension line under the train
    PR.dim_line(d, (110, 1960), (1350, 1960), "~ 20 вагонов, 1 100 тонн", 28, off=-40)


def scene3(d, t):
    """Launch: the roof slides back and the missile rises."""
    p = prog(3, t)
    d.rectangle([0, 0, SW, SH], fill=TUNNEL_D)
    d.rectangle([0, 0, SW, int(760 * U)], fill=(38, 44, 50))
    rrect(d, (150, 1180, 1350, 1580), 18, STEEL, INK, 8)
    rrect(d, (186, 1216, 1314, 1546), 12, (250, 246, 236), INK, 5)
    lift = ease_out(clamp((p - 0.22) / 0.5))
    for i in range(3):
        mx = 420 + i * 330
        rrect(d, (mx - 76, 1246, mx + 76, 1546), 10, (58, 66, 74), INK, 5)
        missile(d, mx, 1540, 0.78, up=40 + 240 * lift)
        # hatch panels swung open on both sides of the silo
        for sgn in (-1, 1):
            hx = mx + sgn * 76
            poly(d, [(hx, 1246), (hx + sgn * 92, 1246 - 54), (hx + sgn * 92, 1192), (hx, 1192)],
                 (206, 212, 216), INK, 5)
    smoke(d, 420, 1300, t, 6, 1.7)
    smoke(d, 1080, 1300, t + 0.4, 6, 1.7)
    PR.tag(d, 750, 1000, "3 ракеты в одном составе", 34, CORAL)


def scene4(d, t):
    """Weight: the wagon sags the bridge."""
    p = prog(4, t)
    d.rectangle([0, 0, SW, SH], fill=SKY)
    PR.hills(d, 1420, (196, 214, 206), (214, 226, 216), seed=2, amp=80)
    d.rectangle([0, int(1420 * U), SW, SH], fill=(196, 190, 174))
    # gorge
    d.polygon([P(120, 1600), P(1380, 1600), P(1380, 2400), P(120, 2400)], fill=(178, 172, 158))
    d.polygon([P(250, 1620), P(700, 1620), P(620, 2400), P(180, 2400)], fill=(160, 155, 142))
    d.polygon([P(800, 1620), P(1250, 1620), P(1320, 2400), P(880, 2400)], fill=(160, 155, 142))
    sag = 24 + 66 * ease_out(clamp(p / 0.7))
    deck = []
    for i in range(11):
        x = 60 + i * 138
        u = (x - 750) / 690.0
        deck.append((x, 1120 + sag * (1 - u * u)))
    for i in range(len(deck) - 1):
        line(d, [deck[i], deck[i + 1]], INK, 26)
        line(d, [deck[i], deck[i + 1]], (150, 146, 134), 12)
    for (px, py) in (deck[1], deck[-2]):
        rrect(d, (px - 30, py, px + 30, 1700), 8, (206, 198, 182), INK, 6)
    wy = deck[5][1] - 52
    wagon(d, 470, wy, 560, 280, cut=False, fill=STEEL)
    PR.tag(d, 750, wy - 330, "200 тонн на вагон", 34, CORAL)
    for bx in (600, 740, 880, 1020):
        PR.arrow(d, (bx, deck[5][1] + 40), (bx, deck[5][1] + 40 + 120 * ease_out(clamp(p / 0.5))), CORAL, 6, 18)
    if p > 0.45:
        for (cx, cy) in ((520, deck[2][1] + 10), (980, deck[8][1] + 10)):
            line(d, [(cx, cy), (cx + 26, cy + 90)], INK, 7)
            line(d, [(cx + 26, cy + 90), (cx - 6, cy + 170)], INK, 7)
    dust = clamp((p - 0.5) * 3)
    if dust > 0:
        for i in range(8):
            circle(d, (240 + i * 140, 1760 - 40 * math.sin(t * 3 + i)), 14 * dust, (206, 198, 182), None, 0)


def scene5(d, t):
    """Jacks take the weight off the wheels."""
    p = prog(5, t)
    d.rectangle([0, 0, SW, SH], fill=(238, 232, 220))
    d.rectangle([0, int(1620 * U), SW, SH], fill=(206, 198, 182))
    line(d, [(0, 1620), (1500, 1620)], INK, 7)
    line(d, [(0, 1652), (1500, 1652)], RAIL, 9)
    ext = ease_out(clamp((p - 0.15) / 0.55))
    lift = 30 * ext
    wy = 1420 - lift
    rrect(d, (260, wy - 300, 1260, wy), 16, STEEL, INK, 8)
    rrect(d, (292, wy - 268, 1228, wy - 26), 10, (232, 236, 238), INK, 5)
    for i in range(9):
        circle(d, (330 + i * 110, wy - 40), 6, shade(STEEL, 0.72), None, 0)
        circle(d, (330 + i * 110, wy - 254), 6, shade(STEEL, 0.72), None, 0)
    rrect(d, (640, wy - 240, 880, wy - 60), 10, (206, 212, 214), INK, 5)
    line(d, [(760, wy - 240), (760, wy - 60)], INK, 4)
    # wheels stay on the rails, the body rises above them
    for bx in (400, 560, 960, 1120):
        circle(d, (bx, wy + 26), 28, shade(INK, 1.5), INK, 5)
        circle(d, (bx, wy + 26), 10, STEEL, INK, 3)
    # jacks push down from the body
    for i in range(4):
        jx = 480 + i * 200
        rrect(d, (jx - 20, wy, jx + 20, 1600), 6, MUSTARD, INK, 5)
        rrect(d, (jx - 44, 1600, jx + 44, 1640), 8, shade(MUSTARD, 0.85), INK, 5)
        PR.arrow(d, (jx + 62, wy + 40), (jx + 62, wy - 60), TEAL_D, 5, 16, ext)
    PR.tag(d, 750, wy - 380, "домкраты приняли вес", 32, TEAL_D)
    for i in range(4):
        PR.check(d, 480 + i * 200, 1740, 0.62, TEAL)


def scene6(d, t):
    """Satellite scan finds nothing."""
    p = prog(6, t)
    d.rectangle([0, 0, SW, SH], fill=(30, 36, 48))
    PR.stars(d, t, 70)
    # ground seen from above
    d.rectangle([0, int(900 * U), SW, SH], fill=(74, 96, 78))
    for i in range(7):
        line(d, [(0, 980 + i * 210), (1500, 900 + i * 210)], (66, 86, 70), 16)
    # rail line and tunnel hill
    line(d, [(0, 1900), (520, 1760), (900, 1700), (1500, 1760)], (198, 190, 172), 12)
    ellipse(d, (1000, 1640), 220, 130, (96, 116, 96), INK, 6)
    d.rectangle([P(940, 1600), P(1060, 1720)], fill=(28, 32, 36))
    PR.tag(d, 1000, 1450, "туннель", 28)
    # the train slipping inside
    tx = lerp(360, 930, ease_out(clamp(p / 0.75)))
    rrect(d, (tx, 1660, tx + 150, 1706), 6, STEEL, INK, 5)
    # satellite
    sx, sy = 420 + 30 * math.sin(t * 0.8), 430
    rrect(d, (sx - 60, sy - 60, sx + 60, sy + 60), 10, (226, 222, 214), INK, 7)
    for sgn in (-1, 1):
        a0, a1 = sorted((sx + sgn * 60, sx + sgn * 190))
        rrect(d, (a0, sy - 34, a1, sy + 34), 6, (86, 118, 168), INK, 6)
    # scan cone sweeping over the ground
    ang = -22 + 14 * math.sin(t * 0.7)
    cone = [F.rot(p_, ang, (sx, sy + 40)) for p_ in
            [(sx - 40, sy + 40), (sx + 40, sy + 40), (sx + 620, sy + 900), (sx - 620, sy + 900)]]
    d.polygon([P(*q) for q in cone], fill=(150, 220, 235, 46))
    PR.tag(d, 1120, 620, "не видно с орбиты", 34, CORAL)


def scene7(d, t):
    """Finale: empty tunnel and the question."""
    p = prog(7, t)
    bg_night(d, t)
    rails(d, 2100, 1000, 470, 120)
    PR.doc(d, 400, 900, 1.0, rot_=-8)
    d.text(P(400, 830), "ДОГОВОР", font=font(30), fill=CORAL, anchor="mm")
    PR.cross(d, 490, 985, 1.0, CORAL)
    if p > 0.25:
        s = back_out(clamp((p - 0.25) / 0.3))
        PR.question(d, 1050, 860, 1.0 * s, CORAL)
    F.hero(d, 300, 2040, 320, {"front_arm": (-46, 24), "back_arm": (10, 16), "head": 8,
                               "look": 3, "mouth": "o", "brow": 4})
    F.circle(d, (168, 1810), 24, (255, 236, 170), INK, 5)
    F.circle(d, (168, 1810), 40, (255, 236, 170, 56), None, 0)
    for i in range(6):
        yy = 1200 + ((t * 40 + i * 70) % 700)
        circle(d, (700 + 40 * math.sin(i + t), yy), 5, (200, 200, 190, 90), None, 0)


SCENE_FN = [scene0, scene1, scene2, scene3, scene4, scene5, scene6, scene7]
CAMS = [
    Cam(750, 1200, 1.02),
    Cam(750, 1200, 1.00),
    Cam(750, 1250, 1.00),
    Cam(750, 1150, 1.04),
    Cam(750, 1320, 1.16),
    Cam(750, 1250, 1.02),
    Cam(750, 1100, 1.00),
    Cam(750, 1250, 1.02),
]
CAPS = [
    (0, "поезд, который не остановить"),
    (1, "проект «Молодец», 1980-е"),
    (2, "подземный ракетный крейсер"),
    (3, "три ракеты на борту"),
    (4, "сотни тонн на вагон"),
    (5, "домкраты разгружают колёса"),
    (6, "спутники его не видели"),
    (7, "почему проект закрыли?"),
]
STICK = {
    0: ("ЯДЕРНЫЙ ПОЕЗД", 0.30, CORAL),
    4: ("200 Т", 0.30, CORAL),
}


if __name__ == "__main__":
    import episode as EP

    EP.main(SCENE_FN, CAMS, CAPS, STICK,
            endcard=("ПОДПИШИСЬ", "истории, которых нет в учебниках", "СОХРАНИ, ЧТОБЫ НЕ ПОТЕРЯТЬ"),
            shake={3: 5})

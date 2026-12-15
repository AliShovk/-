"""03. Озеро, убившее 1700 человек без огня."""

import math

from common import (Camera, H, Palette, Painter, W, dashed, ease, gradient, mix,
                    seg)

PALETTE = Palette("#0a1420", "#a9d6e8", "#f2c14e")
BACKGROUND = lambda: gradient("#0d1a28", "#050b12")

WATER = (30, 70, 100)


def scene1(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    water = mix(bg, WATER, 1.0)

    # луна
    p.ellipse(840, 420, 70, 70, fill=mix(bg, ink, 0.55))
    p.ellipse(820, 400, 16, 16, fill=mix(bg, ink, 0.35))

    # берег и озеро
    p.poly([(0, 1180), (300, 1130), (560, 1160), (820, 1110), (1080, 1150),
            (1080, 1560), (0, 1560)], fill=mix(bg, ink, 0.05))
    p.poly([(0, 1290), (300, 1270), (560, 1290), (820, 1260), (1080, 1285),
            (1080, 1560), (0, 1560)], fill=water)
    for i in range(4):
        p.line(60 + i * 40, 1350 + i * 45, 1020 - i * 30, 1350 + i * 45,
               mix(water, ink, 0.25), 2)

    # деревня
    for x, sc in ((180, 1.5), (360, 1.2), (520, 1.6)):
        p.poly([(x - 90 * sc, 1250), (x, 1250 - 120 * sc), (x + 90 * sc, 1250)],
               fill=mix(bg, ink, 0.14), outline=mix(bg, ink, 0.5), width=3)
        p.rect(x - 76 * sc, 1250, x + 76 * sc, 1360, fill=mix(bg, ink, 0.09),
               outline=mix(bg, ink, 0.5), width=3)
        p.rect(x - 22 * sc, 1300, x + 22 * sc, 1360, fill=mix(bg, ink, 0.02))

    # неподвижные силуэты
    for x, y in ((150, 1420), (300, 1450), (450, 1410), (620, 1450), (760, 1420), (900, 1455)):
        p.rect(x, y, x + 92, y + 20, fill=mix(bg, ink, 0.4))

    # слой газа
    g = seg(t, 0.2, 1.6)
    if g > 0:
        pts = []
        for i in range(10):
            x = i * 120
            pts.append((x, 1330 - 40 * g + 18 * math.sin(i * 0.9 + t * 2)))
        p.poly(pts + [(1080, 1600), (0, 1600)], fill=mix(water, ink, 0.18 * g))

    p.screen_text(W / 2, 250, "ОЗЕРО-УБИЙЦА", 104, acc, 700)
    p.screen_text(W / 2, 360, "НЬОС", 120, ink, 700)
    p.screen_text(W / 2, 450, "1986 · 1700 человек за ночь", 38, mix(bg, ink, 0.8), 400)


def scene2(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    water = mix(bg, WATER, 1.0)

    p.tag(60, 300, "CO2 копился на дне", 44, ink, 600, anchor="lm")

    top, bot = 470, 1290
    p.rect(110, top, 970, bot, fill=water, outline=mix(water, ink, 0.5), width=3)
    p.line(110, top + 120, 970, top + 120, mix(water, ink, 0.25), 2)
    p.line(110, bot - 190, 970, bot - 190, mix(water, ink, 0.25), 2)
    p.line(110, bot - 380, 970, bot - 380, mix(water, ink, 0.25), 2)

    # магма
    p.poly([(110, 1290), (110, 1470), (970, 1470), (970, 1290),
            (760, 1330), (540, 1300), (330, 1340)], fill=mix(bg, acc, 0.28),
           outline=mix(bg, acc, 0.6), width=3)

    # растворённый газ у дна
    g = seg(t, 0.5, 1.6)
    if g > 0:
        for i in range(46):
            x = 140 + (i * 73) % 800
            y = bot - 30 - ((i * 37) % 150)
            p.dot(x, y, 5 + (i % 3), mix(acc, ink, 0.1))

    # давление
    d = seg(t, 1.8, 1.2)
    if d > 0:
        for i in range(3):
            x = 220 + i * 210
            p.arrow(x, top + 90, x, top + 300, acc, 4, 16, d)
        p.tag(540, 400, "давление воды", 34, acc, 600)

    # шкала глубины
    for i, label in enumerate(("0 м", "100 м", "200 м")):
        y = top + i * 150
        p.line(940, y, 970, y, mix(bg, ink, 0.6), 3)
        p.tag(905, y, label, 28, mix(bg, ink, 0.85), 400, anchor="rm")


def scene3(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    water = mix(bg, WATER, 1.0)

    p.tag(60, 300, "триггер: оползень", 44, ink, 600, anchor="lm")

    p.rect(60, 470, 1020, 1500, fill=water, outline=mix(water, ink, 0.4), width=3)
    # склон
    p.poly([(60, 470), (430, 470), (700, 1500), (60, 1500)], fill=mix(water, ink, 0.06))

    # сползающий блок
    slide = seg(t, 0.2, 2.2)
    dy = 190 * slide
    p.poly([(150, 620 + dy), (400, 640 + dy), (520, 980 + dy), (170, 980 + dy)],
           fill=mix(water, ink, 0.16), outline=mix(water, ink, 0.55), width=3)

    # пузыри
    b = seg(t, 1.6, 2.6)
    if b > 0:
        for i in range(24):
            ph = (t * 0.5 + i * 0.13) % 1.0
            x = 570 + (i * 97) % 380 + 16 * math.sin(i + t)
            y = 1420 - ph * 780 * b
            r = 6 + 22 * ph
            p.ellipse(x, y, r, r, outline=mix(acc, ink, 0.15), width=3)

    # сброс давления вверх
    u = seg(t, 2.2, 1.4)
    if u > 0:
        for i in range(3):
            x = 640 + i * 120
            p.arrow(x, 880, x, 660, acc, 4, 16, u)
        p.tag(760, 590, "газ выходит из раствора", 32, acc, 600)


def scene4(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    water = mix(bg, WATER, 1.0)

    p.tag(60, 300, "CO2 тяжелее воздуха", 44, ink, 600, anchor="lm")

    surface = [(300, 660), (450, 700), (600, 760), (750, 850), (900, 950), (1020, 1030)]

    def gy(x):
        for i in range(len(surface) - 1):
            x0, y0 = surface[i]
            x1, y1 = surface[i + 1]
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return surface[-1][1]

    # склон
    p.poly(surface + [(1020, 1520), (300, 1520)], fill=mix(bg, ink, 0.1))
    for i in range(len(surface) - 1):
        p.line(*surface[i], *surface[i + 1], mix(bg, ink, 0.5), 4)

    # озеро
    p.poly([(60, 560), (300, 660), (300, 760), (60, 760)], fill=water,
           outline=mix(water, ink, 0.45), width=3)
    p.tag(180, 520, "озеро", 32, mix(bg, ink, 0.85), 400)

    # газовое одеяло
    g = seg(t, 0.3, 1.8)
    if g > 0:
        top_pts, bot_pts = [], []
        for i in range(13):
            x = 300 + i * 60
            y = gy(x)
            top_pts.append((x, y - (86 + 16 * math.sin(i * 0.9 + t * 1.6)) * g))
            bot_pts.append((x, y + 3))
        p.poly(top_pts + bot_pts[::-1], fill=mix(water, ink, 0.22 * g))
        p.line(*top_pts[0], *top_pts[-1], mix(acc, ink, 0.25), 3)

    # деревья и дома поверх газа
    for x in (470, 545, 620, 700, 780, 860):
        y = gy(x)
        p.line(x, y, x, y - 74, mix(bg, ink, 0.5), 4)
        p.poly([(x - 30, y - 74), (x, y - 138), (x + 30, y - 74)],
               fill=mix(bg, ink, 0.16), outline=mix(bg, ink, 0.55), width=3)
    for x in (390, 930):
        y = gy(x)
        p.rect(x, y - 66, x + 86, y, fill=mix(bg, ink, 0.14), outline=mix(bg, ink, 0.55), width=3)
        p.poly([(x - 8, y - 66), (x + 43, y - 106), (x + 94, y - 66)],
               fill=mix(bg, ink, 0.2), outline=mix(bg, ink, 0.55), width=3)

    p.tag(760, 900, "невидимое одеяло газа", 32, acc, 600)

    if seg(t, 1.8, 1.0) > 0:
        p.arrow(340, 1360, 980, 1360, acc, 5, 22, seg(t, 1.8, 1.0))
        p.tag(660, 1290, "25 км от берега", 34, acc, 600)


def scene5(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    water = mix(bg, WATER, 1.0)

    p.tag(60, 300, "трубы-дегазаторы", 44, ink, 600, anchor="lm")
    p.rect(60, 620, 1020, 1300, fill=water, outline=mix(water, ink, 0.4), width=3)
    p.line(60, 620, 1020, 620, mix(water, ink, 0.55), 4)

    p.rect(500, 700, 560, 1300, fill=mix(bg, ink, 0.2), outline=mix(bg, ink, 0.7), width=4)
    p.rect(500, 660, 560, 700, fill=mix(bg, ink, 0.3), outline=mix(bg, ink, 0.7), width=4)

    f = seg(t, 0.3, 2.4)
    if f > 0:
        for i in range(30):
            ph = (t * 0.6 + i * 0.11) % 1.0
            x = 530 + 60 * math.sin(i * 1.7) * ph
            y = 660 - ph * 460 * f
            p.ellipse(x, y, 5 + 14 * ph, 5 + 14 * ph, outline=mix(acc, ink, 0.2), width=3)
        p.tag(810, 560, "газ сбрасывают постепенно", 32, acc, 600)

    p.screen_text(W / 2, 1450, "но такие озёра есть по всему миру", 38, mix(bg, ink, 0.8), 400)


def _cam(t, dur, z0=1.0, z1=1.05, cy=H / 2):
    return Camera(zoom=z0 + (z1 - z0) * ease(t / dur), cx=W / 2, cy=cy)


SCENES = [scene1, scene2, scene3, scene4, scene5]
CAMERAS = [
    lambda t, d: _cam(t, d, 1.0, 1.08, 1000),
    lambda t, d: _cam(t, d, 1.03, 1.0, 950),
    lambda t, d: _cam(t, d, 1.0, 1.05, 980),
    lambda t, d: _cam(t, d, 1.04, 1.0, 1050),
    lambda t, d: _cam(t, d, 1.02, 1.0, 950),
]

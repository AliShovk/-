"""04. Зачем кашалоту 2 тонны воска в голове."""

import math

from common import (Camera, H, Palette, Painter, W, arrow_curve, dashed, ease,
                    gradient, mix, seg)

PALETTE = Palette("#071626", "#cfe6f2", "#e8862a")
BACKGROUND = lambda: gradient("#0a1c2c", "#03080e")


def whale_body(p: Painter, x, y, w, h, fill, outline, taper=0.45):
    p.poly([(x - w / 2, y), (x - w / 2 + w * 0.1, y - h / 2),
            (x + w / 2 - w * taper, y - h * 0.35), (x + w / 2, y),
            (x + w / 2 - w * taper, y + h * 0.35), (x - w / 2 + w * 0.1, y + h / 2)],
           fill=fill, outline=outline, width=4)


def scene1(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.screen_text(W / 2, 240, "ГОЛОВА-ПОРШЕНЬ", 88, acc, 700)
    p.screen_text(W / 2, 330, "2 тонны воска внутри", 38, mix(bg, ink, 0.75), 400)

    # шкала глубины
    for i, label in enumerate(("0 м", "500 м", "1000 м", "2000 м")):
        y = 460 + i * 300
        p.line(900, y, 930, y, mix(bg, ink, 0.5), 3)
        p.tag(870, y, label, 28, mix(bg, ink, 0.85), 400, anchor="rm")

    # кит
    body = mix(bg, ink, 0.1)
    p.ellipse(430, 900, 330, 140, fill=body, outline=ink, width=4)
    p.poly([(740, 890), (900, 790), (860, 900), (900, 1010), (740, 910)],
           fill=body, outline=ink, width=4)
    # спермацетовый орган
    w = seg(t, 0.4, 1.6)
    if w > 0:
        p.ellipse(300, 830, 120 * w, 90 * w, fill=mix(bg, acc, 0.75))
        p.tag(300, 720, "воск", 34, acc, 600)
    p.ellipse(300, 960, 70, 40, outline=mix(bg, ink, 0.4), width=3)

    if seg(t, 1.4, 0.8) > 0:
        p.arrow(700, 1120, 700, 1380, acc, 6, 24, seg(t, 1.4, 0.8))
        p.tag(700, 1460, "уходит на 2000 м", 34, acc, 600)


def scene2(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    body = mix(bg, ink, 0.1)

    p.tag(60, 300, "разрез головы", 44, ink, 600, anchor="lm")

    # контур головы
    head = [(180, 700), (700, 660), (800, 900), (700, 1140), (180, 1120)]
    p.poly(head, fill=body, outline=ink, width=5)
    # череп
    p.poly([(600, 800), (760, 840), (760, 1040), (600, 1060)], fill=mix(bg, ink, 0.22),
           outline=ink, width=3)

    a = seg(t, 0.3, 1.2)
    if a > 0:
        p.ellipse(400, 830, 190 * a, 130 * a, fill=mix(bg, acc, 0.7))
        p.tag(400, 700, "спермацетовый орган", 32, acc, 600)
    b = seg(t, 1.1, 1.0)
    if b > 0:
        p.ellipse(430, 1030, 170 * b, 70 * b, fill=mix(bg, ink, 0.32))
        p.tag(330, 1120, "воздушная подушка", 30, ink, 500)
    c = seg(t, 1.9, 0.8)
    if c > 0:
        p.tag(720, 900, "череп", 32, ink, 500)

    if seg(t, 2.4, 0.8) > 0:
        p.screen_text(W / 2, 1300, "до 2 тонн воска", 70, acc, 700)
        p.screen_text(W / 2, 1385, "плотнее воды, когда застывает", 34, ink, 400)


def scene3(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    body = mix(bg, ink, 0.1)

    p.tag(60, 300, "кровь греет воск", 44, ink, 600, anchor="lm")

    tilt = seg(t, 0.2, 1.6)
    dy = 120 * tilt
    p.poly([(200, 720 + dy), (700, 660 + dy), (800, 900 + dy), (700, 1120 + dy), (200, 1080 + dy)],
           fill=body, outline=ink, width=5)
    p.ellipse(360, 830 + dy, 170, 120, fill=mix(bg, acc, 0.55 + 0.25 * tilt))

    # тепло
    h = seg(t, 1.2, 1.4)
    if h > 0:
        for i in range(6):
            x = 230 + i * 70
            p.line(x, 980 + dy, x + 26, 890 + dy, mix(acc, ink, 0.2), 4)
        p.tag(600, 700, "тепло от крови", 32, acc, 600)

    # вода вытесняется
    w = seg(t, 2.0, 1.2)
    if w > 0:
        for i in range(3):
            y = 1180 + i * 90
            p.arrow(560, y, 900, y - 40, acc, 4, 18, w)
        p.tag(760, 1340, "вода вытесняется", 32, acc, 600)

    if seg(t, 3.0, 0.8) > 0:
        p.arrow(880, 500, 880, 760, acc, 5, 22, seg(t, 3.0, 0.8))
        p.tag(880, 460, "вниз без взмаха", 34, acc, 600)


def scene4(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    body = mix(bg, ink, 0.1)

    p.tag(60, 300, "акустическая линза", 44, ink, 600, anchor="lm")

    # голова
    p.poly([(80, 780), (420, 720), (480, 900), (420, 1080), (80, 1020)],
           fill=body, outline=ink, width=5)
    p.ellipse(300, 880, 130, 90, fill=mix(bg, acc, 0.5))
    p.tag(300, 690, "жировая подушка", 30, acc, 600)

    # кальмар
    p.poly([(880, 820), (960, 760), (1000, 880), (960, 1000), (880, 940)],
           fill=mix(bg, ink, 0.16), outline=ink, width=4)
    for i in range(4):
        p.line(960, 800 + i * 40, 1040, 760 + i * 46, mix(bg, ink, 0.45), 3)

    # щелчки и отражение
    c = seg(t, 0.3, 1.6)
    if c > 0:
        for i in range(4):
            r = 60 + i * 55
            p.ellipse(430 + r * 0.6, 880, r, r * 0.55, outline=mix(acc, ink, 0.25), width=2)
    r = seg(t, 1.8, 1.4)
    if r > 0:
        dashed(p, 900, 880, 460, 880, acc, 4, 22, 14, r)
    f = seg(t, 2.8, 1.4)
    if f > 0:
        for i in range(3):
            p.arrow(480, 880, 980, 820 + i * 60, acc, 4, 18, f)
        p.tag(760, 1010, "сфокусированный луч", 32, acc, 600)


def scene5(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    body = mix(bg, ink, 0.1)

    p.tag(60, 300, "кто сильнее?", 48, ink, 700, anchor="lm")

    rise = seg(t, 0.2, 2.4)
    y = 1200 - 380 * rise
    p.ellipse(430, y, 300, 130, fill=body, outline=ink, width=4)
    p.poly([(720, y - 10), (880, y - 110), (840, y), (880, y + 110), (720, y + 10)],
           fill=body, outline=ink, width=4)
    # шрамы
    for i in range(6):
        p.ellipse(300 + i * 24, y - 50 + (i % 2) * 36, 14, 14, outline=mix(acc, ink, 0.15), width=3)

    # свет сверху
    for i in range(6):
        x = 120 + i * 160
        p.line(x, 420, x + 40, 640, mix(bg, ink, 0.14), 2)
    p.line(0, 420, W, 420, mix(bg, ink, 0.25), 3)

    if seg(t, 1.6, 0.9) > 0:
        p.tag(620, 700, "шрам от щупалец", 32, acc, 600)
        p.arrow(560, 740, 420, 830, acc, 4, 16, seg(t, 1.6, 0.9))


def _cam(t, dur, z0=1.0, z1=1.05, cy=H / 2):
    return Camera(zoom=z0 + (z1 - z0) * ease(t / dur), cx=W / 2, cy=cy)


SCENES = [scene1, scene2, scene3, scene4, scene5]
CAMERAS = [
    lambda t, d: _cam(t, d, 1.0, 1.07, 900),
    lambda t, d: _cam(t, d, 1.02, 1.0, 900),
    lambda t, d: _cam(t, d, 1.0, 1.05, 950),
    lambda t, d: _cam(t, d, 1.03, 1.0, 950),
    lambda t, d: _cam(t, d, 1.0, 1.05, 950),
]

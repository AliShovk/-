"""05. Почему Чикагский реактор построили под трибунами стадиона."""

import math

from common import (Camera, H, Palette, Painter, W, dashed, ease, gradient, mix,
                    seg)

PALETTE = Palette("#ece3d2", "#1d3557", "#d62828")
BACKGROUND = lambda: gradient("#f2ead9", "#e2d7c0")


def scene1(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.screen_text(W / 2, 240, "РЕАКТОР ПОД ТРИБУНАМИ", 76, ink, 700)
    p.screen_text(W / 2, 320, "Чикаго · 1942", 40, mix(bg, ink, 0.65), 500)

    # трибуны
    p.poly([(60, 900), (60, 620), (1020, 620), (1020, 900)], fill=None, outline=ink, width=4)
    for i in range(5):
        y = 640 + i * 50
        p.line(60, y, 1020, y, mix(bg, ink, 0.3), 2)
        for x in range(90, 1000, 80):
            p.line(x, y, x, y + 50, mix(bg, ink, 0.22), 2)
    # пустые места
    for x in range(90, 1000, 80):
        p.rect(x + 8, 650, x + 62, 690, fill=mix(bg, ink, 0.08))

    # зал под трибунами
    p.rect(200, 900, 880, 1240, fill=mix(bg, ink, 0.05), outline=ink, width=4)
    # куча графита
    for row in range(7):
        for col in range(11):
            x = 260 + col * 52
            y = 1180 - row * 38
            if (row + col) % 9 == 0:
                continue
            p.rect(x, y, x + 44, y + 32, fill=mix(bg, ink, 0.72), outline=None)

    p.tag(540, 1300, "зал под западной трибуной", 34, ink, 500)

    if seg(t, 1.2, 0.8) > 0:
        p.arrow(540, 900, 540, 1040, acc, 4, 18, seg(t, 1.2, 0.8))


def scene2(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "«Чикагская поленница»", 44, ink, 600, anchor="lm")

    # слои графита
    for row in range(8):
        y = 1180 - row * 74
        appear = seg(t, 0.2 + row * 0.14, 0.4)
        if appear <= 0:
            continue
        p.rect(180, y, 900, y + 64, fill=mix(bg, ink, 0.68), outline=mix(bg, ink, 0.3), width=2)
        # уран
        for col in range(4):
            x = 240 + col * 170
            if (row + col) % 3 == 0:
                p.rect(x, y + 10, x + 52, y + 54, fill=mix(bg, ink, 0.95))
            else:
                p.rect(x, y + 10, x + 52, y + 54, fill=mix(bg, ink, 0.82))
        # кадмиевые стержни
        p.line(860, y, 860, y + 64, acc, 6)

    if seg(t, 1.6, 0.8) > 0:
        p.screen_text(W / 2, 1330, "6 т урана", 66, acc, 700)
        p.screen_text(W / 2, 1410, "45 000 графитовых блоков", 38, ink, 500)
    p.tag(790, 620, "кадмий", 32, acc, 600)


def scene3(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "ручное управление", 44, ink, 600, anchor="lm")

    # графитовая кладка
    p.rect(120, 520, 960, 1240, fill=mix(bg, ink, 0.06), outline=ink, width=4)
    for row in range(6):
        for col in range(8):
            x = 150 + col * 100
            y = 560 + row * 110
            p.rect(x, y, x + 84, y + 92, fill=mix(bg, ink, 0.12), outline=mix(bg, ink, 0.28), width=2)

    # нейтроны
    grow = seg(t, 0.3, 2.6)
    rod = seg(t, 3.2, 1.6)
    count = int(10 + 60 * grow * (1 - rod))
    if count > 0:
        for i in range(count):
            x = 150 + (i * 137) % 790
            y = 560 + (i * 211) % 660
            p.dot(x, y, 6, acc)

    # кадмиевый стержень
    ry = 400 + 700 * rod
    p.rect(520, 400, 560, 400 + 60, fill=mix(bg, ink, 0.7), outline=ink, width=3)
    if rod > 0:
        p.rect(520, 460, 560, 400 + 700 * rod, fill=mix(bg, acc, 0.6), outline=acc, width=3)
        p.tag(700, 380, "стержень гасит реакцию", 32, acc, 600)

    if seg(t, 1.4, 0.8) > 0 and rod < 0.2:
        p.tag(540, 1320, "нейтроны размножаются", 32, acc, 600)


def scene4(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "2 декабря 1942", 44, ink, 600, anchor="lm")

    # пульт
    p.rect(120, 1080, 960, 1240, fill=mix(bg, ink, 0.1), outline=ink, width=4)
    p.line(120, 1080, 960, 1080, mix(bg, ink, 0.5), 3)
    # лампы
    for i in range(4):
        p.ellipse(300 + i * 130, 1000, 22, 22, outline=ink, width=3)
    # учёный
    p.ellipse(760, 800, 62, 62, fill=mix(bg, ink, 0.16), outline=ink, width=4)
    p.poly([(700, 1080), (700, 900), (760, 860), (820, 900), (820, 1080)],
           fill=mix(bg, ink, 0.12), outline=ink, width=4)

    # стержень тянут
    pull = seg(t, 0.6, 2.2)
    p.rect(510, 640 - 160 * pull, 550, 1080, fill=mix(bg, acc, 0.5), outline=acc, width=3)
    p.tag(250, 600, "последний стержень", 32, acc, 600)

    # лампа загорается
    lit = seg(t, 2.6, 0.8)
    if lit > 0:
        for i in range(4):
            p.ellipse(330, 1000, 26 + i * 22 * lit, 26 + i * 22 * lit,
                      outline=mix(bg, acc, 0.5 - i * 0.1), width=3)
        p.ellipse(330, 1000, 22, 22, fill=acc)

    if seg(t, 3.2, 0.9) > 0:
        p.screen_text(W / 2, 1370, "28 минут реакции", 62, acc, 700)


def scene5(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "риск ради скорости", 44, ink, 600, anchor="lm")

    # план кампуса
    p.rect(80, 480, 1000, 1280, fill=mix(bg, ink, 0.04), outline=ink, width=4)
    for x in range(180, 1000, 110):
        p.line(x, 480, x, 1280, mix(bg, ink, 0.14), 1)
    for y in range(580, 1280, 110):
        p.line(80, y, 1000, y, mix(bg, ink, 0.14), 1)
    # кварталы
    for x, y, w, h in ((140, 560, 140, 90), (320, 700, 120, 120), (700, 560, 160, 80),
                       (520, 1040, 180, 100), (820, 940, 120, 140)):
        p.rect(x, y, x + w, y + h, fill=mix(bg, ink, 0.1), outline=mix(bg, ink, 0.3), width=2)

    # стадион
    p.rect(420, 800, 620, 960, fill=mix(bg, ink, 0.2), outline=ink, width=3)
    p.tag(520, 880, "стадион", 30, mix(bg, ink, 0.85), 500)

    # радиус поражения
    r = seg(t, 0.5, 2.2)
    if r > 0:
        p.ellipse(520, 880, 420 * r, 420 * r, outline=acc, width=5)
        p.tag(520, 1350, "радиус поражения — центр города", 32, acc, 600)


def _cam(t, dur, z0=1.0, z1=1.05, cy=H / 2):
    return Camera(zoom=z0 + (z1 - z0) * ease(t / dur), cx=W / 2, cy=cy)


SCENES = [scene1, scene2, scene3, scene4, scene5]
CAMERAS = [
    lambda t, d: _cam(t, d, 1.0, 1.06, 950),
    lambda t, d: _cam(t, d, 1.02, 1.0, 950),
    lambda t, d: _cam(t, d, 1.0, 1.04, 900),
    lambda t, d: _cam(t, d, 1.03, 1.0, 900),
    lambda t, d: _cam(t, d, 1.0, 1.05, 900),
]

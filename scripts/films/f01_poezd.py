"""01. Секретный ядерный поезд СССР."""

import math

from common import (Camera, H, Palette, Painter, W, dashed, ease, gradient, mix,
                    seg)

PALETTE = Palette("#1b1d1f", "#c3c9cc", "#e04a1a")
BACKGROUND = lambda: gradient("#23272a", "#101214")


def missile(p: Painter, x, y, h, w, color, cone=True):
    p.rect(x - w / 2, y - h, x + w / 2, y, fill=color, outline=None)
    if cone:
        p.poly([(x - w / 2, y - h), (x, y - h - w * 1.3), (x + w / 2, y - h)], fill=color)
    for s in (-1, 1):
        p.poly([(x + s * w / 2, y - h * 0.25), (x + s * (w / 2 + 26), y),
                (x + s * w / 2, y - h * 0.08)], fill=color)


def tunnel(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    vx, vy = 540, 940

    for i in range(7):
        k = 1 - i / 7
        w = 120 + 560 * k
        h = 150 + 720 * k
        p.poly([(vx - w, vy + h), (vx - w, vy - h * 0.5), (vx - w * 0.55, vy - h * 0.86),
                (vx, vy - h), (vx + w * 0.55, vy - h * 0.86), (vx + w, vy - h * 0.5),
                (vx + w, vy + h)], outline=mix(bg, ink, 0.12 + 0.2 * (1 - k)), width=3)

    for dx in (-150, 150):
        p.line(vx + dx * 2.4, 1980, vx + dx * 0.3, vy + 40, mix(bg, ink, 0.5), 5)
    for i in range(10):
        k = i / 10
        y = 1960 - k * 900
        half = 300 * (1 - k) + 20
        p.line(vx - half, y, vx + half, y, mix(bg, ink, 0.25), 3)

    # поезд с ракетой
    approach = 1 - seg(t, 0, 2.4)
    s = 0.7 + 0.3 * (1 - approach)
    cy = vy + 60 + 60 * approach
    body = mix(bg, ink, 0.2)
    p.rect(vx - 190 * s, cy - 90 * s, vx + 190 * s, cy + 90 * s, fill=body, outline=mix(bg, ink, 0.65), width=4)
    p.poly([(vx - 190 * s, cy - 90 * s), (vx - 110 * s, cy - 170 * s),
            (vx + 110 * s, cy - 170 * s), (vx + 190 * s, cy - 90 * s)],
           fill=mix(bg, ink, 0.26), outline=mix(bg, ink, 0.65), width=4)
    missile(p, vx + 70 * s, cy - 170 * s, 240 * s, 54 * s, mix(bg, acc, 0.75))
    for i in range(4):
        p.ellipse(vx, cy + 10 * s, (50 + i * 44) * s, (34 + i * 30) * s,
                  outline=mix(bg, acc, 0.3 - i * 0.06), width=3)
    p.ellipse(vx, cy + 10 * s, 16 * s, 12 * s, fill=acc)

    p.screen_text(W / 2, 230, "ЯДЕРНЫЙ ПОЕЗД", 96, acc, 700)
    p.screen_text(W / 2, 340, "СССР", 116, ink, 700)
    p.screen_text(W / 2, 440, "1980-е · проект «Молодец»", 40, mix(bg, ink, 0.75), 400)


def cutaway(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    body = mix(bg, ink, 0.13)

    p.tag(60, 300, "подземный ракетный крейсер", 44, ink, 600, anchor="lm")
    p.poly([(20, 1500), (20, 620), (540, 420), (1060, 620), (1060, 1500)],
           outline=mix(bg, ink, 0.2), width=3)
    base = 1120
    cars = [(60, 300, "локомотив"), (400, 300, "управление"), (740, 300, "3 шахты")]
    for i, (x, w, name) in enumerate(cars):
        p.rect(x, base - 210, x + w, base, fill=body, outline=ink, width=4)
        p.rect(x + 8, base - 200, x + w - 8, base - 20, fill=None,
               outline=mix(bg, ink, 0.3), width=2)
        for wx in range(int(x) + 45, int(x + w - 30), 80):
            p.ellipse(wx, base + 30, 24, 24, outline=ink, width=4)
        if seg(t, 0.3 + i * 0.35, 0.5) > 0:
            p.tag(x + w / 2, base + 110, name, 34, ink, 500)

    # шахты с ракетами
    for i in range(3):
        x = 772 + i * 92
        if seg(t, 1.2 + i * 0.35, 0.5) <= 0:
            continue
        p.rect(x, base - 200, x + 64, base - 20, fill=mix(bg, ink, 0.03), outline=acc, width=3)
        missile(p, x + 32, base - 40, 130, 26, mix(bg, acc, 0.65))

    if seg(t, 2.4, 0.6) > 0:
        p.arrow(880, 640, 880, 830, acc, 4, 18, seg(t, 2.4, 0.6))
        p.tag(880, 590, "3 ракеты", 40, acc, 600)

    if seg(t, 3.2, 0.6) > 0:
        p.line(60, base - 210, 60, base, acc, 7)
        p.tag(330, 800, "броня и маскировка", 34, acc, 600)
        p.arrow(330, 830, 90, base - 150, acc, 4, 16, seg(t, 3.2, 0.6))

    p.line(30, base + 90, 1050, base + 90, mix(bg, ink, 0.3), 3)


def weight(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "вес давит на грунт", 44, ink, 600, anchor="lm")
    ground = 980
    p.rect(0, ground, W, 1520, fill=mix(bg, ink, 0.06))
    p.line(0, ground, W, ground, mix(bg, ink, 0.55), 4)
    for y in (1120, 1290, 1440):
        p.line(0, y, W, y, mix(bg, ink, 0.14), 2)

    # разрез пути и вагона
    p.rect(330, ground - 46, 750, ground, fill=mix(bg, ink, 0.3), outline=ink, width=3)
    p.poly([(480, ground - 46), (492, ground - 120), (528, ground - 120), (540, ground - 46)],
           fill=mix(bg, ink, 0.5), outline=ink, width=3)
    p.ellipse(510, ground - 150, 64, 64, fill=mix(bg, ink, 0.18), outline=ink, width=4)
    p.rect(320, ground - 360, 760, ground - 220, fill=mix(bg, ink, 0.16), outline=ink, width=4)

    press = seg(t, 0.2, 1.4)
    if press > 0:
        for i in range(9):
            x = 90 + i * 112
            ln = (120 + 40 * math.sin(i * 1.7)) * press
            p.arrow(x, ground + 40, x, ground + 40 + ln, acc, 4, 16)

    if seg(t, 1.2, 0.8) > 0:
        p.screen_text(W / 2, 430, "> 200 т", 130, acc, 700)
        p.screen_text(W / 2, 520, "на каждый вагон", 38, ink, 500)

    # легенда-сравнение
    ly = 1250
    p.rect(60, ly, 1020, ly + 240, fill=mix(bg, ink, 0.1), outline=mix(bg, ink, 0.3), width=2)
    p.rect(110, ly + 120, 330, ly + 180, fill=mix(bg, ink, 0.2), outline=ink, width=3)
    p.rect(150, ly + 70, 300, ly + 120, fill=mix(bg, ink, 0.26), outline=ink, width=3)
    p.tag(220, ly + 40, "танк ~ 45 т", 32, ink, 500)
    p.rect(620, ly + 90, 1000, ly + 180, fill=mix(bg, ink, 0.32), outline=ink, width=4)
    for wx in (680, 760, 840, 920):
        p.ellipse(wx, ly + 195, 22, 22, fill=mix(bg, ink, 0.45), outline=ink, width=2)
    p.tag(810, ly + 40, "вагон > 200 т", 32, acc, 600)

    j = seg(t, 2.4, 1.0)
    if j > 0:
        for x in (400, 640):
            p.rect(x, ground - 220 - 70 * j, x + 30, ground - 220, fill=mix(bg, acc, 0.55), outline=acc, width=3)
        p.tag(880, 760, "домкраты", 32, acc, 600)


def satellite(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.tag(60, 300, "спутники его не видят", 44, ink, 600, anchor="lm")

    # карта
    p.rect(60, 940, 1020, 1420, fill=mix(bg, ink, 0.05), outline=mix(bg, ink, 0.35), width=3)
    for x in range(160, 1020, 120):
        p.line(x, 940, x, 1420, mix(bg, ink, 0.1), 1)
    for y in range(1040, 1420, 110):
        p.line(60, y, 1020, y, mix(bg, ink, 0.1), 1)

    pts = [(80, 1360), (260, 1240), (420, 1290), (600, 1100), (760, 1160), (1000, 1040)]
    for i in range(len(pts) - 1):
        p.line(*pts[i], *pts[i + 1], mix(bg, ink, 0.6), 4)

    # орбита и спутник
    p.ellipse(540, 1500, 700, 940, outline=mix(bg, ink, 0.2), width=3)
    ang = math.radians(-136 + 34 * ease(t / max(dur, 0.01)))
    sx, sy = 540 + 680 * math.cos(ang), 1500 + 900 * math.sin(ang)
    p.rect(sx - 36, sy - 26, sx + 36, sy + 26, fill=mix(bg, ink, 0.4), outline=ink, width=3)
    p.rect(sx - 116, sy - 14, sx - 36, sy + 14, fill=mix(bg, ink, 0.22), outline=ink, width=2)
    p.rect(sx + 36, sy - 14, sx + 116, sy + 14, fill=mix(bg, ink, 0.22), outline=ink, width=2)
    p.poly([(sx, sy + 26), (sx - 240, 1180), (sx + 240, 1180)],
           outline=mix(bg, acc, 0.5), width=3)

    # поезд на карте
    tr = seg(t, 0.8, 3.0)
    if tr > 0:
        idx = min(len(pts) - 2, int(tr * (len(pts) - 1)))
        f = tr * (len(pts) - 1) - idx
        x = pts[idx][0] + (pts[idx + 1][0] - pts[idx][0]) * f
        y = pts[idx][1] + (pts[idx + 1][1] - pts[idx][1]) * f
        p.dot(x, y, 13, acc)

    # ангар в скале
    p.poly([(720, 1420), (740, 1120), (830, 1030), (930, 1090), (960, 1420)],
           fill=mix(bg, ink, 0.2), outline=ink, width=4)
    p.rect(790, 1150, 900, 1420, fill=mix(bg, ink, 0.01), outline=acc, width=3)
    p.tag(850, 970, "ангар в скале", 34, acc, 600)


def finale(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb

    p.screen_text(W / 2, 330, "проект закрыли", 88, ink, 700)

    d = seg(t, 1.4, 0.8)
    if d > 0:
        p.rect(390, 640, 690, 1040, fill=mix(bg, ink, 0.07), outline=mix(bg, ink, 0.6), width=4)
        for i in range(6):
            p.line(420, 710 + i * 52, 660 - (i % 2) * 60, 710 + i * 52, mix(bg, ink, 0.45), 3)
        p.tag(540, 560, "договор о сокращении", 32, mix(bg, ink, 0.85), 500)

    if seg(t, 2.2, 0.8) > 0:
        p.screen_text(W / 2, 1290, "?", 260, acc, 700)


def _cam(t, dur, z0=1.0, z1=1.05, cy=H / 2):
    return Camera(zoom=z0 + (z1 - z0) * ease(t / dur), cx=W / 2, cy=cy)


SCENES = [tunnel, cutaway, weight, satellite, finale]
CAMERAS = [
    lambda t, d: Camera(zoom=1.0 + 0.18 * seg(t, 0, 2.6), cx=W / 2, cy=940),
    lambda t, d: _cam(t, d, 1.02, 1.0, 950),
    lambda t, d: _cam(t, d, 1.0, 1.04, 1000),
    lambda t, d: _cam(t, d, 1.03, 1.0, 1000),
    lambda t, d: _cam(t, d, 1.02, 1.0, 950),
]

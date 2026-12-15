"""02. Наклонная броня: почему снаряд рикошетит."""

import math

from common import (Camera, H, Palette, Painter, W, dashed, ease, gradient, mix, seg)

PALETTE = Palette("#e8dfcd", "#141414", "#c8281e")
BACKGROUND = lambda: gradient("#f4eddd", "#ddd0b4")


def slab(p: Painter, cx, cy, length, thick, angle, fill, edge, lines=True):
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    L, T = length / 2, thick / 2
    e0 = (cx - ux * L - nx * T, cy - uy * L - ny * T)
    e1 = (cx + ux * L - nx * T, cy + uy * L - ny * T)
    e2 = (cx + ux * L + nx * T, cy + uy * L + ny * T)
    e3 = (cx - ux * L + nx * T, cy - uy * L + ny * T)
    p.poly([e0, e1, e2, e3], fill=fill, outline=edge, width=4)
    if lines:
        steps = max(3, int(length / 30))
        for i in range(1, steps):
            f = i / steps
            p.line(e0[0] + (e3[0] - e0[0]) * f, e0[1] + (e3[1] - e0[1]) * f,
                   e1[0] + (e2[0] - e1[0]) * f, e1[1] + (e2[1] - e1[1]) * f, edge, 2)
    return e0, e1, e2, e3


def normal(angle):
    a = math.radians(angle)
    nx, ny = -math.sin(a), math.cos(a)
    return (-nx, -ny) if nx > 0 else (nx, ny)


def reflect(dx, dy, angle):
    nx, ny = normal(angle)
    dot = dx * nx + dy * ny
    return dx - 2 * dot * nx, dy - 2 * dot * ny


def face(cx, cy, angle, thick, y):
    """Точка на грани, обращённой к снаряду, на высоте y."""
    nx, ny = normal(angle)
    ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    fx, fy = cx + nx * thick / 2, cy + ny * thick / 2
    t = 0.0 if abs(uy) < 1e-6 else (y - fy) / uy
    return fx + ux * t, y


def scene1(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    fill = mix(bg, ink, 0.16)

    p.screen_text(W / 2, 250, "50 мм > 100 мм?", 118, acc, 700)
    p.screen_text(W / 2, 345, "секрет в геометрии", 42, mix(bg, ink, 0.6), 400)

    slab(p, 350, 880, 700, 100, 90, fill, ink)
    p.dim(300, 500, 400, 500, "100 мм", ink, 34, -1)

    ang, ty = -26, 1080
    slab(p, 800, ty, 620, 50, ang, fill, ink)
    sx, _ = face(800, ty, ang, 50, ty)
    p.tag(1000, ty + 170, "50 мм", 34, ink, 500)

    a = seg(t, 0.05, 0.9)
    if a > 0:
        p.line(70, 780, 70 + 400 * a, 780, acc, 5)
        if a < 0.8:
            p.dot(70 + 400 * a, 780, 13, acc)
        else:
            for i in range(5):
                p.line(470, 780, 470 + 40 + i * 6, 780 - 60 + i * 30, acc, 3)
            p.tag(620, 700, "осколки внутрь", 34, acc, 600)

    b = seg(t, 1.25, 0.9)
    if b > 0:
        p.line(70, ty, 70 + (sx - 70) * b, ty, acc, 5)
        p.dot(min(70 + (sx - 70) * b, sx), ty, 13, acc)
        r = seg(t, 1.9, 0.8)
        if r > 0:
            dx, dy = reflect(1, 0, ang)
            L = 520 * r
            p.arrow(sx, ty, sx + dx * L, ty + dy * L, acc, 5, 22)
            if r > 0.9:
                p.tag(sx + dx * L + 30, ty + dy * L - 40, "рикошет", 36, acc, 600)


def scene2(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    fill = mix(bg, ink, 0.1)

    p.tag(80, 380, "вертикальная плита", 46, ink, 600, anchor="lm")
    slab(p, 430, 700, 420, 100, 90, fill, ink)
    a = seg(t, 0.25, 1.4)
    p.line(80, 700, 80 + 390 * a, 700, acc, 5)
    dashed(p, 380, 700, 380 + 100 * seg(t, 1.4, 0.8), 700, acc, 6, 18, 10)
    if a > 0.99:
        p.dim(380, 960, 480, 960, "путь 100 мм", ink, 34, 1)
        p.tag(300, 560, "пробита", 34, acc, 600)

    p.tag(80, 1080, "наклонная 60°", 46, ink, 600, anchor="lm")
    ang, cy = 62, 1400
    slab(p, 470, cy, 560, 60, ang, fill, ink)
    b = seg(t, 2.4, 1.6)
    p.line(80, cy, 80 + 340 * b, cy, acc, 5)
    a2 = math.radians(ang)
    nx, ny = -math.sin(a2), math.cos(a2)
    sx, sy = 470 - nx * 30, cy - ny * 30
    inner = seg(t, 3.6, 1.6)
    dashed(p, sx, sy, sx + nx * 300 * inner, sy + ny * 300 * inner, acc, 6, 16, 10)
    if inner > 0.99:
        p.dim(sx + nx * 40, sy + ny * 40, sx + nx * 320, sy + ny * 320, "путь ≈ 200 мм", ink, 34, 1)
        p.tag(220, 1240, "держится", 34, acc, 600)


def scene3(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    fill = mix(bg, ink, 0.14)
    body = mix(bg, ink, 0.05)

    # --- наклонная плита: удар уходит вверх
    p.tag(80, 320, "наклонная: рикошет", 46, ink, 600, anchor="lm")
    p.poly([(150, 880), (150, 650), (330, 520), (930, 520), (990, 880)], fill=body, outline=ink, width=5)
    ang = -35
    slab(p, 240, 585, 210, 46, ang, fill, ink)
    p.dot(470, 760, 34, mix(bg, ink, 0.25))
    p.dot(700, 760, 34, mix(bg, ink, 0.25))
    ix, iy = face(240, 585, ang, 46, 600)
    r = seg(t, 0.4, 1.1)
    p.line(60, 600, 60 + (ix - 60) * r, 600, acc, 5)
    if r > 0.9:
        dx, dy = reflect(1, 0, ang)
        rr = seg(t, 1.3, 0.8)
        p.arrow(ix, iy, ix + dx * 420 * rr, iy + dy * 420 * rr, acc, 5, 22)
        if rr > 0.9:
            p.tag(ix + dx * 420 + 30, iy + dy * 420 - 40, "энергия вверх", 34, acc, 600)

    # --- вертикальная плита: осколки внутрь
    p.tag(80, 1090, "вертикальная: внутрь", 46, ink, 600, anchor="lm")
    p.poly([(150, 1240), (930, 1240), (990, 1500), (90, 1500)], fill=body, outline=ink, width=5)
    slab(p, 520, 1370, 300, 90, 90, fill, ink)
    p.dot(760, 1400, 34, mix(bg, ink, 0.25))
    p.dot(880, 1400, 34, mix(bg, ink, 0.25))
    r2 = seg(t, 2.2, 1.2)
    p.line(60, 1370, 60 + 415 * r2, 1370, acc, 5)
    f = seg(t, 3.2, 1.2)
    if f > 0:
        for i in range(6):
            ang2 = math.radians(-45 + i * 18)
            ln = 120 * f
            p.line(570, 1370, 570 + math.cos(ang2) * ln, 1370 + math.sin(ang2) * ln, acc, 4)


def scene4(p: Painter, t: float, dur: float):
    ink, acc, bg = p.pal.mid_rgb, p.pal.accent_rgb, p.pal.bg_rgb
    fill = mix(bg, ink, 0.14)

    p.tag(80, 290, "«щучий нос»", 50, ink, 700, anchor="lm")
    p.rect(170, 850, 330, 1000, fill=mix(bg, ink, 0.3), outline=ink, width=4)
    p.rect(750, 850, 910, 1000, fill=mix(bg, ink, 0.3), outline=ink, width=4)
    hull = [(540, 400), (830, 690), (830, 870), (250, 870), (250, 690)]
    p.poly(hull, fill=fill, outline=ink, width=5)
    p.line(540, 400, 540, 870, mix(bg, ink, 0.28), 2)
    p.line(260, 760, 820, 760, mix(bg, ink, 0.28), 2)
    p.line(250, 690, 540, 400, acc, 9)
    p.line(540, 400, 830, 690, acc, 9)
    p.tag(540, 330, "крыша — слабый угол", 34, acc, 600)

    p.tag(80, 1120, "композитная броня", 46, ink, 600, anchor="lm")
    layers = [("сталь", 0.26), ("керамика", 0.36), ("броня", 0.22), ("подбой", 0.14)]
    y = 1180
    for i, (name, tone) in enumerate(layers):
        if seg(t, 0.5 + i * 0.5, 0.45) <= 0:
            continue
        h = 62
        p.rect(170, y, 740, y + h, fill=mix(bg, ink, tone), outline=ink, width=4)
        p.tag(870, y + h / 2, name, 34, ink, 500)
        y += h + 14


def _cam(t, dur, z0=1.0, z1=1.05, cy=H / 2):
    return Camera(zoom=z0 + (z1 - z0) * ease(t / dur), cx=W / 2, cy=cy)


SCENES = [scene1, scene2, scene3, scene4]
CAMERAS = [
    lambda t, d: _cam(t, d, 1.0, 1.07, 900),
    lambda t, d: _cam(t, d, 1.03, 1.0, 920),
    lambda t, d: _cam(t, d, 1.0, 1.05, 960),
    lambda t, d: _cam(t, d, 1.02, 1.0, 940),
]

"""Движок рендера: камера, примитивы, звук, сборка mp4."""

from __future__ import annotations

import hashlib
import math
import subprocess
import sys
import time
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
SS = 1.25  # суперсэмплинг для сглаживания векторных фигур

ROOT = Path(__file__).resolve().parent.parent.parent
FONT_PATH = ROOT / "assets" / "fonts" / "Oswald-Variable.ttf"

_FONT_CACHE: dict[tuple[int, int], ImageFont.FreeTypeFont] = {}


def font(size: int, weight: int = 500) -> ImageFont.FreeTypeFont:
    key = (size, weight)
    if key not in _FONT_CACHE:
        f = ImageFont.truetype(str(FONT_PATH), size)
        f.set_variation_by_axes([weight])
        _FONT_CACHE[key] = f
    return _FONT_CACHE[key]


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t: float):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(t: float, start: float, dur: float) -> float:
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return ease((t - start) / dur)


@dataclass
class Camera:
    zoom: float = 1.0
    cx: float = W / 2
    cy: float = H / 2


class Palette:
    def __init__(self, bg: str, mid: str, accent: str, extra: str = "#ffffff"):
        self.bg_rgb = hex_rgb(bg)
        self.mid_rgb = hex_rgb(mid)
        self.accent_rgb = hex_rgb(accent)
        self.extra_rgb = hex_rgb(extra)
        self.grid_rgb = mix(self.bg_rgb, self.mid_rgb, 0.22)
        self.dim_rgb = mix(self.bg_rgb, self.mid_rgb, 0.55)


class Painter:
    """Рисует в мировых координатах 1080×1920 с учётом камеры."""

    def __init__(self, img: Image.Image, draw: ImageDraw.ImageDraw, cam: Camera, pal: Palette):
        self.img = img
        self.d = draw
        self.cam = cam
        self.pal = pal

    def pt(self, x: float, y: float) -> tuple[float, float]:
        z = self.cam.zoom * SS
        return ((x - self.cam.cx) * z + W * SS / 2, (y - self.cam.cy) * z + H * SS / 2)

    def w(self, width: float) -> int:
        return max(1, int(round(width * self.cam.zoom * SS)))

    def line(self, x0, y0, x1, y1, color, width=3):
        self.d.line([self.pt(x0, y0), self.pt(x1, y1)], fill=color, width=self.w(width))

    def poly(self, points, fill=None, outline=None, width=3):
        pts = [self.pt(x, y) for x, y in points]
        if fill is not None:
            self.d.polygon(pts, fill=fill)
        if outline is not None:
            self.d.line(pts + [pts[0]], fill=outline, width=self.w(width), joint="curve")

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=3):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=fill, outline=outline, width=width)

    def ellipse(self, cx, cy, rx, ry=None, fill=None, outline=None, width=3):
        ry = rx if ry is None else ry
        x0, y0 = self.pt(cx - rx, cy - ry)
        x1, y1 = self.pt(cx + rx, cy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=self.w(width))

    def dot(self, cx, cy, r, fill):
        self.ellipse(cx, cy, r, fill=fill)

    def text(self, x, y, s, size=44, color=None, weight=500, anchor="mm", align="center"):
        color = self.pal.mid_rgb if color is None else color
        f = font(int(size * self.cam.zoom * SS), weight)
        self.d.text(self.pt(x, y), s, font=f, fill=color, anchor=anchor, align=align)

    def arrow(self, x0, y0, x1, y1, color=None, width=4, head=18, progress=1.0):
        color = self.pal.accent_rgb if color is None else color
        if progress <= 0.01:
            return
        xe, ye = x0 + (x1 - x0) * progress, y0 + (y1 - y0) * progress
        self.line(x0, y0, xe, ye, color, width)
        ang = math.atan2(y1 - y0, x1 - x0)
        for s in (+1, -1):
            a = ang + s * math.radians(28)
            self.line(xe, ye, xe - head * math.cos(a), ye - head * math.sin(a), color, width)

    def dim(self, x0, y0, x1, y1, label, color=None, size=34, side=1):
        color = self.pal.dim_rgb if color is None else color
        self.line(x0, y0, x1, y1, color, 2)
        dx, dy = y1 - y0, -(x1 - x0)
        n = math.hypot(dx, dy) or 1
        dx, dy = dx / n * 14, dy / n * 14
        self.line(x0 - dx, y0 - dy, x0 + dx, y0 + dy, color, 2)
        self.line(x1 - dx, y1 - dy, x1 + dx, y1 + dy, color, 2)
        self.text((x0 + x1) / 2 + dy * side * 0.7, (y0 + y1) / 2 + dx * side * 0.7,
                  label, size, color, 500)

    def grid(self, step=60, color=None, width=1):
        color = self.pal.grid_rgb if color is None else color
        for x in range(0, W + 1, step):
            self.line(x, 0, x, H, color, width)
        for y in range(0, H + 1, step):
            self.line(0, y, W, y, color, width)

    def tag(self, x, y, s, size=34, color=None, weight=500, anchor="mm", pad=8, box=True, box_color=None):
        """Подпись с подложкой цвета фона — не теряется на схемах."""
        color = self.pal.mid_rgb if color is None else color
        f = font(int(size * self.cam.zoom * SS), weight)
        bx = self.d.textbbox((0, 0), s, font=f, anchor=anchor)
        px, py = self.pt(x, y)
        if box:
            self.d.rectangle([px + bx[0] - pad * SS, py + bx[1] - pad * 0.4 * SS,
                              px + bx[2] + pad * SS, py + bx[3] + pad * 0.4 * SS],
                             fill=self.pal.bg_rgb if box_color is None else box_color)
        self.d.text((px, py), s, font=f, fill=color, anchor=anchor)

    def screen_tag(self, x, y, s, size=34, color=None, weight=500, anchor="mm", pad=8, box=True):
        color = self.pal.mid_rgb if color is None else color
        f = font(int(size * SS), weight)
        bx = self.d.textbbox((0, 0), s, font=f, anchor=anchor)
        px, py = x * SS, y * SS
        if box:
            self.d.rectangle([px + bx[0] - pad * SS, py + bx[1] - pad * 0.4 * SS,
                              px + bx[2] + pad * SS, py + bx[3] + pad * 0.4 * SS], fill=self.pal.bg_rgb)
        self.d.text((px, py), s, font=f, fill=color, anchor=anchor)

    def screen_text(self, x, y, s, size=44, color=None, weight=500, anchor="mm"):
        color = self.pal.mid_rgb if color is None else color
        f = font(int(size * SS), weight)
        self.d.text((x * SS, y * SS), s, font=f, fill=color, anchor=anchor)


def gradient(top: str, bottom: str) -> Image.Image:
    a, b = hex_rgb(top), hex_rgb(bottom)
    col = Image.new("RGB", (1, H), a)
    px = col.load()
    for y in range(H):
        px[0, y] = mix(a, b, y / (H - 1))
    return col.resize((int(W * SS), int(H * SS)), Image.BILINEAR)


_VIGNETTE: Image.Image | None = None


def vignette() -> Image.Image:
    global _VIGNETTE
    if _VIGNETTE is None:
        small = Image.new("L", (108, 192), 0)
        ImageDraw.Draw(small).ellipse([-26, -18, 134, 210], fill=255)
        small = small.filter(ImageFilter.GaussianBlur(16))
        _VIGNETTE = Image.eval(small.resize((int(W * SS), int(H * SS)), Image.BILINEAR),
                               lambda v: 255 - int(v * 0.55))
    return _VIGNETTE


def caption(p: Painter, text: str, progress: float):
    if progress <= 0.02:
        return
    size = 46
    f = font(int(size * SS), 600)
    tw = p.d.textlength(text, font=f)
    pad_x, pad_y = 34, 22
    bw, bh = tw + pad_x * 2, size + pad_y * 2
    x1 = W * SS - 62 * SS
    x0 = max(28 * SS, x1 - bw)
    y0 = H * SS - 330 * SS + (1 - progress) * 26 * SS
    y1 = y0 + bh
    p.d.rectangle([x0, y0, x1, y1], fill=p.pal.bg_rgb)
    p.d.rectangle([x0, y0, x0 + 9 * SS, y1], fill=p.pal.accent_rgb)
    p.d.text((x0 + pad_x + 6 * SS, y0 + bh / 2), text, font=f, fill=p.pal.mid_rgb, anchor="lm")


def frame(draw_fn, t: float, dur: float, pal: Palette, cam: Camera,
          caption_text: str = "", bg: Image.Image | None = None) -> Image.Image:
    img = Image.new("RGB", (int(W * SS), int(H * SS)), pal.bg_rgb)
    if bg is not None:
        img.paste(bg)
    d = ImageDraw.Draw(img)
    p = Painter(img, d, cam, pal)
    draw_fn(p, t, dur)
    if caption_text:
        caption(p, caption_text, seg(t, 0.12, 0.4))
    img.paste((0, 0, 0), (0, 0), vignette())
    return img.resize((W, H), Image.LANCZOS)


# ---------- звук ----------

SR = 48000


def _load_wav(path: Path) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "quiet", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def tts(text: str, out_mp3: Path, voice: str = "ru-RU-DmitryNeural", rate: str = "+0%") -> Path:
    if out_mp3.exists() and out_mp3.stat().st_size > 1000:
        return out_mp3
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(8):
        subprocess.run([sys.executable, "-m", "edge_tts", "--voice", voice, "--rate", rate,
                        "--text", text, "--write-media", str(out_mp3)],
                       check=False, capture_output=True)
        if out_mp3.exists() and out_mp3.stat().st_size > 1000:
            time.sleep(0.4)
            return out_mp3
        time.sleep(2.0 + 2.0 * attempt)
    raise RuntimeError(f"edge-tts не синтезировал текст: {text[:40]}…")


def _lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(x.size):
        acc = a * acc + (1 - a) * x[i]
        y[i] = acc
    return y


def _lowpass_fast(x: np.ndarray, cutoff: float) -> np.ndarray:
    """Однополюсный ФНЧ через кумулятивное сглаживание (без цикла по сэмплам)."""
    a = math.exp(-2 * math.pi * cutoff / SR)
    n = x.size
    blk = max(1, int(SR / max(cutoff, 1) / 4))
    y = np.empty_like(x)
    acc = 0.0
    for i in range(0, n, blk):
        seg_x = x[i:i + blk]
        out = np.empty_like(seg_x)
        for j in range(seg_x.size):
            acc = a * acc + (1 - a) * seg_x[j]
            out[j] = acc
        y[i:i + blk] = out
    return y


def ambience(total: float, events: list[float], hits: list[float]) -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int(total * SR)
    t = np.arange(n) / SR
    base = 55.0
    drone = (0.55 * np.sin(2 * math.pi * base * t)
             + 0.3 * np.sin(2 * math.pi * base * 1.5 * t + 0.7)
             + 0.15 * np.sin(2 * math.pi * base * 2.02 * t + 1.9))
    drone *= 0.7 + 0.3 * np.sin(2 * math.pi * 0.07 * t)
    rumble = _lowpass_fast(_lowpass_fast(rng.standard_normal(n), 140), 90)
    rumble /= max(1e-6, float(np.abs(rumble).max()))
    out = (0.16 * drone + 0.1 * rumble).astype(np.float32)

    for start in events:
        i0 = int(start * SR)
        if i0 >= n:
            continue
        seg_n = min(int(0.5 * SR), n - i0)
        env = np.exp(-np.linspace(0, 6, seg_n)) * np.linspace(0, 1, seg_n) ** 2
        burst = rng.standard_normal(seg_n)
        burst = burst - _lowpass_fast(burst, 900)
        burst /= max(1e-6, float(np.abs(burst).max()))
        out[i0:i0 + seg_n] += (0.09 * burst * env).astype(np.float32)

    for start in hits:
        i0 = int(start * SR)
        if i0 >= n:
            continue
        seg_n = min(int(1.4 * SR), n - i0)
        tt = np.arange(seg_n) / SR
        hit = np.sin(2 * math.pi * 48 * tt) * np.exp(-tt * 3.2)
        out[i0:i0 + seg_n] += (0.5 * hit).astype(np.float32)
    return out


def build_audio(scenario: dict, slug: str, voice: str = "ru-RU-DmitryNeural") -> Path:
    shots = scenario["shots"]
    total = float(scenario["duration_sec"])
    out_dir = ROOT / "renders" / slug / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    buf = np.zeros(int((total + 1.2) * SR), dtype=np.float32)

    for i, shot in enumerate(shots):
        key = hashlib.md5(shot["voiceover"].encode("utf-8")).hexdigest()[:8]
        mp3 = out_dir / f"vo{i + 1}_{key}.mp3"
        tts(shot["voiceover"], mp3, voice=voice)
        wav = _load_wav(mp3)
        slot = shot["end"] - shot["start"] - 0.12
        dur = wav.size / SR
        if dur > slot:
            tempo = min(1.4, dur / slot)
            tmp = out_dir / f"vo{i + 1}_{key}_fit.wav"
            subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", str(mp3), "-filter:a",
                            f"atempo={tempo:.4f}", str(tmp)], check=True)
            wav = _load_wav(tmp)
        start = int((shot["start"] + 0.05) * SR)
        end = min(buf.size, start + wav.size)
        buf[start:end] += wav[: end - start]

    bed = ambience(total + 1.2, [s["start"] for s in shots[1:]], [0.0, shots[-1]["start"]])
    buf += bed * 0.55
    peak = float(np.abs(buf).max()) or 1.0
    buf = buf / peak * 0.89
    fade = int(0.6 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade).astype(np.float32)
    pcm = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    out_wav = out_dir / "mix.wav"
    with wave.open(str(out_wav), "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(SR)
        fh.writeframes(stereo.tobytes())
    return out_wav


def render_video(scenario: dict, film, out_path: Path, audio_path: Path):
    pal = film.PALETTE
    bg = film.BACKGROUND()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(audio_path),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for idx, shot in enumerate(scenario["shots"]):
            dur = shot["end"] - shot["start"]
            frames = int(round(dur * FPS))
            draw_fn = film.SCENES[idx]
            cam_fn = film.CAMERAS[idx]
            text = "" if idx == 0 else shot.get("on_screen", "")
            for f in range(frames):
                t = f / FPS
                img = frame(draw_fn, t, dur, pal, cam_fn(t, dur), text, bg)
                proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
        proc.wait()
    return out_path


# ---------- общие фигуры ----------

def rot(points, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in points]


def hatch(p: Painter, x0, y0, x1, y1, spacing=18, color=None, width=2, angle=45):
    color = p.pal.dim_rgb if color is None else color
    diag = math.hypot(x1 - x0, y1 - y0)
    n = int(diag / spacing) + 1
    for i in range(n):
        s = i * spacing
        if angle == 45:
            xa, ya = x0 + s, y0
            xb, yb = x0, y0 + s
        else:
            xa, ya = x0 + s, y1
            xb, yb = x0, y1 - s
        xa2, ya2 = min(xa, x1), min(ya, y1)
        xb2, yb2 = min(xb, x1), max(min(yb, y1), y0)
        p.line(xa2, ya2, xb2, yb2, color, width)


def dashed(p: Painter, x0, y0, x1, y1, color=None, width=3, dash=16, gap=12, progress=1.0):
    color = p.pal.accent_rgb if color is None else color
    if progress <= 0.01:
        return
    total = math.hypot(x1 - x0, y1 - y0) * min(1.0, progress)
    ux, uy = (x1 - x0), (y1 - y0)
    n = math.hypot(ux, uy) or 1
    ux, uy = ux / n, uy / n
    s = 0.0
    while s < total:
        e = min(s + dash, total)
        p.line(x0 + ux * s, y0 + uy * s, x0 + ux * e, y0 + uy * e, color, width)
        s = e + gap


def arrow_curve(p: Painter, pts, color=None, width=4, head=18, progress=1.0):
    color = p.pal.accent_rgb if color is None else color
    if progress <= 0.01:
        return
    # простая ломаная с наконечником в конце
    total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    remain = total * min(1.0, progress)
    drawn = [pts[0]]
    for i in range(len(pts) - 1):
        seglen = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        if remain <= seglen:
            f = remain / seglen if seglen else 0
            drawn.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                          pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
            break
        drawn.append(pts[i + 1])
        remain -= seglen
    for i in range(len(drawn) - 1):
        p.line(*drawn[i], *drawn[i + 1], color, width)
    (xa, ya), (xb, yb) = drawn[-2], drawn[-1]
    ang = math.atan2(yb - ya, xb - xa)
    for s in (+1, -1):
        a = ang + s * math.radians(28)
        p.line(xb, yb, xb - head * math.cos(a), yb - head * math.sin(a), color, width)

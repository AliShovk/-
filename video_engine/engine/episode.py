"""Shared episode runner: camera, captions, stickers, endcard, frame render."""
import math
import os
import sys

from PIL import Image, ImageDraw

import settings as S
import flat2d as F
from flat2d import (INK, CREAM, CORAL, TEAL_D, W, H, U, CW, CH, FPS, DUR, T, SCENES,
                    clamp, ease_out, back_out, P, font)

SC_W, SC_H = 1500, 2500
SW, SH = int(SC_W * U), int(SC_H * U)
CAP_Y = 1692


class Cam:
    def __init__(self, cx, cy, z):
        self.cx, self.cy, self.z = cx, cy, z

    def view(self):
        w, h = W / self.z, H / self.z
        return (clamp(self.cx - w / 2, 0, SC_W - w), clamp(self.cy - h / 2, 0, SC_H - h), w, h)


def build_ui(t, caps, stick, endcard, extra=None, cap_y=CAP_Y):
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, text in caps:
        if i >= len(SCENES):
            continue
        a = SCENES[i][0] + 0.05
        end = min(SCENES[i][1], T[i]["end"] + 0.45)
        cap = F.caption(d, t, a, end, text, y=cap_y, w=900)
        if cap is not None:
            lay.alpha_composite(cap)
    for i, (txt, frac, col) in stick.items():
        if i >= len(SCENES):
            continue
        a = SCENES[i][0] + frac * (SCENES[i][1] - SCENES[i][0])
        if a <= t <= SCENES[i][1] + 0.05:
            u = back_out((t - a) / 0.26)
            im = F.sticker(txt, 46, col, rot_=-4 if i % 2 else 3)
            if u < 1:
                im = im.resize((max(2, int(im.width * u)), max(2, int(im.height * u))), Image.LANCZOS)
            lay.alpha_composite(im, (int(CW * 0.5 - im.width / 2), int(230 * U)))
    if extra is not None:
        extra(d, t)
    if endcard:
        ec = T[-1]["end"] + 0.9
        if t >= ec:
            a = ease_out((t - ec) / 0.4)
            head, sub, note = endcard
            box = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rectangle([0, 0, CW, CH], fill=(INK[0], INK[1], INK[2], int(120 * a)))
            F.plate(bd, (90, 1290, W - 90, 1600), r=40, fill=(255, 249, 238), bw=7, shadow=12)
            bd.text(P(W / 2, 1364), head, font=font(72), fill=CORAL, anchor="mm")
            bd.text(P(W / 2, 1448), sub, font=font(34), fill=INK, anchor="mm")
            bd.text(P(W / 2, 1530), note, font=font(28), fill=TEAL_D, anchor="mm")
            if a < 1:
                box.putalpha(box.split()[3].point(lambda v: int(v * a)))
            lay.alpha_composite(box)
    return lay


def make_compose(scene_fn, cams, caps, stick, endcard=None, shake=None, extra=None, bg=CREAM):
    def compose(t):
        scene = Image.new("RGB", (SW, SH), bg)
        d = ImageDraw.Draw(scene, "RGBA")
        idx = len(SCENES) - 1
        for i, (a, b) in enumerate(SCENES):
            if a <= t < b:
                idx = i
        scene_fn[idx](d, t)
        a, b = SCENES[idx]
        p = clamp((t - a) / max(0.001, b - a))
        base = cams[idx]
        sh = 0
        if shake and idx in shake:
            sh = shake[idx]
        cam = Cam(base.cx + 9 * math.sin(2 * math.pi * t / 8.0) + sh * math.sin(t * 47),
                  base.cy - 16 * p + sh * math.cos(t * 39), base.z * (1 + 0.035 * p))
        x0, y0, vw, vh = cam.view()
        crop = scene.crop((int(x0 * U), int(y0 * U), int((x0 + vw) * U), int((y0 + vh) * U)))
        frame = crop.resize((CW, CH), Image.LANCZOS).convert("RGBA")
        frame.alpha_composite(build_ui(t, caps, stick, endcard, extra))
        out = frame.convert("RGB").resize((W, H), Image.LANCZOS)
        return F.grain(out, seed=(int(t * 6) % 4), amount=0.30)
    return compose


_FRAME_AT = None


def _job(i):
    return i, _FRAME_AT(i / FPS).tobytes()


def render_all(frame_at, workers=3):
    global _FRAME_AT
    _FRAME_AT = frame_at
    frames_dir = S.get("paths.frames_dir", "frames")
    os.makedirs(frames_dir, exist_ok=True)
    n = int(round(DUR * FPS))
    done = {int(f[1:5]) for f in os.listdir(frames_dir) if f.startswith("f")}
    todo = [i for i in range(n) if i not in done]
    print(f"frames {len(done)}/{n}, todo {len(todo)}, DUR={DUR:.2f}", flush=True)
    if not todo:
        return
    from multiprocessing import Pool
    with Pool(workers) as pool:
        for k, (i, buf) in enumerate(pool.imap_unordered(_job, todo, chunksize=4)):
            Image.frombytes("RGB", (W, H), buf).save(os.path.join(frames_dir, f"f{i:04d}.png"))
            if k % 60 == 0:
                print(f"{k}/{len(todo)}", flush=True)
    print("frames done", flush=True)


def preview(frame_at, cols=4):
    os.makedirs("preview", exist_ok=True)
    ts = []
    for i, (a, b) in enumerate(SCENES):
        ts.append(round(a + (b - a) * 0.35, 2))
        ts.append(round(a + (b - a) * 0.75, 2))
    rows = (len(ts) + cols - 1) // cols
    sheet = Image.new("RGB", (300 * cols, 533 * rows), (24, 24, 26))
    for i, tt in enumerate(ts):
        im = frame_at(tt).resize((300, 533), Image.LANCZOS)
        sheet.paste(im, ((i % cols) * 300, (i // cols) * 533))
    sheet.save("preview/sheet.png")
    for i, (a, b) in enumerate(SCENES):
        frame_at(a + (b - a) * 0.55).save(f"preview/scene{i}.png")
    print("preview ok", round(DUR, 2))


def main(scene_fn, cams, caps, stick, endcard=None, shake=None, extra=None, bg=CREAM):
    frame_at = make_compose(scene_fn, cams, caps, stick, endcard, shake, extra, bg)
    if "--preview" in sys.argv:
        preview(frame_at)
    elif "--render" in sys.argv:
        workers = int(S.get("video.workers", 3))
        if "--workers" in sys.argv:
            workers = int(sys.argv[sys.argv.index("--workers") + 1])
        render_all(frame_at, workers)

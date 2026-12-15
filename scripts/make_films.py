#!/usr/bin/env python3
"""Рендер роликов из JSON-раскадровок.

    python3 scripts/make_films.py                # все ролики
    python3 scripts/make_films.py 02             # один по номеру
    python3 scripts/make_films.py 02 --preview 0.5,2,4   # PNG-кадры для проверки
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "films"))

import common  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"
FILMS = {
    "01": "f01_poezd",
    "02": "f02_bronya",
    "03": "f03_nios",
    "04": "f04_kashalot",
    "05": "f05_chikago",
}


def load(film_id: str):
    module = importlib.import_module(FILMS[film_id])
    scenario = next(SCENARIOS.glob(f"{film_id}-*.json"))
    return module, json.loads(scenario.read_text(encoding="utf-8"))


def preview(film_id: str, times: list[float], out_dir: Path):
    film, scenario = load(film_id)
    pal, bg = film.PALETTE, film.BACKGROUND()
    out_dir.mkdir(parents=True, exist_ok=True)
    for t in times:
        idx = 0
        for i, shot in enumerate(scenario["shots"]):
            if shot["start"] <= t < shot["end"]:
                idx = i
        shot = scenario["shots"][idx]
        dur = shot["end"] - shot["start"]
        lt = t - shot["start"]
        img = common.frame(film.SCENES[idx], lt, dur, pal, film.CAMERAS[idx](lt, dur),
                           shot.get("on_screen", ""), bg)
        path = out_dir / f"{film_id}_{t:05.2f}.png"
        img.save(path)
        print(path)


def render(film_id: str):
    film, scenario = load(film_id)
    slug = f"{scenario['id']}-{scenario['slug']}"
    audio = common.build_audio(scenario, slug)
    out = ROOT / "renders" / slug / f"{slug}_v1.mp4"
    start = time.time()
    common.render_video(scenario, film, out, audio)
    print(f"{out.relative_to(ROOT)}  ({time.time() - start:.0f} c)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*", default=[])
    ap.add_argument("--preview", default="")
    ap.add_argument("--out", default="/tmp/preview")
    args = ap.parse_args()
    ids = args.ids or sorted(FILMS)
    if args.preview:
        times = [float(x) for x in args.preview.split(",")]
        for i in ids:
            preview(i, times, Path(args.out))
        return
    for i in ids:
        render(i)


if __name__ == "__main__":
    main()

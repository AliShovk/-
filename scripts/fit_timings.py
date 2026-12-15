#!/usr/bin/env python3
"""Подгонка хронометража раскадровок под реальную длительность озвучки.

Измеряет TTS каждой реплики и пересчитывает start/end так, чтобы речь
укладывалась в свой кадр. Итоговая длительность держится в 45–55 с.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "films"))

import common  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"
MIN_SHOT = 2.6
GAP = 0.35
TARGET = (45.0, 55.0)


def fit(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    slug = f"{data['id']}-{data['slug']}"
    audio_dir = ROOT / "renders" / slug / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    needs = []
    for i, shot in enumerate(data["shots"]):
        mp3 = audio_dir / f"vo{i + 1}.mp3"
        common.tts(shot["voiceover"], mp3)
        dur = len(common._load_wav(mp3)) / common.SR
        needs.append(dur)

    durs = [max(MIN_SHOT, n + GAP) for n in needs]
    total = sum(durs)
    orig = float(data["duration_sec"])

    if total < orig:
        # добиваем паузы до исходного хронометража
        extra = orig - total
        durs = [d + extra * (d / total) for d in durs]
    elif total > TARGET[1]:
        scale = TARGET[1] / total
        durs = [d * scale for d in durs]
        print(f"  ! {slug}: сумма {total:.1f} с → сжатие до {TARGET[1]:.0f} с")

    t = 0.0
    for shot, d in zip(data["shots"], durs):
        shot["start"] = round(t, 2)
        t += d
        shot["end"] = round(t, 2)
    data["duration_sec"] = round(t, 2)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{slug}: {data['duration_sec']:.1f} с, реплики {[round(n, 1) for n in needs]}")
    return data


def main():
    for path in sorted(SCENARIOS.glob("*.json")):
        fit(path)


if __name__ == "__main__":
    main()

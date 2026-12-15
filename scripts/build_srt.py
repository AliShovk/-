#!/usr/bin/env python3
"""Собирает .srt с субтитрами озвучки из JSON-раскадровки.

Использование:
    python3 scripts/build_srt.py                     # все сценарии
    python3 scripts/build_srt.py scenarios/03-ozero-nios.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"
RENDERS = ROOT / "renders"


def timestamp(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours, rest = divmod(total_ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, ms = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def build_srt(data: dict) -> str:
    blocks = []
    for index, shot in enumerate(data["shots"], start=1):
        text = " ".join(shot["voiceover"].split())
        blocks.append(
            f"{index}\n"
            f"{timestamp(shot['start'])} --> {timestamp(shot['end'])}\n"
            f"{text}\n"
        )
    return "\n".join(blocks)


def process(path: Path) -> Path:
    data = json.loads(path.read_text(encoding="utf-8"))
    name = f"{data['id']}-{data['slug']}"
    out_dir = RENDERS / name
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{name}.srt"
    out_path.write_text(build_srt(data), encoding="utf-8")
    return out_path


def main(argv: list[str]) -> int:
    paths = [Path(arg) for arg in argv[1:]] or sorted(SCENARIOS.glob("*.json"))
    if not paths:
        print("Не найдено ни одного JSON-сценария", file=sys.stderr)
        return 1
    for path in paths:
        out_path = process(path)
        print(f"{out_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

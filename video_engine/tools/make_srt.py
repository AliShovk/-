"""Write an .srt next to out.mp4 from voice/lines.json (same timeline as the render)."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import settings as S  # noqa: E402

VOICE_DIR = S.get("paths.voice_dir", "voice")
LINES = json.load(open(os.path.join(VOICE_DIR, "lines.json"), encoding="utf-8"))
GAP = float(S.get("timeline.gap", 0.2))


def stamp(t):
    h, rest = divmod(max(0.0, t), 3600)
    m, s = divmod(rest, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


start = 0.35
out = []
for i, ln in enumerate(LINES, start=1):
    out.append(f"{i}\n{stamp(start)} --> {stamp(start + ln['dur'])}\n{ln['text']}\n")
    start += ln["dur"] + GAP

path = sys.argv[1] if len(sys.argv) > 1 else "out.srt"
open(path, "w", encoding="utf-8").write("\n".join(out))
print(f"{len(LINES)} cues -> {path}")

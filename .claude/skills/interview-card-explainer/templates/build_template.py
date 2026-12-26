"""<Video title>: generates compositions/*.html, captions, index.html and sound.
Copy to <project>/tools/build.py. Run from the project root:
    python tools/build.py              normal layout
    SAFE=1 python tools/build.py       safe-zone mode (SAFE=strict passes `check` with no warnings)
Everything shared lives in the interview-card-explainer skill (lib/iclib.py). Reference: SKILL.md."""
import os, sys

def _find_lib():
    d = os.path.abspath(__file__)
    for _ in range(8):
        d = os.path.dirname(d)
        p = os.path.join(d, ".claude", "skills", "interview-card-explainer", "lib")
        if os.path.isdir(p):
            return p
    raise SystemExit("interview-card-explainer/lib not found")
sys.path.insert(0, _find_lib())
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- narration: one entry per voiceover line, **bold** marks caption key words.
# START / DUR come from vidiq_voiceover_generate(scriptLines=...) -> lines[i].startSeconds / durationSeconds.
MARKED = [
    "First line with a **key word**.",
    "Second line.",
]
START = [0.0, 5.0]
DUR = [5.0, 4.0]
VO_END = 9.0      # voiceover file length in seconds
TAIL = 0.8        # hold after the voice ends

import iclib
iclib.init(ROOT, MARKED, START, DUR, VO_END, tail=TAIL)      # add safe="strict" to force a mode
from iclib import *

# ---- scenes. Register each with SCENES.append((id, start, duration)); the last one adds TAIL.
# Times inside a scene are local seconds; at(line, "phrase") gives the moment a phrase is spoken;
# K(line, t, kind) logs a sound (pop | tick | error | success). Blocks return Blk objects for S(...).

def s0():
    L = 0
    SCENES.append(("s00", START[L], DUR[L]))
    S("s00", "teal", DUR[L], [
        terminal("tm0", 58, 150, 604,
                 [("cmd", "pip install fastapi"), ("ok", "Successfully installed fastapi")],
                 [0.5, at(L, "key") + 0.5], L=L),
    ], label="SETUP", h=200)

def s1():
    L = 1
    d = round(DUR[L] + TAIL, 3)
    SCENES.append(("s01", START[L], d))
    scene_file("s01", "amber", eyebrow("DEVELOPER GANESH") + '<div class="big" style="top:300px;font-size:100px">FOLLOW<span class="a">.</span></div>',
               "EB(0.1);R(Q('.big'),0.3,{y:24,d:.6});\n", d, last=True, h=400)

for fn in (s0, s1):
    fn()

iclib.build_all()

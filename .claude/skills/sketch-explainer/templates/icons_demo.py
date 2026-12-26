"""Contact sheets of every sketch icon (35 per scene).   python icons_demo.py <project_dir>"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(here), "lib"))
import sketch
from icons import ICONS
ROOT = os.path.abspath(sys.argv[1])
names = sorted(ICONS)
pages = [names[i:i + 35] for i in range(0, len(names), 35)]
sketch.setup(ROOT, ["Har icon ek **hand-drawn** sketch hai."] * len(pages), [i * 4.0 for i in range(len(pages))], [4.0] * len(pages), 4.0 * len(pages) - 0.2, tail=0.2, voice=False)
from sketch import *
for pi, page in enumerate(pages):
    blocks = [icon(n, f"i{pi}x{i}", 72 + (i % 5) * 144, 130 + (i // 5) * 140, 0.1 + i * 0.04, size=62, label=n, label_size=19, d=0.4) for i, n in enumerate(page)]
    sketch.scene(f"s{pi:02d}", "white", pi, blocks, last=(pi == len(pages) - 1))
sketch.build_all()

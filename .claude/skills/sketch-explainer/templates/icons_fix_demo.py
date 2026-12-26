import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(here), "lib"))
import sketch
ROOT = os.path.abspath(sys.argv[1])
names = ["storage", "hammer", "webhook", "queue", "paperclip", "neural", "handshake"]
sketch.setup(ROOT, ["Weak icons redrawn."], [0], [4.0], 3.8, tail=0.2, voice=False)
from sketch import *
b = [icon(n, f"f{i}", 100 + (i % 4) * 173, 200 + (i // 4) * 260, 0.1, size=130, label=n, label_size=26) for i, n in enumerate(names)]
b += [icon(n, f"g{i}", 100 + (i % 4) * 173, 700 + (i // 4) * 120, 0.1, size=50) for i, n in enumerate(names)]
sketch.scene("s00", "white", 0, b, last=True)
sketch.build_all()

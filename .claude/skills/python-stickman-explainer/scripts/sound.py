"""Sound for a code stickman film, synced from its events. Usage: sound.render(content, out_wav, key=0)"""
import math, random, struct, wave

SR = 44100
KEYS = 0.4  # keystrokes sit 8 dB under the other effects: with no music bed they read as loud
TAU = 2 * math.pi


def render(c, out, key=0):
    off = c.get("offset", 0)
    n = int(c["duration"] * SR)
    L, R = [0.0] * n, [0.0] * n
    rnd = random.Random(7 + key)

    def add(t, samples, vol=1.0, pan=0.0):
        i0 = int((t + off) * SR)
        gl, gr = vol * (1 - max(0, pan)), vol * (1 + min(0, pan))
        for j, s in enumerate(samples):
            i = i0 + j
            if 0 <= i < n:
                L[i] += s * gl
                R[i] += s * gr

    def noise(dur, lo, hi, env):
        out_, a, b = [], 0.0, 0.0
        for j in range(int(dur * SR)):
            p = j / (dur * SR)
            f_lo = lo(p) if callable(lo) else lo
            f_hi = hi(p) if callable(hi) else hi
            x = rnd.uniform(-1, 1)
            a += (1 - math.exp(-TAU * f_hi / SR)) * (x - a)
            b += (1 - math.exp(-TAU * f_lo / SR)) * (a - b)
            out_.append((a - b) * env(p))
        return out_

    def tone(dur, f, env, harm=((1, 1.0),)):
        out_, ph = [], 0.0
        for j in range(int(dur * SR)):
            p = j / (dur * SR)
            ph += TAU * (f(p) if callable(f) else f) / SR
            out_.append(sum(a * math.sin(ph * h) for h, a in harm) * env(p))
        return out_

    decay = lambda k, att=0.004: (lambda p: math.exp(-k * p) * min(1.0, p / att))

    # effects
    def key_click(t, heavy=False):
        add(t, noise(0.035, 900 if heavy else 1800, 5200 if heavy else 8000, decay(7, 0.01)), KEYS * rnd.uniform(0.30, 0.42), rnd.uniform(-0.2, 0.2))
        add(t, tone(0.03, rnd.uniform(150, 190) if heavy else rnd.uniform(240, 330), decay(6, 0.02)), KEYS * (0.16 if heavy else 0.09))

    def run_click(t):
        add(t, noise(0.02, 2500, 9000, decay(5, 0.02)), 0.6)
        add(t + 0.07, noise(0.018, 1800, 7000, decay(5, 0.02)), 0.4)
        add(t + 0.09, tone(0.22, lambda p: 520 + 520 * p, decay(4, 0.05), ((1, 1), (2, 0.25))), 0.16)

    # off unless the film asks for it with "whoosh": true
    def whoosh(t, dur, up=True, vol=0.5, pan=-0.3):
        if not c.get("whoosh"):
            return
        f = (lambda p: 300 + 3200 * p) if up else (lambda p: 3500 - 3200 * p)
        add(t, noise(dur, lambda p: f(p) * 0.4, f, lambda p: math.sin(math.pi * p) ** 2), vol, pan)

    def pop(t, base=420, pan=-0.45):
        add(t, tone(0.12, lambda p: base * (1 + 1.3 * min(1, p * 4)), decay(6, 0.03)), 0.34, pan)

    def sparkle(t):
        for i, f in enumerate((1319, 1760, 2637)):
            add(t + i * 0.055, tone(0.22, f, decay(5, 0.01)), 0.09, -0.4)

    def thud(t, vol=0.4, pan=0.3):
        add(t, tone(0.11, lambda p: 130 - 60 * p, decay(5, 0.02)), vol, pan)
        add(t, noise(0.04, 200, 1400, decay(6, 0.02)), vol * 0.6, pan)

    # sounds of the 5 s opening, on the same clock as the picture
    def buzz(t):
        add(t, tone(0.16, 150, lambda p: math.exp(-1.5 * p) * min(1.0, p * 30), ((1, 1), (3, 0.5), (5, 0.3))), 0.22)

    intro = c.get("intro")
    if intro == "tired":
        for i in range(8):
            for j in range(5):
                key_click(i * 0.34 + j * 0.055 - off)
        thud(3.2 - off, 0.6, 0.0)
        pop(4.1 - off, 380, 0.0)
        sparkle(4.3 - off)
    elif intro == "types":
        for i in range(3):
            thud(1.05 + i * 0.45 - off, 0.45, -0.5 + i * 0.3)
            pop(2.6 + i * 0.4 - off, 420 + i * 110, -0.4 + i * 0.25)
        sparkle(4.0 - off)
    elif intro == "clones":
        for i in range(8):
            thud(0.15 + i * 0.22 - off, 0.22, 0.6 - i * 0.12)
        pop(2.9 - off, 620, -0.2)
        pop(3.25 - off, 760, 0.2)
        sparkle(4.0 - off)
    elif intro == "locked":
        for i in range(5):
            thud(0.2 + i * 0.25 - off, 0.3, 0.6 - i * 0.1)
        for i in range(4):
            key_click(1.95 + i * 0.26 - off, True)
        for i in range(3):
            buzz(3.0 + i * 0.36 - off)
        pop(4.2 - off, 430, 0.0)
        if c.get("camera"):
            for i in range(6):
                thud(4.62 + i * 0.27 - off, 0.24, 0.3 - i * 0.1)

    # sounds for the stickman's moods, by time
    for cue in c.get("cues", []):
        at, kind = cue["at"] - off, cue["kind"]
        if kind == "cry":
            for i, freq in enumerate((392, 330, 262)):
                add(at + i * 0.3, tone(0.45, freq, lambda p: math.exp(-3 * p) * min(1.0, p * 30), ((1, 1), (2, 0.25))), 0.17)
        elif kind == "cheer":
            sparkle(at)
            thud(at + 0.6, 0.28, -0.3)
            thud(at + 1.2, 0.28, -0.3)
        elif kind == "think":
            pop(at, 300, -0.3)
        elif kind == "drop":
            thud(at, 0.42, 0.2)

    for f in c["figure"]:
        t, d = f["at"], f.get("dur", 0.4)
        if f.get("walkIn"):
            for i in range(5):
                thud(t + d * (i + 0.6) / 5.4, 0.30 + 0.03 * i, 0.7 - 0.11 * i)
        elif f.get("walk"):
            walked = sum(1 for g in c["figure"] if g.get("walk") and g["at"] < t)
            way = c.get("walks", [])[walked] if walked < len(c.get("walks", [])) else (-1 if walked % 2 else 1)
            for i in range(5):
                thud(t + d * (i + 0.6) / 5.2, 0.24, way * (0.1 * i - 0.2))
        elif f.get("pose"):
            whoosh(t, d + 0.1, f["pose"] == "stand", 0.25, 0.25)
            thud(t + d, 0.22)
        elif f.get("hop"):
            add(t, tone(d * 0.8, lambda p: 260 + 420 * math.sin(math.pi * p), decay(2.2, 0.03), ((1, 1), (2, 0.2))), 0.20, 0.25)
            thud(t + d, 0.5)

    for e in c["code"]:
        t = e["at"]
        if "type" in e:
            text, start = e["type"], len(e.get("from", ""))
            count = len(text) - start
            step = (e["end"] - t) / max(1, count)
            for i in range(count):
                key_click(t + step * (i + 1) - 0.01, text[start + i] == " ")
            key_click(e["end"] + 0.06, True)
        elif "put" in e:
            key_click(t, True)
            key_click(t + 0.08)
        elif e.get("clear"):
            whoosh(t - 0.05, 0.35, False, 0.45, 0.0)
        elif e.get("run"):
            run_click(t)

    landed = 0
    for o in c["output"]:
        t = o["at"]
        if o.get("how") == "fly":
            d = o.get("dur", 0.6)
            whoosh(t, d, True, 0.34)
            pop(t + d - 0.03, 360 + 55 * (landed % 5))
            landed += 1
        elif o.get("how") == "dot":
            sparkle(t)
            pop(t + 0.4, 520)
        else:
            for i, semi in enumerate((0, 4, 7, 12)):
                add(t + i * 0.09, tone(0.7, 523.25 * 2 ** ((semi + key) / 12), decay(4, 0.01), ((1, 1), (2, 0.3), (3, 0.1))), 0.13)

    if c.get("cta"):
        cta = c["cta"]
        pop(cta["at"], 430, -0.35)
        pop(cta["at"] + 0.18, 540, 0.35)
        for k, pan in (("follow", -0.35), ("subscribe", 0.35)):
            run_click(cta[k])
            sparkle(cta[k] + 0.12)

    peak = max(max(map(abs, L)), max(map(abs, R))) or 1.0
    fade_in, fade_out = int(0.01 * SR), int(0.2 * SR)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = bytearray()
        for i in range(n):
            g = min(1.0, i / fade_in, (n - i) / fade_out) * 0.84 / peak * 32767
            frames += struct.pack("<hh", int(L[i] * g), int(R[i] * g))
        w.writeframes(bytes(frames))

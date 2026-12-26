"""Soft pad, pulse and effects on visible actions, synthesised locally. usage: make_audio.py cues.json out.wav"""
import array, json, math, random, sys, wave

cues = json.load(open(sys.argv[1]))
SR, DUR = 44100, cues["duration"]
L = array.array("d", bytes(8 * int(SR * DUR))); R = array.array("d", bytes(8 * int(SR * DUR))); rnd = random.Random(cues.get("seed", 7))

def add(at, sig, gain, pan=0.0):
    i0 = int(at * SR)
    for n, v in enumerate(sig):
        i = i0 + n
        if 0 <= i < len(L):
            L[i] += v * gain * (1 - pan); R[i] += v * gain * (1 + pan)

def tone(f, d, a=0.005, k=6.0, h=0.0):
    return [math.sin(2*math.pi*f*n/SR) * (1 + h*math.cos(2*math.pi*f*n/SR)) * min(1, n/(a*SR)) * math.exp(-k*n/SR) for n in range(int(d*SR))]

def whoosh(d=1.3):
    out, y = [], 0.0
    for n in range(int(d * SR)):
        p = n / (d * SR); y += (0.015 + 0.14*math.sin(math.pi*p)) * (rnd.uniform(-1, 1) - y); out.append(y * math.sin(math.pi*p) ** 2)
    return out

chords = cues.get("chords", [[110, 220, 261.63, 329.63], [87.31, 174.61, 220, 261.63], [130.81, 196, 261.63, 329.63], [98, 196, 246.94, 293.66]])
for c in range(int(DUR / 8) + 1):
    n_len = int(9 * SR); sig = [0.0] * n_len
    for f in chords[c % len(chords)]:
        for n in range(n_len):
            t = n / SR; sig[n] += math.sin(2*math.pi*f*t) + 0.5*math.sin(2*math.pi*f*1.004*t)
    for n in range(n_len):
        t = n / SR; sig[n] *= min(1, t/1.2, (9-t)/1.2)
    add(c*8 - 0.5 if c else 0, sig, 0.017)

beat = 60 / cues.get("bpm", 100)
kick, tick = tone(62, 0.22, 0.004, 18), tone(880, 0.06, 0.002, 70)
b = 0
while b * beat < DUR - 4:
    add(b*beat, kick, 0.16 if b % 2 == 0 else 0.08); add(b*beat + beat/2, tick, 0.018, 0.3 if b % 2 else -0.3); b += 1

W = whoosh()
for s in cues.get("moves", []):
    add(s, W, 0.9); add(s + 0.05, tone(1318.5, 0.5, 0.004, 9), 0.07)
for i, s in enumerate(cues.get("pops", [])):
    add(s, tone([523.25, 587.33, 659.25, 783.99][i % 4], 0.3, 0.004, 14), 0.09, 0.15 if i % 2 else -0.15)
for s in cues.get("alerts", []):
    add(s, tone(146.8, 0.8, 0.01, 4, 0.9), 0.3); add(s, tone(155.6, 0.8, 0.01, 4, 0.9), 0.22)
for start, count in cues.get("ticks", []):
    for n in range(count):
        add(start + n*0.045, tone(1900 + rnd.uniform(-250, 250), 0.03, 0.001, 160), 0.05, rnd.uniform(-.2, .2))
if "end" in cues:
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        add(cues["end"] + i*0.14, tone(f, 1.8, 0.005, 2.2), 0.09)

peak = max(max(map(abs, L)), max(map(abs, R)))
out = array.array("h")
for i in range(len(L)):
    fade = min(1, (DUR - i/SR) / 2.0)
    out.append(int(L[i]/peak*0.9*fade*32767)); out.append(int(R[i]/peak*0.9*fade*32767))
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

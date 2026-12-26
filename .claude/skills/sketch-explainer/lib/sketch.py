"""Hand-drawn (Excalidraw-style) blocks for HyperFrames, built on interview-card-explainer/lib/iclib.py.

    import sketch                      # finds iclib by walking up for .claude/skills
    sketch.setup(ROOT, MARKED, START, DUR, VO_END, tail=0.8)
    from sketch import *
    sketch.scene("s00", "blue", DUR[0], [ ... blocks ... ])
    ...
    sketch.build_all()

Every block returns Blk(html, js, h) and takes `t` (scene-local seconds when it starts drawing).
Use iclib.at(line, phrase) for the time a phrase is spoken. Pass L=<narration line> to log a pen tick.
All coordinates are on the 720x1280 canvas. Content lives in y 90..1050, captions at y 1108.
"""
import os, sys, math, random, shutil

def _find(name):
    d = os.path.abspath(__file__)
    for _ in range(8):
        d = os.path.dirname(d)
        p = os.path.join(d, ".claude", "skills", name)
        if os.path.isdir(p):
            return p
    raise SystemExit(name + " not found")

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_find("interview-card-explainer"), "lib"))
import iclib
from iclib import Blk, at, K, _esc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons import ICONS

# ---------------------------------------------------------------- palette (Excalidraw dark tints)
# MONO look: shapes are white outlines, no colour fills. Only `yellow` (emphasis: underline, key words) and
# `gray` (secondary lines) differ. Set MONO = False to get the Excalidraw colour palette back.
MONO = True
_W, _WR = "#e8e8e8", "232,232,232"
_FULL = {"blue": ("#74a7ff", "116,167,255"), "orange": ("#ffa94d", "255,169,77"), "green": ("#69db7c", "105,219,124"),
         "purple": ("#b197fc", "177,151,252"), "red": ("#ff8787", "255,135,135")}
PAL = {"white": _W, "yellow": "#ffd43b", "gray": "#868e96"}
RGB = {"white": _WR, "yellow": "255,212,59", "gray": "134,142,150"}
for _k, (_h, _r) in _FULL.items():
    PAL[_k], RGB[_k] = (_W, _WR) if MONO else (_h, _r)
iclib.COLORS.update(RGB)
iclib.HEX.update(PAL)
BG = "#121212"

FONTFACE = ("@font-face{font-family:'Caveat';src:url('assets/fonts/Caveat-Bold.ttf');font-weight:700}"
            "@font-face{font-family:'Patrick Hand';src:url('assets/fonts/PatrickHand-Regular.ttf');font-weight:400}")
SK_CSS = FONTFACE + """
#root{position:absolute;inset:0;color:#e8e8e8;font-family:'Patrick Hand',sans-serif}
.stage{position:absolute;inset:0}
.sk{position:absolute;overflow:visible;fill:none;stroke-linecap:round;stroke-linejoin:round}
.skt{position:absolute;white-space:nowrap;line-height:1.05}
.skn{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;line-height:1.05}
"""


def setup(root, marked, start, dur, vo_end, tail=0.8, voice=True):
    iclib.init(root, marked, start, dur, vo_end, tail=tail, safe="0", voice=voice)
    iclib.BG = BG
    iclib.CAP_FONT = "'Patrick Hand',sans-serif"
    iclib.CAP_SIZE = 27
    iclib.CAP_EXTRA = FONTFACE
    iclib.CHUNK = 70
    fd = os.path.join(root, "assets", "fonts")
    os.makedirs(fd, exist_ok=True)
    for f in ("Caveat-Bold.ttf", "PatrickHand-Regular.ttf"):
        shutil.copy(os.path.join(SKILL, "assets", "fonts", f), os.path.join(fd, f))


def scene(sid, acc, line, blocks, last=False, extra_js=""):
    """one scene = one narration line. The last scene also holds through the tail."""
    dur = iclib.DUR[line] + (iclib.TAIL if last else 0)
    iclib.SCENES.append((sid, iclib.START[line], dur))
    body = "".join(b.html for b in blocks)
    js = "".join(b.js for b in blocks) + extra_js
    iclib.OFFSET[sid] = 0
    iclib.scene_file(sid, acc if acc in iclib.COLORS else "blue", body, js, dur, last=last, base_css=SK_CSS, glow=False, h=0)


def build_all():
    iclib.build_all()


# ---------------------------------------------------------------- rough geometry
def _rng(uid, salt=0):
    return random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(uid)) * 31 + salt)


def _jit(rng, a):
    return rng.uniform(-a, a)


def _seg(p, q, rng, j=1.6, bow=0.018):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    b = ln * bow * rng.uniform(-1, 1)
    cx, cy = (p[0] + q[0]) / 2 + nx * b, (p[1] + q[1]) / 2 + ny * b
    return f"Q{cx:.1f} {cy:.1f} {q[0]+_jit(rng,j):.1f} {q[1]+_jit(rng,j):.1f}"


def _poly(points, rng, j=1.6, bow=0.018):
    d = f"M{points[0][0]+_jit(rng,j):.1f} {points[0][1]+_jit(rng,j):.1f}"
    for a, b in zip(points, points[1:]):
        d += _seg(a, b, rng, j, bow)
    return d


def _smooth(pts):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(n - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def _bbox(paths_pts, pad=14):
    xs = [p[0] for pts in paths_pts for p in pts]; ys = [p[1] for pts in paths_pts for p in pts]
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    return x0, y0, x1 - x0, y1 - y0


def _svg(cls, bbox, inner):
    x0, y0, w, h = bbox
    return (f'<svg class="sk {cls}" data-layout-allow-overflow style="left:{x0:.0f}px;top:{y0:.0f}px;width:{w:.0f}px;height:{h:.0f}px" '
            f'viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}">{inner}</svg>')


def _path(d, color, sw, cls, op=1):
    return (f'<path class="{cls}" d="{d}" pathLength="1" stroke-dasharray="1 2" stroke="{color}" stroke-width="{sw}" '
            f'stroke-opacity="{op}"/>')


def _pen(L, t):
    if L is not None:
        K(L, t, "tick")


def _col(c):
    return PAL.get(c, c)


def _rrect(x, y, w, h, r, rng, j=1.6, overshoot=False):
    """rounded rectangle as one hand-drawn path (starts and ends with a small overlap, like a pen)"""
    def J():
        return _jit(rng, j)
    k = 0.55
    d = f"M{x+r+J():.1f} {y+J():.1f}"
    d += f"L{x+w-r+J():.1f} {y+J():.1f}C{x+w-r+r*k:.1f} {y+J():.1f} {x+w+J():.1f} {y+r-r*k:.1f} {x+w+J():.1f} {y+r:.1f}"
    d += f"L{x+w+J():.1f} {y+h-r+J():.1f}C{x+w+J():.1f} {y+h-r+r*k:.1f} {x+w-r+r*k:.1f} {y+h+J():.1f} {x+w-r:.1f} {y+h+J():.1f}"
    d += f"L{x+r+J():.1f} {y+h+J():.1f}C{x+r-r*k:.1f} {y+h+J():.1f} {x+J():.1f} {y+h-r+r*k:.1f} {x+J():.1f} {y+h-r:.1f}"
    d += f"L{x+J():.1f} {y+r+J():.1f}C{x+J():.1f} {y+r-r*k:.1f} {x+r-r*k:.1f} {y+J():.1f} {x+r+2+J():.1f} {y+J()-1:.1f}"
    return d


# ---------------------------------------------------------------- shapes
def rect(uid, x, y, w, h, t, color="white", fill=None, sw=3, d=0.7, L=None, seed=0, radius=22):
    r = _rng(uid, seed)
    c = _col(color)
    rad = max(8, min(radius, w / 2.2, h / 2.2))
    inner = ""
    if fill:
        inner += (f'<path class="{uid}-f" d="{_rrect(x, y, w, h, rad, _rng(uid, 9), 0)}Z" fill="rgba({RGB.get(fill, RGB.get(color, "232,232,232"))},.06)" stroke="none"/>')
    inner += _path(_rrect(x, y, w, h, rad, r, 1.6, True), c, sw, uid) + _path(_rrect(x + 1.5, y + 1.5, w - 1, h - 1, rad, r, 1.6, True), c, max(1.5, sw - 1.4), uid, .45)
    html = _svg(uid + "-s", (x - 14, y - 14, w + 28, h + 28), inner)
    js = ""
    if fill:
        js += f'R(Q(".{uid}-f"),{t:.2f},{{y:0,d:.5}});\n'
    js += f'D(Q(".{uid}"),{t:.2f},{d});\n'
    _pen(L, t)
    return Blk(html, js, y + h)


def ellipse(uid, cx, cy, rx, ry, t, color="white", fill=None, sw=3, d=0.7, L=None, seed=0, turns=1.08):
    r = _rng(uid, seed)
    c = _col(color)

    def ring(off, k):
        a0 = r.uniform(0, .6)
        n = 22
        return [(cx + (rx + _jit(r, 1.6)) * math.cos(a0 + off + 2 * math.pi * turns * i / n) * k,
                 cy + (ry + _jit(r, 1.6)) * math.sin(a0 + off + 2 * math.pi * turns * i / n) * k) for i in range(n + 1)]
    p1, p2 = ring(0, 1), ring(.3, 1.012)
    inner = ""
    if fill:
        inner += f'<ellipse class="{uid}-f" cx="{cx}" cy="{cy}" rx="{rx-2}" ry="{ry-2}" fill="rgba({RGB.get(fill, "232,232,232")},.13)" stroke="none"/>'
    inner += _path(_smooth(p1), c, sw, uid) + _path(_smooth(p2), c, max(1.5, sw - 1.2), uid, .5)
    html = _svg(uid + "-s", (cx - rx - 12, cy - ry - 12, 2 * rx + 24, 2 * ry + 24), inner)
    js = (f'R(Q(".{uid}-f"),{t:.2f},{{y:0,d:.5}});\n' if fill else "") + f'D(Q(".{uid}"),{t:.2f},{d});\n'
    _pen(L, t)
    return Blk(html, js, cy + ry)


def line(uid, x0, y0, x1, y1, t, color="white", sw=3, d=0.5, dash=False, L=None, seed=0, bow=0.02):
    r = _rng(uid, seed)
    c = _col(color)
    pa = _poly([(x0, y0), (x1, y1)], r, 1.4, bow)
    pb = _poly([(x0 + 1, y0 + 2), (x1 - 1, y1 - 1)], r, 1.4, bow)
    inner = _path(pa, c, sw, uid) + _path(pb, c, max(1.5, sw - 1.4), uid, .45)
    if dash:
        inner = inner.replace('stroke-dasharray="1 2"', 'stroke-dasharray="1 2"')
    html = _svg(uid + "-s", _bbox([[(x0, y0), (x1, y1)]]), inner)
    _pen(L, t)
    return Blk(html, f'D(Q(".{uid}"),{t:.2f},{d});\n', max(y0, y1))


def arrow(uid, x0, y0, x1, y1, t, color="white", sw=3, d=0.6, head=17, bend=0.0, both=False, L=None, seed=0, ease="power2.inOut"):
    """clean arrow drawn with a trim path: the line grows from its start to its end and the arrowhead rides the tip.
    bend curves the shaft (fraction of its length, + is clockwise)."""
    c = _col(color)
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    cx, cy = (x0 + x1) / 2 + nx * ln * bend, (y0 + y1) / 2 + ny * ln * bend
    hw = head * math.sin(math.radians(28))
    hl = head * math.cos(math.radians(28))
    wing = f"M{-hl:.1f} {-hw:.1f}L0 0L{-hl:.1f} {hw:.1f}"
    shaft = f'<path class="{uid}" d="M{x0:.1f} {y0:.1f}Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}" pathLength="1" stroke-dasharray="1 2" stroke-dashoffset="1" stroke="{c}" stroke-width="{sw}"/>'
    heads = f'<path class="{uid}-hd" d="{wing}" stroke="{c}" stroke-width="{sw}" opacity="0"/>'
    if both:
        heads += f'<path class="{uid}-h0" d="{wing}" stroke="{c}" stroke-width="{sw}" opacity="0"/>'
    pts = [(x0, y0), (x1, y1), (cx, cy)]
    html = _svg(uid + "-s", _bbox([pts], 24), shaft + heads)
    js = (f'(()=>{{const o={{p:0}},sh=document.querySelector(Q(".{uid}")),hd=document.querySelector(Q(".{uid}-hd")),h0={"document.querySelector(Q('.%s-h0'))" % uid if both else "null"};'
          f'const P0=[{x0:.1f},{y0:.1f}],C=[{cx:.1f},{cy:.1f}],P1=[{x1:.1f},{y1:.1f}];'
          f'const at=p=>{{const q=1-p;return [q*q*P0[0]+2*q*p*C[0]+p*p*P1[0],q*q*P0[1]+2*q*p*C[1]+p*p*P1[1],Math.atan2(2*q*(C[1]-P0[1])+2*p*(P1[1]-C[1]),2*q*(C[0]-P0[0])+2*p*(P1[0]-C[0]))*180/Math.PI]}};'
          f'const upd=()=>{{const p=o.p;sh.setAttribute("stroke-dashoffset",String(1-p));const a=at(Math.max(p,0.001));'
          f'hd.setAttribute("transform","translate("+a[0]+" "+a[1]+") rotate("+a[2]+")");hd.setAttribute("opacity",p>0.02?1:0);'
          f'if(h0){{const b=at(0.0);h0.setAttribute("transform","translate("+b[0]+" "+b[1]+") rotate("+(b[2]+180)+")");h0.setAttribute("opacity",p>0.02?1:0)}}}};'
          f'upd();tl.fromTo(o,{{p:0}},{{p:1,duration:{d},ease:"{ease}",onUpdate:upd}},{t:.2f})}})();\n')
    _pen(L, t)
    return Blk(html, js, max(y0, y1))


def underline(uid, x0, x1, y, t, color="yellow", sw=4, d=0.45, L=None, double=False):
    r = _rng(uid)
    c = _col(color)
    p = f"M{x0:.1f} {y+_jit(r,2):.1f}Q{(x0+x1)/2:.1f} {y+_jit(r,5)+3:.1f} {x1:.1f} {y+_jit(r,2):.1f}"
    inner = _path(p, c, sw, uid)
    if double:
        inner += _path(f"M{x0+10:.1f} {y+9+_jit(r,2):.1f}Q{(x0+x1)/2:.1f} {y+12:.1f} {x1-6:.1f} {y+8+_jit(r,2):.1f}", c, sw - 1, uid, .8)
    _pen(L, t)
    return Blk(_svg(uid + "-s", (x0, y - 10, x1 - x0, 34), inner), f'D(Q(".{uid}"),{t:.2f},{d});\n', y + 22)


def scribble(uid, x, y, w, h, t, color="gray", sw=3, d=0.7, zig=7, L=None):
    """zig-zag scribble filling a box (cross out / highlight)"""
    r = _rng(uid)
    c = _col(color)
    pts = []
    for i in range(zig * 2 + 1):
        pts.append((x + w * i / (zig * 2) + _jit(r, 2), y + (h if i % 2 else 0) + _jit(r, 3)))
    inner = _path(_poly(pts, r, 1, .0), c, sw, uid)
    _pen(L, t)
    return Blk(_svg(uid + "-s", _bbox([pts]), inner), f'D(Q(".{uid}"),{t:.2f},{d});\n', y + h)


def cross(uid, cx, cy, s, t, color="white", sw=5, L=None):
    r = _rng(uid)
    c = _col(color)
    a = _path(_poly([(cx - s, cy - s), (cx + s, cy + s)], r, 2, .02), c, sw, uid)
    b = _path(_poly([(cx + s, cy - s), (cx - s, cy + s)], r, 2, .02), c, sw, uid + "b")
    _pen(L, t)
    return Blk(_svg(uid + "-s", (cx - s - 8, cy - s - 8, 2 * s + 16, 2 * s + 16), a + b),
               f'D(Q(".{uid}"),{t:.2f},.25);D(Q(".{uid}b"),{t+.22:.2f},.25);\n', cy + s)


def check(uid, cx, cy, s, t, color="white", sw=5, L=None):
    r = _rng(uid)
    p = _poly([(cx - s, cy), (cx - s * .3, cy + s * .75), (cx + s, cy - s * .8)], r, 1.5, .02)
    _pen(L, t)
    return Blk(_svg(uid + "-s", (cx - s - 8, cy - s - 8, 2 * s + 16, 2 * s + 16), _path(p, _col(color), sw, uid)),
               f'D(Q(".{uid}"),{t:.2f},.4);\n', cy + s)


def bracket(uid, x, y0, y1, t, color="white", side="right", sw=3.5, w=14, L=None):
    r = _rng(uid)
    k = 1 if side == "right" else -1
    pts = [(x, y0), (x + k * w, y0 + 4), (x + k * w, (y0 + y1) / 2 - 4), (x + k * (w + 12), (y0 + y1) / 2),
           (x + k * w, (y0 + y1) / 2 + 4), (x + k * w, y1 - 4), (x, y1)]
    p = _smooth([(a + _jit(r, 1), b + _jit(r, 1)) for a, b in pts])
    _pen(L, t)
    return Blk(_svg(uid + "-s", _bbox([pts]), _path(p, _col(color), sw, uid)), f'D(Q(".{uid}"),{t:.2f},.5);\n', y1)


# ---------------------------------------------------------------- text
def text(uid, x, y, s, t, size=34, color="white", font="ph", anchor="l", d=None, L=None, weight=None, rot=0):
    """handwritten text. font 'cav' (Caveat bold, headings) or 'ph' (Patrick Hand, labels).
    y is the top of the text box. anchor l/c/r relative to x."""
    fam = "'Caveat',cursive" if font == "cav" else "'Patrick Hand',sans-serif"
    wt = 700 if font == "cav" else 400
    if anchor == "c":
        pos, al = f"left:{x-340}px;width:680px", "center"
    elif anchor == "r":
        pos, al = f"left:{x-680}px;width:680px", "right"
    else:
        pos, al = f"left:{x}px", "left"
    html = (f'<div class="skt {uid}" data-layout-allow-overflow style="{pos};top:{y}px;text-align:{al};font-family:{fam};'
            f'font-weight:{wt};font-size:{size}px;color:{_col(color)}">{s}</div>')
    d = d if d is not None else min(1.3, max(0.3, 0.045 * len(s)))
    js = (f'tl.fromTo(Q(".{uid}"),{{autoAlpha:0,clipPath:"inset(-10% 100% -10% 0)"}},{{autoAlpha:1,clipPath:"inset(-10% 0% -10% 0)",duration:{d:.2f},ease:"none"}},{t:.2f});\n')
    if rot:
        js += f'gsap.set(Q(".{uid}"),{{rotation:{rot}}});\n'
    _pen(L, t)
    return Blk(html, js, y + size)


def node(uid, x, y, w, h, label, t, color="white", size=30, fill=False, sub=None, font="ph", L=None, sw=3, seed=0):
    """rough box with centered handwritten label (and optional smaller sub label)"""
    b = rect(uid, x, y, w, h, t, color, fill=color if fill else None, sw=sw, L=L, seed=seed)
    inner = f'<div style="font-size:{size}px;color:{_col("white")}">{label}</div>'
    if sub:
        inner += f'<div style="font-size:{int(size*.62)}px;color:{_col(color)};margin-top:6px">{sub}</div>'
    fam = "'Caveat',cursive" if font == "cav" else "'Patrick Hand',sans-serif"
    html = (f'<div class="skn {uid}-l" data-layout-allow-overflow style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;flex-direction:column;'
            f'font-family:{fam};font-weight:{700 if font=="cav" else 400}">{inner}</div>')
    js = f'R(Q(".{uid}-l"),{t+0.35:.2f},{{y:4,d:.4}});\n'
    return Blk(b.html + html, b.js + js, y + h)


def title(uid, s, t, y=110, size=64, color="white", x=360, accent=None, L=None):
    """big handwritten heading (centered) with an optional hand-drawn underline in `accent`"""
    b = text(uid, x, y, s, t, size, color, "cav", "c", d=min(1.2, 0.07 * len(s)), L=L)
    out = [b]
    if accent:
        wid = min(640, int(len(s) * size * 0.40))
        out.append(underline(uid + "u", x - wid // 2, x + wid // 2, y + size + 6, t + 0.7, accent))
    return Blk("".join(o.html for o in out), "".join(o.js for o in out), y + size + 30)


def merge(*blocks):
    return Blk("".join(b.html for b in blocks), "".join(b.js for b in blocks), max(b.h for b in blocks))


# ---------------------------------------------------------------- figures and icons
def stick(uid, x, y, s, t, color="white", pose="stand", L=None, head=None):
    """stick figure, (x,y) = top of the head, s = scale (1 = about 150px tall)"""
    r = _rng(uid)
    c = _col(color)
    hr = 20 * s
    cx = x
    neck = y + hr * 2
    hip = neck + 62 * s
    parts = []
    parts.append(("h", _smooth([(cx + hr * math.cos(a) + _jit(r, .8), y + hr + hr * math.sin(a) + _jit(r, .8)) for a in [i * 0.35 for i in range(20)]])))
    parts.append(("b", _poly([(cx, neck), (cx, hip)], r, 1, .02)))
    if pose == "think":
        parts.append(("a1", _poly([(cx, neck + 14 * s), (cx - 30 * s, neck + 44 * s)], r, 1, .03)))
        parts.append(("a2", _poly([(cx, neck + 14 * s), (cx + 22 * s, neck + 38 * s), (cx + 10 * s, neck - 4 * s)], r, 1, .03)))
    elif pose == "wave":
        parts.append(("a1", _poly([(cx, neck + 14 * s), (cx - 30 * s, neck + 44 * s)], r, 1, .03)))
        parts.append(("a2", _poly([(cx, neck + 14 * s), (cx + 30 * s, neck - 18 * s)], r, 1, .03)))
    else:
        parts.append(("a1", _poly([(cx, neck + 14 * s), (cx - 32 * s, neck + 46 * s)], r, 1, .03)))
        parts.append(("a2", _poly([(cx, neck + 14 * s), (cx + 32 * s, neck + 46 * s)], r, 1, .03)))
    parts.append(("l1", _poly([(cx, hip), (cx - 24 * s, hip + 56 * s)], r, 1, .03)))
    parts.append(("l2", _poly([(cx, hip), (cx + 24 * s, hip + 56 * s)], r, 1, .03)))
    inner = "".join(_path(d_, c, 3.5, f"{uid}-{k}") for k, d_ in parts)
    html = _svg(uid + "-s", (cx - 50 * s, y - 24 * s, 100 * s, 190 * s + 48 * s), inner)
    js = "".join(f'D(Q(".{uid}-{k}"),{t + i*0.14:.2f},.3);\n' for i, (k, _) in enumerate(parts))
    _pen(L, t)
    return Blk(html, js, hip + 56 * s)


def lock(uid, cx, cy, s, t, color="white", L=None):
    r = _rng(uid)
    c = _col(color)
    w, h = 44 * s, 34 * s
    body = _poly([(cx - w / 2, cy), (cx + w / 2, cy), (cx + w / 2, cy + h), (cx - w / 2, cy + h), (cx - w / 2 - 1, cy - 1)], r, 1, .02)
    arc = _smooth([(cx + 14 * s * math.cos(math.pi + i * math.pi / 8), cy - 2 + 18 * s * math.sin(math.pi + i * math.pi / 8)) for i in range(9)])
    inner = _path(body, c, 3.5, uid) + _path(arc, c, 3.5, uid + "a") + _path(f"M{cx:.1f} {cy+h*.35:.1f}L{cx:.1f} {cy+h*.7:.1f}", c, 4, uid + "a")
    _pen(L, t)
    return Blk(_svg(uid + "-s", (cx - 40 * s, cy - 30 * s, 80 * s, 80 * s), inner),
               f'D(Q(".{uid}"),{t:.2f},.4);D(Q(".{uid}a"),{t+.3:.2f},.35);\n', cy + h)


def plug(uid, cx, cy, s, t, color="white", L=None):
    r = _rng(uid)
    c = _col(color)
    body = _poly([(cx - 18 * s, cy), (cx + 18 * s, cy), (cx + 18 * s, cy + 30 * s), (cx - 18 * s, cy + 30 * s), (cx - 19 * s, cy - 1)], r, 1, .02)
    p1 = _poly([(cx - 9 * s, cy), (cx - 9 * s, cy - 20 * s)], r, 1, .02)
    p2 = _poly([(cx + 9 * s, cy), (cx + 9 * s, cy - 20 * s)], r, 1, .02)
    cable = _smooth([(cx, cy + 30 * s), (cx + 4 * s, cy + 52 * s), (cx - 14 * s, cy + 68 * s), (cx + 6 * s, cy + 86 * s)])
    inner = "".join(_path(d_, c, 3.5, uid) for d_ in (body, p1, p2, cable))
    _pen(L, t)
    return Blk(_svg(uid + "-s", (cx - 30 * s, cy - 30 * s, 60 * s, 130 * s), inner), f'D(Q(".{uid}"),{t:.2f},.6);\n', cy + 86 * s)


def envelope(uid, cx, cy, w, t, color="white", L=None):
    r = _rng(uid)
    c = _col(color)
    h = w * 0.66
    x, y = cx - w / 2, cy - h / 2
    box = _poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x - 1, y - 1)], r, 1, .02)
    flap = _poly([(x, y), (cx, cy + h * .08), (x + w, y)], r, 1, .02)
    inner = f'<path class="{uid}-f" d="M{x} {y}L{x+w} {y}L{x+w} {y+h}L{x} {y+h}Z" fill="rgba({RGB.get(color,"255,169,77")},.15)" stroke="none"/>' + _path(box, c, 3, uid) + _path(flap, c, 3, uid)
    js = f'R(Q(".{uid}-f"),{t:.2f},{{y:0,d:.3}});D(Q(".{uid}"),{t:.2f},.5);\n'
    _pen(L, t)
    return Blk(_svg(uid + "-s", (x, y, w, h), inner), js, y + h)


def warning(uid, cx, cy, s, t, color="white", L=None):
    r = _rng(uid)
    c = _col(color)
    tri = _poly([(cx, cy - 34 * s), (cx + 38 * s, cy + 28 * s), (cx - 38 * s, cy + 28 * s), (cx + 1, cy - 35 * s)], r, 1.2, .02)
    ex = _poly([(cx, cy - 10 * s), (cx, cy + 8 * s)], r, 1, .01)
    inner = _path(tri, c, 3.5, uid) + _path(ex, c, 4.5, uid) + f'<circle class="{uid}-d" cx="{cx}" cy="{cy+19*s:.0f}" r="{2.6*s:.1f}" fill="{c}" stroke="none"/>'
    js = f'D(Q(".{uid}"),{t:.2f},.55);R(Q(".{uid}-d"),{t+.5:.2f},{{y:0,d:.2}});\n'
    _pen(L, t)
    return Blk(_svg(uid + "-s", (cx - 44 * s, cy - 40 * s, 88 * s, 76 * s), inner), js, cy + 28 * s)


def bubble(uid, x, y, w, h, s, t, color="white", tail="left", size=26, L=None):
    """speech bubble (rough rounded blob + tail) holding handwritten text"""
    r = _rng(uid)
    c = _col(color)
    cx, cy = x + w / 2, y + h / 2
    pts = [(cx + (w / 2) * math.cos(a) * (1 + _jit(r, .02)), cy + (h / 2) * math.sin(a) * (1 + _jit(r, .02)))
           for a in [i * math.pi / 9 for i in range(19)]]
    tx = x + 38 if tail == "left" else x + w - 38
    tail_p = _poly([(tx - 14, y + h - 6), (tx + (-22 if tail == "left" else 22), y + h + 26), (tx + 10, y + h - 8)], r, 1, .02)
    inner = _path(_smooth(pts), c, 3, uid) + _path(tail_p, c, 3, uid)
    html = (_svg(uid + "-s", (x, y, w, h + 30), inner) +
            f'<div class="skn {uid}-l" data-layout-allow-overflow style="left:{x+16}px;top:{y}px;width:{w-32}px;height:{h}px;font-size:{size}px;font-family:\'Patrick Hand\',sans-serif">{s}</div>')
    js = f'D(Q(".{uid}"),{t:.2f},.6);R(Q(".{uid}-l"),{t+.35:.2f},{{y:3,d:.35}});\n'
    _pen(L, t)
    return Blk(html, js, y + h + 26)


def sticky(uid, x, y, w, h, s, t, color="white", size=26, rot=-3, L=None):
    """sticky-note: tinted filled rough rect with handwritten text, slightly rotated"""
    b = rect(uid, x, y, w, h, t, color, fill=None, sw=2.6, L=L)
    html = (f'<div class="skn {uid}-l" data-layout-allow-overflow style="left:{x+10}px;top:{y}px;width:{w-20}px;height:{h}px;font-size:{size}px;color:{PAL["white"]}">{s}</div>')
    js = f'R(Q(".{uid}-l"),{t+.3:.2f},{{y:3,d:.35}});\n'
    return Blk(b.html + html, b.js + js, y + h)


def packet(uid, x0, y0, x1, y1, t, d=0.8, color="white", r_=9, label=None, L=None):
    """small dot (a message) that travels from one point to another"""
    c = _col(color)
    lab = f'<div class="skn {uid}-t" style="left:{x0-60}px;top:{y0-34}px;width:120px;height:20px;font-size:20px;color:{c}">{label}</div>' if label else ""
    html = (f'<div class="{uid}" data-layout-allow-overflow style="position:absolute;left:{x0-r_}px;top:{y0-r_}px;width:{2*r_}px;height:{2*r_}px;border-radius:50%;background:{c};box-shadow:0 0 0 3px rgba({RGB.get(color,"255,169,77")},.25)"></div>' + lab)
    js = f'PK(Q(".{uid}"),{x1-x0},{y1-y0},{t:.2f},{d});\n'
    if label:
        js += f'PK(Q(".{uid}-t"),{x1-x0},{y1-y0},{t:.2f},{d});\n'
    _pen(L, t)
    return Blk(html, js, max(y0, y1))


def pop(uid, html_inner, x, y, t, w=None):
    """fade-up wrapper for any raw html snippet"""
    wd = f"width:{w}px;" if w else ""
    return Blk(f'<div class="{uid}" data-layout-allow-overflow style="position:absolute;left:{x}px;top:{y}px;{wd}">{html_inner}</div>',
               f'R(Q(".{uid}"),{t:.2f},{{d:.45}});\n', y + 40)


def fadeout(sel_classes, t, d=0.4):
    """fade several element classes out (e.g. 15 tangled arrows before the MCP scene shows 8)"""
    js = "".join(f'tl.to(Q(".{c}"),{{autoAlpha:0,duration:{d},ease:"power2.in"}},{t:.2f});\n' for c in sel_classes)
    return Blk("", js, 0)


# ---------------------------------------------------------------- icon library
def _clean_rr(x, y, w, h, r):
    return (f"M{x+r:.1f} {y:.1f}H{x+w-r:.1f}A{r:.1f} {r:.1f} 0 0 1 {x+w:.1f} {y+r:.1f}V{y+h-r:.1f}A{r:.1f} {r:.1f} 0 0 1 {x+w-r:.1f} {y+h:.1f}"
            f"H{x+r:.1f}A{r:.1f} {r:.1f} 0 0 1 {x:.1f} {y+h-r:.1f}V{y+r:.1f}A{r:.1f} {r:.1f} 0 0 1 {x+r:.1f} {y:.1f}Z")


def _clean_el(cx, cy, rx, ry):
    return f"M{cx-rx:.1f} {cy:.1f}A{rx:.1f} {ry:.1f} 0 1 0 {cx+rx:.1f} {cy:.1f}A{rx:.1f} {ry:.1f} 0 1 0 {cx-rx:.1f} {cy:.1f}Z"


def icon(name, uid, cx, cy, t, size=90, color="white", label=None, label_size=24, sw=None, d=0.9, L=None, label_color="gray", sketch=False):
    """icon from lib/icons.py centred on (cx, cy), optional handwritten label below.
    Default is a clean, precise white line icon that draws on stroke by stroke. sketch=True gives the wobbly hand-drawn version.
    names: see sorted(ICONS)."""
    if name not in ICONS:
        raise KeyError(f"unknown icon {name!r}; have {sorted(ICONS)}")
    r = _rng(uid)
    c = _col(color)
    k = size / 100.0
    if sw is None:
        sw = 3 if sketch else 3.6
    ox, oy = cx - 50 * k, cy - 50 * k
    J = 1.0 if sketch else 0.0

    def P(x, y):
        return (ox + x * k, oy + y * k)
    prims = ICONS[name]
    inner, js, n = "", "", len(prims)
    step = d / max(1, n) * 1.4
    for i, pr in enumerate(prims):
        kind, cls = pr[0], f"{uid}-{i}"
        if kind == "rr":
            _, x, y, w, h, rad = pr
            x0, y0 = P(x, y)
            path = _rrect(x0, y0, w * k, h * k, rad * k, r, 1.2 * k + .4) if sketch else _clean_rr(x0, y0, w * k, h * k, min(rad * k, w * k / 2, h * k / 2))
            inner += _path(path, c, sw, cls)
        elif kind == "el":
            _, ex, ey, rx, ry = pr
            if sketch:
                a0 = r.uniform(0, .6)
                pts = [P(ex + rx * math.cos(a0 + 2 * math.pi * 1.06 * j / 20) + _jit(r, .8), ey + ry * math.sin(a0 + 2 * math.pi * 1.06 * j / 20) + _jit(r, .8)) for j in range(21)]
                inner += _path(_smooth(pts), c, sw, cls)
            else:
                px, py = P(ex, ey)
                inner += _path(_clean_el(px, py, rx * k, ry * k), c, sw, cls)
        elif kind == "arc":
            _, ex, ey, rad, a0, a1 = pr
            m = max(6, int(abs(a1 - a0) / 18)) if sketch else max(12, int(abs(a1 - a0) / 6))
            pts = [P(ex + rad * math.cos(math.radians(a0 + (a1 - a0) * j / m)), ey + rad * math.sin(math.radians(a0 + (a1 - a0) * j / m))) for j in range(m + 1)]
            inner += _path(_smooth(pts), c, sw, cls)
        elif kind == "pl":
            pts = [P(*q) for q in pr[1]]
            if sketch:
                inner += _path(_poly(pts, r, 1.0 * k + .3, .012), c, sw, cls)
            else:
                inner += _path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), c, sw, cls)
        elif kind == "cv":
            inner += _path(_smooth([P(q[0] + _jit(r, .8 * J), q[1] + _jit(r, .8 * J)) for q in pr[1]]), c, sw, cls)
        elif kind == "dot":
            _, x, y, rad = pr
            px, py = P(x, y)
            inner += f'<circle class="{cls}" cx="{px:.1f}" cy="{py:.1f}" r="{rad*k:.1f}" fill="{c}" stroke="none"/>'
        if sketch:
            if kind == "dot":
                js += f'R(Q(".{cls}"),{t + i*step:.2f},{{y:0,d:.2}});\n'
            else:
                js += f'D(Q(".{cls}"),{t + i*step:.2f},{max(.25, step*1.3):.2f});\n'
    if not sketch:
        js += f'R(Q(".{uid}-s"),{t:.2f},{{y:6,s:.82,d:.35,e:"back.out(1.6)"}});\n'
    html = _svg(uid + "-s", (cx - size / 2 - 12, cy - size / 2 - 12, size + 24, size + 24), inner)
    if label:
        html += (f'<div class="skt {uid}-l" data-layout-allow-overflow style="left:{cx-120}px;width:240px;text-align:center;top:{cy+size/2+8:.0f}px;'
                 f'font-size:{label_size}px;font-family:\'Patrick Hand\',sans-serif;color:{_col(label_color)}">{label}</div>')
        js += f'R(Q(".{uid}-l"),{(t + d*0.8) if sketch else (t + 0.12):.2f},{{y:4,d:.35}});\n'
    _pen(L, t)
    return Blk(html, js, cy + size / 2 + (label_size + 14 if label else 0))

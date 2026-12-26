"""Build algo-creatures videos.  python build.py <out_root> [algo ...]
Each simulator returns steps (timed actions for the page) and sound events; the page is starter/player.html.
Add an algorithm = add a simulator + an entry in ALGOS."""
import json, sys, os, shutil, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'starter', 'player.html')
ORANGE, GREEN, WHITE = '#ffa23a', '#4cd37a', '#e8edf7'

class Rec:
    def __init__(s): s.t = 0.7; s.A = []; s.ev = []
    def a(s, k, t=None, **kw): s.A.append(dict(k=k, t=round(s.t if t is None else t, 3), **kw))
    def snd(s, kind, dt=0): s.ev.append((round(s.t + dt, 3), kind))
    def hl(s, a, b): s.a('hl', a=a, b=b)
    def col(s, ids, c): s.a('col', ids=list(ids), c=c)
    def mv(s, id, slot, dur=0.5, **kw): s.a('mv', id=id, slot=slot, dur=dur, **kw)

def swap_hop(r, arr, i, j, dur=0.5):
    """creature at slot i hops to j, creature at j slides under to i"""
    a, b = arr[i], arr[j]
    r.mv(a, j, dur, arc=-46); r.mv(b, i, dur, arc=12)
    arr[i], arr[j] = b, a
    r.snd('whoosh_s', 0.1); r.snd('pop', dur * 0.85)

def finish(r, arr):
    for k in range(len(arr)): r.a('ring', slot=k, t=r.t + 0.06 * k)
    r.snd('chime'); r.a('done', order=[arr.index(x) and 0 or 0 for x in []] or list(arr))
    r.t += 1.8; return r

def sim_bubble(W):
    r = Rec(); n = len(W); arr = list(range(n))
    p = 0
    while True:
        r.hl(4, 4); r.t += 0.16; swapped = False
        for i in range(n - 1 - p):
            x, y = arr[i], arr[i + 1]
            r.hl(6, 6); r.col([x, y], ORANGE); r.snd('tick'); r.t += 0.28
            if W[x] > W[y]:
                r.hl(7, 8); swap_hop(r, arr, i, i + 1); swapped = True; r.t += 0.55
            r.col([x, y], WHITE); r.a('hloff')
        r.a('ring', slot=n - 1 - p, t=r.t)
        if not swapped:
            for k in range(n - 1 - p): r.a('ring', slot=k, t=r.t + 0.05 * k)
            break
        p += 1; r.t += 0.12
    r.hl(9, 10); r.snd('chime'); r.a('done', order=list(arr)); r.t += 1.8
    return r

def sim_selection(W):
    r = Rec(); n = len(W); arr = list(range(n))
    for i in range(n - 1):
        m = i; r.hl(3, 4); r.col([arr[m]], GREEN); r.snd('split'); r.t += 0.3
        for j in range(i + 1, n):
            r.hl(5, 6); r.col([arr[j]], ORANGE); r.snd('tick'); r.t += 0.3
            if W[arr[j]] < W[arr[m]]:
                r.hl(7, 7); r.col([arr[m]], WHITE); m = j; r.col([arr[m]], GREEN); r.snd('lift'); r.t += 0.3
            else:
                r.col([arr[j]], WHITE)
        r.col([arr[j]], WHITE) if False else None
        r.hl(8, 8)
        if m != i:
            swap_hop(r, arr, i, m, 0.55); r.t += 0.6
        else: r.t += 0.25
        r.col(arr, WHITE); r.a('ring', slot=i, t=r.t); r.t += 0.12
    r.a('ring', slot=n - 1, t=r.t)
    r.hl(8, 8); r.snd('chime'); r.a('done', order=list(arr)); r.t += 1.8
    return r

def sim_insertion(W):
    r = Rec(); n = len(W); arr = list(range(n))
    for i in range(1, n):
        key = arr[i]; r.hl(2, 3); r.a('y', ids=[key], y=-75, dur=0.25); r.col([key], ORANGE); r.snd('lift'); r.t += 0.35
        j = i - 1
        while True:
            if j < 0: break
            r.hl(5, 5); r.col([arr[j]], ORANGE); r.snd('tick'); r.t += 0.28
            if W[arr[j]] > W[key]:
                r.hl(6, 7); r.mv(arr[j], j + 1, 0.3); r.snd('whoosh_s'); r.col([arr[j]], WHITE)
                arr[j + 1] = arr[j]; j -= 1; r.t += 0.35
            else:
                r.col([arr[j]], WHITE); break
        r.hl(8, 8); arr[j + 1] = key
        r.mv(key, j + 1, 0.4, y1=0, ease='bounce.out'); r.snd('pop', 0.3); r.col([key], WHITE); r.t += 0.5
    r.hl(8, 8); r.snd('chime'); r.a('done', order=list(arr)); r.t += 0 
    for k in range(n): r.a('ring', slot=k, t=r.t + 0.06 * k)
    r.t += 1.8
    return r

def sim_quick(W):
    r = Rec(); n = len(W); arr = list(range(n))
    def qs(lo, hi):
        if lo > hi: return
        r.hl(2, 2); r.t += 0.3
        if lo == hi:
            r.a('ring', slot=lo, t=r.t); r.t += 0.15; return
        r.a('rng', lo=lo, hi=hi); piv = arr[hi]; p = W[piv]
        r.hl(3, 3); r.col([piv], GREEN); r.a('y', ids=[piv], y=-45, dur=0.25); r.snd('lift'); r.t += 0.4
        i = lo
        for j in range(lo, hi):
            x = arr[j]; r.hl(4, 5); r.col([x], ORANGE); r.snd('tick'); r.t += 0.3
            if W[x] < p:
                r.hl(6, 7)
                if i != j: swap_hop(r, arr, i, j, 0.5); r.t += 0.55
                else: r.t += 0.2
                i += 1
            r.col([x], WHITE)
        r.hl(8, 8)
        o = arr[i]
        r.mv(piv, i, 0.5, y1=0, ease='bounce.out'); 
        if i != hi: r.mv(o, hi, 0.5, arc=12)
        arr[i], arr[hi] = piv, o
        r.snd('whoosh_s', 0.1); r.snd('pop', 0.45); r.t += 0.6
        r.col([piv], WHITE); r.a('ring', slot=i, t=r.t); r.t += 0.15
        r.a('rngoff'); r.hl(9, 9); r.t += 0.2; qs(lo, i - 1)
        r.hl(10, 10); r.t += 0.2; qs(i + 1, hi)
    qs(0, n - 1)
    r.hl(10, 10); r.snd('chime'); r.a('done', order=list(arr)); r.t += 1.8
    return r

def sim_counting(W):
    r = Rec(); n = len(W); K = max(W); arr = list(range(n)); cnt = {v: 0 for v in range(1, K + 1)}
    r.hl(2, 2); r.snd('split'); r.t += 0.45
    for i in range(n):
        v = W[i]; r.hl(3, 4); r.col([i], ORANGE); cnt[v] += 1
        r.a('chip', v=v, n=cnt[v], hot=True); r.snd('tick'); r.t += 0.35
        r.col([i], WHITE); r.a('chip', v=v, n=cnt[v], hot=False, t=r.t)
    r.hl(5, 5); r.a('y', ids=list(range(n)), y=-85, dur=0.3); r.snd('lift'); r.t += 0.45
    k = 0
    for v in range(1, K + 1):
        for i in range(n):
            if W[i] != v: continue
            r.hl(6, 7); r.mv(i, k, 0.4, y1=0, ease='bounce.out'); cnt[v] -= 1
            r.a('chip', v=v, n=cnt[v], hot=True); r.snd('whoosh_s', 0.05); r.snd('pop', 0.35)
            r.a('ring', slot=k, t=r.t + 0.45); r.t += 0.32; k += 1
        r.a('chip', v=v, n=cnt[v], hot=False, t=r.t)
    order = sorted(range(n), key=lambda i: (W[i], i))
    r.t += 0.3; r.hl(8, 8); r.snd('chime'); r.a('done', order=order); r.t += 1.8
    return r

CODE = {
 'bubble': ['<span class="k">def</span> <span class="f">bubble_sort</span>(a):', '    n = <span class="b">len</span>(a)',
  '    <span class="k">for</span> p <span class="k">in</span> <span class="b">range</span>(n - 1):', '        swapped = <span class="c">False</span>',
  '        <span class="k">for</span> i <span class="k">in</span> <span class="b">range</span>(n - 1 - p):', '            <span class="k">if</span> a[i] &gt; a[i + 1]:',
  '                a[i], a[i + 1] = a[i + 1], a[i]', '                swapped = <span class="c">True</span>',
  '        <span class="k">if not</span> swapped:', '            <span class="c">break</span>'],
 'selection': ['<span class="k">def</span> <span class="f">selection_sort</span>(a):', '    n = <span class="b">len</span>(a)',
  '    <span class="k">for</span> i <span class="k">in</span> <span class="b">range</span>(n - 1):', '        m = i',
  '        <span class="k">for</span> j <span class="k">in</span> <span class="b">range</span>(i + 1, n):', '            <span class="k">if</span> a[j] &lt; a[m]:',
  '                m = j', '        a[i], a[m] = a[m], a[i]'],
 'insertion': ['<span class="k">def</span> <span class="f">insertion_sort</span>(a):', '    <span class="k">for</span> i <span class="k">in</span> <span class="b">range</span>(1, <span class="b">len</span>(a)):',
  '        key = a[i]', '        j = i - 1', '        <span class="k">while</span> j &gt;= 0 <span class="k">and</span> a[j] &gt; key:',
  '            a[j + 1] = a[j]', '            j -= 1', '        a[j + 1] = key'],
 'quick': ['<span class="k">def</span> <span class="f">quick_sort</span>(a, lo, hi):', '    <span class="k">if</span> lo &gt;= hi: <span class="k">return</span>',
  '    p, i = a[hi], lo', '    <span class="k">for</span> j <span class="k">in</span> <span class="b">range</span>(lo, hi):', '        <span class="k">if</span> a[j] &lt; p:',
  '            a[i], a[j] = a[j], a[i]', '            i += 1', '    a[i], a[hi] = a[hi], a[i]', '    <span class="f">quick_sort</span>(a, lo, i - 1)', '    <span class="f">quick_sort</span>(a, i + 1, hi)'],
 'counting': ['<span class="k">def</span> <span class="f">counting_sort</span>(a):', '    c = [0] * (<span class="b">max</span>(a) + 1)',
  '    <span class="k">for</span> x <span class="k">in</span> a:', '        c[x] += 1', '    out = []',
  '    <span class="k">for</span> v <span class="k">in</span> <span class="b">range</span>(<span class="b">len</span>(c)):', '        out += [v] * c[v]', '    <span class="k">return</span> out'],
}
ALGOS = {
 'bubble':    dict(title='BUBBLE SORT',    sub='...the big ones float to the end', W=[6, 2, 5, 1, 7, 3, 4], sim=sim_bubble),
 'selection': dict(title='SELECTION SORT', sub='...find the smallest, move it first', W=[5, 7, 3, 6, 2, 4, 1], sim=sim_selection),
 'insertion': dict(title='INSERTION SORT', sub='...pick one, slot it in place', W=[3, 6, 2, 7, 1, 5, 4], sim=sim_insertion),
 'quick':     dict(title='QUICK SORT',     sub='...pick a pivot, split around it', W=[5, 2, 7, 1, 6, 3, 4], sim=sim_quick),
 'counting':  dict(title='COUNTING SORT',  sub='...count each value, then place', W=[3, 1, 4, 1, 2, 4, 3, 2], sim=sim_counting, chips=[1, 2, 3, 4]),
}

# ---- sound ----
SR = 44100
def tt(d): return np.arange(int(SR * d)) / SR
def noise_sweep(rng, d, f0, f1, amp):
    x = tt(d); nz = rng.randn(len(x)); k = max(2, int(SR / (f0 + (f1 - f0) * .5) / 2))
    y = nz - np.convolve(nz, np.ones(k) / k, 'same'); return y * np.sin(np.pi * x / d) ** 2 * amp
def make_sfx(ev, dur, path):
    rng = np.random.RandomState(1); n = int(SR * dur); out = np.zeros(n)
    def pop(): x = tt(.22); return np.sin(2 * np.pi * (260 + 520 * np.exp(-x * 40)) * x) * np.exp(-x * 16) * .8
    def tick(): x = tt(.07); return np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 70) * .35
    def split(): x = tt(.12); return np.sin(2 * np.pi * 700 * x) * np.exp(-x * 35) * .18
    def chime():
        o = np.zeros(int(SR * 1.6))
        for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
            x = tt(1.2); s = (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 3.5) * .35
            q = int(i * .09 * SR); o[q:q + len(s)] += s
        return o
    fn = {'pop': pop, 'tick': tick, 'split': split, 'chime': chime,
          'lift': lambda: noise_sweep(rng, .3, 900, 3000, .25), 'whoosh_s': lambda: noise_sweep(rng, .16, 1200, 3500, .10)}
    for at, k in ev:
        i = int(at * SR)
        if 0 <= i < n: x = fn[k]()[:n - i]; out[i:i + len(x)] += x
    out = out / max(1e-9, np.abs(out).max()) * .9
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()

def build(root, name, bgm):
    cfg = ALGOS[name]; r = cfg['sim'](cfg['W']); end = r.t
    dur = round(end + 1.0, 1)
    d = os.path.join(root, name + '-sort'); os.makedirs(os.path.join(d, 'assets'), exist_ok=True)
    make_sfx(r.ev, dur, os.path.join(d, 'assets', 'sfx.wav'))
    audio = ['  <audio id="sfx" src="assets/sfx.wav" data-start="0" data-duration="%s" data-track-index="10" data-volume="1"></audio>' % dur]
    if bgm:
        shutil.copy(bgm, os.path.join(d, 'assets', 'bgm.mp4')); L = 16.1; t = 0.0; i = 0
        while t < dur - 0.05:
            seg = round(min(L, dur - t), 3)
            audio.append('  <audio id="bgm%d" src="assets/bgm.mp4" data-start="%s" data-duration="%s" data-track-index="%d" data-volume="0.55"></audio>' % (i, round(t, 3), seg, 9 - i if i < 1 else 8))
            t += L; i += 1
    data = dict(W=cfg['W'], CODE=CODE[name], A=r.A, END=round(end, 3), chips=cfg.get('chips'))
    html = open(TEMPLATE, encoding='utf8').read()
    for k, v in [('__DUR__', str(dur)), ('__TITLE__', cfg['title']), ('__SUB__', cfg['sub']), ('__AUDIO__', '\n'.join(audio)), ('__DATA__', json.dumps(data))]:
        html = html.replace(k, v)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(html)
    for f in ('hyperframes.json', 'package.json', 'AGENTS.md', 'CLAUDE.md', 'meta.json'):
        src = os.path.join(root, '_scaffold', f)
        if os.path.exists(src): shutil.copy(src, os.path.join(d, f))
    mp = os.path.join(d, 'meta.json')
    if os.path.exists(mp):
        m = json.load(open(mp)); m['name'] = name + '-sort'; m['id'] = name + '-sort'; json.dump(m, open(mp, 'w'), indent=2)
    print(name, 'duration', dur, 'end', round(end, 1), 'steps', len(r.A)); return d

if __name__ == '__main__':
    root = sys.argv[1]; names = sys.argv[2:] or list(ALGOS)
    bgm = os.environ.get('BGM')
    for n in names: build(root, n, bgm)

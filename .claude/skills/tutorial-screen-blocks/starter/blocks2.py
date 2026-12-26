"""Extra tutorial blocks. Importing this module registers them in kit.BLOCKS."""
import difflib, json
import kit
from kit import esc, nb, classify, seq, shift, vs_chrome, STATUS, BLOCKS

kit.CSS += r"""
.R{height:28px;white-space:nowrap;position:relative}
.R b{display:inline-block;width:52px;text-align:right;padding-right:22px;color:#8b929b;font-weight:400}
.R s{text-decoration:none}.R .sg{display:inline-block;width:20px;font-style:normal;font-weight:700}
.hole{position:absolute;pointer-events:none}
.cliwin{position:absolute;inset:0;background:#0c0c0c;border-radius:14px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.14),0 34px 90px rgba(0,0,0,.65)}
.cliwin .psb{top:40px}
.steptitle{position:absolute;left:0;right:0;top:260px;text-align:center}
.steptitle .p{display:inline-block;background:#fff;color:#111;font:700 28px 'JetBrains Mono',monospace;letter-spacing:2px;padding:10px 28px;border-radius:99px}
.steptitle h1{margin-top:34px;font-size:76px;line-height:1.05;letter-spacing:-2px;color:#fff;font-weight:800;padding:0 30px}
.steptitle h1 em{color:#ffb020;font-style:normal}.steptitle p{margin-top:22px;font-size:26px;color:#9a9ab0;padding:0 60px}
.xp{position:absolute;left:0;top:40px;right:0;bottom:24px;background:#252526;padding-top:8px;font-size:15px;color:#ccc}
.xr{height:30px;display:flex;align-items:center;gap:8px;overflow:hidden;white-space:nowrap}
.xr .ch{width:14px;color:#aaa;font-size:11px;display:inline-block}.xr .nm{padding:2px 6px;border-radius:3px}
.pal{position:absolute;left:90px;top:70px;width:540px;background:rgba(37,37,40,.97);border:1px solid #454545;border-radius:8px;box-shadow:0 18px 50px rgba(0,0,0,.6);overflow:hidden;font-size:15px}
.pal .inp{margin:8px;border:1px solid #0078d4;background:#3c3c3c;border-radius:3px;height:32px;line-height:30px;padding:0 10px;color:#ddd;font-family:'JetBrains Mono',monospace;font-size:15px}
.pal .it{height:30px;line-height:30px;padding:0 14px;display:flex;justify-content:space-between;color:#ccc;overflow:hidden}
.pal .it small{color:#9a9a9a;font-family:'JetBrains Mono',monospace;font-size:12px}
.toast{position:absolute;right:24px;width:380px;background:#252526;border:1px solid #454545;border-radius:10px;box-shadow:0 14px 40px rgba(0,0,0,.6);padding:14px 16px;display:flex;gap:12px}
.toast i{width:30px;height:30px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:700;color:#fff}
.toast b{display:block;color:#fff;font-size:15px}.toast span{display:block;color:#b0b0b8;font-size:13px;margin-top:3px}
.ba{position:absolute;inset:0;overflow:hidden;border-radius:18px}
.balbl{position:absolute;top:50px;padding:4px 14px;border-radius:99px;font:700 15px 'JetBrains Mono',monospace;z-index:3}
.chat{position:absolute;inset:0;background:#212123;border-radius:18px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.12),0 34px 90px rgba(0,0,0,.65)}
.chat .hd{height:52px;line-height:52px;padding-left:22px;font-weight:700;font-size:16px;color:#eee;border-bottom:1px solid #333}
.bub{position:absolute;max-width:520px;padding:14px 18px;border-radius:16px;font-size:18px;line-height:1.5}
.bub.u{right:24px;background:#2f6fed;color:#fff}.bub.a{left:24px;background:#2b2b2f;color:#e6e6ea}
.inbox{position:absolute;left:24px;right:24px;bottom:24px;height:56px;border-radius:28px;background:#2b2b2f;border:1px solid #444;line-height:54px;padding:0 24px;font-size:18px;color:#e6e6ea}
.card{position:absolute;left:60px;right:60px;border-radius:16px;background:#1f1f1f;border:1px solid #3a3a3a;box-shadow:0 20px 60px rgba(0,0,0,.55);overflow:hidden}
.card .hd2{height:36px;line-height:36px;padding:0 18px;font:700 13px 'JetBrains Mono',monospace;letter-spacing:1px;color:#9a9a9a;background:#252526;border-bottom:1px solid #333}
"""

def rows(code):
    code = code.rstrip("\n"); cls = classify(code + "\n"); out = []; idx = 0
    for line in code.split("\n"):
        sp = ""
        for ch in line:
            k = cls[idx]; sp += '<s%s>%s</s>' % ((' class="%s"' % k) if k else "", nb(ch)); idx += 1
        idx += 1; out.append(sp)
    return out

def editor_shell(P, inner, file="main.py", project="PROJECT", panel="", sidebar=False, lang="Python 3.12"):
    edx = 56 + (200 if sidebar else 0)
    return (f'<div class="win">{vs_chrome(P)}<div class="ed" style="left:{edx}px"><div class="tabs"><div class="tab"><em>py</em>{esc(file)} <span style="margin-left:8px;color:#aaa">&#215;</span></div></div>'
            f'<div class="crumb">{esc(project)} &rsaquo; {esc(file)} &rsaquo; ...</div><div class="code" id="{P}code">{inner}</div>{panel}</div>{STATUS.format(lang=lang)}</div>')

def static_rows(P, code, first=1):
    return "".join(f'<div class="R" id="{P}r{i}"><b>{first+i}</b><span class="c">{sp}</span></div>' for i, sp in enumerate(rows(code)))

# ---------------------------------------------------------------- 1 cli
def b_cli(c, P, T0, H_):
    ph, pj, end = seq(P, c["items"], 1.0, c.get("cps", 26), prompt=c.get("prompt", "$"))
    dur = round(end + 1.2, 2)
    html = (f'<div class="cliwin"><div class="pst"><div class="t"><svg width="14" height="14" viewBox="0 0 16 16"><rect width="16" height="16" rx="3" fill="#2d6fb7"/><path d="M4 4l5 4-5 4" stroke="#fff" fill="none" stroke-width="1.6"/></svg>{esc(c.get("title","Terminal"))} <span style="margin-left:auto;margin-right:10px">&#215;</span></div>'
            f'<span style="margin-left:14px;color:#ccc">+</span><div class="c"><span>&ndash;</span><span>&#9744;</span><span>&#10005;</span></div></div><div class="psb" style="font-size:{c.get("font",17)}px">{ph}</div></div>')
    return dict(dur=dur, html=html, js=shift(pj, T0))

# ---------------------------------------------------------------- 2 diff
def b_diff(c, P, T0, H_):
    a = c["before"].rstrip("\n").split("\n"); b = c["after"].rstrip("\n").split("\n")
    sm = difflib.SequenceMatcher(None, a, b); ops = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": ops += [(" ", x) for x in a[i1:i2]]
        else: ops += [("-", x) for x in a[i1:i2]] + [("+", x) for x in b[j1:j2]]
    full = "\n".join(x for _, x in ops); rh = rows(full); html_rows = ""; js = ""
    ln = 0; t1 = 1.4; t2 = 2.6; t3 = 4.4
    for i, (k, x) in enumerate(ops):
        if k != "+": ln += 1
        num = ln if k != "+" else ln + 0
        sign = {"-": "&minus;", "+": "+", " ": "&nbsp;"}[k]
        html_rows += f'<div class="R" id="{P}r{i}"><b>{num}</b><em class="sg" id="{P}g{i}" style="opacity:{0 if k!=" " else 1};color:{"#f14c4c" if k=="-" else "#23d18b"}">{sign}</em><span class="c">{rh[i]}</span></div>'
        if k == "+": js += f'tl.set("#{P}r{i}",{{opacity:0}},0);tl.to("#{P}r{i}",{{opacity:1,backgroundColor:"rgba(35,209,139,.18)",duration:.4}},{round(T0+t2,3)});tl.to("#{P}g{i}",{{opacity:1,duration:.2}},{round(T0+t2,3)});'
        if k == "-": js += f'tl.to("#{P}r{i}",{{backgroundColor:"rgba(244,71,71,.22)",duration:.4}},{round(T0+t1,3)});tl.to("#{P}g{i}",{{opacity:1,duration:.2}},{round(T0+t1,3)});tl.to("#{P}r{i}",{{opacity:.45,duration:.4}},{round(T0+t3,3)});'
    dur = round(t3 + 2.2, 2)
    lab = f'<div class="balbl" style="left:300px;top:6px;color:#ffb020;background:rgba(255,176,32,.12)">{esc(c.get("label","FIX THE BUG"))}</div>'
    return dict(dur=dur, html=editor_shell(P, html_rows, c.get("file", "main.py"), c.get("project", "PROJECT")) + "", js=js)

# ---------------------------------------------------------------- 3 traceback + fix
def b_traceback(c, P, T0, H_):
    code = c["code"].rstrip("\n"); lines = code.split("\n"); bad = c["bad_line"] - 1; fix = c["fix"]
    rh = rows(code); fx = rows(fix)[0]; ph_h = 250
    chars = fx.split("</s>")[:-1]  # per-char spans
    chars_html = "".join(ch + "</s>" for ch in chars)
    inner = ""
    for i, sp in enumerate(rh):
        if i == bad:
            inner += (f'<div class="R" id="{P}r{i}"><b>{i+1}</b><span class="c"><span id="{P}old">{sp}</span><span id="{P}new" style="display:none">{chars_html}</span></span></div>')
        else: inner += f'<div class="R" id="{P}r{i}"><b>{i+1}</b><span class="c">{sp}</span></div>'
    tb = [tuple(x) if isinstance(x, (list, tuple)) else (x, "") for x in c["traceback"]]
    ph1, pj1, e1 = seq(P + "a", [dict(cmd=c.get("command", "python " + c.get("file", "main.py")), out=tb, prompt="$", cmd_cls="yw")], 0, 24)
    run_t = 1.0; start1 = run_t + .9
    ph1, pj1, e1 = seq(P + "a", [dict(cmd=c.get("command", "python " + c.get("file", "main.py")), out=tb, prompt="$", cmd_cls="yw")], start1, 24)
    fix_t = e1 + .6; n = len(chars); fdur = n / 22
    ph2, pj2, e2 = seq(P + "b", [dict(cmd=c.get("command", "python " + c.get("file", "main.py")), out=c.get("fixed_output", ["OK"]), prompt="$", cmd_cls="yw")], fix_t + fdur + .8, 24)
    dur = round(e2 + 1.4, 2)
    panel = (f'<div class="panel" id="{P}pn" style="height:{ph_h}px"><div class="pt"><span>PROBLEMS</span><span>OUTPUT</span><span>DEBUG CONSOLE</span><span class="pa">TERMINAL</span></div><div class="term">{ph1}{ph2}</div></div>')
    html = editor_shell(P, inner, c.get("file", "main.py"), c.get("project", "PROJECT"), panel)
    js = f'tl.set("#{P}pn",{{y:{ph_h+30}}},{T0});tl.to("#{P}pn",{{y:0,duration:.5,ease:"power3.out"}},{round(T0+run_t,3)});'
    js += shift(pj1, T0)
    js += f'tl.to("#{P}r{bad}",{{backgroundColor:"rgba(244,71,71,.28)",duration:.4}},{round(T0+e1-.8,3)});'
    js += f'tl.set("#{P}old",{{display:"none"}},{round(T0+fix_t,3)});tl.set("#{P}new",{{display:"inline"}},{round(T0+fix_t,3)});'
    js += (f'(function(){{const cs=[...document.querySelectorAll("#{P}new s")];cs.forEach(x=>x.style.visibility="hidden");const o={{n:0}};'
           f'tl.to(o,{{n:{n},duration:{fdur},ease:"none",onUpdate(){{cs.forEach((x,i)=>{{x.style.visibility=i<Math.round(o.n)?"visible":"hidden";}});}}}},{round(T0+fix_t,3)});}})();')
    js += f'tl.to("#{P}r{bad}",{{backgroundColor:"rgba(35,209,139,.2)",duration:.4}},{round(T0+fix_t+fdur,3)});'
    js += f'tl.set("#{P}ag0",{{opacity:0}},{round(T0+fix_t+fdur+.8,3)});'
    js += shift(pj2, T0)
    return dict(dur=dur, html=html, js=js)

# ---------------------------------------------------------------- 4 callout
def b_callout(c, P, T0, H_):
    code = c["code"].rstrip("\n"); lines = code.split("\n"); cos = c["callouts"]; per = c.get("per", 3.0)
    edx = 56; html_ov = ""; js = ""; n = len(lines)
    dur = round(.8 + per * len(cos) + .6, 2)
    for k, co in enumerate(cos):
        li = co["line"] - 1; x = 40 + 62 + 6 + 28 * li  # y in .ed coords below tabs? .code top=62 within .ed, .ed top=40
        y = 40 + 62 + 6 + 28 * li; left = edx + 62 + 30; w = len(lines[li]) * 10.2 + 18
        t = T0 + .8 + per * k; style = co.get("style", "box")
        if style == "box": ov = f'<div class="hole" id="{P}h{k}" style="left:{edx+76}px;top:{y-2}px;width:{w+8}px;height:32px;border:2px solid #ffd60a;border-radius:6px;box-shadow:0 0 24px rgba(255,214,10,.65),inset 0 0 18px rgba(255,214,10,.18);opacity:0"></div>'
        elif style == "underline": ov = f'<div class="hole" id="{P}h{k}" style="left:{edx+82}px;top:{y+27}px;width:{w}px;height:4px;border-radius:2px;background:#ffd60a;box-shadow:0 0 16px rgba(255,214,10,.8);opacity:0;transform-origin:0 0"></div>'
        else: ov = f'<div class="hole" id="{P}h{k}" style="left:{edx+82+w+6}px;top:{y-4}px;opacity:0;color:#ffd60a;font-size:34px;line-height:34px;text-shadow:0 0 14px rgba(255,214,10,.8)">&#8592;</div>'
        lbl = f'<div class="hole" id="{P}l{k}" style="left:{edx+76}px;top:{y+40}px;background:#ffd60a;color:#1a1400;font:700 17px Inter,sans-serif;padding:7px 14px;border-radius:8px;opacity:0;white-space:nowrap">{esc(co["label"])}</div>'
        html_ov += ov + lbl
        js += f'tl.to("#{P}h{k}",{{opacity:1,duration:.3}},{round(t,3)});tl.fromTo("#{P}l{k}",{{y:8}},{{opacity:1,y:0,duration:.3,immediateRender:false}},{round(t+.15,3)});'
        if style == "underline": js += f'tl.fromTo("#{P}h{k}",{{scaleX:0}},{{scaleX:1,duration:.45,ease:"power2.out",immediateRender:false}},{round(t,3)});'
        js += f'tl.to(["#{P}h{k}","#{P}l{k}"],{{opacity:0,duration:.3}},{round(t+per-.35,3)});'
        if c.get("dim", True):
            others = [f'#{P}r{i}' for i in range(n) if i != li]
            js += f'tl.to({json.dumps(others)},{{opacity:.3,duration:.3}},{round(t,3)});tl.to({json.dumps(others)},{{opacity:1,duration:.3}},{round(t+per-.35,3)});'
        if co.get("zoom", True) and c.get("zoom", True):
            js += f'tl.to("#{P}zw",{{scale:1.08,transformOrigin:"360px {y}px",duration:.5,ease:"power2.inOut"}},{round(t-.1,3)});tl.to("#{P}zw",{{scale:1,duration:.5,ease:"power2.inOut"}},{round(t+per-.6,3)});'
    html = f'<div class="zw" id="{P}zw" style="position:absolute;inset:0">{editor_shell(P, static_rows(P, code), c.get("file","main.py"), c.get("project","PROJECT"))}{html_ov}</div>'
    return dict(dur=dur, html=html, js=js)

# ---------------------------------------------------------------- 5 step title
def b_step(c, P, T0, H_):
    dur = c.get("dur", 3.0); t = esc(c["title"]).replace("[[", '<em>').replace("]]", "</em>")
    html = (f'<div class="steptitle"><span class="p" id="{P}p">{esc(c.get("badge_text","STEP 1/5"))}</span><h1 id="{P}h">{t}</h1>'
            f'<p id="{P}s">{esc(c.get("sub",""))}</p></div>')
    js = (f'tl.from("#{P}p",{{y:-30,opacity:0,duration:.4,ease:"back.out(1.6)"}},{round(T0+.1,3)});tl.from("#{P}h",{{y:40,opacity:0,duration:.5,ease:"power3.out"}},{round(T0+.35,3)});'
          f'tl.from("#{P}s",{{y:20,opacity:0,duration:.4}},{round(T0+.7,3)});')
    return dict(dur=dur, html=html, js=js)

# ---------------------------------------------------------------- 6 browser with loading (+ optional split)
def b_browser_load(c, P, T0, H_):
    s = {**kit.DEF_SITE, **c.get("site", {})}; url = c.get("url", "example.com"); split = c.get("split_code")
    cards = "".join(f'<div class="cd">{esc(n)}<small style="color:{s["accent"]}">{esc(p)}</small></div>' for n, p in s["cards"])
    site = (f'<div class="site" id="{P}site" style="opacity:0;background:radial-gradient(ellipse at 50% 20%,{s["bg1"]},{s["bg2"]} 75%);color:{s["fg"]}">'
            f'<div class="pill" style="color:{s["sub"]};margin-top:{70 if split else 150}px">&#9679; {esc(s["pill"])}</div><h1 style="color:{s["accent"]};font-size:{46 if split else 62}px">{esc(s["title"])}</h1><p style="color:{s["sub"]}">{esc(s["text"])}</p>'
            f'<div class="btn" style="background:{s["accent"]};color:{s["bg2"]}">{esc(s["button"])}</div><div class="cards">{cards}</div></div>')
    top = 0; bh = H_
    pre = ""
    if split:
        top = 340; bh = H_ - 340
        pre = f'<div class="card" style="left:0;right:0;top:0;height:330px;border-radius:14px 14px 0 0"><div class="hd2">{esc(c.get("file","index.html"))}</div><div style="padding:8px 0;font:400 15px/24px \'JetBrains Mono\',monospace;overflow:hidden;height:290px">{static_rows(P+"c", split)}</div></div>'
    html = (f'{pre}<div class="br" style="top:{top}px;bottom:auto;height:{bh}px;border-radius:{14 if split else 18}px"><div class="bt"><div class="btab"><svg width="14" height="14"><circle cx="7" cy="7" r="6" fill="{s["accent"]}"/></svg><span>{esc(c.get("tab", s["title"]))}</span></div></div>'
            f'<div class="btool"><span>&larr;</span><span>&rarr;</span><span>&#8635;</span><div class="url"><svg width="12" height="14" viewBox="0 0 12 14"><rect x="1" y="6" width="10" height="7" rx="1.5" fill="#bdc1c6"/><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="#bdc1c6" stroke-width="1.4"/></svg><span id="{P}u"></span><i class="cur" id="{P}uc" style="width:2px;height:15px"></i></div><span>&#8942;</span></div>'
            f'<div style="position:absolute;left:0;top:80px;height:3px;width:0;background:#4c8bf5;z-index:5" id="{P}ld"></div><div class="bpage">{site}</div></div>')
    typ = len(url) / 22; tt = 1.0
    js = (f'typeToT({T0},"#{P}u",{json.dumps(url)},{tt},22);tl.set("#{P}uc",{{opacity:0}},{round(T0+tt+typ+.1,3)});'
          f'tl.fromTo("#{P}ld",{{width:"0%"}},{{width:"100%",duration:1.1,ease:"power1.inOut",immediateRender:false}},{round(T0+tt+typ+.3,3)});'
          f'tl.to("#{P}ld",{{opacity:0,duration:.2}},{round(T0+tt+typ+1.45,3)});tl.to("#{P}site",{{opacity:1,duration:.4}},{round(T0+tt+typ+1.3,3)});')
    return dict(dur=round(tt + typ + 1.3 + c.get("hold", 2.5), 2), html=html, js=js)

# ---------------------------------------------------------------- 7 explorer
def b_explorer(c, P, T0, H_):
    rws = c["rows"]; per = c.get("per", 1.1); html = ""; js = ""; mx = 0
    for i, r in enumerate(rws):
        step = r.get("step", 0); mx = max(mx, step, r.get("rename_step", 0))
        icon = '<span class="ch">&#8964;</span>' if r.get("dir") else '<span class="ch"></span>'
        col = "#dcb67a" if r.get("dir") else "#ccc"
        nm = f'<span class="nm" id="{P}n{i}" style="color:{col}">{esc(r["name"])}</span>'
        html += f'<div class="xr" id="{P}x{i}" style="padding-left:{18+r.get("depth",0)*18}px;height:{30 if step==0 else 0}px">{icon}{nm}</div>'
        if step > 0: js += f'tl.to("#{P}x{i}",{{height:30,duration:.35,ease:"power2.out"}},{round(T0+.8+per*step,3)});tl.fromTo("#{P}n{i}",{{backgroundColor:"rgba(0,120,212,.55)"}},{{backgroundColor:"rgba(0,120,212,0)",duration:1.0,immediateRender:false}},{round(T0+.8+per*step,3)});'
        if r.get("rename_to"):
            t = T0 + .8 + per * r["rename_step"]
            js += (f'tl.set("#{P}n{i}",{{boxShadow:"0 0 0 1px #0078d4",backgroundColor:"#3c3c3c"}},{round(t,3)});typeToT({T0},"#{P}n{i}",{json.dumps(r["rename_to"])},{round(.8+per*r["rename_step"]+.2,3)},14);'
                   f'tl.set("#{P}n{i}",{{boxShadow:"none",backgroundColor:"rgba(0,0,0,0)"}},{round(t+.3+len(r["rename_to"])/14+.3,3)});')
    html = (f'<div class="win">{vs_chrome(P)}<div class="side" style="width:280px"><div style="padding:10px 16px;font-size:11px;letter-spacing:.6px">EXPLORER</div>{html}</div>'
            f'<div class="ed" style="left:336px"></div>{STATUS.format(lang="")}</div>')
    html = html.replace('class="side" style="width:280px"', 'class="side" style="width:330px"')
    return dict(dur=round(.8 + per * (mx + 1) + 2.2, 2), html=html, js=js)

# ---------------------------------------------------------------- 8 command palette
def b_palette(c, P, T0, H_):
    items = c["items"]; q = c["query"]; sel = c.get("pick", 0); cps = c.get("cps", 9)
    its = "".join(f'<div class="it" id="{P}i{i}"><span>{esc(a)}</span><small>{esc(b)}</small></div>' for i, (a, b) in enumerate(items))
    html = (f'<div class="win">{vs_chrome(P)}<div class="ed" style="left:56px">' + '' + f'</div>{STATUS.format(lang="")}</div><div class="dimshade" style="opacity:.45;border-radius:18px"></div>'
            f'<div class="pal" id="{P}pal"><div class="inp"><span id="{P}q"></span><i class="cur" id="{P}qc" style="width:2px;height:16px"></i></div>{its}</div>')
    typ = len(q) / cps; t0 = 1.2
    names = json.dumps([a for a, _ in items])
    js = (f'tl.from("#{P}pal",{{y:-20,opacity:0,duration:.35,ease:"power3.out"}},{round(T0+.4,3)});'
          f'(function(){{const N={names},Q={json.dumps(q)},o={{n:0}};const els=N.map((_,i)=>document.getElementById("{P}i"+i));'
          f'function rend(n){{const s=Q.slice(0,n).toLowerCase();document.getElementById("{P}q").textContent=Q.slice(0,n);let first=true;'
          f'els.forEach((e,i)=>{{const ok=s.split(" ").every(w=>N[i].toLowerCase().includes(w));e.style.height=ok?"30px":"0px";e.style.background=(ok&&first)?"#04395e":"transparent";if(ok)first=false;}});}}'
          f'tl.to(o,{{n:{len(q)},duration:{typ},ease:"none",onUpdate(){{rend(Math.round(o.n));}}}},{round(T0+t0,3)});rend(0);}})();'
          f'tl.set("#{P}qc",{{opacity:0}},{round(T0+t0+typ+.2,3)});tl.to("#{P}pal",{{scale:.97,opacity:0,duration:.3}},{round(T0+t0+typ+1.3,3)});')
    return dict(dur=round(t0 + typ + 2.2, 2), html=html, js=js)

# ---------------------------------------------------------------- 9 toast
def b_toast(c, P, T0, H_):
    ts = c["toasts"]; html = ""; js = ""; per = c.get("per", 1.4)
    for i, t in enumerate(ts):
        col = t.get("color", "#23a55a"); y = 560 - 96 * i
        html += (f'<div class="toast" id="{P}t{i}" style="top:{y}px;opacity:0"><i style="background:{col}">{t.get("icon","&#10003;")}</i><div><b>{esc(t["title"])}</b><span>{esc(t.get("text",""))}</span></div></div>')
        js += f'tl.fromTo("#{P}t{i}",{{x:120,opacity:0}},{{x:0,opacity:1,duration:.45,ease:"power3.out",immediateRender:false}},{round(T0+1.0+per*i,3)});'
    bg = f'<div class="win">{vs_chrome(P)}<div class="ed" style="left:56px"></div>{STATUS.format(lang="")}</div>'
    return dict(dur=round(1.0 + per * len(ts) + 2.0, 2), html=bg + html, js=js)

# ---------------------------------------------------------------- 10 before / after wipe
def b_before_after(c, P, T0, H_):
    def pane(code, tag, col):
        return (f'<div class="ba" style="background:#1f1f1f">{editor_shell(P+tag, static_rows(P+tag, code), c.get("file","main.py"), c.get("project","PROJECT"))}'
                f'<div class="balbl" style="right:24px;top:52px;color:{col};background:rgba(0,0,0,.55)">{esc(c.get("before_label" if tag=="b" else "after_label", "BEFORE" if tag=="b" else "AFTER"))}</div></div>')
    html = (pane(c["before"], "b", "#f14c4c") + f'<div id="{P}af" style="position:absolute;inset:0">{pane(c["after"], "a", "#23d18b")}</div>'
            f'<div id="{P}dv" style="position:absolute;top:0;bottom:0;width:4px;background:#fff;box-shadow:0 0 20px #fff;border-radius:2px;left:0;z-index:5"></div>')
    d = c.get("wipe", 2.0); t = 1.6
    js = (f'(function(){{const o={{p:0}},a=document.getElementById("{P}af"),v=document.getElementById("{P}dv");function r(p){{a.style.clipPath="inset(0 0 0 "+(p*100)+"%)";v.style.left="calc("+(p*100)+"% - 2px)";}}'
          f'tl.to(o,{{p:1,duration:0.01,onUpdate(){{r(o.p);}}}},0);tl.to(o,{{p:0,duration:{d},ease:"power2.inOut",onUpdate(){{r(o.p);}}}},{round(T0+t,3)});r(1);}})();')
    js = js.replace("tl.to(o,{p:1,duration:0.01,onUpdate(){r(o.p);}},0);", "")
    return dict(dur=round(t + d + 2.4, 2), html=html, js=js)

# ---------------------------------------------------------------- 11 chat
def b_chat(c, P, T0, H_):
    pr = c["prompt"]; ans = c["answer"].split(" "); cps = c.get("cps", 18)
    wspans = "".join(f'<span id="{P}w{i}" style="opacity:0">{esc(w)} </span>' for i, w in enumerate(ans))
    html = (f'<div class="chat"><div class="hd">&#10022; {esc(c.get("title","AI Assistant"))}</div>'
            f'<div class="bub u" id="{P}u" style="top:90px;opacity:0">{esc(pr)}</div>'
            f'<div class="bub a" id="{P}a" style="top:{c.get("answer_top",230)}px;opacity:0"><span id="{P}dots" style="letter-spacing:4px;color:#9a9a9a">&bull;&bull;&bull;</span><span id="{P}ans" style="display:none">{wspans}</span></div>'
            f'<div class="inbox" id="{P}in"><span id="{P}ty"></span><i class="cur" id="{P}c" style="width:2px;height:20px"></i></div></div>')
    typ = len(pr) / cps; t0 = 1.0; ts = t0 + typ + .5; wps = c.get("wps", 7)
    js = (f'typeToT({T0},"#{P}ty",{json.dumps(pr)},{t0},{cps});tl.set("#{P}in",{{opacity:.35}},{round(T0+ts,3)});tl.set("#{P}ty",{{opacity:0}},{round(T0+ts,3)});tl.set("#{P}c",{{opacity:0}},{round(T0+ts,3)});'
          f'tl.fromTo("#{P}u",{{y:20,opacity:0}},{{y:0,opacity:1,duration:.35,immediateRender:false}},{round(T0+ts,3)});tl.to("#{P}a",{{opacity:1,duration:.3}},{round(T0+ts+.5,3)});'
          f'tl.set("#{P}dots",{{display:"none"}},{round(T0+ts+1.6,3)});tl.set("#{P}ans",{{display:"inline"}},{round(T0+ts+1.6,3)});')
    for i in range(len(ans)): js += f'tl.set("#{P}w{i}",{{opacity:1}},{round(T0+ts+1.6+i/wps,3)});'
    return dict(dur=round(ts + 1.6 + len(ans) / wps + 2.0, 2), html=html, js=js)

# ---------------------------------------------------------------- 12 code -> result flow
def b_code_flow(c, P, T0, H_):
    code = c["code"].rstrip("\n"); out = c["output"]
    rh = rows(code); n = len(rh); ch = 36 + 28 * n + 20
    ran = "".join(f'<div class="ln" id="{P}o{i}" style="opacity:0">{esc(o)}</div>' for i, o in enumerate(out))
    top2 = 80 + ch + 110
    html = (f'<div class="card" id="{P}c1" style="top:80px"><div class="hd2">{esc(c.get("code_label","CODE"))}</div><div style="padding:10px 0;font:400 17px/28px \'JetBrains Mono\',monospace">{static_rows(P+"k", code)}</div></div>'
            f'<svg id="{P}ar" style="position:absolute;left:340px;top:{80+ch+14}px" width="40" height="84" viewBox="0 0 40 84"><path id="{P}ap" d="M20 2V70" stroke="#ffb020" stroke-width="5" stroke-linecap="round" fill="none"/><path id="{P}ah" d="M8 58l12 14 12-14" stroke="#ffb020" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
            f'<div class="card" id="{P}c2" style="top:{top2}px"><div class="hd2" style="color:#23d18b">{esc(c.get("result_label","OUTPUT"))}</div><div style="padding:14px 20px;font:400 18px/28px \'JetBrains Mono\',monospace;color:#e6e6e6">{ran}</div></div>')
    js = (f'tl.from("#{P}c1",{{y:40,opacity:0,duration:.5,ease:"power3.out"}},{round(T0+.2,3)});'
          f'tl.fromTo("#{P}ap",{{strokeDasharray:70,strokeDashoffset:70}},{{strokeDashoffset:0,duration:.5,immediateRender:false}},{round(T0+1.6,3)});'
          f'tl.fromTo("#{P}ah",{{opacity:0}},{{opacity:1,duration:.2,immediateRender:false}},{round(T0+2.0,3)});'
          f'tl.from("#{P}c2",{{y:40,opacity:0,duration:.5,ease:"back.out(1.4)"}},{round(T0+2.2,3)});')
    for i in range(len(out)): js += f'tl.set("#{P}o{i}",{{opacity:1}},{round(T0+2.9+.35*i,3)});'
    return dict(dur=round(2.9 + .35 * len(out) + 2.2, 2), html=html, js=js)

BLOCKS.update(cli=b_cli, diff=b_diff, traceback=b_traceback, callout=b_callout, step=b_step, browser_load=b_browser_load,
              explorer=b_explorer, palette=b_palette, toast=b_toast, before_after=b_before_after, chat=b_chat, code_flow=b_code_flow)

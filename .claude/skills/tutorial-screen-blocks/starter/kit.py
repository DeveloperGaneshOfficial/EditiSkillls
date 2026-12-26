"""Tutorial screen-block kit. Each block = function(cfg, P, T0) -> dict(dur, html, js).
Blocks live in a 720 x STAGE_H design stage (scaled onto the 1080x1920 canvas)."""
import io, html as H, json, keyword, tokenize, builtins, re

def esc(s): return H.escape(str(s))
def nb(s): return esc(s).replace(" ", "&nbsp;")

CSS = r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b12}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b12;font-family:Inter,'Segoe UI',sans-serif;color:#ccc}
#bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 38%,#1c1c2c 0%,#0d0d16 70%)}
.blob{position:absolute;border-radius:50%;filter:blur(130px);opacity:.38}
#b1{width:780px;height:780px;left:-240px;top:300px;background:#3b9d93}
#b2{width:720px;height:720px;right:-270px;top:1000px;background:#5b92e6}
#grid{position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:90px 90px}
#handle{position:absolute;right:48px;font:500 22px 'JetBrains Mono',monospace;color:#9a9ab0}
#stage{position:absolute;width:720px;transform-origin:0 0}
.sc{position:absolute;inset:0}.in{position:absolute;inset:0}
.mono{font-family:'JetBrains Mono',monospace}
.win{position:absolute;inset:0;background:#1f1f1f;border-radius:18px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.12),0 34px 90px rgba(0,0,0,.65)}
.vt{position:absolute;left:0;top:0;right:0;height:40px;background:rgba(60,60,64,.55);border-bottom:1px solid #2b2b2b;color:#a0a0a0;font-size:14px}
.vt i{position:absolute;top:0;height:40px;line-height:40px;font-style:normal}
.va{position:absolute;left:0;top:40px;bottom:24px;width:56px;background:rgba(48,48,52,.55);border-right:1px solid #2b2b2b}
.va div{position:absolute;left:0;width:56px;height:46px;display:flex;align-items:center;justify-content:center;color:#858585}
.va .on{color:#fff;box-shadow:inset 2px 0 0 #0078d4}
.vs{position:absolute;left:0;right:0;bottom:0;height:24px;background:rgba(0,122,204,.9);color:#fff;font-size:12px;display:flex;align-items:center;gap:16px;padding-left:14px}
.side{position:absolute;left:56px;top:40px;bottom:24px;width:200px;background:#252526;border-right:1px solid #2b2b2b;font-size:13px;color:#ccc}
.ed{position:absolute;top:40px;right:0;bottom:24px;background:#1f1f1f}
.tabs{height:38px;background:#252526;display:flex;position:relative}
.tab{display:flex;align-items:center;gap:8px;padding:0 16px;font-size:13px;color:#fff;background:#1f1f1f;box-shadow:inset 0 2px 0 #0078d4}
.tab em{font:700 9px 'JetBrains Mono',monospace;font-style:normal;color:#6fb0e0}
.runbtn{position:absolute;right:14px;top:6px;width:28px;height:26px;border-radius:5px;display:flex;align-items:center;justify-content:center}
.crumb{height:24px;line-height:24px;padding-left:16px;font-size:12px;color:#9a9a9a}
.code{position:absolute;left:0;right:0;top:62px;bottom:0;font:400 17px/28px 'JetBrains Mono',monospace;padding-top:6px;overflow:hidden}
.L{height:28px;white-space:nowrap;visibility:hidden}
.L b{display:inline-block;width:52px;text-align:right;padding-right:22px;color:#8b929b;font-weight:400}
.L .c s{text-decoration:none;visibility:hidden}
.kw{color:#c586c0}.st{color:#ce9178}.cm{color:#7ca668}.nu{color:#b5cea8}.fn,.fn2{color:#dcdcaa}.bi{color:#4ec9b0}.se{color:#569cd6}.bk{color:#ffd700}
.L.cur2{background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)}
.caret{display:inline-block;width:2px;height:21px;background:#aeafad;vertical-align:-4px;margin-left:-1px}
.panel{position:absolute;left:0;right:0;bottom:0;background:#1f1f1f;border-top:1px solid #2b2b2b}
.pt{height:32px;display:flex;align-items:center;gap:20px;padding-left:16px;font-size:12px;color:#9d9d9d}
.pt .pa{height:32px;line-height:32px;color:#e7e7e7;box-shadow:inset 0 -1px 0 #0078d4}
.term{position:absolute;left:0;right:0;top:32px;bottom:0;padding:10px 18px;font:400 15px/23px 'JetBrains Mono',monospace;color:#ccc;overflow:hidden}
.tg{position:absolute;left:18px;right:18px;top:10px}
.ln{white-space:pre-wrap;word-break:break-all;min-height:23px}
.g{color:#23d18b}.gr{color:#9a9a9a}.bl{color:#3b8eea}.yw{color:#e5e510}.rd{color:#f14c4c}
.cur{display:inline-block;width:8px;height:16px;background:#ccc;vertical-align:-3px}
.sel{border-radius:2px}
.bar{display:inline-block;height:10px;width:250px;background:#2a2a2a;vertical-align:middle}.bar i{display:block;height:100%;width:0;background:#16c60c}
/* powershell */
.dimbg{position:absolute;inset:0;background:#181818;border-radius:18px;box-shadow:0 0 0 1px rgba(255,255,255,.12),0 34px 90px rgba(0,0,0,.65)}
.dimbg .vt{background:#181818}.dimshade{position:absolute;inset:0;background:#000;border-radius:18px}
.psw{position:absolute;left:36px;top:230px;width:648px;height:330px;background:#0c0c0c;border-radius:10px;border:1px solid #3a3a3a;box-shadow:0 30px 80px rgba(0,0,0,.7);overflow:hidden}
.pst{height:36px;background:#1f1f1f;display:flex;align-items:center;position:relative}
.pst .t{height:36px;width:200px;background:#0c0c0c;display:flex;align-items:center;gap:8px;padding-left:12px;font-size:12px;color:#ddd}
.pst .c{position:absolute;right:0;top:0;height:36px;display:flex;align-items:center;gap:26px;padding-right:16px;color:#ccc;font-size:14px}
.psb{position:absolute;left:0;right:0;top:36px;bottom:0;padding:12px 16px;font:400 15px/24px 'JetBrains Mono',monospace;color:#ccc}
/* browser */
.br{position:absolute;inset:0;background:#202124;border-radius:18px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.12),0 34px 90px rgba(0,0,0,.65)}
.bt{height:38px;background:#202124;display:flex;align-items:flex-end;padding-left:10px}
.btab{height:30px;width:220px;border-radius:9px 9px 0 0;background:#35363a;display:flex;align-items:center;gap:8px;padding:0 12px;font-size:12px;color:#e8eaed;white-space:nowrap}
.btool{height:42px;background:#35363a;display:flex;align-items:center;gap:12px;padding:0 14px;color:#bdc1c6;font-size:16px}
.url{flex:1;height:28px;border-radius:14px;background:#202124;display:flex;align-items:center;gap:8px;padding:0 14px;font-size:13px;color:#e8eaed}
.bpage{position:absolute;left:0;right:0;top:80px;bottom:0;overflow:hidden}
.site{position:absolute;inset:0;text-align:center}
.site .pill{display:inline-block;margin-top:150px;padding:5px 14px;border-radius:99px;background:rgba(255,255,255,.1);font-size:12px}
.site h1{margin-top:20px;font-size:62px;letter-spacing:-2px;font-weight:800}
.site p{margin:14px auto 0;width:430px;font-size:16px;line-height:1.45}
.site .btn{display:inline-block;margin-top:26px;padding:11px 26px;border-radius:8px;font-weight:700;font-size:15px}
.site .cards{display:flex;justify-content:center;gap:14px;margin-top:46px}
.site .cd{width:120px;padding:14px 0;border-radius:12px;background:rgba(255,255,255,.08);font-size:15px;font-weight:600}
.site .cd small{display:block;margin-top:4px;font-size:13px}
.err{position:absolute;inset:0;background:#fff;color:#313131;padding:70px 44px;font-family:Arial,sans-serif}
.err h1{font-size:46px;font-weight:400}.err h1 small{font-size:12px;color:#999;margin-left:8px}
.err h2{margin-top:30px;font-size:20px;font-weight:400}.err p{margin-top:10px;font-size:13px;line-height:1.5;color:#555}
/* follow card */
.prof{position:absolute;left:210px;top:240px;width:300px;height:330px;background:#fff;border-radius:16px;color:#111;box-shadow:0 30px 80px rgba(0,0,0,.6);padding:16px}
.pav{width:64px;height:64px;border-radius:50%;padding:3px;background:linear-gradient(45deg,#f9a825,#e1306c,#7b3fe4);float:left;margin-right:14px}
.pav b{display:flex;width:100%;height:100%;border-radius:50%;border:3px solid #fff;background:linear-gradient(135deg,#1f3a5f,#3b9d93);color:#fff;align-items:center;justify-content:center;font-size:20px}
.pn{font-size:16px;font-weight:700;margin-top:2px}.pn svg{vertical-align:-2px;margin-left:4px}
.ps2{display:flex;gap:18px;margin-top:6px;font-size:12px;color:#444}.ps2 b{display:block;font-size:15px;color:#111}
.pb{clear:both;padding-top:12px;font-size:12.5px;line-height:1.5;color:#222}.pb a{color:#00376b;font-weight:600}
.pbt{position:absolute;left:16px;right:16px;top:272px;display:flex;gap:8px}
.pbt div{flex:1;height:34px;border-radius:8px;text-align:center;line-height:34px;font-size:13px;font-weight:700;position:relative}
.fol{background:#0095f6;color:#fff}.fol span{position:absolute;inset:0;border-radius:8px}
.msg{background:#efefef;color:#111}
/* keys */
.keysbox{position:absolute;left:60px;right:60px;top:250px;height:300px;text-align:center}
.kc{display:inline-block;min-width:92px;padding:18px 22px;margin:0 8px;border-radius:12px;background:linear-gradient(#3a3a42,#2a2a30);border:1px solid #55555f;box-shadow:0 6px 0 #17171b,0 14px 30px rgba(0,0,0,.5);font:600 26px 'JetBrains Mono',monospace;color:#f2f2f2}
.kl{margin-top:44px;font-size:30px;font-weight:700;color:#fff}
/* badge */
.bdg{position:absolute;left:0;right:0;top:-92px;display:flex;align-items:center;gap:16px}
.pill2{background:#fff;color:#111;font:700 20px 'JetBrains Mono',monospace;letter-spacing:1px;padding:8px 20px;border-radius:99px}
.cap2{font:600 22px Inter,sans-serif;color:#d9d9e6}
#ptr{position:absolute;left:0;top:0;width:24px;height:24px;z-index:99;opacity:0;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
#rip{position:absolute;left:0;top:0;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;border:2px solid #fff;opacity:0;z-index:98}
"""

# ------------------------------------------------------------- python highlight
_BI = set(dir(builtins))
def classify(code):
    cls = [""] * len(code); offs = [0]
    for l in code.split("\n"): offs.append(offs[-1] + len(l) + 1)
    prev = None
    try:
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            t, s, (r1, c1), (r2, c2) = tok.type, tok.string, tok.start, tok.end
            a, b = offs[r1-1] + c1, offs[r2-1] + c2; k = ""
            if t == tokenize.COMMENT: k = "cm"
            elif t == tokenize.STRING: k = "st"
            elif t == tokenize.NUMBER: k = "nu"
            elif t == tokenize.NAME:
                if keyword.iskeyword(s): k = "kw"
                elif prev in ("def", "class"): k = "fn"
                elif s in _BI: k = "bi"
                elif s in ("self", "cls"): k = "se"
            elif t == tokenize.OP and s in "()[]{}": k = "bk"
            for i in range(a, min(b, len(cls))): cls[i] = k
            if t == tokenize.NAME: prev = s
            elif t not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT): prev = None
    except tokenize.TokenError: pass
    for m in re.finditer(r"([A-Za-z_]\w*)\(", code):
        if cls[m.start(1)] == "": cls[m.start(1)] = "fn2"
    return cls

# ------------------------------------------------------------- shared sequence (typed command + output)
def seq(P, items, T, cps=24, prompt="$", prompt_cls="g"):
    """items: dict(cmd, out=[str|(str,cls)|dict(progress=MB)], highlight=str, prompt=str, cmd_cls)
    returns (html, js, end_time)"""
    html = ""; js = ""; t = T
    for i, it in enumerate(items):
        pr = it.get("prompt", prompt); pc = it.get("prompt_cls", prompt_cls)
        g = f"{P}g{i}"
        body = (f'<div class="ln"><span class="{pc}">{esc(pr)}</span> <span class="{it.get("cmd_cls","")}" id="{P}ty{i}"></span>'
                f'<i class="cur" id="{P}c{i}"></i></div>')
        hl = it.get("highlight")
        for j, o in enumerate(it.get("out", [])):
            oid = f"{P}o{i}_{j}"
            if isinstance(o, dict) and "progress" in o:
                body += (f'<div class="ln" id="{oid}" style="opacity:0"><span class="bar"><i id="{oid}b"></i></span>'
                         f'&nbsp; <span id="{oid}m">0.0 MB / {o["progress"]} MB</span></div>')
            elif isinstance(o, dict) and "spinner" in o:
                body += f'<div class="ln" id="{oid}" style="opacity:0"><span class="bl" id="{oid}s">&#10251;</span> {esc(o["spinner"])}</div>'
            else:
                txt, cl = (o if isinstance(o, tuple) else (o, ""))
                s = esc(txt)
                if hl and hl in txt: s = s.replace(esc(hl), f'<span class="sel" id="{P}sel{i}">{esc(hl)}</span>')
                body += f'<div class="ln {cl}" id="{oid}" style="opacity:0">{s}</div>'
        html += f'<div class="tg" id="{g}" style="opacity:0">{body}</div>'
        cmd = it["cmd"]
        js += f'tl.set("#{g}",{{opacity:1}},{round(t,3)});'
        if i > 0: js += f'tl.set("#{P}g{i-1}",{{opacity:0}},{round(t,3)});'
        js += f'typeTo("#{P}ty{i}",{json.dumps(cmd)},{round(t+.3,3)},{cps});'
        t += .3 + len(cmd) / cps + .35
        js += f'tl.set("#{P}c{i}",{{opacity:0}},{round(t,3)});'
        for j, o in enumerate(it.get("out", [])):
            oid = f"{P}o{i}_{j}"
            js += f'tl.set("#{oid}",{{opacity:1}},{round(t,3)});'
            if isinstance(o, dict) and "progress" in o:
                d = o.get("secs", 2.0)
                js += f'bar("#{oid}b","#{oid}m",{o["progress"]},{round(t,3)},{d});'
                t += d + .15
            elif isinstance(o, dict) and "spinner" in o:
                d = o.get("secs", 1.6)
                js += f'spin("#{oid}s",{round(t,3)},{d});'
                t += d + .15
            else:
                t += o.get("gap", .3) if isinstance(o, dict) else .3
        if hl:
            js += f'tl.to("#{P}sel{i}",{{backgroundColor:"rgba(38,79,120,.95)",duration:.2}},{round(t+.3,3)});'
            t += 1.2
        t += it.get("hold", .5)
    return html, js, t

# ------------------------------------------------------------- chrome pieces
def vs_chrome(P, title="local project", acts=4):
    icons = ["&#9635;", "&#9906;", "&#8984;", "&#9655;", "&#9638;"][:acts]
    a = "".join(f'<div class="{"on" if k==0 else ""}" style="top:{6+46*k}px">{ic}</div>' for k, ic in enumerate(icons))
    return (f'<div class="vt"><i style="left:16px;color:#3b9cde">&#9670;</i><i style="left:58px">File</i><i style="left:104px">Edit</i>'
            f'<i style="left:150px">Selection</i><i style="left:224px">View</i><i style="left:272px">Go</i><i style="left:304px">Run</i>'
            f'<i style="left:344px">Terminal</i><i style="left:410px">Help</i><i style="right:14px;letter-spacing:12px">&ndash;&#9744;&#10005;</i></div>'
            f'<div class="va">{a}</div>')
STATUS = '<div class="vs"><span>&#9111; main</span><span>&#8855; 0 &#9888; 0</span><span style="margin-left:auto;margin-right:14px">Ln 1, Col 1 &nbsp; Spaces: 4 &nbsp; UTF-8 &nbsp; {lang}</span></div>'

# ============================================================= BLOCKS
def b_editor_typing(c, P, T0, H_):
    code = c["code"].rstrip("\n"); cps = c.get("cps", 17); pause = c.get("line_pause", .28)
    lead = c.get("lead", .8); side = c.get("sidebar", False)
    file = c.get("file", "main.py"); proj = c.get("project", "PROJECT")
    cls = classify(code + "\n"); lines = code.split("\n")
    times = []; t = lead
    for ch in code:
        times.append(round(t, 3)); t += 1.0 / cps
        if ch == "\n": t += pause
    t_end = t; idx = 0; starts = []; out = []
    for li, line in enumerate(lines):
        starts.append(idx); sp = ""
        for ch in line:
            k = cls[idx]; sp += '<s%s>%s</s>' % ((' class="%s"' % k) if k else "", nb(ch)); idx += 1
        idx += 1
        out.append(f'<div class="L"><b>{li+1}</b><span class="c">{sp}</span></div>')
    vt = [times[i] for i, ch in enumerate(code) if ch != "\n"]
    ls = [lead] + [round(times[starts[i]] - .01, 3) for i in range(1, len(lines))]
    run = c.get("run", True); outl = c.get("output", [])
    edx = 56 + (200 if side else 0)
    run_at = t_end + .6
    cmd = c.get("command", "python " + file)
    ph, pj, pend = seq(P + "t", [dict(cmd=cmd, out=outl, prompt=f"PS C:\\dev\\{proj}>", cmd_cls="yw")], run_at + 1.0, 24) if run else ("", "", t_end + 2)
    dur = round(pend + 1.5, 2)
    ph_h = c.get("panel_h", 270)
    html = (f'<div class="win">{vs_chrome(P)}'
            f'<div class="side" style="{"" if side else "display:none"}"><div style="padding:10px 16px;font-size:11px;letter-spacing:.6px">EXPLORER</div><div style="padding:4px 18px;font-weight:700">&#8964; {esc(proj)}</div><div style="padding:4px 34px">{esc(file)}</div></div>'
            f'<div class="ed" style="left:{edx}px"><div class="tabs"><div class="tab"><em>py</em>{esc(file)} <span style="margin-left:8px;color:#aaa">&#215;</span></div>'
            f'<div class="runbtn" id="{P}rb"><svg width="16" height="16" viewBox="0 0 16 16"><path d="M4 2l10 6-10 6z" fill="#23d18b"/></svg></div></div>'
            f'<div class="crumb">{esc(proj)} &rsaquo; {esc(file)} &rsaquo; ...</div><div class="code" id="{P}code">{"".join(out)}</div>'
            f'<div class="panel" id="{P}pn" style="height:{ph_h}px"><div class="pt"><span>PROBLEMS</span><span>OUTPUT</span><span>DEBUG CONSOLE</span><span class="pa">TERMINAL</span><span>PORTS</span></div>'
            f'<div class="term">{ph}</div></div></div>{STATUS.format(lang=c.get("lang","Python 3.12"))}</div>')
    js = f"""
(function(){{const VT={json.dumps(vt)},LS={json.dumps(ls)},TEND={round(t_end,3)};
const chars=[...document.querySelectorAll("#{P}code .c s")],lines=[...document.querySelectorAll("#{P}code .L")];
const caret=document.createElement("i");caret.className="caret";const o={{t:0}};
function render(t){{let n=0;for(let i=0;i<VT.length;i++){{if(VT[i]<=t)n=i+1;else break;}}
chars.forEach((c,i)=>{{c.style.visibility=i<n?"visible":"hidden";}});let cl=0;
lines.forEach((l,i)=>{{const on=t>=LS[i];l.style.visibility=on?"visible":"hidden";if(on)cl=i;}});
lines.forEach((l,i)=>l.classList.toggle("cur2",i===cl&&t<{round(run_at,3)}));
const host=lines[cl].querySelector(".c"),last=n>0?chars[n-1]:null;
if(last&&last.parentNode===host)last.after(caret);else host.insertBefore(caret,host.firstChild);
caret.style.opacity=(t<{round(run_at,3)})?((Math.floor(t*2)%2===0||t<TEND+.2)?1:0):0;}}
tl.to(o,{{t:{dur},duration:{dur},ease:"none",onUpdate(){{render(o.t);}}}},{T0});}})();
tl.set("#{P}pn",{{y:{ph_h+30}}},{T0});
"""
    if run:
        js += f"""ptrOn({T0},{T0+dur});tl.set("#ptr",{{x:560,y:520}},{T0});
tl.to("#ptr",{{x:658,y:52,duration:.7,ease:"power2.inOut"}},{round(T0+run_at-.8,3)});
tl.to("#{P}rb",{{backgroundColor:"rgba(255,255,255,.18)",duration:.1}},{round(T0+run_at,3)});
tl.to("#{P}pn",{{y:0,duration:.5,ease:"power3.out"}},{round(T0+run_at+.4,3)});
"""
        js += shift(pj, T0)
    return dict(dur=dur, html=html, js=js)

def shift(js, T0):
    """add T0 to the last numeric time arg of typeTo/tl.set/tl.to/bar calls generated by seq()"""
    return js.replace("spin(", f"spinT({T0},").replace("typeTo(", f"typeToT({T0},").replace("bar(", f"barT({T0},") \
             .replace("tl.set(", f"setT({T0},").replace("tl.to(", f"toT({T0},")

def b_terminal(c, P, T0, H_):
    items = c["items"]; cps = c.get("cps", 24)
    ph, pj, end = seq(P, items, 1.0, cps, prompt=c.get("prompt", "$"))
    dur = round(end + 1.0, 2); sh = c.get("sidebar", True)
    files = "".join(f'<div style="padding:3px 18px;font-size:13px"><b class="mono" style="font-size:9px;color:{col};margin-right:6px">{ic}</b>{esc(n)}</div>' for n, ic, col in c.get("files", [("index.html", "&lt;&gt;", "#e44d26"), ("package.json", "{}", "#8bc34a"), ("server.js", "JS", "#f1e05a")]))
    html = (f'<div class="win">{vs_chrome(P)}<div class="side" id="{P}side"><div style="padding:10px 16px;font-size:11px;letter-spacing:.6px">EXPLORER</div>'
            f'<div style="padding:4px 18px;font-weight:700;font-size:12px">&#8964; {esc(c.get("project","LOCAL PROJECT").upper())}</div>{files}</div>'
            f'<div class="ed" style="left:56px"></div><div class="panel" id="{P}pn" style="left:56px;height:{H_-64-int(c.get("editor_gap",110))+110-110}px;top:150px"><div class="pt"><span>Problems</span><span>Output</span><span class="pa">Terminal</span><span>&middot;&middot;&middot;</span><span style="margin-left:auto;margin-right:14px">&#9000; {esc(c.get("shell","powershell"))}</span></div>'
            f'<div class="term">{ph}</div></div>{STATUS.format(lang="")}</div>')
    js = f'tl.set("#{P}pn",{{y:{H_}}},{T0});tl.to("#{P}pn",{{y:0,duration:.5,ease:"power3.out"}},{round(T0+.3,3)});tl.to("#{P}side",{{opacity:0,duration:.3}},{round(T0+.3,3)});'
    js += shift(pj, T0)
    return dict(dur=dur, html=html, js=js)

def b_powershell(c, P, T0, H_):
    items = c["items"]; ph, pj, end = seq(P, items, 1.0, c.get("cps", 26), prompt=c.get("prompt", "PS C:\\>"), prompt_cls="")
    dur = round(end + 1.2, 2)
    html = (f'<div class="dimbg">{vs_chrome(P)}<div class="dimshade" id="{P}sh" style="opacity:.25"></div></div>'
            f'<div class="psw" id="{P}w"><div class="pst"><div class="t"><svg width="14" height="14" viewBox="0 0 16 16"><rect width="16" height="16" rx="3" fill="#2d6fb7"/><path d="M4 4l5 4-5 4" stroke="#fff" fill="none" stroke-width="1.6"/></svg>Windows PowerShell <span style="margin-left:auto;margin-right:10px">&#215;</span></div><span style="margin-left:14px;color:#ccc">+</span>'
            f'<div class="c"><span>&ndash;</span><span>&#9744;</span><span>&#10005;</span></div></div><div class="psb">{ph}</div></div>')
    js = (f'tl.to("#{P}sh",{{opacity:.6,duration:.3}},{round(T0+.3,3)});tl.from("#{P}w",{{y:50,opacity:0,scale:.96,duration:.35,ease:"power3.out"}},{round(T0+.4,3)});'
          f'tl.to("#{P}w",{{y:40,opacity:0,duration:.3}},{round(T0+dur-.6,3)});tl.to("#{P}sh",{{opacity:.25,duration:.3}},{round(T0+dur-.6,3)});')
    js += shift(pj, T0)
    return dict(dur=dur, html=html, js=js)

DEF_SITE = dict(pill="Seattle, WA", title="Brew House", text="Small-batch coffee and fresh pastries, made every morning since 2019.",
                button="Order online", cards=[("Latte", "$4.50"), ("Cold Brew", "$5.00"), ("Croissant", "$3.75")],
                bg1="#3a2618", bg2="#1a110b", accent="#f6b25b", fg="#f3e6d3", sub="#c9b59a")
DEF_ERR = dict(code="1033", ray="8a4f19b2c7d1e6a3", q1="What happened?", t1="You've requested a page on a website that is on the Cloudflare network. The tunnel is currently unable to resolve it.",
               q2="What can I do?", t2="If you are the owner of this website: ensure the tunnel is running and can reach the network.")
def b_browser(c, P, T0, H_):
    s = {**DEF_SITE, **c.get("site", {})}; e = {**DEF_ERR, **c.get("error", {})}
    first = c.get("page", "site"); then = c.get("then")  # then: "error"|"site"|None
    url = c.get("url", "example.com"); dur = c.get("dur", 6.0 if then else 4.0)
    cards = "".join(f'<div class="cd">{esc(n)}<small style="color:{s["accent"]}">{esc(p)}</small></div>' for n, p in s["cards"])
    site = (f'<div class="site" id="{P}site" style="background:radial-gradient(ellipse at 50% 20%,{s["bg1"]},{s["bg2"]} 75%);color:{s["fg"]}">'
            f'<div class="pill" style="color:{s["sub"]}">&#9679; {esc(s["pill"])}</div><h1 style="color:{s["accent"]}">{esc(s["title"])}</h1><p style="color:{s["sub"]}">{esc(s["text"])}</p>'
            f'<div class="btn" style="background:{s["accent"]};color:{s["bg2"]}">{esc(s["button"])}</div><div class="cards">{cards}</div></div>')
    err = (f'<div class="err" id="{P}err"><h1>Error {esc(e["code"])}<small>Ray ID: {esc(e["ray"])}</small></h1><h2>{esc(e["q1"])}</h2><p>{esc(e["t1"])}</p><h2>{esc(e["q2"])}</h2><p>{esc(e["t2"])}</p></div>')
    html = (f'<div class="br"><div class="bt"><div class="btab"><svg width="14" height="14"><circle cx="7" cy="7" r="6" fill="{s["accent"]}"/></svg><span>{esc(c.get("tab", s["title"]))}</span><span style="margin-left:auto">&#215;</span></div><span style="margin:0 0 6px 12px;color:#bdc1c6">+</span></div>'
            f'<div class="btool"><span>&larr;</span><span>&rarr;</span><span>&#8635;</span><div class="url"><svg width="12" height="14" viewBox="0 0 12 14"><rect x="1" y="6" width="10" height="7" rx="1.5" fill="#bdc1c6"/><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="#bdc1c6" stroke-width="1.4"/></svg>{esc(url)}</div><span>&#8942;</span></div>'
            f'<div class="bpage">{site}{err}</div></div>')
    a, b = (f"{P}site", f"{P}err") if first == "site" else (f"{P}err", f"{P}site")
    js = f'tl.set("#{b}",{{opacity:0}},0);tl.to("#{a}",{{opacity:1,duration:.01}},0);'
    if then:
        t = T0 + dur * .45
        js += (f'ptrOn({T0+.3},{T0+dur});tl.set("#ptr",{{x:520,y:600}},{T0});tl.to("#ptr",{{x:86,y:59,duration:.7,ease:"power2.inOut"}},{round(t-.9,3)});'
               f'click(86,59,{round(t,3)});tl.set("#{a}",{{opacity:0}},{round(t+.25,3)});tl.set("#{b}",{{opacity:1}},{round(t+.25,3)});')
    return dict(dur=dur, html=html, js=js)

def b_follow_card(c, P, T0, H_):
    dur = c.get("dur", 4.6); ini = c.get("initials", "".join(w[0] for w in c.get("name", "dev").split())[:2].upper())
    bio = "<br>".join(esc(x) for x in c.get("bio", ["Dev tutorials, made simple", "Code, AI, Python"]))
    st = c.get("stats", [("64", "posts"), ("12.4K", "followers"), ("38", "following")])
    stats = "".join(f"<div><b>{esc(a)}</b>{esc(b)}</div>" for a, b in st)
    ver = '<svg width="14" height="14" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#0095f6"/><path d="M7 12.5l3.2 3.2L17 9" stroke="#fff" stroke-width="2.4" fill="none"/></svg>' if c.get("verified", True) else ""
    html = (f'<div class="prof" id="{P}c"><div class="pav"><b>{esc(ini)}</b></div><div class="pn">{esc(c.get("name","developerganesh"))}{ver}</div><div class="ps2">{stats}</div>'
            f'<div class="pb">{bio}<br><a>{esc(c.get("link","github.com/you"))}</a></div>'
            f'<div class="pbt"><div class="fol" id="{P}f"><span id="{P}f1" style="line-height:34px">Follow</span><span id="{P}f2" style="background:#efefef;color:#111;opacity:0;line-height:34px">Following &#8964;</span></div><div class="msg">Message</div></div></div>')
    js = (f'tl.from("#{P}c",{{scale:.5,opacity:0,duration:.45,ease:"back.out(1.6)"}},{round(T0+.1,3)});ptrOn({T0+.5},{T0+dur});tl.set("#ptr",{{x:600,y:700}},{T0});'
          f'tl.to("#ptr",{{x:291,y:{240+289},duration:.7,ease:"power2.inOut"}},{round(T0+1.2,3)});click(291,{240+289},{round(T0+2.0,3)});'
          f'tl.set("#{P}f1",{{opacity:0}},{round(T0+2.1,3)});tl.set("#{P}f2",{{opacity:1}},{round(T0+2.1,3)});tl.set("#{P}f",{{backgroundColor:"#efefef"}},{round(T0+2.1,3)});')
    return dict(dur=dur, html=html, js=js)

def b_keys(c, P, T0, H_):
    combos = c["combos"]; per = c.get("per", 2.2); dur = round(.6 + per * len(combos) + .5, 2)
    html = ""; js = ""
    for i, cb in enumerate(combos):
        caps = "".join(f'<span class="kc" id="{P}k{i}_{j}" style="opacity:0">{esc(k)}</span>' for j, k in enumerate(cb["keys"]))
        html += f'<div class="keysbox" id="{P}b{i}" style="opacity:0">{caps}<div class="kl">{esc(cb.get("label",""))}</div></div>'
        t = T0 + .4 + per * i
        js += f'tl.set("#{P}b{i}",{{opacity:1}},{round(t,3)});'
        if i: js += f'tl.set("#{P}b{i-1}",{{opacity:0}},{round(t,3)});'
        for j in range(len(cb["keys"])):
            js += f'tl.set("#{P}k{i}_{j}",{{opacity:1}},{round(t+.1+.3*j,3)});tl.fromTo("#{P}k{i}_{j}",{{y:-14}},{{y:0,duration:.18,ease:"bounce.out",immediateRender:false}},{round(t+.1+.3*j,3)});'
    return dict(dur=dur, html=html, js=js)

BLOCKS = dict(editor_typing=b_editor_typing, terminal=b_terminal, powershell=b_powershell,
              browser=b_browser, follow_card=b_follow_card, keys=b_keys)

# ============================================================= build
JS_HELPERS = """
const tl=gsap.timeline({paused:true});const q=s=>document.querySelector(s);
function typeToT(T0,sel,text,t0,cps){const o={n:0};tl.to(o,{n:text.length,duration:text.length/cps,ease:"none",onUpdate(){q(sel).textContent=text.slice(0,Math.round(o.n));}},T0+t0);}
function typeTo(sel,text,t0,cps){typeToT(0,sel,text,t0,cps);}
function setT(T0,sel,v,t){return tl.set(sel,v,T0+t);}
function toT(T0,sel,v,t){return tl.to(sel,v,T0+t);}
function barT(T0,b,m,mb,t0,d){const o={p:0};tl.to(o,{p:1,duration:d,ease:"none",onUpdate(){q(b).style.width=(o.p*100)+"%";q(m).textContent=(o.p*mb).toFixed(1)+" MB / "+mb+" MB";}},T0+t0);}
function spinT(T0,sel,t0,d){const F=["\u280b","\u2819","\u2839","\u2838","\u283c","\u2834","\u2826","\u2827","\u2807","\u280f"];const o={p:0};tl.to(o,{p:1,duration:d,ease:"none",onUpdate(){const e=q(sel);if(o.p>=1){e.textContent="\u2714";e.style.color="#23d18b";}else{e.textContent=F[Math.floor(o.p*d*12)%10];e.style.color="#3b8eea";}}},T0+t0);}
function ptrOn(a,b){tl.set("#ptr",{opacity:1},a);tl.set("#ptr",{opacity:0},b);}
function click(x,y,t){tl.fromTo("#rip",{x:x,y:y,opacity:0,scale:.4},{opacity:.9,scale:1.4,duration:.3,immediateRender:false},t);tl.to("#rip",{opacity:0,duration:.2},t+.3);}
"""

def build(scenes, cfg):
    W_MARGIN = cfg.get("margin", 36); scale = (1080 - 2 * W_MARGIN) / 720.0
    SH = cfg.get("stage_h", 800); top = int((1920 - SH * scale) / 2)
    body = ""; js = ""; t = cfg.get("lead", 0.2); n = 0
    for sc in scenes:
        sc = dict(sc); name = sc.pop("block"); P = f"s{n}_"
        r = BLOCKS[name](sc, P, 0 if False else 0, SH) if False else None
        # blocks emit times relative to T0=0 for their own timeline pieces; we pass absolute T0
        r = BLOCKS[name](sc, P, round(t, 3), SH)
        dur = sc.get("scene_dur", r["dur"]); gap = cfg.get("gap", 0.2)
        bd = ""
        if sc.get("badge") or sc.get("caption"):
            bd = (f'<div class="bdg" id="bd{n}">' + (f'<span class="pill2">{esc(sc.get("badge"))}</span>' if sc.get("badge") else "") +
                  (f'<span class="cap2">{esc(sc.get("caption"))}</span>' if sc.get("caption") else "") + '</div>')
        body += (f'<div class="sc clip" id="sc{n}" data-start="{round(t,3)}" data-duration="{round(dur,3)}" data-track-index="{n%2+1}" data-layout-allow-overlap data-layout-ignore>'
                 f'<div class="in" id="in{n}">{bd}{r["html"]}</div></div>')
        js += r["js"] + f'tl.from("#in{n}",{{opacity:0,duration:.3}},{round(t,3)});tl.to("#in{n}",{{opacity:0,duration:.3}},{round(t+dur-.3,3)});\n'
        t += dur + gap; n += 1
    total = round(t + cfg.get("tail", .3), 2)
    html = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}
#stage{{left:{W_MARGIN}px;top:{top}px;height:{SH}px;transform:scale({scale:.4f})}}#handle{{top:{max(top-100,40)}px}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<div id="bg"><div class="blob" id="b1"></div><div class="blob" id="b2"></div><div id="grid"></div></div>
<div id="handle">{esc(cfg.get("handle","@developerganesh"))}</div>
<div id="stage">{body}
<svg id="ptr" viewBox="0 0 24 24"><path d="M3 2v17l4.5-4.2 3 6.4 3-1.4-3-6.2H17z" fill="#fff" stroke="#000" stroke-width="1.4" stroke-linejoin="round"/></svg><div id="rip"></div></div></div>
<script>{JS_HELPERS}
tl.to("#b1",{{x:180,y:90,duration:{total},ease:"none"}},0).to("#b2",{{x:-180,y:-120,duration:{total},ease:"none"}},0);
{js}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>"""
    return html, total

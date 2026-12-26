"""iclib: shared generator library for the interview-card-explainer style.

A video project keeps only its narration (MARKED / START / DUR / VO_END) and its scene
functions. This module supplies everything else: word timing, the look (CSS), GSAP helpers,
cards, code blocks with line reveal, the new building blocks (terminal, request/response,
architecture map, sequence diagram, diff, file tree, comparison table, metric, chart, step
tracker, quiz), captions, index.html, sound effects and the music bed, plus the safe-zone mode.

Usage in <project>/tools/build.py (see templates/build_template.py):

    import iclib
    iclib.init(ROOT, MARKED, START, DUR, VO_END, safe=False)
    from iclib import *
    ... scene functions that call scene_file(...) or S(...) ...
    iclib.build_all()

Safe-zone mode (`safe=True`/"standard" or env SAFE=1; `safe="strict"` or SAFE=strict).
`npx hyperframes check` flags text outside the area TikTok, Reels and Shorts all leave clear:
on 720x1280 that is y 192..832 and x 80..592, narrowing to x 80..520 below y 560 (TikTok's
action rail). Safe mode scales each scene to fit y 192..724 (so captions can sit under it at
y 736..826, still inside the band) and x 80..592 (standard) or x 80..520 (strict: passes the
check completely, text is about 28% smaller). Pass `h=` (content height) to scene_file/S.
"""
import json, os, re, math, subprocess
from string import Template

# ---------------------------------------------------------------- state (set by init)
ROOT = COMP = ""
MARKED, START, DUR = [], [], []
VO_END = 0.0
TAIL = 0.8
TOTAL = 0.0
SAFE = False
VOICE = True
WORDS, WTIME, SFX, SCENES = [], [], [], []
OFFSET = {}

SAFE_X0, SAFE_Y0, SAFE_Y1 = 80, 192, 724
SAFE_X1 = 592
CHUNK = 92
CAP_TOP = 1108
BG = "#040603"
CAP_FONT = "'Inter',sans-serif"
CAP_SIZE = None
CAP_EXTRA = ""


def init(root, marked, start, dur, vo_end, tail=0.8, safe=None, voice=True):
    global ROOT, COMP, VO_END, TAIL, TOTAL, SAFE, VOICE, CAP_TOP, SAFE_X1, CHUNK
    ROOT = root
    COMP = os.path.join(root, "compositions")
    os.makedirs(COMP, exist_ok=True)
    MARKED[:] = marked
    START[:] = start
    DUR[:] = dur
    VO_END = vo_end
    TAIL = tail
    TOTAL = round(vo_end + tail, 3)
    VOICE = voice
    if safe is None:
        safe = os.environ.get("SAFE", "")
    SAFE = safe not in ("", "0", False, None)
    SAFE_X1 = 520 if safe == "strict" else 592
    CAP_TOP = 736 if SAFE else 1108
    CHUNK = 76 if SAFE else 92
    WORDS[:] = [parse_words(m) for m in MARKED]
    WTIME.clear()
    for i, ws in enumerate(WORDS):
        usable = DUR[i] - 0.18
        tot = sum(weight(t) for t, _ in ws)
        acc, times = 0.0, []
        for t, _ in ws:
            times.append(START[i] + 0.04 + usable * acc / tot)
            acc += weight(t)
        WTIME.append(times)
    SFX.clear()
    SCENES.clear()


def parse_words(marked):
    out, in_b = [], False
    for tok in marked.split():
        if tok.startswith("**"):
            in_b = True
            tok = tok[2:]
        bold = in_b
        if "**" in tok:
            tok = tok.replace("**", "")
            in_b = False
        out.append((tok, bold))
    return out


def weight(tok):
    w = len(tok)
    if tok.endswith((",", ":", ";")): w += 3
    if tok.endswith((".", "?", "!")): w += 6
    return w + 1


def at(line, phrase, nth=0):
    """seconds, local to the scene of narration line `line`, at which `phrase` begins"""
    toks = [t.lower() for t, _ in WORDS[line]]
    ph = phrase.lower().split()
    seen = 0
    for j in range(len(toks) - len(ph) + 1):
        if all(toks[j + k].strip(".,?!:;") == ph[k].strip(".,?!:;") for k in range(len(ph))):
            if seen == nth:
                return round(WTIME[line][j] - START[line], 2)
            seen += 1
    raise ValueError(f"phrase not found: {phrase!r} in line {line}")


def K(line, t, kind="pop"):
    """log a sound effect at local time t of scene `line`; returns t"""
    SFX.append((round(START[line] + t, 3), kind))
    return t


# ---------------------------------------------------------------- the look
COLORS = {"amber": "236,149,28", "teal": "94,234,212", "violet": "139,140,255",
          "coral": "244,105,79", "mint": "110,231,183", "gold": "233,210,122"}
HEX = {"amber": "#EC951C", "teal": "#5EEAD4", "violet": "#8B8CFF", "coral": "#F4694F", "mint": "#6EE7B7", "gold": "#E9D27A"}

ICON = {
 "lock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 "unlock": '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 7.6-1.7"/>',
 "tree": '<circle cx="12" cy="5" r="2.5"/><circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M12 7.5v4M12 11.5H6v5M12 11.5h6v5"/>',
 "shuffle": '<path d="M3 7h4l10 10h4M3 17h4l3-3M14 10l3-3h4"/><path d="M18 4l3 3-3 3M18 14l3 3-3 3"/>',
 "layers": '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
 "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
 "x": '<path d="M6 6l12 12M18 6L6 18"/>',
 "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>',
 "bell": '<path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 2h-15z"/><path d="M10 21a2 2 0 0 0 4 0"/>',
 "code": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4"/>',
 "box": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
 "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
 "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3M14 9l2 2"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/>',
 "terminal": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M7 10l3 2-3 2M12 15h5"/>',
 "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 "file": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/>',
 "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
 "db": '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 "client": '<rect x="4" y="4" width="16" height="12" rx="2"/><path d="M9 20h6M12 16v4"/>',
 "cloud": '<path d="M7 18a4 4 0 0 1-.5-8 5.5 5.5 0 0 1 10.6 1.2A3.4 3.4 0 0 1 17 18z"/>',
 "arrows": '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
 "chart": '<path d="M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6"/>',
 "list": '<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>',
 "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 1-1 1.7M12 17h.01"/>',
}


def ic(name, size=20, sw=1.7):
    return (f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')


COMMON_CSS = """
#root{position:absolute;inset:0;font-family:'Inter',sans-serif;color:#EDE8E3}
.stage{position:absolute;inset:0}
.glow{position:absolute;border-radius:50%;filter:blur(70px);background:rgba(var(--acc-rgb),.10)}
.eb{position:absolute;left:58px;top:96px;display:flex;align-items:center;gap:12px;font:700 13px 'JetBrains Mono',monospace;letter-spacing:.3em;text-transform:uppercase;color:var(--acc);white-space:nowrap}
.eb i{display:block;width:28px;height:2px;background:var(--acc)}
.eb b{font-weight:700}
.big{position:absolute;left:58px;font-family:'Archivo Black',sans-serif;color:#EDE8E3;text-transform:uppercase;line-height:.95;letter-spacing:-1px;white-space:nowrap}
.big .a{color:var(--acc)}
.card{position:absolute;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.38);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),#07090a 42%);overflow:hidden}
.card.dim{border-color:rgba(255,255,255,.12);background:#07090a}
.hd{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border-bottom:1px solid rgba(var(--acc-rgb),.22);font:700 15px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase}
.hd span{display:flex;align-items:center;gap:8px;color:#EDE8E3}
.hd em{font-style:normal;font-weight:600;font-size:11px;letter-spacing:.2em;color:#8c867f}
.lab{font:700 11px 'JetBrains Mono',monospace;letter-spacing:.28em;text-transform:uppercase;color:#7d7871}
.row{display:flex;align-items:center;justify-content:space-between;border:1px solid rgba(255,255,255,.11);border-radius:10px;padding:0 16px;background:rgba(255,255,255,.025);font:500 17px 'JetBrains Mono',monospace;color:#EDE8E3;white-space:nowrap}
.row.hot{border-color:rgba(var(--acc-rgb),.7);background:rgba(var(--acc-rgb),.09)}
.row.bad{border-color:rgba(244,105,79,.65);background:rgba(244,105,79,.08)}
.row.ok{border-color:rgba(110,231,183,.6);background:rgba(110,231,183,.07)}
.chip{--c:var(--acc-rgb);display:inline-flex;align-items:center;gap:6px;border:1px solid rgba(var(--c),.55);color:rgb(var(--c));background:rgba(var(--c),.1);border-radius:7px;padding:4px 9px;font:700 11px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;white-space:nowrap}
.chip.red{--c:244,105,79}.chip.mint{--c:110,231,183}.chip.teal{--c:94,234,212}.chip.violet{--c:139,140,255}.chip.gold{--c:233,210,122}.chip.amber{--c:236,149,28}
.chip.mute{--c:140,134,127}
.pill{display:inline-flex;align-items:center;justify-content:center;border:1px solid rgba(255,255,255,.14);border-radius:9px;background:rgba(255,255,255,.03);font:600 16px 'JetBrains Mono',monospace;color:#EDE8E3;white-space:nowrap}
.code{font:500 17px/1.55 'JetBrains Mono',monospace;color:#C9C4BE;white-space:pre}
.code .kw{color:#EC951C}.code .fn{color:#5EEAD4}.code .st{color:#6EE7B7}.code .cm{color:#6F6B66}.code .nm{color:#8B8CFF}.code .rd{color:#F4694F}
.code .cl{display:block;margin:0 -20px;padding:0 20px;min-height:1.75em}
.ic{flex:none}
.ln{fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1}
.ah{stroke:none}
.sticker{position:absolute;display:flex;align-items:center;gap:10px;padding:11px 16px;border:2px solid #EC951C;border-radius:14px;color:#EC951C;font:700 15px 'JetBrains Mono',monospace;letter-spacing:.2em;background:rgba(236,149,28,.07);white-space:nowrap}
.sticker em{width:26px;height:26px;border-radius:50%;background:#EC951C;color:#040603;display:grid;place-items:center;font:900 14px 'Inter',sans-serif;font-style:normal;letter-spacing:0}
.icon-sq{display:grid;place-items:center;width:44px;height:44px;border-radius:12px;border:1px solid rgba(var(--c),.5);background:rgba(var(--c),.1);color:rgb(var(--c))}
/* ---- iclib blocks */
.tm{padding:14px 18px;font:500 15px 'JetBrains Mono',monospace;color:#C9C4BE;white-space:pre}
.tm .tl{display:block;min-height:26px;line-height:26px}
.tm .pr{color:var(--acc)}.tm .ok{color:#6EE7B7}.tm .er{color:#F4694F}.tm .dm{color:#6F6B66}
.tm .ty{display:inline-block;vertical-align:top;color:#EDE8E3}
.kv{font:500 13.5px 'JetBrains Mono',monospace;line-height:24px;color:#C9C4BE;white-space:pre}
.kv b{color:#8c867f;font-weight:500}
.mth{font:800 13px 'JetBrains Mono',monospace;letter-spacing:.12em;padding:5px 10px;border-radius:7px;background:rgba(var(--acc-rgb),.16);color:var(--acc);border:1px solid rgba(var(--acc-rgb),.5)}
.node{position:absolute;border-radius:14px;border:1px solid rgba(var(--acc-rgb),.45);background:linear-gradient(180deg,rgba(var(--acc-rgb),.1),#07090a 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;color:#EDE8E3}
.node b{font:700 14px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase}
.node small{font:500 11.5px 'JetBrains Mono',monospace;color:#8c867f}
.node svg{color:var(--acc)}
.pk{position:absolute;width:12px;height:12px;border-radius:50%;background:var(--acc);box-shadow:0 0 14px rgba(var(--acc-rgb),.9)}
.pk.red{background:#F4694F;box-shadow:0 0 14px rgba(244,105,79,.9)}
.sq-a{position:absolute;display:flex;align-items:center;justify-content:center;height:42px;border-radius:10px;border:1px solid rgba(var(--acc-rgb),.5);background:rgba(var(--acc-rgb),.1);font:700 13px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:#EDE8E3}
.lf{stroke:rgba(255,255,255,.18);stroke-width:1.2;stroke-dasharray:3 5;fill:none}
.sq-l{position:absolute;text-align:center;font:600 12.5px 'JetBrains Mono',monospace;color:#C9C4BE;white-space:nowrap}
.nb{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--c,#EC951C);color:#040603;font:800 11px 'Inter',sans-serif;margin-right:6px;vertical-align:1px}
.df{display:flex;align-items:center;min-height:28px;margin:0 -2px;padding:0 10px 0 0;font:500 14.5px 'JetBrains Mono',monospace;white-space:pre;border-radius:6px}
.df s{display:inline-block;width:26px;flex:none;text-align:center;text-decoration:none;font-weight:800}
.df.add s{color:#6EE7B7}.df.del s{color:#F4694F}.df.ctx s{color:#4a4743}
.ft{display:flex;align-items:center;gap:9px;height:36px;border-radius:8px;padding-right:10px;font:500 15px 'JetBrains Mono',monospace;color:#C9C4BE;white-space:nowrap}
.ft.dir{color:#EDE8E3;font-weight:700}
.ft.hot{background:rgba(var(--acc-rgb),.12);color:#EDE8E3}
.ft .nt{margin-left:auto}
.cmp{display:flex;align-items:center;height:54px;border-top:1px solid rgba(255,255,255,.07);padding:0 18px;font:500 15px 'Inter',sans-serif;color:#C9C4BE}
.cmp .c1{flex:1}.cmp .c2,.cmp .c3{width:136px;text-align:center;font:600 13px 'JetBrains Mono',monospace;display:flex;justify-content:center}
.cmp .c2{color:var(--a)}.cmp .c3{color:var(--b)}
.mn{font:400 104px/1 'Archivo Black',sans-serif;letter-spacing:-2px;color:#EDE8E3}
.mu{font:700 22px 'JetBrains Mono',monospace;color:var(--acc);letter-spacing:.1em}
.mbar{height:6px;border-radius:3px;background:rgba(255,255,255,.1);overflow:hidden}
.mbar i{display:block;height:100%;background:var(--acc);transform-origin:left center}
.bar{position:absolute;bottom:0;border-radius:6px 6px 0 0;transform-origin:bottom center}
.bv{position:absolute;text-align:center;font:700 13px 'JetBrains Mono',monospace;color:#EDE8E3}
.bl{position:absolute;text-align:center;font:600 11.5px 'JetBrains Mono',monospace;letter-spacing:.08em;color:#8c867f;text-transform:uppercase}
.stp{display:flex;flex-direction:column;gap:9px}
.stp .sg{display:flex;gap:6px}
.stp .sg span{flex:1;height:5px;border-radius:3px;background:rgba(255,255,255,.12);overflow:hidden}
.stp .sg i{display:block;height:100%;background:var(--acc);transform-origin:left center}
.qo{display:flex;align-items:center;gap:14px;height:56px;border:1px solid rgba(255,255,255,.13);border-radius:12px;padding:0 16px;background:rgba(255,255,255,.03);font:500 16px 'Inter',sans-serif;color:#EDE8E3}
.qo .qb{display:grid;place-items:center;width:30px;height:30px;border-radius:9px;border:1px solid rgba(255,255,255,.25);font:800 13px 'JetBrains Mono',monospace;color:#C9C4BE}
"""

PRELUDE = """
const P="$P";
const Q=s=>s.split(",").map(x=>"#"+P+"-stage "+x.trim()).join(",");
const QA=s=>gsap.utils.toArray(Q(s));
const tl=gsap.timeline({paused:true});
const R=(s,at,o)=>{o=o||{};tl.fromTo(s,{autoAlpha:0,y:o.y===undefined?14:o.y,x:o.x||0,scale:o.s||1},{autoAlpha:1,y:0,x:0,scale:1,duration:o.d||.5,ease:o.e||"power3.out",stagger:o.g||0},at)};
const D=(s,at,d)=>tl.fromTo(s,{strokeDashoffset:1},{strokeDashoffset:0,duration:d||.6,ease:"power2.inOut"},at);
const EB=(at)=>{tl.fromTo(Q(".eb i"),{scaleX:0},{scaleX:1,duration:.35,ease:"power3.out",transformOrigin:"left center"},at);tl.fromTo(Q(".eb b"),{autoAlpha:0,x:-8},{autoAlpha:1,x:0,duration:.4,ease:"power3.out"},at+.1)};
const ST=(s,at)=>tl.fromTo(s,{autoAlpha:0,scale:.55,rotation:-16},{autoAlpha:1,scale:1,rotation:-8,duration:.55,ease:"back.out(2.2)"},at);
const OUT=(d)=>tl.to("#"+P+"-stage",{autoAlpha:0,y:-20,duration:.28,ease:"power2.in"},d-.3);
const SET=(s,at,props,d)=>tl.to(s,Object.assign({duration:d||.3,ease:"power2.out"},props),at);
const CL=(sel,times,rgb)=>{const els=document.querySelectorAll(sel);times.forEach((t,i)=>{const e=els[i];if(!e)return;tl.fromTo(e,{autoAlpha:0,x:-12,clipPath:"inset(0 100% 0 0)"},{autoAlpha:1,x:0,clipPath:"inset(0 0% 0 0)",duration:.42,ease:"power2.out"},t);tl.fromTo(e,{backgroundColor:"rgba("+rgb+",.2)"},{backgroundColor:"rgba("+rgb+",0)",duration:.9,ease:"power1.out",immediateRender:false},t)})};
const CLC=(sel,times,rgbs,ends)=>{const els=document.querySelectorAll(sel);times.forEach((t,i)=>{const e=els[i];if(!e)return;const c=rgbs[i]||"236,149,28",en=ends?ends[i]:0;tl.fromTo(e,{autoAlpha:0,x:-12,clipPath:"inset(0 100% 0 0)"},{autoAlpha:1,x:0,clipPath:"inset(0 0% 0 0)",duration:.42,ease:"power2.out"},t);tl.fromTo(e,{backgroundColor:"rgba("+c+",.32)"},{backgroundColor:"rgba("+c+","+en+")",duration:.9,ease:"power1.out",immediateRender:false},t)})};
const TY=(el,t,n,d)=>tl.fromTo(el,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:d,ease:"steps("+n+")"},t);
const CNT=(sel,to,t,d,dec,pre,suf)=>{const el=document.querySelector(Q(sel));const o={v:0};const f=v=>pre+v.toLocaleString("en-US",{minimumFractionDigits:dec,maximumFractionDigits:dec})+suf;el.textContent=f(0);tl.to(o,{v:to,duration:d,ease:"power2.out",onUpdate:()=>{el.textContent=f(o.v)}},t)};
const PK=(el,dx,dy,t,d)=>{tl.fromTo(el,{autoAlpha:0,x:0,y:0},{autoAlpha:1,duration:.12},t);tl.to(el,{x:dx,y:dy,duration:d,ease:"none"},t+.1);tl.to(el,{autoAlpha:0,duration:.12},t+.1+d)};
"""


def eyebrow(label):
    return f'<div class="eb"><i></i><b>{label}</b></div>'


def card(x, y, w, h, title, tag, body="", cls="", icon="code", acc=None, id_=""):
    idattr = f' id="{id_}"' if id_ else ""
    st = f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;"
    if acc:
        st += f"--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]};"
    return (f'<div class="card {cls}"{idattr} style="{st}"><div class="hd"><span>{ic(icon,17)}{title}</span><em>{tag}</em></div>{body}</div>')


def scene_file(sid, acc, body, js, dur, last=False, extra_css="", h=560, base_css=None, glow=True):
    """Write compositions/<sid>.html. `h` is the content height (y 96 to bottom) used only to
    centre the scene in safe-zone mode."""
    css = (COMMON_CSS if base_css is None else base_css) + extra_css
    if SAFE:
        s = min(1.0, (SAFE_X1 - SAFE_X0) / 604, (SAFE_Y1 - SAFE_Y0) / h)
        ty = 96 + max(0, ((SAFE_Y1 - SAFE_Y0) - h * s) / 2)
        wrap = f"transform-origin:58px 96px;transform:translate({SAFE_X0-58}px,{ty:.0f}px) scale({s:.3f})"
        off = ty
    else:
        off = OFFSET.get(sid, max(0, int((880 - h) / 2) - 60))
        wrap = f"transform:translateY({off}px)"
    stage = (f'<div class="stage" id="{sid}-stage" style="--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">'
             + (f'<div class="glow" data-layout-allow-overflow style="left:-160px;top:{120+off:.0f}px;width:560px;height:560px"></div>' if glow else '') +
             f'<div class="cnt" style="position:absolute;inset:0;{wrap}">{body}</div></div>')
    script = Template(PRELUDE + js + ("" if last else f"\nOUT({dur});") + f'\nwindow.__timelines["{sid}"]=tl;').safe_substitute(P=sid)
    html = (f'<template>\n<style>\n{css}\n</style>\n'
            f'<div id="root" data-composition-id="{sid}" data-width="720" data-height="1280">\n{stage}\n</div>\n'
            f'<script>\n{script}\n</script>\n</template>\n')
    with open(os.path.join(COMP, f"{sid}.html"), "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- code blocks
def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

_STR = re.compile(r'("[^"]*"|\'[^\']*\')')
_TOK = re.compile(r'(?P<dec>^\s*@\w+)|(?P<def>\bdef\b)(?P<sp>\s+)(?P<fn>\w+)|(?P<kw>\b(?:return|import|from|raise|except|class|as|in|if|else|with|True|False|None)\b)|(?P<num>\b\d+\b)')


def _plain(part):
    out, pos = [], 0
    for m in _TOK.finditer(part):
        out.append(_esc(part[pos:m.start()]))
        if m.group("dec"):
            out.append(f'<span class="kw">{_esc(m.group("dec"))}</span>')
        elif m.group("def"):
            out.append(f'<span class="kw">def</span>{m.group("sp")}<span class="fn">{_esc(m.group("fn"))}</span>')
        elif m.group("kw"):
            out.append(f'<span class="kw">{m.group("kw")}</span>')
        else:
            out.append(f'<span class="nm">{m.group("num")}</span>')
        pos = m.end()
    out.append(_esc(part[pos:]))
    return "".join(out)


def hl(line):
    if line.strip().startswith("#"):
        return f'<span class="cm">{_esc(line)}</span>'
    if line.startswith("$ "):
        return f'<span class="cm">$</span> {_esc(line[2:])}'
    out = []
    for part in _STR.split(line):
        if part and _STR.fullmatch(part):
            out.append(f'<span class="st">{_esc(part)}</span>')
        else:
            out.append(_plain(part))
    return "".join(out)


class Raw(str):
    """a code line that is already HTML"""


def codeblock(lines, cls, fs=14.5, pad="16px 20px", lh=1.75):
    spans = "".join(f'<span class="cl">{l if isinstance(l, Raw) else hl(l)}</span>' for l in lines)
    return f'<div class="code {cls}" style="padding:{pad};font-size:{fs}px;line-height:{lh}">{spans}</div>'


def CLJ(L, sel, times, rgb="236,149,28"):
    """JS for a line-by-line reveal of `sel .cl` lines at `times`, with a tick sound per line"""
    for t in times:
        K(L, t, "tick")
    return f'CL(Q("{sel}"),{json.dumps([round(t,2) for t in times])},"{rgb}");\n'


# ================================================================ blocks
class Blk:
    """a block: html + js + its height in px"""
    def __init__(self, html, js, h):
        self.html, self.js, self.h = html, js, h


def S(sid, acc, dur, blocks, label=None, last=False, h=None, extra_js="", extra_css=""):
    """Compose blocks into a scene: eyebrow + blocks. `h` defaults to the lowest block bottom."""
    body = eyebrow(label) if label else ""
    js = "EB(0.1);\n" if label else ""
    for b in blocks:
        body += b.html
        js += b.js
    scene_file(sid, acc, body, js + extra_js, dur, last=last, extra_css=extra_css, h=h or 560)


def _q(sel):
    return f'Q("{sel}")'


def _tick(L, t, kind="tick"):
    if L is not None:
        K(L, t, kind)


def terminal(uid, x, y, w, lines, times, acc="teal", title="TERMINAL", tag="ZSH", L=None, type_speed=0.035):
    """lines: [(kind, text)] kind = cmd (typed) | out | ok | err | dim. times: one per line."""
    h = 48 + 28 + 26 * len(lines)
    rows = []
    js = ""
    ti = 0
    for i, (k, t) in enumerate(lines):
        if k == "cmd":
            rows.append(f'<span class="tl {uid}-l"><span class="pr">$</span> <span class="ty {uid}-t">{_esc(t)}</span></span>')
            n = max(1, len(t))
            dur = min(n * type_speed, 1.8)
            js += (f'R(QA(".{uid}-l")[{i}],{times[i]},{{y:6,d:.15}});'
                   f'TY(QA(".{uid}-t")[{ti}],{times[i]+0.1:.2f},{n},{dur:.2f});\n')
            ti += 1
            _tick(L, times[i])
        else:
            cls = {"out": "", "ok": "ok", "err": "er", "dim": "dm"}[k]
            rows.append(f'<span class="tl {uid}-l {cls}">{_esc(t)}</span>')
            js += f'R(QA(".{uid}-l")[{i}],{times[i]},{{y:6,d:.2}});\n'
            _tick(L, times[i], "error" if k == "err" else ("success" if k == "ok" else "tick"))
    body = f'<div class="tm">{"".join(rows)}</div>'
    html = card(x, y, w, h, title, tag, body, cls=uid, icon="terminal", acc=acc)
    js = f'R(Q(".{uid}"),{max(0, times[0]-0.25):.2f},{{}});\n' + js
    return Blk(html, js, h)


def request_response(uid, x, y, w, method, url, headers, body_lines, status, times, acc="violet", L=None):
    """HTTP exchange: a request card (method chip, URL, headers, JSON body) and a response card.
    status = (code, text, kind) kind in ok|bad.  times = [t_request, t_response]."""
    nh, nb = len(headers), len(body_lines)
    hr = 48 + 62 + 24 * nh + (14 + 26 * nb if nb else 0) + 16
    hs = 48 + 64 + (14 + 26 * 0)
    req_body = (f'<div style="display:flex;align-items:center;gap:12px;padding:16px 18px 6px"><span class="mth">{_esc(method)}</span>'
                f'<span style="font:600 16px \'JetBrains Mono\',monospace;color:#EDE8E3">{_esc(url)}</span></div>'
                f'<div class="kv" style="padding:6px 18px 0">'
                + "".join(f'<span class="{uid}-h" style="display:block"><b>{_esc(k)}:</b> {_esc(v)}</span>' for k, v in headers)
                + '</div>')
    if nb:
        req_body += codeblock(body_lines, uid + "-b", fs=14, pad="10px 18px 6px", lh=1.7)
    code, text, kind = status
    chip_cls = "mint" if kind == "ok" else "red"
    resp_body = (f'<div style="display:flex;align-items:center;gap:12px;padding:16px 18px">'
                 f'<span class="chip {chip_cls}" style="font-size:14px;padding:6px 12px">{ic("check" if kind=="ok" else "x",14)}{code} {_esc(text)}</span></div>')
    y2 = y + hr + 18
    html = (card(x, y, w, hr, "REQUEST", "HTTP", req_body, cls=uid + "-rq", icon="arrows", acc=acc)
            + card(x, y2, w, hs, "RESPONSE", "HTTP", resp_body, cls=uid + "-rs", icon="check" if kind == "ok" else "x",
                   acc="mint" if kind == "ok" else "coral"))
    t0, t1 = times
    js = f'R(Q(".{uid}-rq"),{t0},{{}});\n'
    for i in range(nh):
        js += f'R(QA(".{uid}-h")[{i}],{t0+0.25+0.18*i:.2f},{{y:4,x:-8,d:.3}});\n'
        _tick(L, t0 + 0.25 + 0.18 * i)
    if nb:
        ts = [round(t0 + 0.4 + 0.18 * nh + 0.25 * i, 2) for i in range(nb)]
        js += CLJ(L, f".{uid}-b .cl", ts, COLORS[acc]) if L is not None else f'CL(Q(".{uid}-b .cl"),{json.dumps(ts)},"{COLORS[acc]}");\n'
    js += f'R(Q(".{uid}-rs"),{t1},{{}});\n'
    _tick(L, t1, "success" if kind == "ok" else "error")
    return Blk(html, js, hr + 18 + hs)


def architecture(uid, x, y, nodes, edges, node_t, edge_t, packets=None, nw=150, nh=100, gx=64, gy=64, acc="teal", L=None):
    """nodes: [(id, label, sub, icon, col, row)]; edges: [(a, b, label, kind)] (same row or same column);
    node_t / edge_t: reveal times (one per node / edge); packets: {edge_index: [times]}."""
    pos = {}
    for (nid, label, sub, icon, col, row) in nodes:
        pos[nid] = (x + col * (nw + gx), y + row * (nh + gy))
    cols = max(n[4] for n in nodes) + 1
    rows = max(n[5] for n in nodes) + 1
    W, H = cols * nw + (cols - 1) * gx, rows * nh + (rows - 1) * gy
    html, js = "", ""
    for i, (nid, label, sub, icon, col, row) in enumerate(nodes):
        nx, ny = pos[nid]
        html += (f'<div class="node {uid}-n" style="left:{nx}px;top:{ny}px;width:{nw}px;height:{nh}px">{ic(icon,26)}'
                 f'<b>{_esc(label)}</b><small>{_esc(sub)}</small></div>')
        js += f'R(QA(".{uid}-n")[{i}],{node_t[i]},{{y:10,s:.92}});\n'
        _tick(L, node_t[i], "pop")
    svg, lbls, pkd = "", "", ""
    for j, (a, b, label, kind) in enumerate(edges):
        ax, ay = pos[a]; bx, by = pos[b]
        col = HEX["coral"] if kind == "err" else HEX[acc]
        if ay == by:
            if bx > ax: x0, y0, x1, y1 = ax + nw + 6, ay + nh / 2, bx - 6, by + nh / 2
            else: x0, y0, x1, y1 = ax - 6, ay + nh / 2, bx + nw + 6, by + nh / 2
        else:
            if by > ay: x0, y0, x1, y1 = ax + nw / 2, ay + nh + 6, bx + nw / 2, by - 6
            else: x0, y0, x1, y1 = ax + nw / 2, ay - 6, bx + nw / 2, by + nh + 6
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        bxh, byh = x1 - 11 * ux, y1 - 11 * uy
        px, py = -uy, ux
        head = f"M{x1:.1f} {y1:.1f} L{bxh+6*px:.1f} {byh+6*py:.1f} L{bxh-6*px:.1f} {byh-6*py:.1f}z"
        svg += (f'<path class="ln {uid}-e" pathLength="1" d="M{x0:.1f} {y0:.1f} L{x1-8*ux:.1f} {y1-8*uy:.1f}" stroke="{col}"/>'
                f'<path class="ah {uid}-a" d="{head}" fill="{col}"/>')
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if label:
            if ay == by:
                lbls += f'<div class="lab {uid}-lb" style="position:absolute;left:{mx-60:.0f}px;top:{my-22:.0f}px;width:120px;text-align:center;font-size:10px;color:{col}">{_esc(label)}</div>'
            else:
                lbls += f'<div class="lab {uid}-lb" style="position:absolute;left:{mx+10:.0f}px;top:{my-7:.0f}px;font-size:10px;color:{col}">{_esc(label)}</div>'
        js += (f'D(QA(".{uid}-e")[{j}],{edge_t[j]},.4);R(QA(".{uid}-a")[{j}],{edge_t[j]+0.3:.2f},{{y:0,d:.15}});\n')
        if label:
            js += f'R(QA(".{uid}-lb")[{j}],{edge_t[j]+0.1:.2f},{{y:0,d:.3}});\n'
        for k, tp in enumerate((packets or {}).get(j, [])):
            cls = "pk red" if kind == "err" else "pk"
            pkd += f'<div class="{cls} {uid}-pk{j}" style="left:{x0-6:.0f}px;top:{y0-6:.0f}px"></div>'
            js += f'PK(QA(".{uid}-pk{j}")[{k}],{dx:.0f},{dy:.0f},{tp},{max(.5, ln/260):.2f});\n'
            _tick(L, tp, "tick")
    html += (f'<svg style="position:absolute;left:0;top:0" width="720" height="{int(y+H+30)}" viewBox="0 0 720 {int(y+H+30)}">{svg}</svg>'
             + lbls + pkd)
    html = f'<div style="--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">{html}</div>'
    return Blk(html, js, H)


def sequence(uid, x, y, w, actors, messages, actor_t, msg_t, acc="violet", L=None, pitch=58):
    """actors: [name]; messages: [(from_idx, to_idx, label, kind)] kind '' | ok | err.
    Arrows draw in order with numbered badges."""
    n = len(actors)
    cw = w / n
    cx = lambda i: x + cw * (i + 0.5)
    top = y + 52
    H = 52 + 30 + pitch * len(messages) + 10
    html, js, svg = "", "", ""
    for i, name in enumerate(actors):
        html += f'<div class="sq-a {uid}-ac" style="left:{cx(i)-cw/2+6:.0f}px;top:{y}px;width:{cw-12:.0f}px">{_esc(name)}</div>'
        svg += f'<path class="lf {uid}-lf" d="M{cx(i):.0f} {top} V {y+H}"/>'
    js += f'R(QA(".{uid}-ac"),{actor_t},{{y:8,g:.1,d:.4}});R(QA(".{uid}-lf"),{actor_t+0.2:.2f},{{y:0,d:.5}});\n'
    _tick(L, actor_t, "pop")
    for j, (a, b, label, kind) in enumerate(messages):
        col = HEX["coral"] if kind == "err" else (HEX["mint"] if kind == "ok" else HEX[acc])
        cc = col.lstrip("#")
        yy = top + 30 + pitch * j + 18
        d = 1 if cx(b) > cx(a) else -1
        x0, x1 = cx(a) + 4 * d, cx(b) - 4 * d
        svg += (f'<path class="ln {uid}-m" pathLength="1" d="M{x0:.1f} {yy} L{x1-8*d:.1f} {yy}" stroke="{col}"/>'
                f'<path class="ah {uid}-h" d="M{x1:.1f} {yy} l{-10*d} -6 l0 12z" fill="{col}"/>')
        lx = min(x0, x1)
        html += (f'<div class="sq-l {uid}-t" style="left:{lx:.0f}px;top:{yy-26}px;width:{abs(x1-x0):.0f}px;--c:{col}">'
                 f'<span class="nb">{j+1}</span>{_esc(label)}</div>')
        js += (f'D(QA(".{uid}-m")[{j}],{msg_t[j]},.4);R(QA(".{uid}-h")[{j}],{msg_t[j]+0.3:.2f},{{y:0,d:.15}});'
               f'R(QA(".{uid}-t")[{j}],{msg_t[j]},{{y:4,d:.3}});\n')
        _tick(L, msg_t[j], "error" if kind == "err" else ("success" if kind == "ok" else "pop"))
    html += f'<svg style="position:absolute;left:0;top:0" width="720" height="{int(y+H+20)}" viewBox="0 0 720 {int(y+H+20)}">{svg}</svg>'
    html = f'<div style="--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">{html}</div>'
    return Blk(html, js, H)


def diff(uid, x, y, w, lines, times, title="DIFF", tag="BEFORE / AFTER", acc="amber", L=None):
    """lines: [(op, text)] op '+', '-' or ' '."""
    h = 48 + 24 + 28 * len(lines)
    rows = ""
    rgbs, ends = [], []
    for op, t in lines:
        cls = {"+": "add", "-": "del", " ": "ctx"}[op]
        sign = {"+": "+", "-": "−", " ": "·"}[op]
        rows += f'<span class="df {cls} {uid}-d"><s>{sign}</s><span>{hl(t)}</span></span>'
        rgbs.append({"+": COLORS["mint"], "-": COLORS["coral"], " ": "140,134,127"}[op])
        ends.append({"+": .09, "-": .1, " ": 0}[op])
    body = f'<div class="code" style="padding:12px 16px">{rows}</div>'
    html = card(x, y, w, h, title, tag, body, cls=uid, icon="shuffle", acc=acc)
    for i, t in enumerate(times):
        _tick(L, t, "error" if lines[i][0] == "-" else ("success" if lines[i][0] == "+" else "tick"))
    js = (f'R(Q(".{uid}"),{max(0,times[0]-0.25):.2f},{{}});\n'
          f'CLC(Q(".{uid}-d"),{json.dumps([round(t,2) for t in times])},{json.dumps(rgbs)},{json.dumps(ends)});\n')
    return Blk(html, js, h)


def filetree(uid, x, y, w, items, times, title="PROJECT", tag="FILES", acc="teal", L=None):
    """items: [(depth, name, kind, note, hot)] kind dir|file. Each row appears at its time."""
    h = 48 + 20 + 36 * len(items)
    rows = ""
    for (d, name, kind, note, hot) in items:
        icon = ic("folder" if kind == "dir" else "file", 18)
        nt = f'<span class="chip nt">{_esc(note)}</span>' if note else ""
        rows += (f'<div class="ft {kind} {"hot" if hot else ""} {uid}-i" style="padding-left:{10+d*24}px">'
                 f'<span style="color:{"var(--acc)" if kind=="dir" else "#8c867f"};display:flex">{icon}</span>{_esc(name)}{nt}</div>')
    html = card(x, y, w, h, title, tag, f'<div style="padding:10px 10px">{rows}</div>', cls=uid, icon="folder", acc=acc)
    js = f'R(Q(".{uid}"),{max(0,times[0]-0.25):.2f},{{}});\n'
    for i, t in enumerate(times):
        js += f'R(QA(".{uid}-i")[{i}],{t},{{x:-14,y:0,d:.35}});\n'
        _tick(L, t, "tick")
    return Blk(html, js, h)


def compare_table(uid, x, y, w, col_a, col_b, rows, times, acc_a="coral", acc_b="mint", title="COMPARE", tag="X VS Y", L=None):
    """rows: [(label, a, b)] with a / b = True | False | short string. times: [header, row1, row2, ...]."""
    h = 48 + 52 + 54 * len(rows) + 4
    def cell(v):
        if v is True: return f'<span style="color:#6EE7B7">{ic("check",20,2)}</span>'
        if v is False: return f'<span style="color:#F4694F">{ic("x",20,2)}</span>'
        return _esc(str(v))
    head = (f'<div class="cmp {uid}-hd" style="height:52px;border-top:0"><span class="c1 lab">{_esc(title)}</span>'
            f'<span class="c2 chip" style="--c:{COLORS[acc_a]};justify-content:center;margin:0 8px">{_esc(col_a)}</span>'
            f'<span class="c3 chip" style="--c:{COLORS[acc_b]};justify-content:center;margin:0 8px">{_esc(col_b)}</span></div>')
    body = head
    for (label, a, b) in rows:
        body += f'<div class="cmp {uid}-r"><span class="c1">{_esc(label)}</span><span class="c2">{cell(a)}</span><span class="c3">{cell(b)}</span></div>'
    html = (f'<div style="--a:{HEX[acc_a]};--b:{HEX[acc_b]}">' + card(x, y, w, h, title, tag, body, cls=uid, icon="list", acc="amber") + '</div>')
    js = f'R(Q(".{uid}"),{times[0]},{{}});R(Q(".{uid}-hd"),{times[0]+0.15:.2f},{{y:6,d:.3}});\n'
    for i in range(len(rows)):
        js += f'R(QA(".{uid}-r")[{i}],{times[i+1]},{{y:8,d:.35}});\n'
        _tick(L, times[i + 1], "tick")
    return Blk(html, js, h)


def metric(uid, x, y, w, value, label, unit="", prefix="", decimals=0, t=0.3, dur=1.4, acc="amber", sub="", pct=None, L=None):
    """One big number that counts up. pct (0..1) adds a progress bar that fills with it."""
    start = f"{prefix}0"
    bar = f'<div class="mbar {uid}-b" style="margin-top:18px"><i style="width:{int((pct or 0)*100)}%"></i></div>' if pct is not None else ""
    subh = f'<div style="font:500 17px Inter;color:#9b958e;margin-top:14px" class="{uid}-s">{_esc(sub)}</div>' if sub else ""
    html = (f'<div class="{uid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">'
            f'<div class="lab" style="color:{HEX[acc]}">{_esc(label)}</div>'
            f'<div style="display:flex;align-items:baseline;gap:12px;margin-top:10px"><span class="mn {uid}-n">{start}</span>'
            f'<span class="mu">{_esc(unit)}</span></div>{bar}{subh}</div>')
    h = 14 + 10 + 104 + (24 if pct is not None else 0) + (40 if sub else 0)
    js = (f'R(Q(".{uid}"),{max(0,t-0.2):.2f},{{}});CNT(".{uid}-n",{value},{t},{dur},{decimals},{json.dumps(prefix)},{json.dumps(unit and "")});\n')
    if pct is not None:
        js += f'tl.fromTo(Q(".{uid}-b i"),{{scaleX:0}},{{scaleX:1,duration:{dur},ease:"power2.out"}},{t});\n'
    if sub:
        js += f'R(Q(".{uid}-s"),{t+dur*0.6:.2f},{{y:6,d:.4}});\n'
    _tick(L, t, "pop")
    return Blk(html, js, h)


def chart(uid, x, y, w, labels, values, times, kind="bar", acc="teal", colors=None, title="CHART", tag="", fmt="{v}", L=None, ch=190):
    """kind 'bar': bars grow in at times[i]. kind 'line': the line draws from times[0] over times[1]-times[0]."""
    h = 48 + ch + 70
    n = len(values)
    pad = 26
    cw = w - 2 * pad
    mx = max(values) * 1.12
    inner = ""
    js = ""
    if kind == "bar":
        slot = cw / n
        bw = min(70, slot * 0.58)
        for i, (lab, v) in enumerate(zip(labels, values)):
            col = HEX[(colors[i] if colors else acc)]
            bh = ch * v / mx
            bx = pad + slot * i + (slot - bw) / 2
            inner += (f'<div class="bar {uid}-bar" style="left:{bx:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;top:{18+ch-bh:.0f}px;bottom:auto;background:{col}"></div>'
                      f'<div class="bv {uid}-bv" style="left:{bx-10:.0f}px;width:{bw+20:.0f}px;top:{18+ch-bh-22:.0f}px">{_esc(fmt.format(v=v))}</div>'
                      f'<div class="bl" style="left:{bx-14:.0f}px;width:{bw+28:.0f}px;top:{18+ch+10}px">{_esc(lab)}</div>')
            js += (f'tl.fromTo(QA(".{uid}-bar")[{i}],{{scaleY:0}},{{scaleY:1,duration:.7,ease:"power3.out"}},{times[i]});'
                   f'R(QA(".{uid}-bv")[{i}],{times[i]+0.45:.2f},{{y:6,d:.3}});\n')
            _tick(L, times[i], "pop")
    else:
        pts = []
        for i, v in enumerate(values):
            px = pad + cw * i / (n - 1)
            py = 18 + ch - ch * v / mx
            pts.append((px, py))
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        col = HEX[acc]
        inner += (f'<svg style="position:absolute;left:0;top:0" width="{w}" height="{h-48}" viewBox="0 0 {w} {h-48}">'
                  f'<path class="ln {uid}-ln" pathLength="1" d="{d}" stroke="{col}" style="stroke-width:3"/>'
                  + "".join(f'<circle class="{uid}-dt" cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{col}"/>' for px, py in pts) + '</svg>')
        for i, (lab, (px, py)) in enumerate(zip(labels, pts)):
            inner += f'<div class="bl" style="left:{px-30:.0f}px;width:60px;top:{18+ch+10}px">{_esc(lab)}</div>'
            inner += f'<div class="bv {uid}-bv" style="left:{px-30:.0f}px;width:60px;top:{py-26:.0f}px">{_esc(fmt.format(v=values[i]))}</div>'
        span = max(0.6, times[-1] - times[0]) if len(times) > 1 else 1.2
        js += f'D(Q(".{uid}-ln"),{times[0]},{span:.2f});\n'
        for i in range(n):
            tt = times[0] + span * i / (n - 1)
            js += f'R(QA(".{uid}-dt")[{i}],{tt:.2f},{{y:0,s:.2,d:.25}});R(QA(".{uid}-bv")[{i}],{tt+0.1:.2f},{{y:4,d:.25}});\n'
            _tick(L, tt, "tick")
    base = f'<div style="position:absolute;left:{pad}px;right:{pad}px;top:{18+ch}px;height:1px;background:rgba(255,255,255,.18)"></div>'
    body = f'<div style="position:relative;height:{h-48}px">{base}{inner}</div>'
    html = card(x, y, w, h, title, tag, body, cls=uid, icon="chart", acc=acc)
    js = f'R(Q(".{uid}"),{max(0,times[0]-0.3):.2f},{{}});\n' + js
    return Blk(html, js, h)


def step_tracker(uid, x, y, w, total, current, t, acc="amber", label="STEP", L=None):
    """'STEP 2 OF 4' strip; segments before `current` are full, the current one fills at t."""
    segs = "".join(f'<span><i class="{uid}-sg" style="transform:scaleX({1 if i < current-1 else 0})"></i></span>' for i in range(total))
    html = (f'<div class="stp {uid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">'
            f'<div class="lab" style="color:{HEX[acc]}">{_esc(label)} {current} OF {total}</div><div class="sg">{segs}</div></div>')
    js = (f'R(Q(".{uid}"),{max(0,t-0.2):.2f},{{y:6,d:.3}});'
          f'tl.to(QA(".{uid}-sg")[{current-1}],{{scaleX:1,duration:.6,ease:"power2.out"}},{t});\n')
    _tick(L, t, "pop")
    return Blk(html, js, 46)


def quiz(uid, x, y, w, question, options, correct, times, wrong_first=None, acc="amber", L=None):
    """times = [t_question, t_opt_first, t_reveal]; options appear 0.25 s apart from t_opt_first.
    wrong_first: option index flashed coral just before the reveal."""
    qh = 78
    h = 48 + 18 + qh + 66 * len(options) + 14
    opts = ""
    for i, o in enumerate(options):
        opts += (f'<div class="qo {uid}-o" style="margin-top:10px"><span class="qb {uid}-qb">{"ABCD"[i]}</span>{_esc(o)}</div>')
    body = (f'<div style="padding:18px 18px 4px;height:{qh}px;font:700 21px/1.3 Inter;color:#EDE8E3" class="{uid}-q">{_esc(question)}</div>'
            f'<div style="padding:0 18px">{opts}</div>')
    html = card(x, y, w, h, "QUIZ", "PICK ONE", body, cls=uid, icon="help", acc=acc)
    tq, to, tr = times
    js = f'R(Q(".{uid}"),{max(0,tq-0.2):.2f},{{}});R(Q(".{uid}-q"),{tq},{{y:6,d:.4}});\n'
    for i in range(len(options)):
        js += f'R(QA(".{uid}-o")[{i}],{to+0.25*i:.2f},{{y:8,d:.3}});\n'
    if wrong_first is not None:
        tw = tr - 0.9
        js += (f'tl.to(QA(".{uid}-o")[{wrong_first}],{{borderColor:"rgba(244,105,79,.8)",backgroundColor:"rgba(244,105,79,.12)",duration:.25}},{tw});'
               f'tl.to(QA(".{uid}-o")[{wrong_first}],{{borderColor:"rgba(255,255,255,.13)",backgroundColor:"rgba(255,255,255,.03)",duration:.25}},{tw+0.6});\n')
        _tick(L, tw, "error")
    for i in range(len(options)):
        if i == correct:
            js += (f'tl.to(QA(".{uid}-o")[{i}],{{borderColor:"rgba(110,231,183,.85)",backgroundColor:"rgba(110,231,183,.13)",duration:.3}},{tr});'
                   f'tl.to(QA(".{uid}-qb")[{i}],{{backgroundColor:"#6EE7B7",borderColor:"#6EE7B7",color:"#040603",duration:.3}},{tr});\n')
        else:
            js += f'tl.to(QA(".{uid}-o")[{i}],{{opacity:.35,duration:.3}},{tr});\n'
    _tick(L, tr, "success")
    return Blk(html, js, h)


# ---------------------------------------------------------------- interview blocks
COMMON_CSS += """
.an-u{position:absolute;height:3px;border-radius:2px;background:var(--acc);transform-origin:left center}
.an-c{position:absolute;display:inline-flex;align-items:center;white-space:nowrap;height:24px;padding:0 9px;border-radius:6px;border:1px solid var(--acc);background:#07090a;color:var(--acc);font:700 11px 'JetBrains Mono',monospace;letter-spacing:.08em;text-transform:uppercase;z-index:3}
.cur{position:absolute;border-left:3px solid var(--acc);background:rgba(var(--acc-rgb),.13);border-radius:3px}
.dv{position:absolute;width:1px;background:rgba(255,255,255,.16)}
.dv i{position:absolute;left:-5px;top:-6px;width:11px;height:11px;background:#EC951C;transform:rotate(45deg)}
.li{display:flex;gap:10px;align-items:flex-start;font:500 15px/1.35 Inter;color:#C9C4BE}
.li:before{content:"";flex:none;width:6px;height:6px;border-radius:50%;margin-top:7px;background:var(--acc)}
.ovc{position:absolute;border-radius:14px;border:1px solid rgba(var(--acc-rgb),.4);background:linear-gradient(180deg,rgba(var(--acc-rgb),.09),#07090a 65%);padding:16px 14px;display:flex;flex-direction:column;gap:10px}
.ovc small{font:700 12px 'JetBrains Mono',monospace;color:#6F6B66;letter-spacing:.2em}
.ovc b{font:700 13px 'JetBrains Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:#EDE8E3;margin-top:auto}
.ovc u{display:block;width:30px;height:2px;background:var(--acc);text-decoration:none}
.ovc svg{color:var(--acc)}
.cs{display:flex;align-items:center;gap:14px;height:54px;border-top:1px solid rgba(255,255,255,.07);padding:0 18px;font:500 16px Inter;color:#EDE8E3}
.cs em{font:800 12px 'JetBrains Mono',monospace;color:var(--acc);font-style:normal;letter-spacing:.1em}
"""


def callout(uid, x, y, w, title, text, t, acc="teal", icon="gear", L=None):
    """icon square + two lines: accent mono caps title, grey sentence"""
    html = (f'<div class="{uid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;display:flex;align-items:center;gap:14px;--c:{COLORS[acc]};--acc:{HEX[acc]}">'
            f'<div class="icon-sq">{ic(icon,22)}</div><div><div style="font:700 13px \'JetBrains Mono\',monospace;letter-spacing:.14em;text-transform:uppercase;color:{HEX[acc]}">{_esc(title)}</div>'
            f'<div style="font:500 15px Inter;color:#9b958e;margin-top:4px">{_esc(text)}</div></div></div>')
    _tick(L, t, "pop")
    return Blk(html, f'R(Q(".{uid}"),{t},{{x:-12,y:0,d:.4}});\n', 48)


def trap_card(uid, x, y, w, trap, fix, times, L=None, h=214):
    """red-edged 'COMMON TRAP' card with a one-line fix. times = [t_trap, t_fix]"""
    body = (f'<div class="{uid}-t" style="padding:18px 18px 14px;font:700 19px/1.35 Inter;color:#EDE8E3">{_esc(trap)}</div>'
            f'<div class="{uid}-f" style="margin:0 18px;padding-top:14px;border-top:1px solid rgba(255,255,255,.1);display:flex;gap:12px;align-items:flex-start">'
            f'<span class="chip mint" style="flex:none;margin-top:2px">{ic("check",12)}fix</span>'
            f'<span style="font:500 16px/1.4 Inter;color:#C9C4BE">{_esc(fix)}</span></div>')
    html = card(x, y, w, h, "COMMON TRAP", "WATCH OUT", body, cls=uid, icon="x", acc="coral")
    js = f'R(Q(".{uid}"),{times[0]},{{}});R(Q(".{uid}-t"),{times[0]+0.2:.2f},{{y:6,d:.4}});R(Q(".{uid}-f"),{times[1]},{{y:8,d:.4}});\n'
    _tick(L, times[0], "error"); _tick(L, times[1], "success")
    return Blk(html, js, h)


def answer_split(uid, x, y, w, bad, good, times, h=250, L=None):
    """bad answer card next to a good answer card. times = [t_bad, t_good]"""
    cw = (w - 16) // 2
    def col(kind, text, cx, acc, icon, tag):
        body = f'<div style="padding:16px 16px;font:500 15px/1.45 Inter;color:#C9C4BE">{_esc(text)}</div>'
        return card(cx, y, cw, h, kind, tag, body, cls=f"{uid}-{tag.lower()}", icon=icon, acc=acc)
    html = col("BAD ANSWER", bad, x, "coral", "x", "NO") + col("GOOD ANSWER", good, x + cw + 16, "mint", "check", "YES")
    js = f'R(Q(".{uid}-no"),{times[0]},{{}});R(Q(".{uid}-yes"),{times[1]},{{}});\n'
    _tick(L, times[0], "error"); _tick(L, times[1], "success")
    return Blk(html, js, h)


def cheatsheet(uid, x, y, w, title, lines, times, acc="amber", L=None):
    """3 to 5 numbered lines to screenshot. times: one per line."""
    h = 48 + 54 * len(lines) + 6
    rows = "".join(f'<div class="cs {uid}-r"><em>{i+1:02d}</em>{_esc(t)}</div>' for i, t in enumerate(lines))
    html = f'<div style="--acc:{HEX[acc]}">' + card(x, y, w, h, title, "SCREENSHOT THIS", rows, cls=uid, icon="list", acc=acc) + "</div>"
    js = f'R(Q(".{uid}"),{max(0,times[0]-0.3):.2f},{{}});\n'
    for i, t in enumerate(times):
        js += f'R(QA(".{uid}-r")[{i}],{t},{{x:-14,y:0,d:.4}});\n'
        _tick(L, t, "tick")
    return Blk(html, js, h)


def sticker(uid, x, y, t, text="INTERVIEW QUESTION", L=None):
    """rotated amber sticker with a Q badge that pops in"""
    html = f'<div class="sticker {uid}" style="left:{x}px;top:{y}px"><em>Q</em>{_esc(text)}</div>'
    _tick(L, t, "pop")
    return Blk(html, f'ST(Q(".{uid}"),{t});\n', 54)


def compare_split(uid, y, headline, sub, left, right, times, L=None, acc_dot="amber"):
    """THE DIFFERENCE. scene: two-line headline, mono subtitle, two columns split by a line with a diamond.
    left / right = (eyebrow, acc, card_title, [lines]). times = [t_head, t_left, t_right]."""
    size = 66
    parts = headline.split("|")
    hl_html = "<br>".join(parts[:-1] + [parts[-1] + '<span class="a" style="color:#EC951C">.</span>'])
    cy = y + int(len(parts) * size * .95) + 74
    cols, js = "", ""
    h = (cy - y) + 40 + 250
    for k, ((eb, acc, ttl, lines), cx, tt) in enumerate(((left, 58, times[1]), (right, 376, times[2]))):
        items = "".join(f'<div class="li {uid}-li{k}">{_esc(l)}</div>' for l in lines)
        body = f'<div style="padding:16px 16px;display:flex;flex-direction:column;gap:12px">{items}</div>'
        cols += (f'<div class="lab {uid}-eb{k}" style="position:absolute;left:{cx}px;top:{cy}px;color:{HEX[acc]};letter-spacing:.24em">{_esc(eb)}</div>'
                 + card(cx, cy + 30, 286, 250, ttl, "", body, cls=f"{uid}-cd{k}", icon="code", acc=acc))
        js += (f'R(Q(".{uid}-eb{k}"),{tt},{{y:6,d:.3}});R(Q(".{uid}-cd{k}"),{tt+0.15:.2f},{{}});'
               f'R(QA(".{uid}-li{k}"),{tt+0.5:.2f},{{y:6,d:.3,g:.3}});\n')
        _tick(L, tt, "pop")
    html = (f'<div class="big {uid}-h" style="top:{y}px;font-size:{size}px">{hl_html}</div>'
            f'<div class="lab {uid}-s" style="position:absolute;left:58px;top:{cy-34}px;color:#8c867f">{_esc(sub)}</div>'
            f'<div class="dv {uid}-dv" style="left:360px;top:{cy+6}px;height:{275}px"><i></i></div>' + cols)
    js = f'R(Q(".{uid}-h"),{times[0]},{{y:20,d:.6}});R(Q(".{uid}-s"),{times[0]+0.4:.2f},{{y:0,d:.3}});R(Q(".{uid}-dv"),{times[0]+0.6:.2f},{{y:0,d:.4}});\n' + js
    return Blk(html, js, h)


def overview_row(uid, x, y, w, label, items, times, accs=("amber", "teal", "violet", "coral"), L=None, ch=190):
    """label with boxed count + N tall numbered cards, appearing left to right. items = [(title, icon)]"""
    n = len(items)
    gap = 12
    cw = (w - gap * (n - 1)) / n
    html = (f'<div class="lab {uid}-lb" style="position:absolute;left:{x}px;top:{y}px;display:flex;align-items:center;gap:10px;color:#C9C4BE">{_esc(label)}'
            f'<span class="chip mute">{n:02d}</span></div>')
    js = f'R(Q(".{uid}-lb"),{max(0,times[0]-0.3):.2f},{{y:6,d:.3}});\n'
    for i, (title, icon) in enumerate(items):
        acc = accs[i % len(accs)]
        html += (f'<div class="ovc {uid}-c" style="left:{x+i*(cw+gap):.0f}px;top:{y+32}px;width:{cw:.0f}px;height:{ch}px;--acc-rgb:{COLORS[acc]};--acc:{HEX[acc]}">'
                 f'<small>{i+1:02d}</small>{ic(icon,28)}<b>{_esc(title)}</b><u></u></div>')
        js += f'R(QA(".{uid}-c")[{i}],{times[i]},{{y:16,d:.5}});\n'
        _tick(L, times[i], "pop")
    return Blk(html, js, 32 + ch)


def hook(uid, brand, label, line1, line2, y=100, size=126, sub="", acc="amber", t=0.1, L=None):
    """brand row + giant white line + giant accent line (+ optional mono subline)"""
    html = (f'<div class="{uid}-br" style="position:absolute;left:58px;top:{y}px;display:flex;align-items:center;gap:12px;font:700 12px \'JetBrains Mono\',monospace;letter-spacing:.3em;color:#EDE8E3">'
            f'<span style="color:{HEX[acc]}">◆</span>{_esc(brand)}<span style="display:block;width:44px;height:1px;background:#4a4743"></span><span style="color:#8c867f;font-weight:600">{_esc(label)}</span></div>'
            f'<div class="big {uid}-a" style="top:{y+76}px;font-size:{size}px">{line1}</div>'
            f'<div class="big {uid}-b" style="top:{y+76+int(size*.98)}px;font-size:{size}px;color:{HEX[acc]}">{line2}</div>')
    h = 76 + int(size * 1.96)
    js = (f'R(Q(".{uid}-br"),{t-0.05:.2f},{{y:0,d:.4}});R(Q(".{uid}-a"),{t+0.05:.2f},{{x:-24,y:0,d:.6}});R(Q(".{uid}-b"),{t+0.35:.2f},{{x:-24,y:0,d:.6}});\n')
    if sub:
        html += f'<div class="lab {uid}-s" style="position:absolute;left:58px;top:{y+h+14}px;font-size:12px;color:#8c867f">{_esc(sub)}</div>'
        js += f'R(Q(".{uid}-s"),{t+0.9:.2f},{{y:0,d:.4}});\n'
        h += 40
    _tick(L, t + 0.35, "pop")
    return Blk(html, js, h)


def annotate(uid, cx, cy, w, lines, line, token, label, t, fs=16, lh=1.75, pad=(20, 16), acc="amber", side="right", L=None):
    """underline a token in a code card and attach a small chip. (cx, cy, w) = the card; `lines` the raw code lines.
    side 'right' puts the chip at the card's right edge on that line, 'below' puts it under the token."""
    raw = lines[line]
    raw = raw if not isinstance(raw, Raw) else re.sub("<[^>]+>", "", raw)
    col = raw.find(token)
    assert col >= 0, f"token {token!r} not in line {line}"
    cwid = fs * 0.6
    P = fs * lh
    ux = cx + 1 + pad[0] + col * cwid
    ly = cy + 48 + pad[1] + line * P
    uw = len(token) * cwid
    html = f'<div class="an-u {uid}" style="left:{ux:.1f}px;top:{ly+P-5:.1f}px;width:{uw:.1f}px;--acc:{HEX[acc]}"></div>'
    if side == "right":
        chip = f'<div class="an-c {uid}-c" style="right:{720-(cx+w)+14}px;top:{ly+(P-24)/2:.1f}px;--acc:{HEX[acc]}">{_esc(label)}</div>'
    else:
        chip = f'<div class="an-c {uid}-c" style="left:{ux:.1f}px;top:{ly+P+2:.1f}px;--acc:{HEX[acc]}">{_esc(label)}</div>'
    html += chip
    js = (f'tl.fromTo(Q(".{uid}"),{{scaleX:0,autoAlpha:1}},{{scaleX:1,duration:.35,ease:"power3.out"}},{t});'
          f'R(Q(".{uid}-c"),{t+0.2:.2f},{{y:0,x:10,d:.35}});\n')
    _tick(L, t, "pop")
    return Blk(html, js, 0)


def code_cursor(uid, cx, cy, w, steps, fs=16, lh=1.75, pad_top=16, acc="amber", t_end=None, L=None):
    """a highlight bar that moves to the code line being discussed. steps = [(line, t), ...]"""
    P = fs * lh
    top0 = cy + 48 + pad_top
    html = f'<div class="cur {uid}" style="left:{cx+1}px;top:{top0:.1f}px;width:{w-2}px;height:{P:.1f}px;--acc:{HEX[acc]};--acc-rgb:{COLORS[acc]}"></div>'
    l0, t0 = steps[0]
    js = f'tl.fromTo(Q(".{uid}"),{{autoAlpha:0,y:{l0*P:.1f}}},{{autoAlpha:1,y:{l0*P:.1f},duration:.25}},{t0});\n'
    for (ln, tt) in steps[1:]:
        js += f'tl.to(Q(".{uid}"),{{y:{ln*P:.1f},duration:.35,ease:"power2.inOut"}},{tt});\n'
        _tick(L, tt, "tick")
    if t_end is not None:
        js += f'tl.to(Q(".{uid}"),{{autoAlpha:0,duration:.25}},{t_end});\n'
    return Blk(html, js, 0)


def focus(keep, t_on, t_off=None, dim=0.28):
    """dim every top-level element except those matching the `keep` selectors (e.g. ['.cc4']) between t_on and t_off"""
    sel = ",".join(keep)
    js = (f'{{const ks=QA({json.dumps(sel)});const ot=gsap.utils.toArray(Q(".cnt")+" > *").filter(e=>!e.classList.contains("eb")&&!ks.some(k=>e===k||e.contains(k)||k.contains(e)));'
          f'tl.to(ot,{{opacity:{dim},duration:.35}},{t_on});')
    if t_off is not None:
        js += f'tl.to(ot,{{opacity:1,duration:.35}},{t_off});'
    js += '}\n'
    return Blk("", js, 0)


# ---------------------------------------------------------------- captions
def build_chunks():
    chunks = []
    for i, ws in enumerate(WORDS):
        sents, cur = [], []
        for j in range(len(ws)):
            cur.append(j)
            if ws[j][0].endswith((".", "?", "!")) or (ws[j][0].endswith(":") and len(cur) > 1):
                sents.append(cur); cur = []
        if cur: sents.append(cur)
        def length(js): return sum(len(ws[j][0]) + 1 for j in js)
        out = []
        for s in sents:
            parts = [s]
            while any(length(p) > CHUNK for p in parts):
                np_ = []
                for p in parts:
                    if length(p) <= CHUNK:
                        np_.append(p); continue
                    best, bs = None, 1e9
                    half = length(p) / 2
                    run = 0
                    for k, j in enumerate(p[:-1]):
                        run += len(ws[j][0]) + 1
                        bonus = -12 if ws[j][0].endswith(",") else 0
                        sc = abs(run - half) + bonus
                        if sc < bs: bs, best = sc, k
                    np_ += [p[:best + 1], p[best + 1:]]
                parts = np_
            out += parts
        for p in out:
            chunks.append((i, p))
    return chunks


def build_captions():
    chunks = build_chunks()
    html, js = [], []
    for ci, (line, idxs) in enumerate(chunks):
        t0 = WTIME[line][idxs[0]] - 0.03 if idxs[0] != 0 else START[line]
        if ci + 1 < len(chunks):
            nl, nidx = chunks[ci + 1]
            t1 = WTIME[nl][nidx[0]] - 0.03 if nidx[0] != 0 else START[nl]
        else:
            t1 = TOTAL
        t0 = round(max(0.0, t0), 3); t1 = round(t1, 3)
        spans = ""
        for k, j in enumerate(idxs):
            tok, bold = WORDS[line][j]
            spans += f'<span id="c{ci}w{k}" class="w{" b" if bold else ""}">{tok}</span> '
        html.append(f'<div id="cap{ci}" class="clip cap" data-start="{t0}" data-duration="{round(t1-t0,3)}" data-track-index="1"><div class="capin">{spans.strip()}</div></div>')
        for k, j in enumerate(idxs):
            ws = round(WTIME[line][j] - t0, 3)
            js.append(f'tl.fromTo("#c{ci}w{k}",{{color:"#6F6B66"}},{{color:"#EDE8E3",duration:.12,ease:"none"}},{max(ws,0)});')
        js.append(f'tl.fromTo("#cap{ci} .capin",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.18,ease:"power2.out"}},0);')
    left, width = (80, 440) if SAFE else (70, 580)
    css = (f"#root{{position:absolute;inset:0;font-family:{CAP_FONT}}}"
           f".cap{{position:absolute;left:{left}px;top:{CAP_TOP}px;width:{width}px;height:{90 if SAFE else 84}px}}"
           f".capin{{text-align:center;font-size:{CAP_SIZE or (18 if SAFE else 19)}px;line-height:1.42;font-weight:500;color:#6F6B66}}"
           ".w{color:#6F6B66;font-weight:500}.w.b{font-weight:800}" + CAP_EXTRA)
    page = (f'<template>\n<style>{css}</style>\n<div id="root" data-composition-id="captions" data-width="720" data-height="1280">\n'
            + "\n".join(html) + '\n</div>\n<script>\nconst tl=gsap.timeline({paused:true});\n' + "\n".join(js)
            + '\nwindow.__timelines["captions"]=tl;\n</script>\n</template>\n')
    with open(os.path.join(COMP, "captions.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return len(chunks)


def build_index():
    hosts = []
    for k, (sid, st, du) in enumerate(SCENES):
        hosts.append(f'  <div id="{sid}" class="clip host" style="z-index:{k+1}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{round(st,3)}" data-duration="{round(du,3)}" data-track-index="1" data-track-kind="graphics" data-width="720" data-height="1280"></div>')
    voice = (f'  <audio id="voice" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_END}" data-track-index="3" data-volume="1"></audio>\n' if VOICE else "")
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=720, height=1280" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:720px;height:1280px;overflow:hidden;background:{BG}}}#root{{position:relative;width:720px;height:1280px;overflow:hidden;background:{BG}}}.host{{position:absolute;inset:0}}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="30" data-width="720" data-height="1280">
{chr(10).join(hosts)}
  <div id="captions" class="clip host" style="z-index:40" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" data-width="720" data-height="1280"></div>
{voice}  <audio id="sfx" src="assets/sfx.m4a" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.8"></audio>
  <audio id="bed" src="assets/bed.m4a" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
</body>
</html>
"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)


# ---------------------------------------------------------------- sound
GAIN = {"pop": 0.5, "error": 0.45, "success": 0.45, "tick": 0.28}


def build_sound():
    import numpy as np, wave
    SR = 44100
    N = int(TOTAL * SR)
    sfx = np.zeros(N, dtype=np.float32)
    rng = np.random.default_rng(7)

    def put(t, sig, g=1.0):
        i = int(t * SR)
        j = min(N, i + len(sig))
        if i < N: sfx[i:j] += sig[: j - i] * g

    def env(n, a=0.004, d=8.0):
        x = np.arange(n) / SR
        return np.minimum(1, x / a) * np.exp(-d * x)

    def pop():
        n = int(0.16 * SR); x = np.arange(n) / SR
        f = 620 * np.exp(-14 * x) + 260
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, 22)
        c = rng.standard_normal(n) * env(n, .0005, 90) * 0.25
        return (s * .7 + c).astype(np.float32)

    def tick():
        n = int(0.05 * SR)
        return (rng.standard_normal(n) * env(n, .0004, 120) * .4).astype(np.float32)

    def error():
        n = int(0.28 * SR); x = np.arange(n) / SR
        s = (np.sign(np.sin(2 * np.pi * 96 * x)) * .5 + np.sin(2 * np.pi * 144 * x) * .3) * env(n, .003, 9)
        return (s * .55).astype(np.float32)

    def success():
        n = int(0.5 * SR); x = np.arange(n) / SR
        s = (np.sin(2 * np.pi * 880 * x) + .6 * np.sin(2 * np.pi * 1320 * x)) * env(n, .003, 6)
        s2 = np.roll(np.sin(2 * np.pi * 1320 * x) * env(n, .003, 6), int(.09 * SR))
        return ((s * .35 + s2 * .3)).astype(np.float32)

    def whoosh():
        n = int(0.42 * SR)
        nz = rng.standard_normal(n)
        out = np.zeros(n); y = 0.0
        for i in range(n):
            a = 0.02 + 0.28 * math.sin(math.pi * i / n)
            y += a * (nz[i] - y); out[i] = y
        out *= np.sin(math.pi * np.arange(n) / n) ** 1.5
        return (out * 1.6).astype(np.float32)

    lib = {"pop": pop(), "error": error(), "success": success(), "tick": tick()}
    wh = whoosh()
    for (sid, st, du) in SCENES[1:]:
        put(max(0, st - 0.12), wh, 0.32)
    put(0.0, pop(), 0.5)
    for t, kind in SFX:
        put(t, lib[kind], GAIN[kind])
    sfx = np.clip(sfx, -1, 1)

    x = np.arange(N) / SR
    bed = np.zeros(N, dtype=np.float32)
    for f, a in [(110.0, 1.0), (164.81, .7), (220.0, .5), (277.18, .25)]:
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.05 + f / 5000) * x + f)
        bed += (np.sin(2 * np.pi * f * x) * a * lfo).astype(np.float32)
    bed *= 0.05
    bed *= (np.minimum(1, x / 2.0) * np.minimum(1, (TOTAL - x) / 2.0)).astype(np.float32)

    def write_wav(path, arr):
        pcm = (np.clip(arr, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

    assets = os.path.join(ROOT, "assets")
    os.makedirs(assets, exist_ok=True)
    for name, arr in (("sfx", sfx), ("bed", bed)):
        wav = os.path.join(assets, name + ".wav")
        write_wav(wav, arr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "160k", os.path.join(assets, name + ".m4a")], check=True)
        os.remove(wav)


def build_all():
    nch = build_captions()
    build_index()
    build_sound()
    print("scenes", len(SCENES), "caption chunks", nch, "sfx events", len(SFX), "total", TOTAL, "safe" if SAFE else "")

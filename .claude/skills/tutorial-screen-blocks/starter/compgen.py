"""Writes real HyperFrames sub-compositions: one <template> file per scene (compositions/NN-block.html),
mounted by a root index.html with data-composition-src. Also writes a library of one standalone file per block (blocks/)."""
import os, re, json
import kit, blocks2
from kit import esc, BLOCKS, JS_HELPERS

DROP = ("*{", "html,body", "#root{", "#bg{", ".blob", "#b1{", "#b2{", "#grid{", "#handle{", "#stage{")
def comp_css():
    out = []
    for ln in kit.CSS.split("\n"):
        if ln.startswith(DROP): continue
        ln = ln.replace("#ptr{", ".ptr{").replace("#rip{", ".rip{")
        out.append(ln)
    return "\n".join(out)

HELP = (JS_HELPERS.replace("const tl=gsap.timeline({paused:true});const q=s=>document.querySelector(s);", "")
        .replace('"#ptr"', "PTR").replace('"#rip"', "RIP"))
FROM_FIX = """const _fr=tl.from.bind(tl);tl.from=function(sel,v,t){const to={},fr={};for(const k in v){if(k==="duration"||k==="ease"||k==="delay"||k==="stagger"){to[k]=v[k];}else{fr[k]=v[k];to[k]=(k==="opacity"||k==="scale"||k==="scaleX"||k==="scaleY")?1:0;}}return tl.fromTo(sel,fr,to,t);};"""

def scene_file(sc, n, cfg, cid):
    sc = dict(sc); name = sc.pop("block"); P = f"s{n}_"
    margin = cfg.get("margin", 36); scale = (1080 - 2 * margin) / 720.0; SH = cfg.get("stage_h", 800); top = int((1920 - SH * scale) / 2)
    r = BLOCKS[name](sc, P, 0, SH)
    dur = round(sc.get("scene_dur", r["dur"]), 2)
    js = r["js"].replace('"#ptr"', f'"#{P}ptr"').replace('"#rip"', f'"#{P}rip"')
    bd = ""
    if sc.get("badge") or sc.get("caption"):
        bd = ('<div class="bdg">' + (f'<span class="pill2">{esc(sc["badge"])}</span>' if sc.get("badge") else "") +
              (f'<span class="cap2">{esc(sc["caption"])}</span>' if sc.get("caption") else "") + '</div>')
    html = f"""<template>
<style>
#root{{position:absolute;inset:0;font-family:Inter,'Segoe UI',sans-serif;color:#ccc}}
{comp_css()}
.stg{{position:absolute;left:{margin}px;top:{top}px;width:720px;height:{SH}px;transform:scale({scale:.4f});transform-origin:0 0}}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
<div class="stg"><div class="in" id="{P}wrap">{bd}{r["html"]}</div>
<svg class="ptr" id="{P}ptr" viewBox="0 0 24 24"><path d="M3 2v17l4.5-4.2 3 6.4 3-1.4-3-6.2H17z" fill="#fff" stroke="#000" stroke-width="1.4" stroke-linejoin="round"/></svg><div class="rip" id="{P}rip"></div></div>
</div>
<script>
(function(){{
const tl=gsap.timeline({{paused:true}});const q=s=>document.querySelector(s);const PTR="#{P}ptr",RIP="#{P}rip";
{FROM_FIX}
{HELP}
{js}
tl.from("#{P}wrap",{{opacity:0,duration:.3}},0);tl.to("#{P}wrap",{{opacity:0,duration:.3}},{round(dur-.3,3)});
window.__timelines["{cid}"]=tl;
}})();
</script>
</template>
"""
    return html, dur

ROOT_CSS = """*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0b0b12}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b12}
#bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 38%,#1c1c2c 0%,#0d0d16 70%)}
.blob{position:absolute;border-radius:50%;filter:blur(130px);opacity:.38}
#b1{width:780px;height:780px;left:-240px;top:300px;background:#3b9d93}
#b2{width:720px;height:720px;right:-270px;top:1000px;background:#5b92e6}
#grid{position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:90px 90px}
#handle{position:absolute;right:48px;font:500 22px 'JetBrains Mono',monospace;color:#9a9ab0}
.host{position:absolute;inset:0}"""

def write_project(scenes, cfg, outdir="."):
    os.makedirs(os.path.join(outdir, "compositions"), exist_ok=True)
    for f in os.listdir(os.path.join(outdir, "compositions")):
        if f.endswith(".html"): os.remove(os.path.join(outdir, "compositions", f))
    t = cfg.get("lead", 0.2); gap = cfg.get("gap", 0.2); hosts = ""
    for n, sc in enumerate(scenes):
        cid = f"s{n:02d}-{sc['block'].replace('_','-')}"
        html, dur = scene_file(sc, n, cfg, cid)
        open(os.path.join(outdir, "compositions", cid + ".html"), "w", encoding="utf-8").write(html)
        hosts += (f'<div class="host" id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                  f'data-start="{round(t,3)}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>\n')
        t += dur + gap
    total = round(t + cfg.get("tail", .3), 2); margin = cfg.get("margin", 36); SH = cfg.get("stage_h", 800)
    top = int((1920 - SH * ((1080 - 2 * margin) / 720.0)) / 2)
    index = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{ROOT_CSS}
#handle{{top:{max(top-100,40)}px}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
<div id="bg"><div class="blob" id="b1"></div><div class="blob" id="b2"></div><div id="grid"></div></div>
<div id="handle">{esc(cfg.get("handle","@developerganesh"))}</div>
{hosts}</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
tl.to("#b1",{{x:180,y:90,duration:{total},ease:"none"}},0).to("#b2",{{x:-180,y:-120,duration:{total},ease:"none"}},0);
window.__timelines["main"]=tl;</script></body></html>"""
    open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(index)
    return total

def write_library(samples, cfg, outdir="blocks"):
    """one standalone mountable composition per block, using its sample config"""
    os.makedirs(outdir, exist_ok=True); man = {}
    for i, (name, sc) in enumerate(samples.items()):
        cid = f"block-{name.replace('_','-')}"
        html, dur = scene_file(dict(sc, block=name), 90 + i, cfg, cid)
        open(os.path.join(outdir, name + ".html"), "w", encoding="utf-8").write(html)
        man[name] = dict(file=f"{outdir}/{name}.html", composition_id=cid, duration=dur)
    json.dump(man, open(os.path.join(outdir, "manifest.json"), "w"), indent=1)
    return man

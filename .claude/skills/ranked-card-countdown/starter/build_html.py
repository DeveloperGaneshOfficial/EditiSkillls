import random
STEP=2.2    # seconds per rank (original style: 1.0, too fast to read)
LEAD=0.4    # title only, before rank 10
HOLD=3.0    # rank 1 holds this long
TOTAL=round(LEAD+9*STEP+HOLD,2)
COUNT=round(min(0.9,STEP*0.4),2)
D=[(10,"Impeccable","pbakaus/impeccable","Cleans up AI slop in your designs.",131,"#b6cbc6"),
(9,"Taste Skill","Leonxlnx/taste-skill","Gives your AI taste. No generic pages.",133,"#ea6a4b"),
(8,"gstack","garrytan/gstack","Plan, review and ship, by Garry Tan.",146,"#a6bb50"),
(7,"Graphify","Graphify-Labs/graphify","Turns code into a knowledge graph.",165,"#a894f0"),
(6,"UI UX Pro Max","nextlevelbuilder/ui-ux-pro-max-skill","Design know-how for pro-looking UI.",171,"#5b92e6"),
(5,"Anthropic Skills","anthropics/skills","Official set: docs, PDFs, slides.",212,"#e6b13b"),
(4,"Ponytail","DietrichGebert/ponytail","Codes like the laziest senior dev.",220,"#3b9d93"),
(3,"Karpathy Skills","multica-ai/andrej-karpathy-skills","One file, from Karpathy's coding notes.",243,"#c656c9"),
(2,"Superpowers","obra/superpowers","Makes your AI plan and test first.",344,"#ee9544"),
(1,"Matt Pocock Skills","mattpocock/skills","Skills for real engineers.",357,"#ee8fa9")]
MAXV=max(d[4] for d in D)
def dots(seed,side):
    r=random.Random(seed); s=[]
    # dither: grid of 10px cells, density falls off away from the corner
    for gx in range(0,12):
        for gy in range(0,13 if side=='b' else 9):
            d=(gx+ (gy if side=='t' else 12-gy))/ (22 if side=='t' else 24)
            p=max(0,1-d*1.15)**1.6
            if side=='t' and 2<=gy<=4: continue  # keep the label row clear
            if r.random()<p*0.9:
                s.append(f'<i style="left:{gx*10+ (0)}px;top:{gy*10}px"></i>')
    return ''.join(s)
cards=[]
for i,(n,name,repo,desc,val,col) in enumerate(D):
    st=round(LEAD+i*STEP,3)
    dur=round((TOTAL-st) if i==9 else STEP,3)
    cards.append(f'''<div id="g{n}" class="clip grp" data-start="{st}" data-duration="{dur}" data-track-index="1" style="--c:{col}">
  <div class="card"><div class="dt"><span>Claude Code / Codex skills</span><span>Ranked by GitHub stars</span></div>
   <div class="dots a">{dots(n,'t')}</div><div class="dots b">{dots(n+50,'b')}</div>
   <div class="no">No.{n:02d}</div><div class="nm">{name}</div><div class="repo">{repo}</div>
   <div class="gh">GitHub stars, 25 Dec 2026</div><div class="num" id="v{n}">0k</div>
   <div class="bar"><u id="f{n}"></u></div><div class="ds">{desc}</div><canvas class="mask" data-layout-allow-overlap data-layout-ignore width="560" height="426"></canvas></div>
</div>''')
cells=''.join(f'<b id="t{m}" style="left:{34+54.7*(10-m)-27.5:.1f}px">{m}</b>' for m in range(10,0,-1))
data=','.join(f'[{n},{v}]' for n,_,_,_,v,_ in D)
html=f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=720, height=1280"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:720px;height:1280px;overflow:hidden;background:#0b0b12}}
#root{{position:relative;width:720px;height:1280px;overflow:hidden;font-family:Inter,sans-serif;color:#14141c;background:#0b0b12}}
#bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 35%,#1c1c2c 0%,#0d0d16 70%)}}
.blob{{position:absolute;border-radius:50%;filter:blur(90px);opacity:.38}}
#b1{{width:520px;height:520px;left:-160px;top:80px;background:#5b92e6}}
#b2{{width:480px;height:480px;right:-180px;top:640px;background:#c656c9}}
#grid{{position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:60px 60px}}
#pill{{position:absolute;left:107px;top:198px;width:506px;height:87px;border-radius:20px;background:#fff;text-align:center;line-height:87px;font-size:46px;font-weight:700;letter-spacing:-1px;color:#0b0b12}}
.grp{{position:absolute;left:0;top:0;width:720px;height:1280px}}
.card{{position:absolute;left:80px;top:344px;width:560px;height:426px;border-radius:18px;background:var(--c);overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.35)}}
.dt{{position:absolute;left:24px;right:24px;top:25px;display:flex;justify-content:space-between;font:400 14px 'JetBrains Mono',monospace;color:#14141c}}
.dots{{position:absolute;width:120px;height:130px}} .dots i{{position:absolute;width:5px;height:5px;background:#14141c}}
.dots.a{{right:0;top:0;transform:scaleX(-1)}} .dots.b{{right:0;bottom:0;transform:scaleX(-1) scaleY(-1)}}
.no{{position:absolute;left:24px;top:59px;padding:3px 8px;background:#14141c;color:var(--c);font:500 20px 'JetBrains Mono',monospace;border-radius:2px}}
.nm{{position:absolute;left:24px;top:98px;font-size:56px;font-weight:700;letter-spacing:-2.6px;white-space:nowrap}}
.repo{{position:absolute;left:24px;top:170px;padding:3px 8px;background:#14141c;color:var(--c);font:400 14px 'JetBrains Mono',monospace;border-radius:2px;white-space:nowrap}}
.gh{{position:absolute;left:24px;top:226px;font:400 14.5px 'JetBrains Mono',monospace}}
.num{{position:absolute;left:22px;top:240px;font-size:88px;font-weight:600;letter-spacing:-5px;line-height:1.1}}
.bar{{position:absolute;left:24px;top:338px;width:373px;height:8px;background:rgba(20,20,28,.22)}} .bar u{{display:block;height:100%;width:0;background:#14141c}}
.ds{{position:absolute;left:24px;top:366px;font-size:19.5px;font-weight:400}}
.mask{{position:absolute;left:0;top:0;width:560px;height:426px}}
#trk{{position:absolute;left:80px;top:787px;width:560px;height:55px;border-radius:16px;background:#14141c}}
#trk b{{position:absolute;top:5px;width:55px;height:45px;line-height:45px;text-align:center;border-radius:10px;font-size:19px;font-weight:600;color:#7d7d89}}
#chip{{position:absolute;left:6.5px;top:5px;width:55px;height:45px;border-radius:10px;background:#b6cbc6}}
#save{{position:absolute;left:0;width:720px;top:893px;text-align:center;color:#fff;font-size:22px;font-weight:600;text-shadow:0 1px 8px rgba(0,0,0,.5)}}
#save svg{{vertical-align:-4px;margin-right:8px}}
#handle{{position:absolute;left:0;width:720px;top:1190px;text-align:center;font:500 20px 'JetBrains Mono',monospace;color:#9a9ab0;letter-spacing:.5px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="720" data-height="1280">
<div id="bg"><div class="blob" id="b1"></div><div class="blob" id="b2"></div><div id="grid"></div></div>
<div id="pill">Top 10 Claude Skills</div>
{chr(10).join(cards)}
<div id="trk" class="clip" data-start="{LEAD}" data-duration="{round(TOTAL-LEAD,2)}" data-track-index="2"><div id="chip"></div>{cells}</div>
<div id="save"><svg width="18" height="22" viewBox="0 0 18 22" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"><path d="M3 2h12v18l-6-4.5L3 20z"/></svg>Save this for later</div>
<div id="handle">@developerganesh</div>
</div>
<script>
const D=[{data}], COL={{{",".join(f'{n}:"{c}"' for n,_,_,_,_,c in D)}}};
const PITCH=5,CW=112,CH=86;
function mkThr(seed){{let a=seed*9301+49297,t=[];for(let j=0;j<CH;j++)for(let i=0;i<CW;i++){{a=(Math.imul(a,1103515245)+12345)&0x7fffffff;const r=a/0x7fffffff,n=(Math.sin(i*.11+seed)*Math.sin(j*.13+seed*2)+1)/2;t.push(.6*r+.4*n);}}return t;}}
function drawMask(cv,thr,d){{const c=cv.getContext("2d");c.clearRect(0,0,560,426);c.fillStyle="#14141c";for(let j=0;j<CH;j++)for(let i=0;i<CW;i++)if(thr[j*CW+i]<d)c.fillRect(i*PITCH,j*PITCH,4,4);}}
const tl=gsap.timeline({{paused:true}});
tl.from("#pill",{{scale:.92,autoAlpha:0,duration:.35,ease:"back.out(2)"}},0);
tl.from("#save",{{autoAlpha:0,y:10,duration:.3}},{LEAD});
tl.to("#b1",{{x:120,y:60,duration:{TOTAL},ease:"none"}},0).to("#b2",{{x:-120,y:-80,duration:{TOTAL},ease:"none"}},0);
D.forEach(([n,v],i)=>{{
  const s={LEAD}+i*{STEP}, st={{p:0}};
  // rank tracker: one chip slides to the new rank; numbers recolour as ranks pass
  if(i===0) tl.set("#chip",{{x:0,backgroundColor:COL[n]}},s);
  else tl.to("#chip",{{x:(10-n)*54.7,backgroundColor:COL[n],duration:.32,ease:"back.out(1.5)"}},s);
  tl.to("#t"+n,{{color:"#14141c",duration:.15}},s+.1);
  if(i>0) tl.to("#t"+(n+1),{{color:"#fff",duration:.15}},s);
  // pixel-dither dissolve: dense dark grid for 2 frames, then it thins out in clumps (~0.33 s)
  const cv=document.querySelector("#g"+n+" .mask"), thr=mkThr(n+3), m={{d:1.001}};
  drawMask(cv,thr,m.d);
  tl.to(m,{{d:0,duration:.33,ease:"none",onUpdate(){{drawMask(cv,thr,m.d);}}}},s+.067);
  tl.to("#b1",{{backgroundColor:COL[n],duration:.4}},s);
  tl.to(st,{{p:1,duration:{COUNT},ease:"back.out(1.3)",onUpdate(){{
    const x=v*st.p; document.getElementById("v"+n).textContent=(x<100?x.toFixed(1):Math.round(x))+"k";
    document.getElementById("f"+n).style.width=Math.min(100,x/{MAXV}*100)+"%";}}}},s+.067);
}});
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>'''
open("index.html","w",encoding="utf-8").write(html)

# Stacked Term Cards - edit the CONFIG block, then run: python build_html.py
# ---------------- CONFIG ----------------
EYEBROW="AI GLOSSARY"
TITLE_NUM="20"                      # big amber number in the title ("" for none)
TITLE_REST="terms you should<br>know in AI"
HANDLE="@developerganesh"
FOOT="Save this for later"          # line under the progress bar ("" for none)
ORDER="forward"                     # "forward": 1 -> N   |   "countdown": N -> 1
STEP=2.6                            # seconds each term stays in front
BGM=None; BGM_VOLUME=0.25            # background music file in assets/, e.g. "assets/bgm.mp3" (None = silent)
LEAD=0.5; HOLD=2.0                  # title-only lead-in; hold on the last card
PALETTE=["#5b92e6","#e6b13b","#3b9d93","#ea6a4b","#c656c9","#a6bb50","#ee9544","#a894f0"]
# (term, sub-label, category, plain meaning, "like..." analogy) - listed in rank order 1..N
TERMS=[
("LLM","Large Language Model","MODELS","AI trained on huge amounts of text to predict the next word.","Autocomplete that read the whole internet."),
("Transformer","The design behind LLMs","MODELS","A design that lets a model weigh which words matter most to each other.","A reader who highlights the key words."),
("Foundation Model","One model, many jobs","MODELS","A big general model you can adapt to many different tasks.","A graduate you can train for any job."),
("Diffusion Model","Images from noise","MODELS","Makes images by removing noise from random static, step by step.","A sculptor revealing a statue."),
("Token","Chunk of text","BASICS","A small piece of text, about three quarters of a word, that a model reads and writes.","Lego bricks for sentences."),
("Parameters","The model's dials","BASICS","The numbers a model adjusts while learning. More usually means more capable.","Dials on a giant mixing desk."),
("Context Window","Short-term memory","BASICS","How much text the model can look at in one go.","A desk that only fits so many pages."),
("Prompt","Your instruction","USING","The question or instruction you give the model.","The order you hand the chef."),
("System Prompt","Hidden ground rules","USING","Instructions that set the model's role and limits before you type anything.","A job description on day one."),
("Temperature","The creativity dial","USING","Controls how random the model's word choices are.","Play it safe, or surprise me."),
("Training","The learning phase","TRAINING","Showing a model lots of data so it learns patterns.","Years of studying before the exam."),
("Fine-tuning","Specialising a model","TRAINING","Extra training on your own data to teach a skill or style.","A specialist course after graduating."),
("RLHF","Learning from human feedback","TRAINING","People rate the answers so the model learns what humans prefer.","A coach scoring every attempt."),
("Inference","Using the model","TRAINING","Running a trained model to get an answer.","Sitting the exam."),
("Embedding","Meaning as numbers","SEARCH","Text turned into numbers so similar meanings sit close together.","GPS coordinates for meaning."),
("Vector Database","Search by meaning","SEARCH","Stores embeddings so you can find similar things fast.","A library shelved by meaning, not title."),
("RAG","Retrieval-Augmented Generation","SEARCH","Fetches relevant documents first, then answers using them.","An open-book exam."),
("Hallucination","Confident and wrong","SAFETY","When a model states something false with full confidence.","A friend who bluffs in a quiz."),
("Guardrails","Safety limits","SAFETY","Rules that stop a model giving harmful or off-topic answers.","Bumpers on a bowling lane."),
("AI Agent","AI that takes action","AGENTS","A model that plans, uses tools and finishes tasks by itself.","An assistant who runs the errands."),
]
# ---------------- BUILD ----------------
N=len(TERMS); GAP=40; STACK_PX=150   # every card stays in the stack; spacing tightens so the whole stack fits in STACK_PX above the front card
cats=[]
for t in TERMS:
    if t[2] not in cats: cats.append(t[2])
CC={c:PALETTE[i%len(PALETTE)] for i,c in enumerate(cats)}
seq=list(range(N)) if ORDER=="forward" else list(range(N-1,-1,-1))   # display order -> index in TERMS
TOTAL=round(LEAD+N*STEP+HOLD,2)
cards=[]; cols=[]
for i,ti in enumerate(seq):
    term,full,cat,mean,like=TERMS[ti]; col=CC[cat]; cols.append(col)
    st=round(LEAD+i*STEP,3); dur=round(TOTAL-st,3)
    fs=78 if len(term)<=12 else int(78*12.0/len(term))
    cards.append(f'''<div id="c{i}" class="clip card" data-layout-allow-overlap data-layout-ignore data-start="{st}" data-duration="{dur}" data-track-index="1" style="--a:{col};z-index:{10+i}">
  <div class="top rv"><span class="n">TERM {ti+1:02d} / {N}</span><span class="chip">{cat}</span></div>
  <div class="term rv" style="font-size:{fs}px">{term}</div><div class="full rv">{full}</div><div class="rule rv"></div>
  <div class="mean rv">{mean}</div>
  <div class="like rv"><b>LIKE</b>{like}</div><div class="dim"></div></div>''')
tick_of=[(i if ORDER=="forward" else N-1-i) for i in range(N)]
ticks=''.join(f'<i id="k{k}"></i>' for k in range(N))
audio=f'<audio id="bgm" src="{BGM}" data-start="0" data-duration="{TOTAL}" data-track-index="9" data-volume="{BGM_VOLUME}"></audio>' if BGM else ''
head=f'<em>{TITLE_NUM}</em> {TITLE_REST}' if TITLE_NUM else TITLE_REST
foot=f'<div id="foot"><svg width="16" height="20" viewBox="0 0 18 22" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"><path d="M3 2h12v18l-6-4.5L3 20z"/></svg>{FOOT}</div>' if FOOT else ''
html=f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=720, height=1280"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:720px;height:1280px;overflow:hidden;background:#0b0b12}}
#root{{position:relative;width:720px;height:1280px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;background:#0b0b12}}
#bg{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 35%,#1c1c2c 0%,#0d0d16 70%)}}
.blob{{position:absolute;border-radius:50%;filter:blur(90px);opacity:.38}}
#b1{{width:520px;height:520px;left:-160px;top:80px;background:#5b92e6}}
#b2{{width:480px;height:480px;right:-180px;top:640px;background:#c656c9}}
#grid{{position:absolute;inset:0;opacity:.07;background-image:linear-gradient(#fff 1px,transparent 1px),linear-gradient(90deg,#fff 1px,transparent 1px);background-size:60px 60px}}
#eye{{position:absolute;left:80px;top:96px;font:500 16px 'JetBrains Mono',monospace;letter-spacing:2px;color:#e6b13b}}
#ttl{{position:absolute;left:80px;top:126px;font-size:46px;font-weight:800;letter-spacing:-1.5px;line-height:1.08}}
#ttl em{{font-style:normal;color:#e6b13b}}
.card{{position:absolute;left:80px;top:400px;width:560px;height:520px;border-radius:24px;padding:30px 34px;background:linear-gradient(160deg,#1b1b2a,#12121c);border:1.5px solid rgba(255,255,255,.12);border-top:5px solid var(--a);box-shadow:0 24px 60px rgba(0,0,0,.5);transform-origin:50% 0%;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center;font:500 15px 'JetBrains Mono',monospace;color:#9a9ab0}}
.chip{{padding:5px 12px;border-radius:99px;background:var(--a);color:#14141c;font-weight:600;letter-spacing:1px}}
.term{{margin-top:44px;font-weight:800;letter-spacing:-3.5px;line-height:1;white-space:nowrap}}
.full{{margin-top:12px;font:400 19px 'JetBrains Mono',monospace;color:var(--a);white-space:nowrap}}
.rule{{margin-top:26px;height:2px;width:70px;background:var(--a)}}
.mean{{margin-top:26px;font-size:29px;font-weight:500;line-height:1.3;letter-spacing:-.3px;color:#eeeef6}}
.like{{position:absolute;left:34px;right:34px;bottom:30px;padding:14px 16px;border-radius:14px;background:rgba(255,255,255,.06);font-size:20px;color:#c9c9d8}}
.like b{{margin-right:12px;font:600 14px 'JetBrains Mono',monospace;letter-spacing:1.5px;color:var(--a)}}
.dim{{position:absolute;inset:0;background:#0b0b12;opacity:0;border-radius:20px}}
#prog{{position:absolute;left:80px;top:990px;width:560px;display:flex;gap:4px}}
#prog i{{flex:1;height:8px;border-radius:4px;background:rgba(255,255,255,.12)}}
#foot{{position:absolute;left:0;width:720px;top:1030px;text-align:center;font-size:21px;font-weight:600;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.5)}}
#foot svg{{vertical-align:-3px;margin-right:8px}}
#handle{{position:absolute;left:0;width:720px;top:1190px;text-align:center;font:500 20px 'JetBrains Mono',monospace;color:#9a9ab0;letter-spacing:.5px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="720" data-height="1280">
{audio}
<div id="bg"><div class="blob" id="b1"></div><div class="blob" id="b2"></div><div id="grid"></div></div>
<div id="eye">{EYEBROW}</div><div id="ttl">{head}</div>
{chr(10).join(cards)}
<div id="prog">{ticks}</div>{foot}
<div id="handle">{HANDLE}</div></div>
<script>
const COL={cols},TICK={tick_of},N={N},STEP={STEP},LEAD={LEAD},GAP={GAP},STACK={STACK_PX},TOTAL={TOTAL};
const gap=m=>Math.min(GAP,STACK/Math.max(1,m)), ssc=m=>Math.min(.05,.24/Math.max(1,m)), dm=k=>Math.min(.75,.22*k);
const tl=gsap.timeline({{paused:true}});
tl.to("#b1",{{x:120,y:60,duration:TOTAL,ease:"none"}},0).to("#b2",{{x:-120,y:-80,duration:TOTAL,ease:"none"}},0);
tl.from("#eye",{{autoAlpha:0,y:8,duration:.3}},0).from("#ttl",{{autoAlpha:0,y:12,duration:.4}},.1);
if(document.getElementById("foot")) tl.from("#foot",{{autoAlpha:0,duration:.4}},LEAD);
for(let j=0;j<N;j++){{
  const s=LEAD+j*STEP;
  tl.fromTo("#c"+j,{{y:170,autoAlpha:0}},{{y:0,autoAlpha:1,duration:.5,ease:"back.out(1.25)"}},s);
  tl.from("#c"+j+" .rv",{{autoAlpha:0,y:14,duration:.3,stagger:.1,ease:"power2.out"}},s+.22);
  tl.to("#b1",{{backgroundColor:COL[j],duration:.5}},s);
  tl.to("#k"+TICK[j],{{backgroundColor:COL[j],duration:.25}},s+.1);
  for(let i=0;i<j;i++){{const k=j-i;
    tl.fromTo("#c"+i,{{y:-gap(j-1)*(k-1),scale:1-ssc(j-1)*(k-1)}},{{y:-gap(j)*k,scale:1-ssc(j)*k,duration:.5,ease:"power3.out",immediateRender:false}},s);
    tl.fromTo("#c"+i+" .dim",{{opacity:dm(k-1)}},{{opacity:dm(k),duration:.5,immediateRender:false}},s);
  }}
}}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>'''
open("index.html","w",encoding="utf-8").write(html)
print("TOTAL",TOTAL,"terms",N,"order",ORDER)

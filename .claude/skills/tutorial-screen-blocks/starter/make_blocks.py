"""python make_blocks.py  ->  blocks/<name>.html : one standalone HyperFrames composition per block (sample content)
plus blocks/manifest.json (composition id and duration). Mount one with:
<div id="block-cli" data-composition-id="block-cli" data-composition-src="blocks/cli.html" data-start="0" data-duration="8" data-width="1080" data-height="1920"></div>"""
import blocks2, compgen
CFG = dict(margin=36, stage_h=800)
CODE = "def average(nums):\n    total = sum(nums)\n    return total / len(nums)\n\nprint(average([]))\n"
SAMPLES = dict(
    editor_typing=dict(file="main.py", code='for n in ["Ada", "Linus"]:\n    print(f"Hello, {n}!")\n', output=["Hello, Ada!", "Hello, Linus!"]),
    terminal=dict(items=[dict(cmd="npm start", out=[("> node server.js", "gr"), "Server running at http://localhost:3000"], highlight="http://localhost:3000")]),
    powershell=dict(items=[dict(cmd="winget install --id Cloudflare.cloudflared", out=[dict(progress=19.6, secs=1.8), ("Successfully installed", "g")])]),
    browser=dict(url="my-site.example.com", page="site", then="error"),
    follow_card=dict(name="developerganesh", bio=["Dev tutorials, made simple"], link="github.com/developerganesh"),
    keys=dict(combos=[dict(keys=["Ctrl", "Shift", "P"], label="Command palette")]),
    cli=dict(items=[dict(cmd="pip install requests", out=[dict(spinner="Collecting requests", secs=1.3), dict(progress=24.8, secs=1.6), ("Successfully installed requests", "g")])]),
    diff=dict(before=CODE, after=CODE.replace("len(nums)", "len(nums) if nums else 0")),
    traceback=dict(code=CODE, bad_line=3, fix="    return total / len(nums) if nums else 0",
                   traceback=[("Traceback (most recent call last):", "rd"), ('  File "main.py", line 3, in average', "gr"), ("ZeroDivisionError: division by zero", "rd")], fixed_output=["0"]),
    callout=dict(code=CODE, callouts=[dict(line=3, label="Divides by zero on []", style="box")]),
    step=dict(badge_text="STEP 1/5", title="Fix the [[bug]]", sub="Find it, read it, fix it"),
    browser_load=dict(url="my-site.example.com", split_code="<h1>My site</h1>"),
    explorer=dict(rows=[dict(name="PROJECT", dir=True), dict(name="src", dir=True, depth=1), dict(name="app.py", depth=2, step=1, rename_to="main.py", rename_step=2)]),
    palette=dict(query="python select", items=[("Python: Select Interpreter", ""), ("Python: Run File", "Ctrl+F5")]),
    toast=dict(toasts=[dict(title="Server started", text="http://localhost:3000"), dict(title="Git push complete", text="main -> origin/main", color="#0078d4", icon="&uarr;")]),
    before_after=dict(before="for i in range(len(xs)):\n    print(xs[i])\n", after="for x in xs:\n    print(x)\n"),
    chat=dict(prompt="What is a decorator?", answer="A decorator wraps a function to add behavior without changing its code."),
    code_flow=dict(code="print([n * 2 for n in [1, 2, 3]])\n", output=["[2, 4, 6]"]),
)
if __name__ == "__main__":
    m = compgen.write_library(SAMPLES, CFG)
    for k, v in m.items(): print(k, v["duration"])

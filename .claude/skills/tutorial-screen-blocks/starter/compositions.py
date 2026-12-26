"""Compositions = named recipes that expand into an ordered list of blocks.
Each returns a list of scene dicts. Combine with compose(...); steps get 'Step i/N' badges automatically."""
import blocks2

def numbered(scenes, label="Step"):
    """give every scene that has a 'caption' a 'Step i/N' badge"""
    caps = [s for s in scenes if s.get("caption")]
    for i, s in enumerate(caps, 1): s["badge"] = f"{label} {i}/{len(caps)}"
    return scenes

def compose(*parts, steps=True):
    out = [s for p in parts for s in p]
    return numbered(out) if steps else out

def intro(title, sub=""):
    return [dict(block="step", badge_text="START", title=title, sub=sub, dur=2.8)]

def outro(name="developerganesh", text="Follow for more", **kw):
    return [dict(block="follow_card", name=name, bio=[text], **kw)]

def fix_the_bug(code, bad_line, fix, traceback, fixed_output, file="main.py"):
    """see the error -> read it -> highlight the line -> type the fix -> diff -> rerun"""
    old = code.rstrip("\n").split("\n"); new = list(old); new[bad_line - 1] = fix
    return [
        dict(block="traceback", file=file, code=code, bad_line=bad_line, fix=fix, traceback=traceback, fixed_output=fixed_output, caption="Run it and read the error"),
        dict(block="callout", file=file, code=code, callouts=[dict(line=bad_line, label="This is the line that breaks", style="box")], caption="Find the line"),
        dict(block="diff", file=file, before=code, after="\n".join(new), label="THE FIX", caption="Apply the fix"),
    ]

def install_and_run(package, code, output, file="main.py", pip="pip install"):
    """pip install -> write the code -> run it"""
    return [
        dict(block="cli", title="Terminal", caption=f"Install {package}", items=[dict(cmd=f"{pip} {package}",
             out=[dict(spinner=f"Collecting {package}", secs=1.3), dict(progress=24.8, secs=1.6), (f"Successfully installed {package}", "g")])]),
        dict(block="editor_typing", file=file, code=code, output=output, run=True, caption="Write the code"),
    ]

def explain_code(code, callouts, file="main.py", result=None):
    """annotate code line by line, optionally show the result flow"""
    s = [dict(block="callout", file=file, code=code, callouts=callouts, caption="Walk through the code")]
    if result: s.append(dict(block="code_flow", code=code, output=result, caption="What it prints"))
    return s

def show_website(url="my-site.trycloudflare.com", project="local project", start_cmd="npm start", tunnel_cmd=None, site=None):
    """the 'show your site to a client' flow from the reference video"""
    tunnel_cmd = tunnel_cmd or "cloudflared tunnel --url http://localhost:3000"
    return [
        dict(block="terminal", project=project, caption="Run the project locally", items=[
            dict(cmd=start_cmd, out=[("> node server.js", "gr"), "", "Server running at http://localhost:3000"], highlight="http://localhost:3000")]),
        dict(block="powershell", caption="Install the tunnel tool", items=[dict(cmd="winget install --id Cloudflare.cloudflared",
             out=[dict(progress=19.6, secs=1.8), ("Successfully installed", "g")])]),
        dict(block="terminal", project=project, caption="Start the tunnel", items=[dict(cmd=tunnel_cmd, cmd_cls="yw",
             out=["INF Your quick Tunnel has been created!", "INF https://" + url], highlight="https://" + url)]),
        dict(block="browser_load", url=url, site=site or {}, caption="Open the public link", hold=3.0),
    ]

def ask_ai(prompt, answer, title="AI Assistant"):
    return [dict(block="chat", title=title, prompt=prompt, answer=answer, caption="Ask the AI")]

def refactor(before, after, file="main.py"):
    return [dict(block="before_after", before=before, after=after, file=file, caption="Before and after")]

def setup_project(rows):
    return [dict(block="explorer", rows=rows, caption="Set up the project"),
            dict(block="palette", query="python select", items=[("Python: Select Interpreter", ""), ("Python: Run File", "Ctrl+F5"), ("Git: Commit", "")], caption="Pick the interpreter")]

REGISTRY = dict(fix_the_bug=fix_the_bug, install_and_run=install_and_run, explain_code=explain_code, show_website=show_website,
                ask_ai=ask_ai, refactor=refactor, setup_project=setup_project)

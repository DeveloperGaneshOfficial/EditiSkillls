"""Portrait 2K premium cover, text only.  python cover.py TITLE "one short line" out.png [gold|editorial|poster]"""
import os, shutil, subprocess, sys, tempfile
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(os.path.dirname(SKILL), "hyperframes", "scripts", "plugin-cli.mjs")

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><script src="assets/gsap.min.js"></script>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 720px; height: 1280px; overflow: hidden; background: #0d0719; }
#film { width: 720px; height: 1280px; position: relative; font-family: "Playfair Display"; text-align: center;
  background: radial-gradient(ellipse 620px 720px at 50% 48%, #35205f 0%, #1c1035 52%, #0b0616 100%); }
.frame { position: absolute; left: 56px; top: 196px; width: 608px; height: 888px; border: 2px solid #c9a45c; }
.inner { position: absolute; left: 70px; top: 210px; width: 580px; height: 860px; border: 1px solid rgba(201,164,92,.45); }
.row { position: absolute; left: 0; width: 720px; white-space: nowrap; }
.kicker { top: 330px; font-size: 40px; font-weight: 700; letter-spacing: 18px; padding-left: 18px; color: #e6c98a; }
.rule { position: absolute; left: 300px; width: 120px; height: 2px; background: #c9a45c; }
.title { top: 500px; height: 260px; line-height: 250px; font-size: SIZEpx; font-weight: 900; font-style: italic; }
.title span { padding: 0 24px; background: linear-gradient(180deg, #fff3cf 20%, #e8bd62 55%, #a9772b 90%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.line { top: 850px; font-size: 40px; font-weight: 400; font-style: italic; color: #f3ecdd; }
.handle { top: 990px; font-size: 26px; font-weight: 400; letter-spacing: 3px; color: #b8a6d6; }
</style></head>
<body>
<div id="film" data-composition-id="film" data-width="720" data-height="1280" data-start="0" data-duration="0.5" data-fps="30">
  <div class="frame"></div><div class="inner"></div>
  <div class="row kicker">PYTHON</div>
  <div class="rule" style="top: 420px"></div>
  <div class="row title"><span>TITLE</span></div>
  <div class="rule" style="top: 804px"></div>
  <div class="row line">LINE</div>
  <div class="row handle">@developerganesh</div>
</div>
<script>window.__timelines = window.__timelines || {}; window.__timelines.film = gsap.timeline({ paused: true });</script>
</body></html>
"""

def shell(bg, css, body):
    head = PAGE[:PAGE.index("#film {")]
    tail = PAGE[PAGE.index("<script>window"):]
    return (head.replace("background: #0d0719;", "background: " + bg + ";") + "#film { width: 720px; height: 1280px; position: relative; overflow: hidden; background: " + bg + "; }\n"
            ".t { position: absolute; white-space: nowrap; }\n" + css + "</style></head>\n<body>\n"
            '<div id="film" data-composition-id="film" data-width="720" data-height="1280" data-start="0" data-duration="0.5" data-fps="30">\n'
            + body + "\n</div>\n" + tail)


# light magazine page: black serif, one red accent, left aligned
EDITORIAL = shell("#f3eee3", """#film { font-family: "EB Garamond"; color: #15120f; background-image: radial-gradient(circle, #c3b8a0 2px, transparent 2.6px); background-size: 36px 36px; background-position: 0 4px; }
.kicker { left: 64px; top: 236px; font-size: 34px; font-weight: 700; letter-spacing: 12px; }
.bar { position: absolute; left: 64px; width: 592px; background: #15120f; }
.title { left: 58px; top: 400px; font-size: SIZEpx; line-height: 1.1; font-weight: 400; letter-spacing: -4px; }
.dot { color: #c8341f; }
.line { left: 64px; top: 740px; font-size: 62px; font-style: italic; color: #c8341f; }
.handle { left: 64px; top: 1032px; font-size: 32px; letter-spacing: 2px; }
""", """<div class="t kicker">PYTHON</div><div class="bar" style="top: 298px; height: 5px"></div>
<div class="t title">TITLE<span class="dot">.</span></div>
<div class="t line">LINE</div>
<div class="bar" style="top: 994px; height: 2px"></div><div class="t handle">@developerganesh</div>""")

# tall condensed poster: black, one acid-lime block
POSTER = shell("#0c0c0e", """#film { font-family: "League Gothic"; color: #f5f5f0; text-align: center; text-transform: uppercase; }
.t { left: 0; width: 720px; }
.kicker { top: 236px; font-size: 76px; letter-spacing: 26px; padding-left: 26px; color: #c8f53c; }
.title { top: 350px; font-size: SIZEpx; line-height: 450px; }
.block { position: absolute; left: 60px; top: 842px; width: 600px; height: 118px; background: #c8f53c; }
.line { top: 850px; font-size: 66px; line-height: 102px; letter-spacing: 2px; color: #0c0c0e; }
.handle { top: 1030px; font-size: 40px; letter-spacing: 5px; text-transform: none; color: #8d8d93; }
""", """<div class="t kicker">Python</div><div class="t title">TITLE</div><div class="block"></div>
<div class="t line">LINE</div><div class="t handle">@developerganesh</div>""")


def main(title, line, out, style="editorial"):
    with tempfile.TemporaryDirectory() as tmp:
        project = os.path.join(tmp, "cover")
        shutil.copytree(os.path.join(SKILL, "starter"), project)
        page = {"gold": PAGE, "editorial": EDITORIAL, "poster": POSTER}[style]
        size = int(min(*{"gold": (190, 1000 / len(title)), "editorial": (250, 1350 / len(title)), "poster": (410, 1900 / len(title))}[style]))
        if style == "editorial" and " " in title:
            # one word per line, sized by the longest
            size = int(min(150, 1350 / max(map(len, title.split(" ")))))
            title = title.replace(" ", "<br>")
        with open(os.path.join(project, "index.html"), "w", encoding="utf-8") as f:
            f.write(page.replace("SIZE", str(size)).replace("TITLE", title).replace("LINE", line))
        video = os.path.join(tmp, "cover.mp4")
        subprocess.run(["node", CLI, "render", "--fps", "30", "--quality", "high", "--resolution", "portrait-1440p", "-o", video], cwd=project, check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.3", "-i", video, "-frames:v", "1", os.path.abspath(out)], check=True)
    print(os.path.basename(out))


if __name__ == "__main__":
    main(*sys.argv[1:5])

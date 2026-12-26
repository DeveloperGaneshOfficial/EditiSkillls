"""Portrait 2K cover for a lesson: text only.  python thumb.py lesson.json out.png
The lesson's "thumb" holds {"title": "LISTS"}."""
import json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(os.path.dirname(SKILL), "hyperframes", "scripts", "plugin-cli.mjs")


def main(lesson_file, out):
    with open(lesson_file, encoding="utf-8") as f:
        lesson = json.load(f)
    title = lesson["thumb"]["title"]
    if max(map(len, title.split(" "))) > 10:
        raise SystemExit("thumbnail: no word longer than 10 characters")
    content = {"duration": 0.5, "handle": lesson["handle"], "thumb": {"title": title},
               "figure": [], "code": [], "output": []}
    with tempfile.TemporaryDirectory() as tmp:
        project = os.path.join(tmp, "thumb")
        shutil.copytree(os.path.join(SKILL, "starter"), project)
        with open(os.path.join(project, "assets", "content.js"), "w", encoding="utf-8") as f:
            f.write("window.CONTENT = " + json.dumps(content) + ";\n")
        page = os.path.join(project, "index.html")
        with open(page, encoding="utf-8") as f:
            html = f.read()
        with open(page, "w", encoding="utf-8") as f:
            f.write(re.sub(r'data-duration="[\d.]+"', 'data-duration="0.5"', html))
        video = os.path.join(tmp, "thumb.mp4")
        subprocess.run(["node", CLI, "render", "--fps", "30", "--quality", "high", "--resolution", "portrait-1440p", "-o", video],
                       cwd=project, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.3", "-i", video, "-frames:v", "1", os.path.abspath(out)], check=True)
    print(os.path.basename(out))


if __name__ == "__main__":
    main(*sys.argv[1:3])

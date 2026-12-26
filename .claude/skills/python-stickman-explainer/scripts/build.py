"""Build a code stickman film from a lesson file.  python build.py lesson.json <project dir>
Runs every program with Python for its real output, times the events, writes assets/content.js,
sets the duration in index.html and makes assets/soundtrack.m4a."""
import io, json, os, re, subprocess, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound

CHAR, STEP_Y, BASE_Y = 0.1, 57, 912


def real_output(lines):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec("\n".join(lines), {})
    return buf.getvalue().rstrip("\n").split("\n")


def check_coverage(lesson):
    """"methods": "list" needs every public method of the type, "covers" needs each listed text.
    "other_parts" holds what the other parts of the same topic teach."""
    typed = []
    for step in lesson["steps"]:
        typed += step.get("type", [])
        if "edit" in step:
            typed.append(step["edit"][2])
    used = "\n".join(typed) + "\n" + lesson.get("other_parts", "")
    missing = [x for x in lesson.get("covers", []) if x not in used]
    kind = lesson.get("methods")
    if kind:
        every = [m for m in dir(getattr(__import__("builtins"), kind)) if not m.startswith("_")]
        missing += [f".{m}(" for m in every if f".{m}(" not in used]
    if missing:
        raise SystemExit(f"topic not fully covered, missing: {missing}")


def build(lesson):
    check_coverage(lesson)
    figure = [{"at": 0, "walkIn": 260, "dur": 1.45}, {"at": 1.5, "pose": "crouch", "dur": 0.35}]
    code, output, lines, shown = [], [], [], []
    t, pose = 2.05, "crouch"
    titles = []
    pace = lesson.get("pace", {})
    per_char, default_hold, gap = pace.get("char", CHAR), pace.get("hold", 0.8), pace.get("gap", 0.4)

    def set_pose(p, at):
        nonlocal pose
        if p != pose:
            figure.append({"at": round(at, 2), "pose": p, "dur": 0.35})
            pose = p

    def drop(at):
        for o in shown:
            o["until"] = round(at, 2)
        shown.clear()

    for step in lesson["steps"]:
        if "title" in step:
            if lines and lesson.get("camera"):
                # stand up, walk to the next station, sit down again; the old code and output stay behind
                set_pose("stand", t)
                code.append({"at": round(t + 0.4, 2), "clear": True, "next": True})
                figure.append({"at": round(t + 0.4, 2), "walk": True, "dur": 1.5})
                drop(t + 0.2)  # clear the floor before he walks over it
                lines.clear()
                set_pose("crouch", t + 1.95)
                t += 2.35
            elif lines:
                code.append({"at": round(t, 2), "clear": True})
                drop(t)
                lines.clear()
                set_pose("crouch", t)
                t += 0.4
            titles.append({"at": round(t, 2), "text": step["title"]})
            t += 0.2
        elif "type" in step:
            for text in step["type"]:
                indent = len(text) - len(text.lstrip(" "))
                if len(text) > 32:
                    raise SystemExit(f"line over 32 characters: {text}")
                if len(lines) >= 5:
                    raise SystemExit(f"more than 5 code lines at: {text}")
                end = t + (len(text) - indent) * per_char
                e = {"at": round(t, 2), "line": len(lines), "type": text, "end": round(end, 2)}
                if indent:
                    e["from"] = " " * indent
                code.append(e)
                lines.append(text)
                t = end + gap
        elif "run" in step:
            out = real_output(lines)
            if len(out) > 4 or max(map(len, out)) > 14 or not out[0]:
                raise SystemExit(f"output does not fit the style: {out}")
            wide = max(map(len, out)) > 8
            if wide:
                if len(lines) > 4:
                    raise SystemExit("a wide output needs at most 4 code lines")
                set_pose("stand", t)
                t += 0.4
            t += 0.25
            code.append({"at": round(t, 2), "run": list(range(len(lines))), "hold": 0.85})
            size = 38 if max(map(len, out)) <= 8 else 34
            x = 186 if size == 38 else 200
            if len(out) == 1 and len(shown) == 1:
                new = {"at": round(t + 0.05, 2), "how": "dot", "text": out[0], "x": x, "y": BASE_Y, "size": size}
                shown[0]["swap"] = round(t + 0.45, 2)
                shown.clear()
                output.append(new)
                shown.append(new)
                t += 0.65
            else:
                drop(t)
                for i, text in enumerate(out):
                    new = {"at": round(t + 0.1 + i * 0.22, 2), "how": "fly", "text": text, "x": x, "y": BASE_Y - STEP_Y * (len(out) - 1 - i), "size": size}
                    output.append(new)
                    shown.append(new)
                t += 0.7 + 0.22 * len(out)
            t += step.get("hold", default_hold)
        elif "edit" in step:
            i, old, new = step["edit"]
            col = lines[i].rindex(old)
            code.append({"at": round(t, 2), "select": [[i, col, col + len(old)]]})
            lines[i] = lines[i][:col] + new + lines[i][col + len(old):]
            code.append({"at": round(t + 0.5, 2), "line": i, "put": lines[i]})
            t += 0.85
        elif "clear" in step:
            code.append({"at": round(t, 2), "select": [[i, 0, len(s)] for i, s in enumerate(lines)]})
            code.append({"at": round(t + 0.3, 2), "clear": True})
            drop(t + 0.3)
            lines.clear()
            set_pose("crouch", t + 0.35)
            t += 0.95

    set_pose("stand", t)
    t += 0.45
    output.append({"at": round(t, 2), "text": lesson["takeaway"], "x": 360, "y": 1040, "size": 40, "color": "yellow", "dur": 0.35})
    figure.append({"at": round(t + 0.25, 2), "hop": 22, "dur": 0.75})
    for i, h in enumerate(titles):
        h.update(n=i + 1, of=len(titles))
    film = {"handle": lesson["handle"], "figure": figure, "code": code, "output": output, "titles": titles, "part": lesson.get("part")}
    if lesson.get("cta", True) is False:
        return {"duration": round(t + 2.8, 1), **film}
    at = round(t + 1.4, 1)
    film["cta"] = {"at": at, "follow": round(at + 1.0, 2), "subscribe": round(at + 1.7, 2)}
    if isinstance(lesson.get("cta"), str):
        film["cta"]["text"] = lesson["cta"]
    return {"duration": round(at + 3.0, 1), **film}


def main(lesson_file, project):
    with open(lesson_file, encoding="utf-8") as f:
        lesson = json.load(f)
    c = build(lesson)
    if lesson.get("intro"):
        # the figure is already on screen after the opening, so no second walk-in; the lesson starts 1.4 s in
        c["figure"] = [f for f in c["figure"] if not f.get("walkIn")]
        # with the side camera he also has to walk from the opening to the first station
        off = 4.9 if lesson.get("camera") else 3.6
        c["intro"], c["offset"] = lesson["intro"], off
        c["duration"] = round(c["duration"] + off, 1)
    if lesson.get("camera"):
        c["camera"] = True
        # "walks": ["right", "left", ...], one per change of concept; left out, they alternate
        c["walks"] = [1 if d == "right" else -1 for d in lesson.get("walks", [])]
    if lesson.get("theme"):
        c["theme"] = lesson["theme"]
    if c["duration"] >= 60:
        raise SystemExit(f"video is {c['duration']} s, it must be under 60: drop the least important concept, do not speed it up")
    assets = os.path.join(project, "assets")
    with open(os.path.join(assets, "content.js"), "w", encoding="utf-8") as f:
        f.write("// Built by build.py from the lesson file. Edit the lesson, not this.\nwindow.CONTENT = " + json.dumps(c, indent=1) + ";\n")
    wav = os.path.join(assets, "sound.wav")
    sound.render(c, wav, lesson.get("key", 0))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", os.path.join(assets, "soundtrack.m4a")], check=True)
    os.remove(wav)
    page = os.path.join(project, "index.html")
    with open(page, encoding="utf-8") as f:
        html = f.read()
    d = str(c["duration"])
    html = re.sub(r'data-duration="[\d.]+"', f'data-duration="{d}"', html)
    if c.get("theme") == "light":
        html = html.replace("#1c1030", "#ffffff")
    audio = f'<audio id="music" src="assets/soundtrack.m4a" data-start="0" data-duration="{d}" data-track-index="5"></audio>'
    html = re.sub(r'<!-- add the sound:.*?-->|<audio id="music".*?</audio>', audio, html)
    with open(page, "w", encoding="utf-8") as f:
        f.write(html)
    runs = [e["at"] + 0.9 + c.get("offset", 0) for e in c["code"] if e.get("run")]
    print(os.path.basename(project), "duration", d, "stills", ",".join(f"{x:.1f}" for x in runs + ([c["cta"]["at"] - 0.2, c["cta"]["at"] + 0.8] if "cta" in c else []) + [c["duration"] - 0.4]))


if __name__ == "__main__":
    main(*sys.argv[1:3])

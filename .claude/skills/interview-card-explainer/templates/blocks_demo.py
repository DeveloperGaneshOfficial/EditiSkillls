"""Showcase of every iclib block, one per scene, with placeholder timings (no voiceover).
Run:  python blocks_demo.py <project_dir>            (add SAFE=1 for safe-zone mode)
<project_dir> must be a HyperFrames project (npx hyperframes init). Use it to see how each block is called."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
ROOT = os.path.abspath(sys.argv[1])

MARKED = [
 "Terminal card **types** the commands and colours the output.",
 "Request and response card shows **method**, URL, headers and the body.",
 "Architecture map sends **packets** along the arrows.",
 "Sequence diagram draws numbered **arrows** in order.",
 "Diff card shows the **before** and **after** lines.",
 "File tree opens **folders** as they are named.",
 "Comparison table puts two options **side by side**.",
 "Metric card **counts up** one big number.",
 "Chart card draws **bars** and a line.",
 "Quiz card lights the **right** answer.",
 "Interview **sticker**, hook and callout chip open an interview scene.",
 "Overview row lists the **parts**, a callout names the first.",
 "A **bad** answer next to a **good** one, then the common **trap**.",
 "Compare split shows **the difference** between two ideas.",
 "Annotated code points at **sub** and **exp**, with a moving highlight.",
 "Cheat sheet recaps the **key lines** to screenshot.",
]
DUR = [5.5] * len(MARKED)
START = [round(5.5 * i, 3) for i in range(len(MARKED))]
VO_END = round(5.5 * len(MARKED), 3)

import iclib
iclib.init(ROOT, MARKED, START, DUR, VO_END, voice=False)
from iclib import *

for i in range(len(MARKED)):
    SCENES.append((f"s{i:02d}", START[i], DUR[i] + (iclib.TAIL if i == len(MARKED) - 1 else 0)))

def last(i): return i == len(MARKED) - 1

# 0 terminal
S("s00", "teal", DUR[0], [
    step_tracker("st0", 58, 150, 300, 5, 1, 0.3, acc="teal"),
    terminal("tm0", 58, 220, 604, [
        ("cmd", "pip install fastapi uvicorn"), ("out", "Collecting fastapi"), ("dim", "Downloading fastapi-0.115.0-py3-none-any.whl"),
        ("ok", "Successfully installed fastapi uvicorn"), ("cmd", "uvicorn main:app --reload"),
        ("ok", "INFO  Uvicorn running on http://127.0.0.1:8000"), ("err", "WARNING  reload is slow on network drives")],
        [0.5, 1.9, 2.3, 2.8, 3.3, 4.6, 5.0], L=0)], label="TERMINAL CARD", h=480)

# 1 request / response
S("s01", "violet", DUR[1], [
    request_response("rr1", 58, 150, 604, "POST", "/token",
        [("Content-Type", "application/x-www-form-urlencoded"), ("Accept", "application/json")],
        ['username=ganesh&password=••••'], (200, "OK", "ok"), [0.4, 3.6], L=1)], label="REQUEST AND RESPONSE", h=470)

# 2 architecture
S("s02", "teal", DUR[2], [
    architecture("ar2", 58, 170,
        [("c", "Client", "browser", "client", 0, 0), ("s", "Server", "FastAPI", "server", 1, 0), ("d", "Database", "postgres", "db", 2, 0),
         ("k", "Cache", "redis", "box", 1, 1)],
        [("c", "s", "REQUEST", ""), ("s", "d", "QUERY", ""), ("s", "k", "MISS", "err")],
        [0.4, 0.9, 1.4, 2.0], [1.2, 2.0, 2.8], packets={0: [1.9, 3.6], 1: [2.7], 2: [3.4]}, L=2)], label="ARCHITECTURE MAP", h=420)

# 3 sequence
S("s03", "violet", DUR[3], [
    sequence("sq3", 58, 170, 604, ["Client", "API", "Database"],
        [(0, 1, "POST /login", ""), (1, 2, "SELECT user", ""), (2, 1, "user row", "ok"), (1, 0, "200 + token", "ok"), (0, 1, "GET /me (no token)", ""), (1, 0, "401", "err")],
        0.3, [0.9, 1.6, 2.3, 3.0, 3.7, 4.4], L=3)], label="SEQUENCE DIAGRAM", h=470)

# 4 diff
S("s04", "amber", DUR[4], [
    diff("df4", 58, 170, 604, [(" ", "def login(form):"), ("-", '    SECRET_KEY = "abc123"'), ("+", '    SECRET_KEY = os.environ["SECRET_KEY"]'),
        (" ", "    user = authenticate(form)"), ("-", "    token = jwt.encode(data, SECRET_KEY)"), ("+", '    token = jwt.encode(data, SECRET_KEY, algorithm="HS256")')],
        [0.5, 1.0, 1.5, 2.2, 2.7, 3.2], L=4)], label="DIFF CARD", h=400)

# 5 file tree
S("s05", "teal", DUR[5], [
    filetree("ft5", 58, 170, 604, [
        (0, "app", "dir", "", False), (1, "main.py", "file", "routes", True), (1, "auth.py", "file", "jwt", True), (1, "models.py", "file", "", False),
        (0, "tests", "dir", "", False), (1, "test_auth.py", "file", "", False), (0, ".env", "file", "never commit", True)],
        [0.4, 0.9, 1.4, 1.9, 2.5, 3.0, 3.6], L=5)], label="FILE TREE", h=400)

# 6 comparison
S("s06", "amber", DUR[6], [
    compare_table("cp6", 58, 170, 604, "SESSION", "JWT", [
        ("Server stores state", True, False), ("Works across servers", False, True), ("Easy to revoke", True, False), ("Size per request", "small", "larger")],
        [0.3, 1.0, 1.7, 2.4, 3.1], L=6)], label="COMPARISON TABLE", h=420)

# 7 metric + tracker
S("s07", "amber", DUR[7], [
    step_tracker("st7", 58, 150, 300, 5, 4, 0.3),
    metric("mt7", 58, 250, 604, 1250000, "TOKENS ISSUED", unit="", prefix="", decimals=0, t=0.6, dur=1.8, sub="per day on a mid-size API", pct=0.72, L=7)],
    label="METRIC CARD", h=420)

# 8 charts
S("s08", "teal", DUR[8], [
    chart("bc8", 58, 150, 604, ["Plain", "Hashed", "Salted"], [12, 48, 96], [0.4, 0.9, 1.4], kind="bar", colors=["coral", "amber", "mint"], title="CRACK TIME", tag="LOWER IS WORSE", fmt="{v}h", L=8),
    chart("lc8", 58, 490, 604, ["Mon", "Tue", "Wed", "Thu", "Fri"], [20, 35, 30, 60, 85], [2.0, 4.0], kind="line", acc="violet", title="LOGINS", tag="WEEK", L=8)],
    label="CHART CARD", h=705)

# 9 quiz
S("s09", "amber", DUR[9], [
    quiz("qz9", 58, 150, 604, "Where should the JWT secret key live?",
         ["In the source code", "In an environment variable", "In the JWT payload", "In the README"], 1, [0.4, 1.1, 3.8], wrong_first=0, L=9)],
    label="QUIZ CARD", h=480)

# 10 hook + sticker + callout
S("s10", "amber", DUR[10], [
    sticker("sk10", 400, 96, 0.2, L=10),
    hook("hk10", "ACME", "INTERVIEW QUESTION", "TOKENS", "EXPLAINED.", y=170, size=92, sub="FASTAPI · AUTH", t=0.5, L=10),
    callout("co10", 58, 640, 604, "COMPILER DECIDES", "which version to call", 2.6, acc="teal", L=10)],
    h=700)

# 11 overview row + callout
S("s11", "teal", DUR[11], [
    overview_row("ov11", 58, 170, 604, "FOUR PARTS", [("Hash", "lock"), ("Sign", "key"), ("Verify", "shield"), ("Expire", "gear")],
                 [0.5, 1.1, 1.7, 2.3], L=11),
    callout("co11", 58, 440, 604, "START HERE", "hash the password first", 3.2, acc="amber", icon="lock", L=11)],
    label="OVERVIEW ROW", h=420)

# 12 answer split + trap card + focus
S("s12", "mint", DUR[12], [
    answer_split("as12", 58, 150, 604, "I store the password and compare it on login. It works fine.",
                 "I store only a salted hash and verify it on login, so a leak does not expose passwords.", [0.4, 1.8], L=12),
    trap_card("tp12", 58, 430, 604, "Saving passwords as plain text", "Hash them with a slow, salted algorithm.", [3.0, 4.0], L=12),
    focus([".tp12"], 2.9, 5.2)],
    label="ANSWER SPLIT + TRAP", h=500)

# 13 compare split
S("s13", "amber", DUR[13], [
    compare_split("cs13", 120, "THE|DIFFERENCE", "ENCODING VS ENCRYPTION",
                  ("ENCODING", "amber", "BASE64", ["Anyone can reverse it", "No key needed", "Used to carry data"]),
                  ("ENCRYPTION", "teal", "AES", ["Needs the key to read", "Hides the data", "Used to protect data"]),
                  [0.3, 1.8, 3.2], L=13)],
    h=560)

# 14 annotated code + moving highlight
_code = ["def create_access_token(username):", '    payload = {"sub": username, "exp": exp}', "    return jwt.encode(payload, SECRET_KEY)"]
S("s14", "violet", DUR[14], [
    Blk(card(58, 170, 604, 170, "AUTH.PY", "PYJWT", codeblock(_code, "k14", fs=16), cls="cc14", icon="key"), "R(Q('.cc14'),0.2,{});\n" + CLJ(14, ".k14 .cl", [0.4, 0.8, 1.2], "139,140,255"), 170),
    code_cursor("cu14", 58, 170, 604, [(0, 1.5), (1, 2.2), (2, 3.6)], t_end=5.0, acc="violet", L=14),
    annotate("an14a", 58, 170, 604, _code, 1, '"sub"', "who the user is", 2.4, acc="violet", side="right", L=14),
    annotate("an14b", 58, 170, 604, _code, 2, "SECRET_KEY", "from env", 3.8, acc="amber", side="right", L=14)],
    label="ANNOTATED CODE", h=300)

# 15 cheat sheet (last scene)
S("s15", "amber", DUR[15] + iclib.TAIL, [
    cheatsheet("ch15", 58, 150, 604, "JWT IN 4 LINES", ["Hash passwords, never store them plain", "Sign tokens with a secret from the environment",
               "Always set an expiry", "A payload is readable, keep secrets out"], [0.4, 1.2, 2.0, 2.8], L=15)],
    label="CHEAT SHEET", last=True, h=330)

iclib.build_all()

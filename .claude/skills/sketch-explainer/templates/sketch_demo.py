"""Demo of the sketch blocks, no voiceover.   python sketch_demo.py <project_dir>   (project made with `hyperframes init`)"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(here), "lib"))
import sketch
ROOT = os.path.abspath(sys.argv[1])
MARKED = ["Pehla scene **title** aur tangled arrows dikhata hai aur ek plug.",
          "Teen apps aur paanch tools, matlab **paandrah** lines.",
          "Host ke andar client aur server, user stick figure ke saath.",
          "Tags, envelope, warning aur lock ek saath."]
DUR = [6.0, 7.0, 6.0, 6.0]
START = [0, 6.0, 13.0, 19.0]
sketch.setup(ROOT, MARKED, START, DUR, 25.0, tail=0.5, voice=False)
from sketch import *

sketch.scene("s00", "white", 0, [
    title("t0", "How MCP works", 0.2, accent="yellow"),
    node("ai", 250, 330, 220, 110, "AI app", 0.9, "white", 38, font="cav"),
    node("gh", 40, 600, 170, 80, "GitHub", 1.4),
    node("db", 275, 640, 170, 80, "Database", 1.7),
    node("sl", 510, 600, 170, 80, "Slack", 2.0),
    arrow("a1", 300, 440, 140, 600, 2.4, "gray", bend=.25), arrow("a2", 330, 440, 330, 640, 2.6, "gray", bend=-.12),
    arrow("a3", 440, 440, 560, 600, 2.8, "gray", bend=.2), arrow("a4", 280, 440, 520, 610, 3.0, "gray", bend=.3),
    plug("pl", 360, 800, 1.5, 4.0),
    text("tx", 360, 930, "ek standard, ek plug", 4.4, 38, "yellow", "cav", "c"),
])
sketch.scene("s01", "white", 1, [
    title("t1", "3 apps x 5 tools", 0.2, accent="orange"),
    *[node(f"p{i}", 40 + i * 225, 220, 190, 70, n, 0.6 + i * .2) for i, n in enumerate(["Claude", "Editor", "Chatbot"])],
    *[node(f"q{i}", 30 + i * 135, 640, 115, 64, n, 1.4 + i * .12, "white", 22) for i, n in enumerate(["GitHub", "DB", "Slack", "Drive", "Mail"])],
    *[arrow(f"x{i}{j}", 135 + i * 225, 292, 88 + j * 135, 638, 2.2 + (i * 5 + j) * .09, "gray", sw=2, d=.35, head=10, bend=0.04 * (j - 2), seed=i * 5 + j) for i in range(3) for j in range(5)],
    ellipse("c15", 360, 820, 120, 70, 5.0), text("n15", 360, 785, "15", 5.2, 78, "cav", "c"),
])
sketch.scene("s02", "white", 2, [
    title("t2", "Host, client, server", 0.2, accent="blue"),
    stick("u", 90, 200, 1.0, 0.6, "white", "wave"),
    rect("host", 170, 260, 330, 330, 1.2), text("hl", 180, 232, "HOST", 1.3, 28, "gray"),
    node("c1", 200, 300, 150, 70, "client", 1.8, "white", 26), node("c2", 200, 420, 150, 70, "client", 2.1, "white", 26),
    arrow("l1", 355, 335, 560, 335, 2.5, "white"), arrow("l2", 355, 455, 560, 455, 2.8, "white"),
    node("s1", 565, 300, 130, 70, "server", 3.0, "white", 26), node("s2", 565, 420, 130, 70, "server", 3.3, "white", 26),
    bubble("bb", 60, 700, 360, 90, "kya hai mere repo mein?", 3.8), packet("pk", 200, 870, 640, 870, 4.4, 1.0, "yellow", label="tools/list"),
    bracket("br", 520, 300, 490, 4.6, "yellow"),
])
sketch.scene("s03", "white", 3, [
    title("t3", "Tags and warning", 0.2, accent="purple"),
    sticky("tg1", 60, 240, 190, 70, "tools", 0.8), sticky("tg2", 265, 250, 190, 70, "resources", 1.1), sticky("tg3", 470, 240, 190, 70, "prompts", 1.4),
    envelope("env", 200, 520, 130, 2.0), arrow("ea", 280, 520, 480, 520, 2.4, "gray"), node("sv", 490, 480, 170, 80, "server", 2.8),
    warning("w", 130, 800, 1.3, 3.6), text("wt", 220, 770, "bharosa wale server hi", 4.0, 34, "cav"),
    lock("lk", 560, 800, 1.4, 4.6, "yellow"), cross("x1", 580, 640, 22, 5.0), check("ck", 140, 640, 22, 5.2),
    scribble("sc", 220, 920, 280, 40, 5.4),
])
sketch.build_all()

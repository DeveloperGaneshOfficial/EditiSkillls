"""EDIT THIS FILE ONLY. List the blocks in order; then run:  python scenes.py"""
import blocks2
from kit import build

CONFIG = dict(handle="@developerganesh", margin=36, stage_h=800, gap=0.2)

from compositions import *

# Pick compositions (or raw blocks) and join them. Steps are numbered automatically.
SCENES = compose(
    intro("Fix a Python [[bug]]", "Read the error, find the line, fix it"),
    fix_the_bug(code='''def average(nums):
    total = sum(nums)
    return total / len(nums)

print(average([]))
''', bad_line=3, fix="    return total / len(nums) if nums else 0",
        traceback=[("Traceback (most recent call last):", "rd"), ('  File "main.py", line 5, in <module>', "gr"), ('  File "main.py", line 3, in average', "gr"), ("ZeroDivisionError: division by zero", "rd")],
        fixed_output=["0"]),
    install_and_run("requests", '''import requests
r = requests.get("https://example.com")
print(r.status_code)
''', ["200"]),
    outro(text="Follow for more Python"),
)

if __name__ == "__main__":
    import sys, compgen
    if "--single" in sys.argv:          # one big index.html (no sub-compositions)
        html, total = build(SCENES, CONFIG); open("index.html", "w", encoding="utf-8").write(html)
    else:                                # real HyperFrames compositions in compositions/
        total = compgen.write_project(SCENES, CONFIG)
    print("TOTAL", total)

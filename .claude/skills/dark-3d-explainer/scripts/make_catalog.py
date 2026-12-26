"""Build a HyperFrames project that shows every asset: python make_catalog.py <out_dir>"""
import re, shutil, sys, pathlib
skill = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1]); shutil.copytree(skill / "starter", out, dirs_exist_ok=True)
names = re.findall(r"^  (\w+): \(", (skill / "starter/assets/assets.js").read_text(encoding="utf-8"), re.M)
if len(sys.argv) > 2: names = sys.argv[2].split(",")
PER = 9; pages = (len(names) + PER - 1) // PER; dur = pages
idx = (out / "index.html").read_text(encoding="utf-8")
idx = idx.replace('"default":"TOPIC"', '"default":"ASSET CATALOG"').replace('data-duration="60"', f'data-duration="{dur}"')
idx = re.sub(r"<audio[^>]*></audio>", "", idx)
(out / "index.html").write_text(idx, encoding="utf-8")
labels = "".join(f'<div class="a" data-s="0" data-at="{130+(i%PER%3)*230},{500+(i%PER//3)*270}" data-in="{i//PER}" data-out="{i//PER+1}"><div class="in tag white">{n}</div></div>\n' for i, n in enumerate(names))
w = (out / "compositions/world.html").read_text(encoding="utf-8").replace("<!-- labels and bubbles for this video -->", labels).replace("opacity: 0;", "opacity: 0;")
(out / "compositions/world.html").write_text(w, encoding="utf-8")
(out / "compositions/cards.html").write_text((out / "compositions/cards.html").read_text(encoding="utf-8").replace("DX.cards(60)", f"DX.cards({dur})"), encoding="utf-8")
(out / "assets/scenes.js").write_text("""DX.film({ duration: %d, moves: [], scenes: [ (t, k) => {
  const names = %s, pal = ["blue","cyan","purple","green","amber"], page = Math.floor(t);
  names.slice(page*%d, (page+1)*%d).forEach((n, i) => {
    const x = 130 + (i%%3)*230, y = 390 + Math.floor(i/3)*270;
    k.asset(n, x, y, 145, pal[(page*%d + i) %% 5], { yaw: 0.55, p: 0.3 });
  });
} ] });
""" % (dur, names, PER, PER, PER), encoding="utf-8")
print(len(names), "assets,", pages, "pages")

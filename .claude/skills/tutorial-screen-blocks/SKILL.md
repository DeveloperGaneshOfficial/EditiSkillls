---
name: tutorial-screen-blocks
description: Reusable, configurable screen blocks for vertical (1080x1920) developer tutorial videos - a VS Code window that TYPES syntax-highlighted Python and runs it, a VS Code terminal that runs commands, a floating PowerShell window with a progress bar, a Chrome browser window (site or error page), an Instagram-style follow card and keyboard-shortcut keycaps. Pick blocks in order from one scene list. Use for "show your website without deploying", "install X", or any code tutorial. Handle @developerganesh.
---

# Tutorial screen blocks

One kit, many blocks. You only edit `scenes.py` (a list of scenes) and run `python scenes.py`; `kit.py` holds the blocks. Window is 720 design px scaled to fit 1080 minus a side margin (default 36 px each side, `margin`), centred vertically on the ambient grid backdrop. Silent by default (the user adds sound later).

## Ask first
1. Which blocks, in what order? 2. The Python code and what it prints. 3. Commands to show (terminal, PowerShell) and their output. 4. Website/error page text, profile for the follow card. 5. Sidebar on or off, typing speed, margin.

## Use
Copy `starter/` into a new project folder (add `hyperframes.json`, `package.json`, `meta.json` from any project). Edit `SCENES` in `scenes.py`, then `python scenes.py`. It writes **real HyperFrames sub-compositions**: one `<template>` file per scene in `compositions/` (`s00-step.html`, `s01-traceback.html`, ...), mounted by a small root `index.html` with `data-composition-src` hosts (backdrop, handle and the drifting glows live in the root). Then `check`, `snapshot`, `render`. `python scenes.py --single` writes the old one-file version.

## Block library (HTML compositions)
`python make_blocks.py` writes `blocks/<name>.html`, one standalone composition per block with sample content, and `blocks/manifest.json` (composition id and duration). Mount any of them in a project:
`<div class="host" id="block-cli" data-composition-id="block-cli" data-composition-src="blocks/cli.html" data-start="0" data-duration="7.62" data-width="1080" data-height="1920"></div>`
To change a block's content, edit its sample in `make_blocks.py` and rerun, or generate the scene through `scenes.py`.
Composition rules the generator follows: styles, markup and script inside `<template>`; scene root `#root` with `data-composition-id` equal to the host id and the timeline key; ids prefixed per scene (`s3_...`); script wrapped in an IIFE; `gsap.from` is rewritten to `fromTo` so seek-back is exact. Never reuse the `{P}wrap` id inside a block (the scene fade wrapper owns it).

## Blocks (key = `block`)
- `editor_typing`: `code` (Python), `file`, `project`, `cps` (17), `line_pause`, `sidebar` (False), `run` (True), `command`, `output` (list), `panel_h`. Highlights Python with the tokenizer; caret, current-line highlight, line numbers appear as typed; pointer clicks Run, terminal slides up, prints output.
- `terminal`: `items` = list of `dict(cmd, out=[...], highlight, cmd_cls, prompt, hold)`; sidebar hides and the terminal slides up; each item is one screen. `out` entries: a string, `(text, cls)` with cls `gr` grey, `g` green, `bl` blue, `yw` yellow, `rd` red, or `dict(progress=MB, secs=2)` for a green bar. `highlight` selects a substring in blue (e.g. a URL). Options: `project`, `files`, `shell`.
- `powershell`: same `items`; editor dims, a floating Windows PowerShell window pops over it.
- `browser`: `url`, `page` ("site"|"error"), `then` ("error"|"site"|None, pointer clicks refresh and the page swaps), `site=dict(pill,title,text,button,cards,bg1,bg2,accent,fg,sub)`, `error=dict(code,ray,q1,t1,q2,t2)`, `tab`, `dur`.
- `follow_card`: `name`, `initials`, `bio` (list), `stats`, `link`, `verified`, `dur`; card pops in, pointer clicks Follow, it flips to Following.
- `keys`: `combos=[dict(keys=["Ctrl","Shift","P"], label="Command palette")]`, `per` seconds each; keycaps press in one by one.
Any scene accepts `scene_dur` to override its length. Config keys: `handle, margin, stage_h, gap, lead, tail`.

## More blocks (in `blocks2.py`, imported by `scenes.py`)
- `cli`: standalone terminal window for `pip install`, `git`, `npm`. Same `items` as terminal; `out` entries may be `dict(spinner="Collecting x", secs=1.4)` (braille spinner that ends in a green check), `dict(progress=MB, secs=2)` bar, `("Successfully installed ...", "g")`. Options `title, prompt, font`.
- `diff`: `before`, `after` code; removed lines turn red with a minus, added lines slide in green with a plus, old lines dim. `label`, `file`.
- `traceback`: `code`, `bad_line`, `fix` (the replacement line, typed in), `traceback` (list of `(text, cls)`), `fixed_output`. Terminal slides up and prints the red traceback, the bad line goes red, the fix types in and turns green, then the program re-runs.
- `callout`: `code`, `callouts=[dict(line, label, style="box"|"underline"|"arrow", zoom=True)]`, `per` seconds each, `dim` (other lines fade), `zoom`. Yellow glowing box/underline/arrow plus label pill.
- `step`: title card with a white `badge_text` pill ("STEP 1/5"), big `title` (wrap a word in `[[ ]]` for amber), `sub`.
- Any scene also accepts `badge="Step 2/5"` and `caption="..."`: a pill and a caption drawn above the window.
- `browser_load`: URL types into the address bar, blue loading bar, page fades in. `split_code="<html>"` shows code on top and the browser below. `site=dict(...)` same as `browser`.
- `explorer`: `rows=[dict(name, dir, depth, step, rename_to, rename_step)]`; rows slide in at their step, a rename types into a highlighted box.
- `palette`: `query`, `items=[(label, shortcut)]`; list filters as the query types (all words must match), first match highlighted.
- `toast`: `toasts=[dict(title, text, color, icon)]`; notifications slide in and stack over a dim window.
- `before_after`: `before`, `after` code, a white divider wipes from right to left. `before_label`, `after_label`.
- `chat`: `prompt` types into the input, sends as a blue bubble, three dots, then `answer` streams word by word (`wps`).
- `code_flow`: `code` card, animated arrow, `output` card with lines printing. `code_label`, `result_label`.

## Compositions (in `compositions.py`)
A composition is a named recipe that expands into several blocks. Join them with `compose(...)`; any scene with a `caption` gets a "Step i/N" badge automatically. Ask the user which recipe fits, then fill its arguments.
- `intro(title, sub)` title card, `outro(name, text)` follow card.
- `fix_the_bug(code, bad_line, fix, traceback, fixed_output)`: traceback + fix, callout on the bad line, diff.
- `install_and_run(package, code, output)`: pip install with spinner and bar, then type the code and run it.
- `explain_code(code, callouts, result=None)`: line-by-line callouts, optionally the code-to-output flow.
- `show_website(url, start_cmd, tunnel_cmd, site)`: the reference "show your site without deploying" flow (terminal, PowerShell install, tunnel, browser loads).
- `ask_ai(prompt, answer)`, `refactor(before, after)`, `setup_project(rows)` (explorer + palette).
Example: `SCENES = compose(intro("Fix a [[bug]]"), fix_the_bug(...), outro())`.
To make a new composition, write a function returning a list of scene dicts and add it to `REGISTRY`. Raw block dicts can be mixed in freely.

## Add a block
Write `b_name(c, P, T0, H_)` in `kit.py` returning `dict(dur, html, js)`; use `P` as an id prefix, absolute times from `T0`, helpers `typeToT, setT, toT, barT, ptrOn, click`, and register it in `BLOCKS`. Ideas not built yet: outro card, split view of two editors.

## Gotchas
- Never reuse a token class name that collides with a block class (a `.br` clash once covered the editor; brackets are `.bk`).
- Do not tween `autoAlpha` on `.clip`; scenes fade an inner `.in` wrapper with opacity.
- Pointer tweens that start from a set position use `immediateRender:false`.
- Keep grey log text at `#9a9a9a` or lighter on dark panels (contrast).
- Mock websites use invented names, never a real company.

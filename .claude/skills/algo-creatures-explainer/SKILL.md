---
name: algo-creatures-explainer
description: Visual style for short vertical algorithm videos (sorting, searching, anything with items in a row) - a title with a yellow italic subtitle, a dark stage where little yellow capsule characters stand on rings with their value above them and hop to swap places, and a Python code panel below whose current line is highlighted in green. Use when the user asks for the "algo creatures", "bubble sort with minions" or "algorithm on a stage with code" style. It defines look and motion only; the algorithm and values come from the topic. Handle is @developerganesh.
---

# Algo Creatures Explainer

A **style**, not a template. The look is fixed; the algorithm, the values and the code come from the topic.
Build to the `/hyperframes` contract. `reference.png` shows the starter (bubble sort) mid-swap: read it for layout.
`starter/index.html` is a working composition: copy it into a project made with `npx hyperframes init <dir> --skip-skills`.

## The look (fixed)
- 720x1280, 30 fps, black page. Render portrait: `npx hyperframes render --fps 30` (use `--resolution portrait-1440p` for 2K).
- Handle `@developerganesh` top right (small, bold, blue with the second half white) and again, faint grey, centred at the bottom of the code panel. Never another brand.
- Title: white, Inter 900, 44px, centred (`BUBBLE SORT`). Under it a yellow italic subtitle (`...but with <creatures>`).
- Stage: rounded panel 590x535 at (65,193), dark navy radial gradient, a lighter floor band at the bottom. A dark ring under every slot.
- Creatures: yellow capsules with goggles (1 or 2 eyes), blue overalls and little arms, drawn in HTML/CSS. **Body height is proportional to the value.** The value sits above the head in white bold; compared items turn orange.
- Code panel: 590x358 at (65,748), JetBrains Mono, line numbers, syntax colours. The current line (or the two swap lines) gets a dark-green bar with a bright green left edge.
- Sorted slots light up their ring (white outline). At the end the last line (`break`) highlights, creatures bounce in order and white confetti falls. The row then resets to the unsorted state so the clip loops.

## Motion
- Compare: highlight the `if` line ~0.28 s, both values orange.
- Swap: the left creature hops over (arc up 46px) while the other slides under; 0.5 s; code lines 7-8 highlighted.
- **No fixed length.** The film lasts as long as the algorithm takes at this pace (bubble sort with 8 items ran about 16 s, merge sort with 6 items about 16 s). Keep the pace; never speed up or pad to hit a number. Pick as many items as the algorithm needs to be clear.

## Process (generator)
`scripts/build.py` writes finished projects: a Python simulator per algorithm produces the timed steps, `starter/player.html` plays them, and the same steps place the sound effects.
1. Make a scaffold folder `<root>/_scaffold` holding `hyperframes.json`, `package.json`, `AGENTS.md`, `CLAUDE.md`, `meta.json` from any `hyperframes init` project.
2. `python scripts/build.py <root> [bubble selection insertion quick counting]` (set env `BGM=<file>` to lay a music/audio file under the film; it loops to cover the length). Needs `numpy`.
3. New algorithm: add a simulator (`sim_*`), its `CODE` lines (max 10, 40 chars) and an `ALGOS` entry (title, subtitle, values). Steps available: `hl` (green code bar), `col` (label colour), `mv` (hop or slide to a slot), `y` (lift/drop), `ring`, `rng`, `chip` (count boxes), `done`. Always move with `slot` targets, never relative to the current position.
4. Length comes out of the simulation: `data-duration` = last step + 1 s. Never pad or speed up.
5. `npx hyperframes check`, `snapshot --at` a compare, a move, the end and the reset, look at them, open the preview, then render only when approved.

Built so far: bubble, selection, insertion, quick, counting (counting shows value-count boxes at the top of the stage), merge (hand-built, see the merge-sort project).

## Rules
- Characters are original capsule drawings; never reuse any studio's character art or names.
- One algorithm per video. Never reuse a previous film's values or code.
- Confetti must use `immediateRender:false`, otherwise it shows from frame 0.

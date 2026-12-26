---
name: ranked-card-countdown
description: Visual style for short vertical "Top 10" countdown videos - a white rounded title pill, one big flat-colour card per rank (mono labels, huge number that counts up, progress bar, pixel-dither corners), a dark rank tracker strip 10 to 1 with the current rank lit, and a "Save this for later" line, all over a dark animated backdrop with no people. Use when the user asks for the "ranked card countdown", "Top 10 cards" or "GitHub stars ranking" style. It defines look and motion only; the skill asks the user for the list, numbers and colours. Handle is @developerganesh.
---

# Ranked Card Countdown

A **style**, not a template. The look is fixed; the list, the figures and the card colours come from the topic.
Build to the `/hyperframes` contract. `reference.png` shows rank 6 mid-film: read it for layout.
`starter/` holds `build_html.py` (writes `index.html` from a data list), `make_audio.py` (sfx + light music) and a built `index.html`.

## The look (fixed)
- 720x1280, 30 fps, portrait. Page `#0b0b12`; soft blurred colour blobs drift slowly behind a faint 60px grid. **No person, no footage**: the original style sits on a filmed background, this version replaces it with the dark backdrop from the `ambient-grid-backdrop` skill. One blob takes the current card's colour.
- Title pill: white, radius 20, 506x87 at (107,198), Inter 700 46px (41px when the title is over ~20 characters, so it keeps a margin), `-1px` tracking, near-black text (`Top 10 <Topic>`). Visible from frame 0.
- Card: 560x426 at (80,344), radius 18, one flat colour per rank, near-black `#14141c` ink. Contents top to bottom:
  - JetBrains Mono 14px row: category left, "Ranked by ..." right.
  - `No.06` chip: ink background, card-coloured mono text.
  - Name: Inter 700 56px, `-2.6px` tracking, one line.
  - Source chip (repo, handle, URL): small mono, ink background, card-coloured text.
  - Caption line (mono 14.5px, with date), then the **big figure**: Inter 600 88px, `-5px` tracking, e.g. `171k`.
  - Progress bar 373x8: ink fill on a 22% ink track, fill = value / maximum of the list.
  - One-line description, Inter 19.5px.
  - Pixel-dither corners top-right and bottom-right: 5px ink squares on a 10px grid, dense at the corner, thinning out. Seeded so it is repeatable.
- Tracker (persistent, see Motion): 560x55 at (80,787), `#14141c`, radius 16. Ten cells 54.7px apart, numbers 10 to 1. Passed ranks white, upcoming ranks grey `#7d7d89`, the current rank a 55x45 rounded chip in the card colour with ink text.
- `Save this for later`: white Inter 600 22px with an outline bookmark icon, centred at y 893, soft text shadow.
- Handle `@developerganesh`, faint grey mono, centred near the bottom. Never another brand.
- Palette used (one per rank, pastel-saturated, all readable with dark ink): `#b6cbc6 #ea6a4b #a6bb50 #a894f0 #5b92e6 #e6b13b #3b9d93 #c656c9 #ee9544 #ee8fa9`. Swap freely, keep them flat and mid-bright.

## Motion
- 0 to 0.3 s: title pill pops in (scale .92, back ease); save line fades in at 0.3 s.
- **Pace is a setting, not a rule.** The source video ran one rank per second (12 s), which is too fast to read. The default is **2.2 s per rank** (`STEP` in `build_html.py`): card `k` starts at `0.4 + k*STEP`. Offer the user a choice up front: 1.0 s (fast, like the source), 2.2 s (default, about 23 s) or 3 s (about 31 s).
- **Transition = pixel-dither dissolve, on every card including the first.** There is no slide or fade. The previous card hard-cuts out; the new card (colour, text and tracker already in place) starts covered by a dense dark `#14141c` pixel grid (5px pitch, 4px squares, a 1px gap showing the card colour) for 2 frames (0.067 s). The grid then thins out over 0.33 s, linear, clearing in organic clumps (per-cell threshold = 60% seeded random + 40% low-frequency noise) until the card is clean. The count-up starts the moment the grid starts to thin, so mid-dissolve frames show a small number such as `2.1k` behind the dots. Implemented as one `<canvas class="mask">` per card, redrawn from the timeline (`drawMask`, `mkThr` in the starter); mark it `data-layout-allow-overlap data-layout-ignore`. The tracker is not masked; its chip slides at the same moment.
- The figure counts from 0 to its value over `COUNT` (0.9 s at the default) with `back.out(1.3)`: it **overshoots by about 5% and settles** onto the true value, so it feels like it lands. The bar fills with it, clamped to 100%. Under 100 it shows one decimal (`93.0k`), from 100 up a whole number (`131k`).
- **Rank tracker is one persistent strip, not one per card.** A single chip slides to each new rank over 0.32 s (`back.out(1.5)`, a small overshoot) and cross-fades to the card's colour; the rank number it leaves turns white, the number it lands on turns ink. The first card places the chip on 10 with no slide. The strip is visible from the first card to the end.
- Rank 1 holds 3 s at the end. Total = `0.4 + 9*STEP + 3`. Never pad the middle ranks unevenly.
- Sound: **none by default; the user adds music and effects later.** `build_html.py` writes no `<audio>` tags. `starter/make_audio.py` is an optional recipe (whoosh + pop per card, ticks under the count, a chime on rank 1, a soft 112 bpm loop) if the user asks for generated sound; keep it quiet (sfx volume 0.35, music 0.15) and add the `<audio>` tags back by hand.

## Process
1. **Ask the user for the list before building anything.** Never invent or look up the items yourself. Ask in one message for: the title (`Top 10 <Topic>`), the category line and the "Ranked by ..." label, and for each rank its name, source (repo, handle or URL), the figure (number plus unit) and a one-line description (under 40 characters; offer to write them from the user's notes). Also ask the caption date and whether they have colour preferences (default: the palette above). Accept a pasted list, table or spreadsheet. If an item is missing a field, ask for it; if the list is shorter than ten, confirm the count. Then sort so rank 10 shows first and rank 1 last, and read the list back in one line before building.
2. Copy `starter/` into a project made with `npx hyperframes init <dir> --skip-skills`, edit the `D` list at the top of `build_html.py` (rank, name, source, description, value, colour), the title text, the `357` bar maximum, and set `STEP`, then run `python build_html.py` and `python make_audio.py assets <STEP> 0.4 <TOTAL>` (TOTAL is printed in `index.html` as the root `data-duration`).
3. Fewer than ten items: change the range of ranks, keep the one-second pace and adjust `data-duration` and the tracker length.
4. `npx hyperframes check` (the reading-time and small-text warnings are part of this style; 0 errors is the bar), `snapshot --at` a few ranks, then `render`.
5. If the user wants a filmed background back, put it under `#bg` as a muted `<video>`; the cards and tracker are unchanged.

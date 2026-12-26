---
name: stacked-term-cards
description: Visual style for short vertical "N terms you should know" glossary videos (AI terms, finance terms, Python terms, any list of definitions) - dark glass cards that stack on top of each other, one per term, each with a category tag, a big term, a plain-English meaning and a "LIKE" analogy, over the ambient grid backdrop with a segmented progress bar. Runs forward (1 to N) or as a countdown (N to 1). Use when the user asks for "stacked cards", "terms you should know", a glossary or a definitions video. The skill ASKS the user for the terms, the order and the pace; it never invents the list on its own.
---

# Stacked Term Cards

A **style**, not a template. The look and motion are fixed; the terms, the order, the pace and the wording come from the user.
Build to the `/hyperframes` contract. Background: the `ambient-grid-backdrop` skill (already inlined in the starter). `reference.png` shows term 16 of 20 mid-film.
`starter/build_html.py` holds a CONFIG block and writes `index.html`; `starter/index.html` is the built 20-term AI example.

## Ask the user first (one message, before building)
Never invent the list. Ask for:
1. **Topic and title**: e.g. "20 terms you should know in AI". Which words are the big amber number and the rest of the headline, and the small eyebrow label ("AI GLOSSARY").
2. **The terms** (paste a list or just names). Per term: the term, a short sub-label (full name or two-word hint), a category (3-6 categories in all), a plain-English meaning (under ~70 characters), and a "LIKE..." analogy (under ~40 characters). If they give only term names, offer to write the rest, then show the full list for approval before building.
3. **Order**: **forward** (term 1 first, 20 last, good when ideas build on each other) or **countdown** (starts at 20 and ends on 1, good for suspense). The counter, the progress bar and the card colours follow the chosen order.
4. **Pace**: 2.0 s per term (fast, about 42 s for 20), **2.6 s (default, about 55 s)** or 3.2 s (slower, about 66 s). Warn that Shorts over about 60 s lose viewers.
5. Closing line under the progress bar (default "Save this for later", or none) and the handle (default `@developerganesh`).
6. Sound: none by default. If they want background music, quote the cost first (vidIQ `vidiq_audio_generate`, instrumental, about 60 s, around 25 credits) and wait for a yes; then trim and fade the track to the video length with ffmpeg, put it in `assets/` and set `BGM` and `BGM_VOLUME` (0.25 gives about -27 dB under the cards) in the CONFIG block.
Fewer than 20 terms is fine; the title number and counter follow the list.

## The look (fixed)
- 720x1280, 30 fps, portrait. Background from `ambient-grid-backdrop`; blob 1 takes each card's category colour as it arrives.
- Header: mono eyebrow (`#e6b13b`, 16px, 2px tracking) at (80,96); headline Inter 800 46px at (80,126), the number in amber.
- Card: 560x520 at (80,400), radius 24, dark glass gradient `#1b1b2a` to `#12121c`, 1.5px white-12% border, **5px top edge in the category colour**, heavy shadow. Contents: top row (mono `TERM 07 / 20` left, category chip right in the category colour with dark text), the term (Inter 800, 78px, -3.5px tracking, shrinks for names over 12 characters), sub-label (mono 19px, category colour), a 70px rule, the meaning (Inter 500 29px), and at the bottom a pill `LIKE` (mono, category colour) + analogy (20px, light grey).
- One colour per category, taken in order of first appearance from the palette `#5b92e6 #e6b13b #3b9d93 #ea6a4b #c656c9 #a6bb50 #ee9544 #a894f0`.
- Progress bar: 20 segments (one per term) at y 990, filling in each term's category colour. Forward fills left to right; countdown fills right to left.
- Under it the closing line (white 21px 600, outline bookmark icon). Handle faint grey mono at the bottom (`#9a9ab0`, never darker).

## Motion
- Card `k` enters at `LEAD + k*STEP` (LEAD 0.5 s): rises from 170px below with `back.out(1.25)` over 0.5 s. Its contents (counter row, term, sub-label, rule, meaning, analogy) fade up 14px in sequence, 0.1 s apart, starting 0.22 s in.
- Every older card steps back by one level at the same moment: moves up, scales down (origin top centre) and darkens. **Every card stays in the stack for the whole film; none fades out.** The stack therefore ends as a rainbow of thin coloured rims, one per term.
- The spacing tightens as the stack grows so it always fits under the header: gap per level = `min(40, 150 / cards_behind)` px (40 px for the first few cards, about 8 px by term 20), and the scale step = `min(.05, .24 / cards_behind)`. `STACK_PX` (150) in the CONFIG is the vertical budget above the front card; raise it only if the header is shorter.
- The last card holds `HOLD` seconds (2 s) at the end.
- Do not speed up the middle terms or add per-term sound. Pacing is the same for every term.

## Process
1. Ask the questions above; get a complete approved list.
2. Copy `starter/` into a project made with `npx hyperframes init <dir> --skip-skills`. Edit only the CONFIG block of `build_html.py` (`EYEBROW`, `TITLE_NUM`, `TITLE_REST`, `FOOT`, `HANDLE`, `ORDER`, `STEP`, `TERMS`), then `python build_html.py` (it prints the total length).
3. Check the total is under ~60 s; if not, tell the user the options (fewer terms, faster pace) instead of silently cutting.
4. `npx hyperframes check` (0 errors is the bar; the cards are marked `data-layout-allow-overlap data-layout-ignore` on purpose because they stack), `snapshot --at` the first card, a mid card and the last, then `render`.
5. Long terms: if a term or sub-label does not fit one line at the current size, shorten the text rather than shrinking below ~58px.
6. Vary between videos so they do not all look the same: palette order, blob colours (see `ambient-grid-backdrop`), the `GAP` between stacked cards (30 to 50) and `STACK_PX` (120 to 170).

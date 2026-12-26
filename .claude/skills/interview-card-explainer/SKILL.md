---
name: interview-card-explainer
description: Visual style for vertical tech-interview explainer videos (OOP pillars, DBMS, OS, system design, any concept with "asked at <company>" framing) - near-black stage, huge heavy white headlines with an amber word, mono eyebrow labels with a dash, glassy bordered diagram cards that build piece by piece, one accent colour per concept, rotated "INTERVIEW QUESTION" stickers and word-by-word grey-to-white captions. Use when the user asks for the "interview card" style, "interview question explainer", or "dark cards with mono labels". It defines look and motion only; the topic, cards and script come from the subject. Handle is @developerganesh.
---

# Interview Card Explainer

A **style**, not a template. The look is fixed; topic, diagrams, numbers and narration come from the subject.
Build to the `/hyperframes` contract. `reference/` holds contact sheets (`sheet-1..4`) and two full-size frames (`card-closeup.png`, `rows-closeup.png`): read them for layout before building.
The reference video taught OOP four pillars in Hinglish. Never reuse its topic, numbers or objects for another video.

## The look (fixed)
- 720x1280 portrait, 30 fps. Render 2K with `--resolution portrait-1440p` when asked.
- Page `#040603` (near-black with a hint of green). Never pure white backgrounds, never gradients across the whole page. Faint tinted glows (accent at 6-10% opacity, large soft radial) sit behind the active card or headline.
- Ink: warm white `#EDE8E3` for headlines, `#C9C4BE` body, `#6F6B66` muted/upcoming text.
- Accent colours, one per concept section (pick a different one for each pillar/topic; never mix more than one accent in a card, except red for "blocked/error" and green for "ok/result"):
  - Amber `#EC951C` - default, questions, hooks, the first concept
  - Teal `#5EEAD4` - structure, flow, reuse
  - Violet `#8B8CFF` - behaviour, runtime, change
  - Coral `#F4694F` - blocked, wrong, danger (strike-through, "not allowed")
  - Mint `#6EE7B7` - correct, returns, success
- Type (Google Fonts):
  - Headlines: heavy grotesque, Archivo 900 or Inter Tight 900, uppercase, tight leading (0.92), -1px tracking. 70-130px. One word or line in amber; sometimes a closing amber full stop (`NOTES.`, `THE DIFFERENCE.`).
  - Labels and code: JetBrains Mono. Eyebrows 11-13px, uppercase, letter-spacing 0.3em, accent colour, preceded by a short dash (`— HOW IT WORKS`). Code and card titles 14-18px.
  - Captions and short sentences: Inter 500-600, 17-20px.
- Margins 58px left/right. Content sits in the upper 60% (y 90-840); captions own y 1110-1180.

## Building blocks
- **Hook**: tiny brand row top-left (`◆ COMPANY — INTERVIEW QUESTION`, mono, 10px, spaced), then a giant number or phrase (white, 200px+, with a small currency/unit mark) and a big amber word under it. Soft light beam in the corner.
- **Question title**: eyebrow `— THE QUESTION`, small mono `ASKED AT <COMPANY>`, then a 3-line stacked headline, last line amber.
- **Overview row**: label `FOUR PILLARS [04]` with a small boxed count, then N tall cards side by side numbered `01..N`, each with a line icon and a short accent underline. They appear left to right.
- **Section opener**: eyebrow in the section accent (`— PILLAR 02`), a single huge white word (`INHERITANCE`), tiny mono chips under it.
- **Diagram card**: rounded 16px, 1px border in accent at 35% opacity, fill `#07090a` with a faint accent glow at the top edge, header strip (`</> CLASS ACCOUNT` left, `BLUEPRINT` right, mono, thin divider below). Inside: mono section labels (`DATA`, `METHODS`), row pills with 1px borders, small chips (`● read only`, `✓ organized`) in accent.
- **Flow connectors**: 1px lines with arrowheads, elbow or curved, drawn on (stroke-dashoffset) when the idea is introduced; a small mono label rides on the line (`EXTENDS`, `DIRECT ACCESS`). Blocked arrows are coral and stop at a red dot.
- **Code rows**: dark row cards, mono 20px code with a smaller grey call below, and a right-side `RETURNS [5]` result box with a mint 1px outline.
- **Callout chip**: 30px rounded icon square plus two lines (accent mono caps, then grey sentence), e.g. `COMPILER DECIDES / which version to call`.
- **Interview sticker**: a rounded-rectangle outlined in amber, text `INTERVIEW QUESTION` mono caps, rotated about -8 degrees, with a small round `Q` badge; it pops in with a tiny overshoot.
- **Compare split**: headline `THE DIFFERENCE.`, mono subtitle, then two columns divided by a thin vertical line with an amber diamond; each column has its own eyebrow in a different accent and a card below.
- **Strike-through**: wrong code lines in coral with a line through them plus `✕ NOT ALLOWED`.
- **Outro**: `NOTES.` giant, amber full stop, a small tilted chat icon above it, and the caption says to comment a keyword. Handle `@developerganesh` small and faint near the bottom (never another brand).

## Captions
- Two lines max, centred at y~1140, Inter 600, about 18px, bold on the key word.
- Word by word: spoken words are white (`#EDE8E3`), upcoming words muted grey (`#6F6B66`); key terms in the sentence are bolder. Language follows the script (the reference used Hinglish in Latin letters).

## Motion
- Everything builds, nothing sits finished at start: each card fades up 14px, children stagger 0.12-0.2 s, lines draw on, headings reveal word by word. Ease `power3.out`, 0.45-0.6 s.
- Scene to scene: the old scene fades and drifts up 20px while the next eyebrow dashes in; no hard wipes. A small camera-free feel: no 3D, no zoom.
- Highlight state change on a card (a row turns teal, a box gets a coral border, a check mark draws) happens exactly when the narration names it.
- Waveform bars, small pulses and a slow glow breathe are the only idle motion.
- Hold each scene for the length of its sentence; pace follows the narration, never padded.

## Story shape (adapt, don't copy)
Hook (company, salary or stakes) → the question → overview of N parts → per part: opener word, how-it-works card, concrete example, a likely follow-up interview question with its trap → the difference between two easily confused parts → notes CTA.
Aim for 2-3 minutes only when the user asks; otherwise follow the user's length rule (under 60 s for Shorts, key concepts only).

## Shared build library (`lib/iclib.py`)
Every project generates its scenes from a small `tools/build.py`. Start from `templates/build_template.py`; it holds only the narration (`MARKED`, `START`, `DUR`, `VO_END` from vidIQ `scriptLines`) and the scene functions. `iclib` supplies the rest: word timing (`at(line, "phrase")`), sound logging (`K(line, t, kind)`), the look (CSS, icons, GSAP helpers), `card`, `eyebrow`, `scene_file`, code blocks with line reveal (`codeblock`, `CLJ`), captions, `index.html`, sound effects and the music bed. `S(sid, acc, dur, [blocks], label=..., h=...)` builds a scene from blocks. `templates/blocks_demo.py <project>` shows every block once. The JWT video was ported onto it with identical output.

### Blocks (each returns a `Blk`; `times` are local seconds, `L` = narration line so sounds are logged)
- `terminal(uid,x,y,w, [("cmd"|"out"|"ok"|"err"|"dim", text)], times)`: commands type character by character, output colours by kind.
- `request_response(uid,x,y,w, method, url, headers, body_lines, (code,text,"ok"|"bad"), [t_req,t_resp])`
- `architecture(uid,x,y, nodes, edges, node_t, edge_t, packets={edge: [times]})`: nodes `(id,label,sub,icon,col,row)`, edges between nodes in the same row or column; `"err"` edges are coral.
- `sequence(uid,x,y,w, actors, [(from,to,label,""|"ok"|"err")], actor_t, msg_t)`: numbered arrows draw in order.
- `diff(uid,x,y,w, [("+"|"-"|" ", code)], times)`, `filetree(uid,x,y,w, [(depth,name,"dir"|"file",note,hot)], times)`
- `compare_table(uid,x,y,w, col_a, col_b, [(label, True|False|text, ...)], [t_head, t_row1...])`
- `metric(uid,x,y,w, value, label, unit, prefix, decimals, t, dur, sub=, pct=)`: big number that counts up, optional progress bar.
- `chart(uid,x,y,w, labels, values, times, kind="bar"|"line", colors=[...])`
- `step_tracker(uid,x,y,w, total, current, t)` ("STEP 2 OF 4"; earlier segments are full), `quiz(uid,x,y,w, question, options, correct, [t_q,t_opts,t_reveal], wrong_first=)`
- Interview blocks: `hook(uid, brand, label, line1, line2, y=, size=, sub=)` (brand row + giant white and accent lines; keep `size` so the longer line fits 604px), `sticker(uid,x,y,t)`, `callout(uid,x,y,w, title, text, t, acc=, icon=)`, `overview_row(uid,x,y,w, label, [(title, icon)], times)`, `compare_split(uid, y, "THE|DIFFERENCE", sub, (eyebrow, acc, card_title, [lines]), (...), [t_head,t_left,t_right])`, `answer_split(uid,x,y,w, bad, good, [t_bad,t_good])`, `trap_card(uid,x,y,w, trap, fix, [t_trap,t_fix])`, `cheatsheet(uid,x,y,w, title, lines, times)` (3 to 5 lines, last scene before the outro or as the outro).
- Code teaching: `annotate(uid, card_x, card_y, card_w, code_lines, line, token, label, t, side="right"|"below")` underlines a token and adds a chip (`below` covers the next line, so leave a blank line or use `right`); `code_cursor(uid, card_x, card_y, card_w, [(line, t), ...], t_end=)` moves a highlight bar to the line being discussed (use the same `fs`/`lh` as the `codeblock`); `focus([".cc4"], t_on, t_off)` dims every other top-level element while a card is discussed.
- Give every block a unique `uid` per scene. New icons go in `ICON` (24px line paths).

## Safe-zone mode
`npx hyperframes check` warns when text sits where TikTok, Reels or Shorts draw their own UI. On 720x1280 the clear area is y 192..832 and x 80..592, narrowing to x 80..520 below y 560. Build with `SAFE=1 python tools/build.py` (or `iclib.init(..., safe=True)`): each scene is scaled to fit y 192..724 and x 80..592, and captions move to y 736 (440px wide, 18px) so they stay inside the band. `SAFE=strict` fits x 80..520 and passes `check` with no safe-zone warnings (text about 28% smaller). Pass `h=` (content height, from y 96 to the lowest element) to `scene_file`/`S` so scaling and centring are right; a too-small `h` shows up as overlap with the captions. Use safe mode for anything the user will post on those platforms; the default layout keeps the reference's larger text.

## Rules
- Dark only. One accent per concept. Eyebrow label on every scene after the hook.
- Cards are drawn in HTML/CSS/SVG; no stock photos, no emoji, no brand logos of the named company (text only).
- Never reuse the reference's OOP content, `Account`, `Vehicle`, `Animal` examples or its numbers for a new topic.
- Handle only `@developerganesh`. Check at snapshots: eyebrow not clipped, captions inside safe area, card text 12px or larger.
- `npx hyperframes check`, `snapshot --at` each scene's start and end, look at them, preview, render only when approved.

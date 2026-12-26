---
name: python-stickman-explainer
description: Visual style for short vertical Python (or other code) videos - a code editor window that types and runs real code, a yellow stick figure holding a laptop, and program output that flies out of the laptop, on a dark purple wavy grid. Use when the user asks for a "Python video", the "stickman coding" style, or to show what code does line by line. It defines the look and motion only; the code and lesson come from the topic.
---

# Python Stickman Explainer

A **style**, not a template. The look is fixed; the code, the outputs and the order of ideas come from the topic.
Build to the `/hyperframes` contract.

`reference.png` shows the placeholder starter: read it for layout only (colours below are current).

## The look (fixed)
- Composed at 720x1280, 30 fps and **always rendered in portrait 2K**: `npx hyperframes render --resolution portrait-1440p` (1440x2560), dark purple with a slowly waving grid.
- Editor window at the top (`main.py`, Run button, line numbers, syntax colours). It grows a row per line.
- Yellow stick figure with a laptop below it. It walks in, crouches to type, stands to present and can hop.
- Output is big bold mono text to the left of the figure. New output flies out of the laptop; a changed value arrives as a yellow dot and replaces the old one.
- No captions or headline: the code and its output are the explanation. One short yellow takeaway line near the bottom at most.
- Handle small at the top, centred above the editor.

## Teaching rules
- One idea per step: type, press Run, show the output, hold at least 1 s.
- When time allows, show a change by editing the smallest part and running again.
- Clear the editor between ideas.
- At most 4 code lines on screen, 32 characters a line, output under 18 characters.

## Process
1. List everything important in the topic (see below), then write one small program per item.
2. `npx hyperframes init <dir> --skip-skills`, then copy `starter/*` over it.
3. Write `lesson.json` and run `python scripts/build.py lesson.json <dir>`. It runs every program with Python for the real output, times typing, runs, poses and output, writes `assets/content.js`, sets the duration and makes the sound. It prints the times to snapshot.
4. `npx hyperframes check`, snapshot those times, then render.

Never reuse a previous film's programs, takeaway line or order of ideas.

## One video per topic, under 60 s, at the original pace
- One video per topic, never split into parts, **under 60 s** (the build fails otherwise). Under 60 is a ceiling, not a target.
- Teach the **most important** concepts only, about 5-7, one idea per section. Do not try to fit everything in.
- **Never speed up to fit.** Leave `"pace"` out: the defaults are the original video's pace with typing a little slower (0.1 s a character). Too long means drop a concept.
- Where it helps, edit one small part and run again, as the original does.
- Put the chosen concepts in `"covers"` (texts that must appear in the typed code); the build fails if one is missing.

## lesson.json
```json
{"handle": "@name", "key": 0, "takeaway": "for -> repeat", "steps": [
  {"type": ["for i in range(3):", "    print(i)"]}, {"run": true},
  {"edit": [0, "3", "4"]}, {"run": true},
  {"clear": true}
]}
```
- `title` starts a section: it clears the editor and shows the name and a counter.
- `type` adds lines, `run` runs everything on screen, `edit` is `[line, old text, new text]`, `clear` empties the editor. `run` takes an optional `hold` (seconds to read).
- `key` moves the closing chime up or down by semitones; change it from video to video.
- `takeaway`: at most 24 characters.

## Thumbnail
Every video gets a portrait 2K cover, **text only** (no code, no stick figure): "PYTHON", the topic in large yellow and the handle, in the video's font on its background. Add `"thumb": {"title": "LISTS"}` to the lesson and run `python scripts/thumb.py lesson.json thumbnails/name.png`.

## Opening
**Every video opens differently.** The first 5 s are a small scene with the stickman that acts out the topic's problem, with a short on-screen line. Draw a new one in `starter/assets/intros.js`, add its sounds under the same name in `scripts/sound.py`, and set `"intro": "name"` in the lesson. Never reuse an opening. The total stays under 60 s.

**Camera.** `"camera": true` in the lesson lays the video out on one long canvas: each concept has its own code window, the stickman walks to the next one and the camera follows sideways. **Mix the walking directions** within a video with `"walks": ["right", "left", ...]`. **No zooming, no push in or out.** An opening used with it needs an `INTROS.name.side` entry in `intros.js` (only `locked` has one so far).

**Cover.** `scripts/cover.py TITLE "short line" out.png` makes the text-only cover in the light editorial style (EB Garamond, cream page, dotted grid, one red accent).

**Light theme.** `"theme": "light"` in the lesson: white page with a dotted grid, black stickman, light editor, red accent.

## Call to action
Every film ends with 3 seconds of call to action: the scene dims and Follow and Subscribe buttons sit in the middle of the screen, then get pressed one after the other. `"cta": "text"` changes the line above them (default "for more Python", keep it under 30 characters); `"cta": false` leaves it out.

## What fits
- Good: loops, lists, conditions, comparisons, string methods, slicing, maths, short functions.
- Limits: 4 code lines (5 if every output is 8 characters or less), 32 characters a line, 4 output lines, 14 characters an output (9 or more: at most 4 code lines).
- Poor fit: files, network, classes over several methods, `input()`, anything whose point is a long output. Say so and suggest another style.

## Sound
`build.py` uses `scripts/sound.py`: sound effects only, **no background music**. A key click per typed character, footsteps, Run click, pop for flying output (**never a whoosh or swish**), sparkle for a changed value, a landing thud and a closing chime, all synced from the events. No downloads.

## Changing the style
`assets/code.js` draws it (colours, figure, editor). `content.js` is generated; its events are `figure` (walkIn, pose, hop), `code` (type, run, select, put, clear) and `output` (fly, dot, until, swap), for hand edits in special cases.

---
name: flat-story-explainer
description: Visual style for vertical explainer videos built as one continuous flat animation - solid colour illustrations on a light background, a main subject that stays on screen and grows or changes as the story builds, word-by-word captions. Use when the user asks for the "flat" or "Flat Story" style, or for a clean illustrated explainer without particles or 3D. It defines the look and motion only; story and pictures are designed fresh from the topic.
---

# Flat Story Explainer

A **style**, not a template. It says how things look and move. What happens and what is drawn come from the topic.
Build to the `/hyperframes` contract.

`reference.png` shows the placeholder starter: read it for colour, type and spacing only.

## The idea
One **hero** stays on screen and the story happens to it. Choose it from the topic (a parcel, a request, a coin, a seed, a document, a character). Things attach to it, change its colour, split off from it or gather round it. The viewer never loses it.
No cuts and no full-screen wipes: supporting pieces enter, do their job and leave while the hero moves, shrinks or makes room.

Suits stories that build up level by level or follow one thing through a process. A list of unrelated facts has no hero: suggest another style.

## The look (fixed)
- 720x1280, 30 fps, warm off-white `#f4f1ea`, ink `#1b2033`. Light background.
- Solid filled shapes, rounded corners, thick ink outlines (5-8 px) on the parts that need them, a soft offset shadow under cards and a flat ellipse under standing things. No gradients, glows, particles or 3D.
- Build objects from several parts so they read as the real thing (a phone has a screen and a notch, a ticket a stub and a barcode). Draw them as inline SVG; no emoji, stock or footage.
- Colour carries meaning: pick one accent per stage or state and use it for the heading, the hero and the connectors.
- Top: small tracked mono kicker and a one-line condensed heading (Oswald 700). Bottom: caption in Inter 900, muted until each word is spoken.
- Everything centred on x 360; art in y 250-980; rows share one y; labels sit directly under their object; at most about 7 things on screen. 19 px minimum for anything to be read.

## Motion
- Enter: `pop` (grows with a slight overshoot) or `fly` (arrives from where it came from). Leave: `leave`.
- A change of state is animated on the object itself: recolour, attach, highlight one and dim the rest, redraw a connector.
- Changing level is a pull back: the hero shrinks into place inside the bigger picture.
- Something moves every 1-2 s, and the finished arrangement holds at least 1.5 s.

## Process
1. **Understand the topic** and verify every technical claim.
2. **Get the voice.** With a voiceover, time captions and actions from it. Without one, about 0.35 s a word, and add music.
3. **Name the hero** and write what happens to it, beat by beat, 3-6 s each. No fixed number of beats, opening or ending.
4. **Draw** the hero and the pieces for this topic only.
5. Snapshot every beat and one change between beats, fix overlaps, then render.

## Before building, answer
- Could this beat list serve another topic by swapping words? If yes, redo it.
- Is the hero the same object from the first beat to the last?
- Does each beat show an action, not only a card with words on it?
Never reuse a previous film's hero, objects, heading wording or ending.

## Building
1. `npx hyperframes init <dir> --skip-skills`, then copy `starter/*` over it.
2. In `index.html` set `data-duration` (root and audio). Write the film in `assets/content.js`, replacing every placeholder.
3. `assets/flat.js` is the style. Keep topic content out of it.

`content.js` sets `window.CONTENT = { duration, heads, captions, art(h), motion(h) }`:
- `heads: [[start, kicker, title, color]]`, `captions: [[start, end, text]]` (one sentence each, at most about 60 characters).
- `art(h)` returns SVG built with `h.at(x, y, inner, id, class)`, `h.rect, h.circle, h.label, h.shadow, h.card, h.wire`. Draw each object around its own (0,0).
- `motion(h)` animates it: `h.pop(sel, t)`, `h.fly(sel, dx, dy, t)`, `h.leave(sel, t)`, `h.drawWire(sel, t)`, and `h.tl` (a GSAP timeline) for anything else. Scale with `transformOrigin: "50% 50%"`, never `svgOrigin`.

## Sound
The user's voiceover or music; otherwise `scripts/make_audio.py cues.json out.wav`:
`{"duration":24,"moves":[5.2,11.2],"pops":[..],"alerts":[..],"ticks":[],"end":22}`, then
`ffmpeg -i out.wav -af loudnorm=I=-16:TP=-1.5 -c:a aac assets/soundtrack.m4a`.

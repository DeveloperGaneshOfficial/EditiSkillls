---
name: line-particle-explainer
description: Visual style for vertical videos built around one effect - glowing line drawings that dissolve into particles, flow as a cloud and re-form as the next drawing, on black. Headlines and word-by-word captions stay secondary. Use when the user asks for the "Line Particle" style or for drawings turning into particles and back. It defines the look and motion only; story and pictures are designed fresh from the topic.
---

# Line Particle Explainer

A **style**, not a template. It says how things look and move. What happens and what is drawn come from the topic.
Build to the `/hyperframes` contract.

`reference.png` shows one change between two placeholder drawings (rings to columns), left to right, top to bottom: read it for the effect and line weight only.

## The effect (the point of this style)
A drawing never cuts, slides or fades to the next one. It changes state, and the same curve runs both ways:

| Frames from the scene change | What the lines do |
| --- | --- |
| -26 to -21 | solid strokes turn to grain exactly where they are |
| -18 | grain swells into a band; the shape is still readable |
| -13 to -5 | a loose cloud, travelling to the next shape (left stays left, top stays top) |
| 0 to +3 | tightens into a band shaped like the next drawing |
| +5 to +11 | grain line settles and the solid stroke draws on over it |

Words are not turned into particles: labels in the drawing and the headline blur out and in.

Settings in `content.js`:
- `particles: { count: 2800, spread: 34, size: 1, length: 1 }`: `length` 1.5 is a slower, grander change; `spread` is how loose the cloud gets; lower `count` suits very small drawings.
- `opening: "form"`: the first drawing gathers out of dust. Without it the film starts on a finished drawing.
- `ending: "dissolve"`: the last drawing breaks up into dust. Without it the film holds on the drawing.

**Make pictures that morph well**
- The drawing is the hero; it gets most of the frame and most of the time.
- Build it from strokes with real length (outlines, curves, arrows). `d.text` and tiny dots give particles nothing to hold.
- Neighbouring scenes should differ strongly in silhouette (wide then tall, one big shape then many small ones) so the change is visible.
- Hold each finished drawing at least 2 s. Scene changes are at least `3 * length` seconds apart.
- Check the effect itself: snapshot every 4 frames across at least two scene changes and confirm both shapes are readable going in and coming out.

## Process
1. **Understand the topic.** Verify every technical claim (run it or read the source).
2. **Get the voice.** With a voiceover, scenes and captions are timed from it (transcribe with `/media-use` for word times). Without one, write the lines yourself, give each word about 0.3 s, and add music.
3. **Write the scene list from the topic's own logic.** One sentence-sized idea per scene, 3-8 s each, as many as it takes. No fixed opening, middle or ending.
4. **Draw each scene's picture for that idea.** It should make no sense for another topic, and something in it should change while it is on screen (a count, a needle, a row struck out, a line typing, a part moving).
5. Snapshot every scene and one transition, then render.

## The look (fixed)
- 720x1280, 30 fps, near-black `#020203` with faint dust. No fills, footage, stock or 3D.
- Drawings: thin glowing white strokes (about 2.4 px) that draw on. Colour means something: by default `red` wrong, `blue` right; choose the meanings for the topic and keep them.
- Transition: the particle change above; old words blur out, new ones blur in, the kicker decodes from symbols.
- Top: small tracked mono kicker, then a two-line condensed headline (Oswald 700, about 76 px) with one line or neither in colour.
- Bottom: one caption line (Inter), dim line, spoken word bright.
- Mono labels name parts of the drawing. Anything the viewer must read is 19 px or more.
- Art lives in y 350-850; captions near y 1020.

## Choose per video
Pick from the topic, and differ from the last video made in this style.

| Setting | Options |
| --- | --- |
| `morph` (film or per scene) | `swarm` scatter and gather, `fall` drop and rise, `sweep` sideways stream, `vortex` swirl |
| `titleAt` | `top` centred, `left` editorial |
| `header` | `ticks` progress by section, `plain` counter only, `none` |
| `caption` | `underline`, `pill` |
| `colors` | override `red`, `blue`, or add names, e.g. `{ amber: "#ffb020" }` |

Kicker wording, section names, counters, hooks, questions, comparisons, follow or comment cards and recaps are all optional. Use one only if this topic needs it. Never reuse a previous film's scene list, card wording or ending.

## Before building, answer
- Could this scene list serve another topic by swapping words? If yes, redo it.
- Are there at least four clearly different kinds of picture (diagram, object, code or console, chart or gauge, counter, map, timeline, ...)?
- Does each transition land on a drawing with enough lines for the particles to form? Text alone does not morph.

## Building
1. `npx hyperframes init <dir> --skip-skills`, then copy `starter/*` over it.
2. In `index.html` set `data-duration` (root and audio) and the handle. Write the film in `assets/content.js`, replacing every placeholder.
3. `assets/line.js` is the style. Keep topic content out of it; add a primitive there if a picture needs one.

`content.js` sets `window.CONTENT`:
```js
{ duration, scenes: [{ at /*seconds*/, section, kicker, title: [[text, color?, widthPx?], [..]], draw(d, u), morph? }],
  captions: [[startFrame, [[word, frame], ...]], ...] }   // one entry per caption line, at most ~28 characters
```
`draw(d, u)`: `u` is seconds since the drawing appeared; use it for counters and moving parts.
`d.line(x1,y1,x2,y2,o)`, `d.path(points,o)`, `d.rect(x,y,w,h,radius,o)`, `d.circle(x,y,r,o)`, `d.ellipse(x,y,rx,ry,o,from,to)`, `d.arrow(x1,y1,x2,y2,o)`, `d.cyl(x,topY,w,h,o)`, `d.text(str,x,y,o)`.
Options: `in` (seconds), `dur`, `color`, `w`, `alpha`; text also `size`, `font: "title"|"body"`, `align`, `spacing`.
Helpers: `LF.ramp(t,at,d)`, `LF.ease(p)`, `LF.clamp`.


## Sound
Use the user's voiceover or music. Otherwise `scripts/make_audio.py cues.json out.wav` writes a soft bed with whooshes and blips, locally:
`{"duration":24,"moves":[5.2,11.2,17.2],"pops":[..],"alerts":[..],"end":22}`, then
`ffmpeg -i out.wav -af loudnorm=I=-16:TP=-1.5 -c:a aac assets/soundtrack.m4a`.

## 3D drawings (optional)
For a "3D" request, build the pictures with a turning camera: `const v = d.view({ cx: 360, cy: 600, yaw: -0.5 + d.u*0.1, pitch: 0.42, scale: 1 })`
then `v.box(centre, [w,h,d], o)`, `v.cyl(centre, r, h, o)`, `v.ring(centre, r, o, axis)`, `v.line(a, b, o)`, `v.path(points, o)`, `v.arrow`, `v.label(text, point, o)`, `v.floor(y, halfSize)` (scenery, never becomes particles).
x right, y up, z towards the viewer, about 200 across. Keep the turn slow (under 0.15 rad/s) so the particle change lands on the right pose.
Use `morph: "orbit"` to turn the particle cloud in depth between 3D drawings. Put long labels in screen space with `d.text` so they do not cross the objects.

## Realistic drawings and alignment
`assets/objects.js` (load it before `content.js`) has detailed line-art objects: `LF.obj.person, airliner, phone, laptop, chip, calendar, ticket, canalHouse, water, cloud, rain, sun, lens, padlock, bookshelf, door, database, window, dart, clipboard`, each `(d, x, y, size, options)`.
Draw an object the topic needs in the same detail if it is not there (outline plus the small features that identify it), and add it to the file if it is reusable.
Wrap every scene as `draw: LF.fit((d) => {...})`: it centres the drawing with its words in the art area and sizes it to fill it, so scenes line up with each other.
Keep a label directly under or inside its object, with labels of one row on the same y.

---
name: dark-3d-explainer
description: Visual style for vertical explainer videos on any topic - a dark 3D world, glowing objects, a camera that flies between ideas, mono tags and tinted cards, generated music. Use when the user asks for the "Dark 3D Explainer" style. It defines the look and motion only; story and objects are designed fresh from the topic.
---

# Dark 3D Explainer

A **style**, not a template. It says how things look and move. What happens and what is shown come from the topic.
Build to the `/hyperframes` contract.

`reference.png` shows one film made this way. Read it for colour, light, type and density ONLY.
Never carry over its topic, story beats, objects or card wording.

## Process
1. **Understand the topic.** Verify every technical claim (run it, or read the source). Note what the viewer should be able to explain afterwards.
2. **Find the topic's own shape.** What actually moves, changes, splits, nests, queues, competes or repeats?
3. **Pick one thread** that the viewer follows through the film (a request, a line of code, a coin, a drop of water, a vote).
4. **Write the scene list** from 2 and 3: one idea per scene, 5-10 scenes, 6-12 s each. Order follows the topic's logic. There is no fixed sequence.
5. **Invent a picture per scene** that would make no sense for another topic. Show the change happening; a card only names it.
6. Build, check stills of every scene, then render.

### Shapes to pictures (starting ideas, not a menu)
| The idea is | Possible picture |
| --- | --- |
| a transformation | the same object breaking apart or re-forming |
| a pipeline | gates or stations the thread passes through |
| a hierarchy | a tree or nested shells |
| storage, layers | stacked plates, shelves, a tube |
| a loop | a ring with a travelling marker |
| growth, cost | columns or discs changing size |
| concurrency | parallel lanes, one shared lock or bridge |
| failure | the thread stopping at a point and turning red |

## Assets: build pictures out of real 3D objects
`assets/assets.js` has 75 3D assets and the generators to make more. `catalog/all-assets.png` shows them all.
`assets/gl.js` lights them per pixel: smooth curves, rounded edges, studio reflections and a floor reflection (`reflect: false` turns that off).
`k.asset(name, x, y, size, color, {yaw, pitch, roll, style, alpha, explode, build, p})`; `p` animates the moving ones.

- **solids** cube brick hexColumn pyramid cone crystal lowpolyBall torus capsule
- **structures** stairs barChart tower plates voxelCube tileFloor arch bridge conveyor funnel hourglass pipeElbow
- **machines** gear serverRack chip monitor laptop phone robotHead dish
- **objects** document folder envelope lock key shield magnifier flag cloud globe atom helix chain network cabinet vault
- **places, people** house factory building person rocket scales clock
- **tech, transport** database router satellite drone car truck windTurbine piston fan battery bulb camera headphones keyboard speaker trafficLight
- **everyday** tree mug book coins planet trophy bell

**Materials** make objects believable: `plastic` (default), `metal`, `gold`, `rubber`, `screen`, `led`, `glass`.
Set one part with `DX.shapes.mat("metal", ...parts)` or a whole object with `k.asset(..., { material: "metal" })`.
Give an invented object at least two materials, and keep real-world colours where they help recognition.

Motion comes free: `build` 0→1 assembles an object piece by piece, `explode` pulls it apart, `yaw` turns it,
`style` switches `solid` / `glass` (see inside) / `wire` (plan, not yet real) / `holo` (copy, virtual).

**Variety rules**
- Each scene has its own hero object. Do not use the same hero in two scenes, or in the previous film, unless it is the thread.
- Spheres and flat blocks are for tokens and labels, not for heroes.
- If the topic needs an object that is not here, **invent it** for this video:
  `k.mesh([DX.shapes.box(w,h,d,[x,y,z]), DX.shapes.prism(...)], x, y, size, color, {...})`.
  Generators: `box, prism, extrude, lathe, beam, path, tube, torus, ball, grid` (`tube` is a smooth round pipe or cable). Units: about 200 across, y up, z to the viewer.
  A topic-specific object (a turbine, a piston, a leaf) beats a generic one. If it is reusable, add it to `assets.js`.

### Before building, answer
- Could this scene list be reused for a different topic by swapping words? If yes, redo it.
- Is any object here only because the reference film had it? Remove it.
- Are there at least three different kinds of picture across the film?

Hooks, questions, checklists, comparisons, charts, series counters, follow buttons and recap cards are all optional. Use one only when this topic needs it.

## The look

**Format:** 720x1280, 30 fps. Everything drawn; no footage or stock.

**Background:** `#030712 → #071120 (12%) → #02040b`, faint blue-grey floor grid, soft colour disc under objects.

**Colour is state.** Choose roles for the topic, keep them for the whole film:
| Role | Name in engine | Value |
| --- | --- | --- |
| neutral active | `blue` | 40,112,240 |
| good, done | `green` | 34,200,122 |
| wrong, stopped | `red` | 214,48,60 |
| the thread / focus | `amber` | 240,170,30 |
| copy, fast path | `cyan` | 28,200,220 |
| alternative | `purple` | 140,92,240 |
| idle, old | `grey` | 104,116,144 |

Text `#eef1f8`, muted `#8a93a6`.

**Type:** Outfit 700 for headings; JetBrains Mono for tags, cards, code. Nothing under 19 px that must be read.

**Frame:** small white monogram badge and topic title top left; optional short label top right; creator handle bottom centre.

**Titles and words: choose a treatment from the topic.** Starter classes in `cards.html`, or design a new one:
| Treatment | Class | Suits |
| --- | --- | --- |
| boxed card | `.box .t` | definitions, side by side facts |
| editorial, left aligned | `.side` | stories, history, opinion |
| one giant word | `.huge` | contrasts, short punchy ideas |
| subtitle under the objects | `.lower` | physical processes where the picture leads |
| console or query lines, typed (`data-type="<s>"`) | `.log` | requests, commands, questions and answers |

Do not use the previous video's treatment. Number steps ("STEP 2") only when the topic is a procedure.
Colour still means state; `.tag` labels sit under objects.

**Between scenes** (all optional): `between(t, k, progress, i)` in `DX.film` draws this topic's own thing crossing the screen
(the request, the drop, the coin); or a command bubble; or nothing but the camera move.

**Surfaces:** 3D assets are lit with real materials and reflections; tokens, discs and rails stay flat and glowing. Objects sit in y 450-900.

## Motion
- Scenes stand in one 3D space. The camera moves between them in about 1.4 s. Choose the move from the topic with
  `transition` (a name, or one per move): `rail` (something travels along a path), `lift` (going up a level or layer),
  `dive` (going inside something), `orbit` (seeing another side). Do not default to the previous film's choice.
- **The ending is designed like any other scene.** It answers what the opening raised, with this topic's own objects.
  `outro` (pull back to show all scenes on one line) is rarely right: use it only when the length of the chain is the point.
  Never end two films the same way. Recap cards and the command bubble are not required.
- Something changes every 1-3 s. Cards rise 24 px in 0.4 s; tags fade in 0.3 s; groups arrive 0.3-0.6 s apart.
- Things move and transform; they do not only appear.

## Sound
Unless the user gives voiceover or music: `scripts/make_audio.py cues.json out.wav` writes a soft pad, pulse, whooshes on camera moves and blips on visible actions, locally and free.
Cues: `{"duration":60,"moves":[..],"pops":[..],"alerts":[..],"ticks":[[start,count]],"end":55}`.
Then `ffmpeg -i out.wav -af loudnorm=I=-16:TP=-1.5 -c:a aac assets/soundtrack.m4a`.

## Building
1. `npx hyperframes init <dir> --skip-skills`, then copy `starter/*` over it.
2. Fill `index.html` (duration, title, label, handle) and write `cards.html`, `world.html`, `assets/scenes.js`.
3. `assets/engine.js` is the style (camera, drawing, labels, transitions). Do not put topic content in it; add a primitive there if a picture needs one.

`scenes.js`:
```js
DX.film({
  duration: 60,
  moves: [8, 17, 26],          // camera leaves scene i at moves[i]; each takes 1.4 s
  transition: "dive",          // rail | lift | dive | orbit, or one per move
  alarms: [[20, 23]],          // optional red pulsing edge
  scenes: [ (t, k) => { k.sphere(360, 700, 60, "amber"); }, ... ]
});
```
Coordinates are screen pixels as seen when that scene is at rest.
Floor objects: `disc, cylinder, box`. Floating objects: `block, sphere, ring, tube, flow, packet`. 3D objects: `asset, mesh`. Helpers: `k.ramp(t,at,d)`, `k.ease(p)`, `k.lerp(t,[[t,v],..])`, `k.alpha(a, ()=>{...})`.
Each primitive is documented at the top of `engine.js`.

Labels in `world.html`:
`<div class="a" data-s="0" data-at="360,900" data-in="1" data-out="6"><div class="in tag blue">NAME</div></div>`
Moving label: `data-path="10:100,600;11:360,500"` (eased between keyframes with `k.ease`, so move its object with `k.ease` over the same times). Bubble: `<div class="a bubble" data-i="0"><div class="in pill">next idea</div></div>`.

---
name: ambient-grid-backdrop
description: A reusable background for vertical videos - near-black page with a soft radial glow, a faint 60px line grid and two huge blurred colour blobs that drift slowly across the whole film and can shift colour to match what is on screen. Pure HTML/CSS plus two GSAP tweens, no footage, no people, no randomness. Use when the user asks for the "ambient grid backdrop", a "dark grid background with glowing blobs", or a footage-free background behind cards, charts or captions. It is a background only; the foreground comes from the style or topic.
---

# Ambient Grid Backdrop

A **background**, not a video style. It sits under any foreground (cards, charts, code, captions) and never competes with it: low contrast, slow, no focal point.
Build to the `/hyperframes` contract. `reference.png` shows it alone mid-film (one blob has already turned teal). `starter/index.html` is a complete working composition (10 s, 720x1280): copy the `#bg` block, its CSS and the three tweens into the real project.

## The look (fixed)
- 720x1280 portrait, page colour `#0b0b12`.
- `#bg` fills the frame: `radial-gradient(ellipse at 50% 35%, #1c1c2c 0%, #0d0d16 70%)`. The glow sits behind where the main content goes (upper middle).
- Two blobs, `border-radius:50%`, `filter:blur(90px)`, `opacity:.38`. Blob 1: 520px, bleeding off the left edge near the top (`left:-160px; top:80px`), blue `#5b92e6`. Blob 2: 480px, bleeding off the right edge in the lower half (`right:-180px; top:640px`), magenta `#c656c9`. They always bleed off an edge, so the viewer sees a glow, never a circle.
- Grid: two 1px white `linear-gradient` layers at `background-size:60px 60px`, `opacity:.07`. It should be felt, not read.
- Anything small on top (a handle, a caption) must reach 4.5:1 on this background: use `#9a9ab0` or lighter for grey text, never `#6b6b80`.

## Motion
- Both blobs drift **linearly for the whole film** (`ease:"none"`, duration = the video's length): blob 1 by `x:+120, y:+60`, blob 2 by `x:-120, y:-80`. They move in opposite directions so the light never sits still.
- **Colour follows the content (optional).** Tween blob 1's `backgroundColor` to the current accent over ~0.4 s whenever the foreground changes (a new card, a new section). Keep blob 2 constant; two blobs changing at once looks like a flicker.
- Everything is a function of timeline time. No `Math.random()`, no `repeat:-1`, no CSS animation, no canvas.

## Make it different each time
A single identical backdrop across many videos reads as a template. Vary at least two of these per video, keeping the rest:
- blob colours (pick two hues about 90-150 degrees apart);
- blob start positions and which side each bleeds from;
- grid pitch (48, 60 or 80 px) or grid opacity (.05 to .09);
- drift direction (swap the signs).
Keep blur at 80-100px and opacity .3-.45. Brighter or sharper blobs pull the eye off the foreground.

## Process
1. Paste the `#bg` markup and CSS from `starter/index.html` as the first child of `#root`; keep it behind everything (it needs no `class="clip"`, it lasts the whole film).
2. Set the drift tween duration to the root `data-duration`.
3. Add the colour-follow tweens only if the foreground has distinct accents.
4. `npx hyperframes check`, then `snapshot --at` three times (start, middle, end) and confirm the foreground stays the brightest thing in frame.

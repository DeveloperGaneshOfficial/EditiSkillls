---
name: sketch-explainer
description: Visual style for vertical concept explainers (how X works, architecture, flows, analogies) drawn by hand on a dark board, Excalidraw look - wobbly boxes, circles, arrows that draw themselves, handwritten labels, stick figures, sticky notes. Use when the user asks for the "sketch", "hand-drawn", "Excalidraw" or "whiteboard on dark" style. It defines look and motion only; topic, diagrams and script come from the subject. Handle is @developerganesh.
---

# Sketch Explainer

A second style next to `interview-card-explainer`. Use this one for concepts and flows. Code-heavy topics stay better in the card style.

## The look (fixed)
- 720x1280, 30 fps, page `#121212`. No glows, no gradients, no cards with shadows.
- Shapes are rounded, white outlines with no colour fills. Strokes are slightly wobbly, drawn twice (a main stroke and a thinner ghost stroke), and always draw on over time.
- Palette (`MONO = True` in `lib/sketch.py`): white `#e8e8e8` for everything, gray `#868e96` for secondary lines and labels, yellow `#ffd43b` only for emphasis (underline, key phrase, a travelling message dot). Colour names like "blue" or "red" still work but map to white; set `MONO = False` to get the Excalidraw colour palette back.
- Fonts (shipped in `assets/fonts/`, copied into each project by `setup`): Caveat Bold for titles and big numbers, Patrick Hand for labels and captions. Captions are Patrick Hand 27px, word by word grey to white, at y 1108.
- Content sits in y 90-1050. Titles are centred handwriting with a hand-drawn underline.

## Library (`lib/sketch.py`, built on `interview-card-explainer/lib/iclib.py`)
Start from `templates/sketch_demo.py` (shows every block). In a project: `sketch.setup(ROOT, MARKED, START, DUR, VO_END)`, then one `sketch.scene(sid, colour, narration_line, [blocks])` per narration line, then `sketch.build_all()`. Narration lines use `**bold**` marks and `iclib.at(line, phrase)` gives the second a phrase is spoken. Every block takes `t` (scene-local start) and an optional `L=` line to log a pen tick.

| Block | Use |
| --- | --- |
| `title`, `text` | handwritten heading (with `accent=` underline), free text with write-on reveal |
| `rect`, `ellipse`, `line`, `arrow` (bend, both) | basic shapes, arrows with hand-drawn heads |
| `node`, `sticky`, `bubble` | labelled box, sticky note, speech bubble |
| `underline`, `scribble`, `bracket`, `cross`, `check` | emphasis and verdict marks |
| `stick` (stand, wave, think), `lock`, `plug`, `envelope`, `warning` | figures and icons |
| `packet` | a dot (message) travelling along a path, optional label |
| `icon(name, uid, cx, cy, t, size=90, label=...)` | clean white line icons from `lib/icons.py` (list below), optional handwritten label; `sketch=True` gives the wobbly version |
| `pop`, `merge`, `fadeout` | raw html fade-in, combine blocks, fade drawn shapes out (`.uid-s`) |

## Rules
- Draw to the narration: a shape starts when its word is spoken, never before.
- One idea per scene, 6-10 drawn elements at most. Clear or fade old shapes only when the idea is replaced.
- Keep text 20px or larger. Keep elements inside x 30-690.
- Do not reuse a diagram from another topic. Numbers shown must be arithmetic the script states.
- Voice Ganesh1, Hinglish, humanizer rules for scripts, follow/subscribe `@developerganesh` at the end, no render until the preview is approved.
- Run `check`, snapshot each scene late in its hold, look at them, then preview.

## Icon library (`lib/icons.py`)
Icons are clean, precise white line icons by default (they draw on stroke by stroke). Pass `sketch=True` for the hand-drawn wobble.
`sketch.icon("database", "db1", 360, 400, t, size=90, label="Database")`. Names (230): admin, agent, api, areachart, arrow_down, arrow_left, arrow_right, arrow_up, auditlog, battery, bell, bell_badge, bolt, book, bookmark, brain, branch, briefcase, broker, browser, bucket, bug, building, bulb, cache, cachehit, cachemiss, calendar, camera, card, cart, cdn, certificate, chart, chat, check, check_circle, chevron_down, chevron_left, chevron_right, chevron_up, chip, client, clipboard, clock, close, cloud, cluster, code, codereview, coin, collapse, commit, compass, container, cookie, copy, cron, crown, csv, cube, database, datalake, dataset, deploy, desktop, diff, dns, docstore, download, drag, eventbus, expand, external, eye, eye_off, file, filter, fingerprint, fire, firewall, flag, flask, folder, funnel, gateway, gear, gift, globe, goal, gpu, graph, grid, hammer, handshake, headphones, heart, heatmap, histogram, home, hostapp, hourglass, httplink, ide, image, inbox, index, infinity, info, invoice, issue, jsonrpc, key, keyvalue, kpi, lambda, laptop, layers, layout, linechart, link, list, loadbalancer, lock, mail, map, mask, memory, menu, merge, mic, minus, model, moon, more, network, neural, package, packet, paperclip, password, pencil, permission, phone, pie, pin, pipeline, play, plug, plus, port, printer, process, prompt, proxy, pubsub, pullrequest, qr, question, queue, redo, refresh, registry, replica, resource, roadmap, robot, rocket, role, router, save, scale, scatter, search, search_plus, send, server, session, shard, share, shield, shieldkey, sliders, socket, sort, sparkle, speaker, spinner, star, stdio, stopwatch, storage, stream, subscription, sun, support, swap, table, tablet, tag, target, team, terminal, test, thread, toggle, token, tokens, toolcall, training, trash, tree, trophy, trust, twofa, undo, unlock, upload, user, users, vector, video, vm, vpn, warehouse, warning, webhook, wifi, worker, x_circle. Run `templates/icons_demo.py <project>` to see them all drawn. To add one, write its strokes in `ICONS` on a 100x100 grid (rr, el, pl, cv, arc, dot); no brand logos, use the generic name as a label.

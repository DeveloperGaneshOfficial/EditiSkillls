/* Code Stickman engine: a code editor, a stick figure with a laptop, and program output.
   Everything is a pure function of time. Topic content lives in content.js (CS.film(CONTENT)). */
(() => {
  const W = 720, H = 1280, MONO = '"JetBrains Mono", monospace';
  const C = { bg: "#1c1030", card: "#1b1b1b", head: "#212121", edge: "#2d2d2d", num: "#6e7178", text: "#d4d4d4", fn: "#dcdcaa", id: "#9cdcfe", str: "#ce9178", kw: "#c586c0", nm: "#b5cea8", note: "#6a9955", run: "#22c55e", yellow: "#f8c813", shade: "#cfa40a", white: "#f4f4f5",
    fig: "#f8c813", figShade: "#cfa40a", eye: "#15130a", lid: "#c9c9d2", base: "#e9e9ef", under: "#8f8f9a", muted: "#a99bc9", title: "#ffffff", file: "#d0d0d3", cursor: "#e8e8e8", drop: "rgba(0,0,0,.55)", floor: 0.45, grid: "rgba(180,150,240,0.07)" };
  // lesson "theme": "light": white page, black stickman, red accent
  const LIGHT = { bg: "#ffffff", card: "#ffffff", head: "#f4f4f6", edge: "#dddde3", num: "#a0a3ab", text: "#1f2328", fn: "#795e26", id: "#0451a5", str: "#a31515", kw: "#af00db", nm: "#098658", note: "#3f7f3f", run: "#16a34a", yellow: "#c8341f", white: "#141414",
    fig: "#141414", figShade: "#55555c", eye: "#ffffff", lid: "#6b6b73", base: "#8b8b94", under: "#b9b9c0", muted: "#6b6b73", title: "#141414", file: "#3f3f46", cursor: "#141414", drop: "rgba(20,20,30,.14)", floor: 0.16, grid: "#d5d5dc" };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ramp = (t, at, d) => clamp((t - at) / d), ease = (p) => p * p * (3 - 2 * p), mix = (a, b, p) => a + (b - a) * p;
  const BUILTIN = new Set("print len range str int float input list dict set tuple type sum max min abs round sorted enumerate zip map filter open bool".split(" "));
  const KEY = new Set("False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" "));

  // ---------- editor state ----------
  const closers = (s) => { const stack = []; let q = ""; for (const c of s) { if (q) { if (c === q) { q = ""; stack.pop(); } continue; } if (c === '"' || c === "'") { q = c; stack.push(c); } else if ("([{".includes(c)) stack.push({ "(": ")", "[": "]", "{": "}" }[c]); else if (")]}".includes(c)) stack.pop(); } return stack.reverse().join(""); };
  function codeAt(events, t) {
    let lines = [], cur = [0, 0, ""], sel = null, run = null, lastKey = -9;
    for (const e of events) {
      if (e.at > t) break;
      if (e.type != null) { const end = e.end || e.at + e.type.length * 0.08, from = e.from || "", full = e.type, n = Math.floor(mix(from.length, full.length, ramp(t, e.at, end - e.at)) + 1e-6); const typed = full.slice(0, n), tail = n < full.length ? closers(typed) : ""; lines[e.line] = typed + tail; cur = [e.line, typed.length]; if (t < end) lastKey = t; sel = null; }
      else if (e.select) sel = e.until == null || t < e.until ? e.select : null;
      else if (e.put != null) { lines[e.line] = e.put; cur = [e.line, e.put.length]; sel = null; }
      else if (e.clear) { lines = []; cur = [0, 0]; sel = null; }
      else if (e.run) run = e;
    }
    return { lines, cur, sel, run, typing: t - lastKey < 0.05 };
  }
  function colorize(s) {
    const out = [], re = /(#.*$)|("[^"]*"?|'[^']*'?)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|(.)/g; let m;
    while ((m = re.exec(s))) { let c = C.text; if (m[1]) c = C.note; else if (m[2]) c = C.str; else if (m[3]) c = C.nm; else if (m[4]) c = KEY.has(m[4]) ? C.kw : BUILTIN.has(m[4]) || /^\s*\(/.test(s.slice(re.lastIndex)) ? C.fn : C.id; out.push([m[0], c]); }
    return out;
  }

  // ---------- figure ----------
  // joints: head, neck, hip, knee/foot/toe (front, back), elbow/hand (front, back), laptop hinge
  const P = {
    stand: { head: [518, 583], neck: [516, 627], hip: [519, 762], k1: [508, 845], f1: [502, 922], t1: [489, 922], k2: [530, 845], f2: [534, 922], t2: [521, 922], e1: [496, 690], h1: [429, 679], e2: [503, 694], h2: [441, 686], lap: [386, 699] },
    crouch: { head: [374, 762], neck: [418, 771], hip: [521, 853], k1: [439, 844], f1: [462, 922], t1: [445, 922], k2: [478, 918], f2: [555, 907], t2: [555, 907], e1: [399, 835], h1: [338, 857], e2: [408, 842], h2: [361, 878], lap: [302, 888] },
  };
  const lerpPose = (a, b, p) => Object.fromEntries(Object.keys(a).map((k) => [k, [mix(a[k][0], b[k][0], p), mix(a[k][1], b[k][1], p)]]));
  function walking(x, phase) {
    const b = lerpPose(P.stand, P.stand, 0), swing = Math.sin(phase), lift = Math.cos(phase);
    b.k1 = [508 - 24 * swing, 843]; b.f1 = [502 - 52 * swing, 922 - 16 * Math.max(0, lift)]; b.t1 = [b.f1[0] - 13, b.f1[1]];
    b.k2 = [530 + 24 * swing, 843]; b.f2 = [534 + 52 * swing, 922 - 16 * Math.max(0, -lift)]; b.t2 = [b.f2[0] - 13, b.f2[1]];
    for (const k in b) b[k] = [b[k][0] + x, b[k][1]]; return b;
  }
  const STATION = 760, WALK_PHASE = 17, HIP = 521;
  function figureAt(acts, t, typing) {
    let pose = P.stand, lift = 0;
    for (const a of acts) {
      if (a.at > t) break; const p = ramp(t, a.at, a.dur || 0.4);
      if (a.walkIn) { const x = a.walkIn * Math.pow(1 - p, 2); pose = p < 1 ? walking(x, (1 - p) * 9.4) : P.stand; }
      else if (a.walk) pose = p < 1 ? walking(0, p * WALK_PHASE) : P.stand;
      else if (a.pose) pose = lerpPose(pose, P[a.pose], ease(p));
      else if (a.hop) lift = p < 1 ? a.hop * Math.sin(Math.PI * p) : 0;
    }
    pose = lerpPose(pose, pose, 0);
    const bob = 2.2 * Math.sin(t * 2.6); for (const k of ["head", "neck", "e1", "e2", "h1", "h2", "lap"]) pose[k][1] += bob;
    if (typing) { pose.h1[1] += 5 * Math.sin(t * 34); pose.h2[1] += 5 * Math.sin(t * 34 + 2.4); }
    for (const k in pose) pose[k][1] -= lift; return { pose, lift, blink: (t % 3.3) > 3.18 };
  }

  function film(F) {
    const light = F.theme === "light"; if (light) Object.assign(C, LIGHT);
    const canvas = document.querySelector("#film canvas"), g = canvas.getContext("2d");
    // 2x backing store so a portrait 2K (1440x2560) render is sharp; shadow and filter sizes are in device pixels, hence the * S
    const S = 2; canvas.width = W * S; canvas.height = H * S; canvas.style.width = W + "px"; canvas.style.height = H + "px"; g.scale(S, S);
    const line = (pts, color, w = 15) => { g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.strokeStyle = color; g.lineWidth = w; g.lineCap = "round"; g.lineJoin = "round"; g.stroke(); };
    const box = (x, y, w, h, r, fill) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill(); };
    const text = (s, x, y, size, color, o = {}) => { g.font = `${o.weight || 400} ${size}px ${MONO}`; g.textAlign = o.align || "left"; g.textBaseline = "middle"; g.fillStyle = color; if (!s.includes("->")) return g.fillText(s, x, y); const cw = g.measureText("m").width; let cx = o.align === "center" ? x - s.length * cw / 2 : x; g.textAlign = "left"; for (const c of s) { g.fillText(c, cx, y); cx += cw; } };

    function background(t, cam = 0) {
      g.fillStyle = C.bg; g.fillRect(0, 0, W, H); g.strokeStyle = C.grid; g.lineWidth = 1.5;
      if (light) { g.fillStyle = C.grid; for (let x = -(((cam % 36) + 36) % 36); x <= W; x += 36) for (let y = 18; y < H; y += 36) { g.beginPath(); g.arc(x, y, 2, 0, 7); g.fill(); } return; }
      for (let i = 0; i <= 26; i++) { g.beginPath(); for (let y = 0; y <= W; y += 24) { const yy = i * 52 + 5 * Math.sin((y + cam) * 0.018 + i * 0.7 + t * 0.5); y ? g.lineTo(y, yy) : g.moveTo(y, yy); } g.stroke(); }
      const first = Math.floor(cam / 52), shift = first * 52 - cam;
      for (let i = 0; i <= 15; i++) { g.beginPath(); for (let y = 0; y <= H; y += 24) { const xx = shift + i * 52 + 5 * Math.sin(y * 0.016 + (i + first) * 0.9 + t * 0.4); y ? g.lineTo(xx, y) : g.moveTo(xx, y); } g.stroke(); }
    }
    function editor(t, s) {
      let used = 0; s.lines.forEach((l, i) => { if (l) used = i + 1; });
      const rows = Math.max(2, used + 1), x = 35, y = 263, h = 65 + 48.5 * rows;
      g.save(); g.globalAlpha = s.fade ?? ramp(t, 0, 0.25); g.shadowColor = C.drop; g.shadowBlur = 30 * S; g.shadowOffsetY = 14 * S; box(x, y, 650, h, 16, C.card); g.restore();
      g.save(); g.globalAlpha = s.fade ?? ramp(t, 0, 0.25);
      g.beginPath(); g.roundRect(x, y, 650, h, 16); g.save(); g.clip(); g.fillStyle = C.head; g.fillRect(x, y, 650, 48); g.fillStyle = C.edge; g.fillRect(x, y + 48, 650, 1.5); g.restore(); g.strokeStyle = C.edge; g.lineWidth = 1.5; g.stroke();
      // two-tone file icon
      box(55, 276, 15, 17, 5, "#3873a3"); box(56, 290, 7, 7, 3, "#3873a3"); box(62, 283, 15, 17, 5, "#f7c93e"); box(69, 279, 7, 7, 3, "#f7c93e");
      text(F.file || "main.py", 86, 288, 20, C.file);
      const press = s.run && t - s.run.at < 0.3; box(596, 271, 72, 31, 7, press ? "#c084fc" : "#9333ea"); text("▶ Run", 632, 287.5, 17, "#ffffff", { align: "center", weight: 700 });
      g.font = `400 29.8px ${MONO}`; const cw = g.measureText("m").width;
      for (let i = 0; i < rows; i++) {
        const ly = 347 + 48.4 * i, str = s.lines[i] || "";
        if (s.run && s.run.run.includes(i)) { const a = 1 - ramp(t, s.run.at + (s.run.hold || 0.9), 0.3); if (a > 0 && str) { g.save(); g.globalAlpha *= a; box(87, ly - 21, str.length * cw + 10, 42, 7, "rgba(34,197,94,.16)"); g.strokeStyle = C.run; g.lineWidth = 2; g.stroke(); g.restore(); } }
        if (s.sel) for (const [li, a, b] of s.sel) if (li === i) box(92 + a * cw, ly - 19, (b - a) * cw, 38, 2, "rgba(66,135,205,.45)");
        text(String(i + 1), 58, ly + 2, 22, C.num, { align: "center" });
        let cx = 92; for (const [tok, col] of colorize(str)) { text(tok, cx, ly, 29.8, col); cx += tok.length * cw; }
      }
      const [cl, cc] = s.cur; if (t > 0.55 && !s.sel && (s.typing || (t * 1.9) % 1 < 0.55) && !s.idle) { g.fillStyle = C.cursor; g.fillRect(92 + cc * cw + 1, 347 + 48.4 * cl - 19, 2.5, 38); }
      g.restore();
    }
    function figure(t, typing) {
      const { pose: p, lift, blink } = figureAt(F.figure, t, typing);
      g.save(); g.globalAlpha = C.floor * (1 - lift / 90); g.fillStyle = "#000"; g.filter = `blur(${5 * S}px)`; g.beginPath(); g.ellipse(p.hip[0], 933, 62, 8, 0, 0, 7); g.fill(); g.restore();
      paint(p, blink, true);
      return p;
    }
    function paint(p, blink, laptop) {
      line([p.hip, p.k2, p.f2, p.t2], C.figShade); line([p.neck, p.e2, p.h2], C.figShade);
      if (laptop) line([p.lap, [p.lap[0] - 16, p.lap[1] - 57]], C.lid, 8);
      line([p.neck, p.hip], C.fig); line([p.hip, p.k1, p.f1, p.t1], C.fig);
      if (laptop) line([p.lap, [p.lap[0] + 84, p.lap[1]]], C.base, 9); if (laptop) line([[p.lap[0] + 5, p.lap[1] + 6], [p.lap[0] + 82, p.lap[1] + 6]], C.under, 3);
      line([p.neck, p.e1, p.h1], C.fig);
      g.fillStyle = C.fig; g.beginPath(); g.arc(...p.head, 30, 0, 7); g.fill();
      g.fillStyle = C.eye; if (blink) g.fillRect(p.head[0] - 17, p.head[1] - 8, 9, 2.5); else { g.beginPath(); g.arc(p.head[0] - 12, p.head[1] - 7, 4.5, 0, 7); g.fill(); }
    }
    // output words fly out of the laptop, spinning, and land
    const where = (t) => figureAt(F.figure, t, false).pose.lap;
    function word(s, x, y, size, color, o = {}) { g.save(); g.translate(x, y); g.rotate(o.rot || 0); g.scale(o.k || 1, o.k || 1); g.globalAlpha *= o.a == null ? 1 : o.a; if (o.glow) { g.shadowColor = color; g.shadowBlur = o.glow * S; } text(s, 0, 0, size, color, { align: "center", weight: 700 }); g.restore(); }
    function output(t, list = F.output, mirrored = false) {
      const flip = (x) => (mirrored ? W - x : x);
      for (const o of list) {
        if (t < o.at || (o.until != null && t >= o.until + 0.45)) continue;
        const size = o.size || 38, color = o.color ? C[o.color] || o.color : C.white, gone = o.until == null ? 0 : ramp(t, o.until, 0.45);
        let x = flip(o.x), y = o.y, rot = gone * 0.35, k = 1, a = 1 - gone, glow = 0;
        if (o.how === "fly") { const p = ramp(t, o.at, o.dur || 0.6), q = ease(p), from = where(o.at); x = mix(flip(from[0] + 20), flip(o.x), q); y = mix(from[1] - 30, o.y, q) - 90 * Math.sin(Math.PI * p); rot = (1 - q) * -3.5; k = 0.25 + 0.75 * q; }
        else if (o.how === "dot") { const p = ramp(t, o.at, 0.4), from = where(o.at); if (p < 1) { const dx = mix(flip(from[0] - 10), flip(o.x), p), dy = mix(from[1] - 40, o.y - 16, p) - 50 * Math.sin(Math.PI * p); g.save(); g.shadowColor = C.yellow; g.shadowBlur = 16 * S; g.fillStyle = C.yellow; g.beginPath(); g.arc(dx, dy, 6, 0, 7); g.fill(); g.restore(); continue; } const q = ramp(t, o.at + 0.4, 0.25); a *= q; y = o.y + (1 - q) * 14; }
        else { a *= ramp(t, o.at, o.dur || 0.3); glow = o.glow ? 20 * (1 - ramp(t, o.at + 0.5, 0.5)) : 0; }
        if (o.swap != null && t >= o.swap) { const q = ramp(t, o.swap, o.size > 40 ? 0.05 : 0.25); a *= 1 - q; y -= o.size > 40 ? 0 : 30 * q; }
        y += gone * 60; x += gone * (mirrored ? 40 : -40);
        if (a > 0.01) word(o.text, x, y, size, color, { rot, k, a, glow });
      }
    }
    // closing call to action: the scene dims and two buttons sit in the middle, then get pressed
    function cta(t) {
      const c = F.cta; if (!c || t < c.at) return;
      const fade = ease(ramp(t, c.at, 0.3));
      g.save(); g.globalAlpha = 0.95 * fade; g.fillStyle = C.bg; g.fillRect(0, 0, W, H); g.restore();
      g.save(); g.globalAlpha = fade; const rise = (1 - fade) * 16;
      text(c.text || "for more Python", 360, 500 + rise, 32, C.title, { align: "center", weight: 700 });
      text(F.handle || "", 360, 548 + rise, 24, C.muted, { align: "center" });
      g.restore();
      [["+ Follow", "\u2713 Following", 640, "#9333ea", 0.05, c.follow], ["Subscribe", "\u2713 Subscribed", 750, "#e11d48", 0.2, c.subscribe]].forEach(([off, on, y, color, delay, press]) => {
        const p = ramp(t, c.at + delay, 0.35); if (!p) return;
        const done = t >= press, q = ramp(t, press, 0.45), pop = 1 + 0.18 * Math.sin(Math.PI * p) * (1 - p) - (done && q < 0.35 ? 0.08 * Math.sin(Math.PI * q / 0.35) : 0);
        g.save(); g.translate(360, y); g.scale(ease(p) * pop, ease(p) * pop);
        box(-170, -43, 340, 86, 43, done ? "#3b2d5e" : color);
        text(done ? on : off, 0, 1, 34, "#ffffff", { align: "center", weight: 700 });
        if (done && q < 1) { g.globalAlpha = 1 - q; g.strokeStyle = C.yellow; g.lineWidth = 5; g.lineCap = "round"; for (let i = 0; i < 10; i++) { const an = i * Math.PI / 5, dx = Math.cos(an), dy = Math.sin(an); g.beginPath(); g.moveTo(dx * (180 + 25 * q), dy * (52 + 25 * q)); g.lineTo(dx * (192 + 45 * q), dy * (64 + 45 * q)); g.stroke(); } }
        g.restore();
      });
    }
    // section title above the editor, with the part and its place in it
    function heading(t) {
      let h = null; for (const x of F.titles || []) if (x.at <= t) h = x; if (!h) return;
      const p = ease(ramp(t, h.at, 0.25)); g.save(); g.globalAlpha = p;
      text(h.text, 360, 224 + (1 - p) * 10, 32, C.yellow, { align: "center", weight: 700 });
      text((F.part ? "part " + F.part + " \u00b7 " : "") + h.n + "/" + h.of, 690, 170, 18, C.muted, { align: "right" }); g.restore();
    }
    // cover image: text only, centred
    function thumbnail() {
      const T = F.thumb;
      background(0);
      const words = T.title.split(" "), size = Math.min(170, 1100 / Math.max(...words.map((w) => w.length))), step = size * 1.1;
      // "PYTHON" plus the topic words, centred as one block
      const top = 640 - (130 + (words.length - 1) * step) / 2;
      text("PYTHON", 360, top, 80, "#ffffff", { align: "center", weight: 700 });
      words.forEach((w, i) => text(w, 360, top + 70 + size / 2 + i * step - 10, size, C.yellow, { align: "center", weight: 700 }));
      text(F.handle || "", 360, 1190, 30, C.muted, { align: "center" });
    }
    // ---------- side-scrolling camera (lesson "camera": true) ----------
    // One long canvas: each concept has its own station, further left than the last. The stickman walks
    // there and the camera follows sideways. No zoom.
    const nexts = F.code.filter((e) => e.next).map((e) => e.at), offset = F.offset || 0;
    const stationOf = (t) => nexts.filter((at) => at <= t).length;
    // dirs[k]: which way he walks from station k to the next (1 right, -1 left). Stations sit where that leads.
    const acts = F.figure.filter((a) => a.walk), dirs = acts.map((a, k) => (F.walks || [])[k] || (k % 2 ? -1 : 1));
    const spots = dirs.reduce((list, d) => [...list, list[list.length - 1] + STATION * d], [0]);
    // he faces the way he arrived; facing right mirrors the station: stickman on the left, output on the right
    const faces = [-1, ...dirs], hip = (k) => spots[k] + (faces[k] > 0 ? W - HIP : HIP);
    const set = F.intro ? INTROS[F.intro].side : null;
    // walks on the video clock: camera from/to, hip from/to, the way he faces
    const walks = (set ? [{ at: set.leave, dur: 1.7, from: set.x, to: 0, a: set.x + HIP + set.from, b: hip(0), face: -1, was: -1 }] : [])
      .concat(acts.map((a, k) => ({ at: a.at + offset, dur: a.dur, from: spots[k], to: spots[k + 1], a: hip(k), b: hip(k + 1), face: dirs[k], was: faces[k] })));
    const along = (t, start, lag, from, to) => walks.reduce((x, w) => (t < w.at + lag ? x : mix(w[from], w[to], ease(ramp(t, w.at + lag, w.dur)))), start);
    // -1 faces left, 1 faces right; passing through 0 reads as turning around
    const facing = (t) => walks.reduce((f, w) => (t < w.at - 0.15 ? f : mix(w.was, w.face, ramp(t, w.at - 0.15, 0.22))), -1);
    // text that stays put on screen while the camera moves
    const screen = (fn) => { g.save(); g.setTransform(S, 0, 0, S, 0, 0); fn(); g.restore(); };
    const kit = () => ({ g, text, box, line, paint, walking, lerpPose, P, C, ramp, ease, mix, screen });
    function side(now) {
      const t = now - offset, scene = set && INTROS[F.intro];
      let cam = along(now, set ? set.x : 0, 0.2, "from", "to");
      if (set && now < set.leave) cam = set.x + set.camera(now, ramp, ease, mix);
      background(now, cam);
      // the opening's place on the canvas
      if (scene && now < set.leave + 1.2 && Math.abs(set.x - cam) < W) { g.save(); g.translate(set.x - cam, 0); scene(now, kit()); g.restore(); }
      // only the station he is at and the one he just left: older ones are off screen and their place gets reused
      const current = stationOf(t);
      for (let k = Math.max(0, current - 1); k <= current; k++) {
        if (Math.abs(spots[k] - cam) >= W) continue;
        const from = k ? nexts[k - 1] : -1e9, to = k < nexts.length ? nexts[k] : 1e9;
        const here = Math.min(t, to - 0.001), s = codeAt(F.code.filter((e) => e.at >= from && e.at < to), here);
        s.idle = t < from || t >= to;
        g.save(); g.translate(spots[k] - cam, 0);
        s.fade = set ? 1 : ramp(now, 0, 0.25);
        editor(here, s);
        let h = null; for (const x of F.titles || []) if (x.at <= t && x.at >= from && x.at < to) h = x;
        if (h) { g.save(); g.globalAlpha = ease(ramp(t, h.at, 0.25)); text(h.text, 360, 224, 32, C.yellow, { align: "center", weight: 700 }); g.restore(); }
        output(t, F.output.filter((o) => o.at >= from && o.at < to), faces[k] > 0);
        g.restore();
      }
      if (!set || now >= set.leave) {
        const x = along(now, set ? set.x + HIP + set.from : hip(0), 0, "a", "b");
        g.save(); g.translate(x - cam, 0); g.scale(-facing(now) || 0.01, 1); g.translate(-HIP, 0); figure(t, codeAt(F.code, t).typing); g.restore();
      }
      text(F.handle || "", 360, 170, 22, C.muted, { align: "center" });
      let n = null; for (const x of F.titles || []) if (x.at <= t) n = x;
      if (n) text(n.n + "/" + n.of, 690, 170, 18, C.muted, { align: "right" });
      cta(t);
    }
    function draw(t) {
      if (F.thumb) return thumbnail();
      if (F.camera) return side(t);
      // a lesson with an opening plays it for 5 s, then the lesson runs F.offset seconds behind the clock
      if (F.intro) {
        if (t < 5) { background(t); INTROS[F.intro](t, kit()); text(F.handle || "", 360, 1100, 22, C.muted, { align: "center" }); return; }
        t -= F.offset;
      }
      const s = codeAt(F.code, t);
      background(t); editor(t, s); figure(t, s.typing); output(t); heading(t); text(F.handle || "", 360, 170, 22, C.muted, { align: "center" }); cta(t);
    }
    const tl = gsap.timeline({ paused: true }), clock = { t: 0 };
    tl.to(clock, { t: F.duration, duration: F.duration, ease: "none", onUpdate: () => draw(tl.time()) });
    window.__timelines = window.__timelines || {};
    window.__timelines.film = tl;
    draw(0);
    document.fonts.load(`400 30px ${MONO}`).then(() => document.fonts.load(`700 38px ${MONO}`)).then(() => draw(tl.time()));
  }
  window.CS = { film };
})();

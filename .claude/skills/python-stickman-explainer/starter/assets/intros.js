/* Five-second openings, one per topic. Each is a pure function of t (0-5 s) using the kit from code.js.
   A lesson picks one with "intro": "<name>"; its sounds are under the same name in scripts/sound.py. */
(() => {
  // the stickman at (x, ground y), scaled, optionally tipped over around the feet
  function man(k, pose, o) {
    const { g, paint } = k, { x = 520, y = 922, s = 1, rot = 0, laptop = true, blink = false } = o;
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.translate(-520, -922); paint(pose, blink, laptop); g.restore();
  }
  // a pose with some joints moved
  const tweak = (base, joints) => Object.assign(Object.fromEntries(Object.entries(base).map(([n, v]) => [n, [...v]])), joints);
  const caption = (k, t, at, s, y, size, color) => { const p = k.ease(k.ramp(t, at, 0.25)); if (!p) return; k.screen(() => { k.g.globalAlpha *= p; k.text(s, 360, y + (1 - p) * 18, size, color, { align: "center", weight: 700 }); }); };

  const INTROS = {
    // types print("hi") again and again, keels over, springs up
    tired(t, k) {
      const { g, box, text, C, P, ramp, ease, lerpPose } = k;
      const n = Math.min(8, Math.floor(t / 0.34) + 1);
      box(90, 250, 540, 40 + 50 * n, 16, C.card);
      for (let i = 0; i < n; i++) { text(String(i + 1), 126, 295 + i * 50, 22, C.num, { align: "center" }); text('print("hi")', 165, 295 + i * 50, 34, C.text); }
      if (t < 2.9) { const p = tweak(P.crouch, {}); p.h1[1] += 7 * Math.sin(t * 40); p.h2[1] += 7 * Math.sin(t * 40 + 2.4); man(k, p, { x: 560, y: 1050 }); }
      else if (t < 4.1) { const q = ease(ramp(t, 2.9, 0.35)); man(k, P.stand, { x: 520, y: 1010, rot: -q * Math.PI / 2, laptop: false }); if (t > 3.3) caption(k, t, 3.3, "z z z", 930, 44, "#a99bc9"); }
      else { const lift = 40 * Math.sin(Math.PI * ramp(t, 4.1, 0.6)); man(k, lerpPose(P.stand, P.stand, 0), { x: 520, y: 1068 - lift, s: 0.9 }); }
      caption(k, t, 2.1, "100 times?!", 190, 46, C.white);
      if (t > 4.1) { g.fillStyle = C.bg; g.fillRect(0, 150, 720, 90); caption(k, t, 4.1, "There's a better way", 190, 42, C.yellow); }
    },
    // copies walk in, the duplicates vanish
    clones(t, k) {
      const { g, text, C, P, ramp, ease, mix, walking } = k;
      const who = [{ n: 1, to: 1 }, { n: 2, to: 2 }, { n: 2 }, { n: 3, to: 3 }, { n: 3 }];
      who.forEach((w, i) => {
        const walk = ramp(t, i * 0.14, 1.3), from = 90 + i * 135, start = 900 + i * 90;
        const gone = w.to == null ? ramp(t, 2.9 + (i > 3 ? 0.35 : 0), 0.3) : 0;
        const x = mix(mix(start, from, walk), w.to == null ? from : 160 + (w.to - 1) * 200, ease(ramp(t, 3.5, 0.5)));
        const pose = walk < 1 ? walking(0, walk * 14 + i) : P.stand;
        if (gone < 1) {
          g.save(); g.globalAlpha = 1 - gone; man(k, pose, { x, y: 960, s: 0.62 * (1 + gone * 0.4), laptop: false });
          g.fillStyle = C.white; g.beginPath(); g.arc(x, 675, 34, 0, 7); g.fill(); text(String(w.n), x, 677, 40, C.bg, { align: "center", weight: 700 }); g.restore();
        }
        if (gone > 0 && gone < 1) { g.save(); g.globalAlpha = 1 - gone; g.strokeStyle = C.yellow; g.lineWidth = 6; g.lineCap = "round"; for (let a = 0; a < 8; a++) { const d = a * Math.PI / 4; g.beginPath(); g.moveTo(x + Math.cos(d) * (30 + 70 * gone), 820 + Math.sin(d) * (30 + 70 * gone)); g.lineTo(x + Math.cos(d) * (55 + 80 * gone), 820 + Math.sin(d) * (55 + 80 * gone)); g.stroke(); } g.restore(); }
      });
      if (t < 4) caption(k, t, 1.5, "Too many copies!", 420, 50, C.white);
      caption(k, t, 4.0, "One of each", 420, 62, C.yellow);
      caption(k, t, 4.2, "{1, 2, 3}", 520, 56, C.white);
    },
    // tries to pull a number out of a locked glass case
    locked: function scene(t, k) {
      const { g, box, text, C, P, ramp, ease, mix, walking, screen } = k;
      const alarm = t >= 3.0 && t < 4.2 && Math.floor((t - 3.0) * 6) % 2 === 0;
      if (alarm) screen(() => { g.fillStyle = "rgba(225,29,72,.35)"; g.fillRect(0, 0, 720, 1280); });
      const walk = ramp(t, 0, 1.8), tug = t > 1.9 && t < 3.0 ? 14 * Math.sin((t - 1.9) * 24) : 0;
      // the case
      g.save(); g.translate(0, -40); g.globalAlpha = 1 - ramp(t, 4.3, 0.35); // gone before he walks past
      box(60, 640, 300, 250, 18, "rgba(150,200,255,.12)"); g.strokeStyle = alarm ? "#e11d48" : "#9cdcfe"; g.lineWidth = 5; g.stroke();
      g.strokeStyle = "rgba(255,255,255,.25)"; g.lineWidth = 8; g.beginPath(); g.moveTo(85, 700); g.lineTo(125, 660); g.moveTo(85, 750); g.lineTo(175, 660); g.stroke();
      text("(4, 7)", 210 + tug * 0.6, 765, 64, C.white, { align: "center", weight: 700 });
      box(165, 890, 90, 72, 12, C.yellow); g.strokeStyle = C.yellow; g.lineWidth = 13; g.beginPath(); g.arc(210, 893, 27, Math.PI, 0); g.stroke(); g.fillStyle = C.bg; g.beginPath(); g.arc(210, 920, 9, 0, 7); g.fill(); g.fillRect(206, 920, 8, 20);
      g.restore();
      // after set.leave the lesson's own stickman takes over and walks away
      if (t < scene.side.leave) {
        let pose = walk < 1 ? walking(0, (1 - walk) * 17) : P.stand;
        if (t >= 1.8 && t < 3.0) { const q = ease(ramp(t, 1.8, 0.3)); pose = tweak(P.stand, { e1: [mix(496, 450, q) + tug, mix(690, 700, q)], h1: [mix(429, 370, q) + tug, mix(679, 760, q)], e2: [mix(503, 470, q) + tug, mix(694, 730, q)], h2: [mix(441, 385, q) + tug, mix(686, 790, q)] }); }
        if (t >= 3.0) pose = tweak(P.stand, { e1: [460, 620], h1: [440, 540], e2: [575, 620], h2: [595, 540] });
        const x = t < 1.8 ? scene.side.camera(t, ramp, ease, mix) + mix(640, 505, walk) : 505 + (t >= 3.0 ? 50 * ease(ramp(t, 3.0, 0.3)) : 0);
        man(k, pose, { x, laptop: false });
      }
      if (t < 3.0) caption(k, t, 0.3, "Just change the 4...", 330, 46, C.white);
      if (t >= 3.0 && t < 4.2) caption(k, t, 3.0, "LOCKED!", 330, 92, "#ff5a70");
      if (t >= 4.2 && t < 5.2) caption(k, t, 4.2, "Why can't it change?", 330, 46, C.yellow);
    },
  };
  // its place on the canvas: x = how far right of station 0, camera = extra camera travel while he walks in,
  // leave = when he sets off to the first station, from = where he stands then
  INTROS.locked.side = { x: 820, leave: 4.5, from: 35, camera: (t, ramp, ease) => 700 * (1 - ease(ramp(t, 0, 1.8))) };
  window.INTROS = INTROS;
})();

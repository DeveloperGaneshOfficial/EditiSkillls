/* Line & Particle engine: the style only, no topic content.
   White line drawings draw themselves on black, burst into particles and re-form as the next drawing.
   LF.film({ duration, handle, scenes: [{at, section, kicker, title:[[text,color,width]], draw(d,u), morph}], captions: [[start, [[word, t], ..]]],
                art: {dx,dy,s}, colors: {blue: "#.."}, morph: "swarm"|"fall"|"vortex"|"sweep"|"orbit" (3D turn),
                particles: {count,spread,size,length}, opening: "form", ending: "dissolve", titleAt: "top"|"left", header: "ticks"|"plain"|"none", caption: "underline"|"pill" })
   at and start are seconds-of-scene and frame numbers: scenes[].at is in seconds, caption start/t are frames at 30 fps.
   d.line / path / rect / circle / ellipse / arrow / cyl draw strokes; d.text writes; each takes {in: seconds after scene start, color, w, dur, alpha}. */
window.LF = (() => {
  const C = { white: "#f4f6fa", red: "#ff4d5e", blue: "#4da3ff", grey: "#8b8f98" };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ramp = (t, a, d) => clamp((t - a) / d);
  const ease = (p) => p < 0.5 ? 4*p*p*p : 1 - Math.pow(-2*p+2, 3)/2;
  const rnd = (n) => { const x = Math.sin(n*127.1 + 311.7)*43758.5453; return x - Math.floor(x); };
  const GLYPHS = "/\\01#%&*+=<>";

  function film(cfg) {
    Object.assign(C, cfg.colors || {});
    const root = document.querySelector("[data-composition-id='film']");
    root.dataset.title = cfg.titleAt || "top"; root.dataset.header = cfg.header || "ticks"; root.dataset.caption = cfg.caption || "underline";
    const g = root.querySelector("canvas").getContext("2d");
    const $ = (s) => root.querySelector(s);
    const S = cfg.scenes, N = S.length, A = cfg.art || { dx: 0, dy: 0, s: 1 };
    const end = (i) => i + 1 < N ? S[i+1].at : cfg.duration;

    // ---------- drawing surface: the same scene code either paints or records its strokes ----------
    function surface(u, rec, opacity) {
      const stroke = (pts, o = {}) => {
        const at = o.in || 0, p = clamp((u - at) / (o.dur || 0.55));
        if (rec) { if (!o.ghost && at <= rec.limit) rec.paths.push({ pts, color: C[o.color] || o.color || C.white }); return; }
        if (p <= 0) return;
        let total = 0; const len = pts.slice(1).map((q, i) => { const l = Math.hypot(q[0]-pts[i][0], q[1]-pts[i][1]); total += l; return l; });
        let left = total*ease(p); const col = C[o.color] || o.color || C.white;
        g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 0; i < len.length && left > 0; i++) { const f = Math.min(1, left/(len[i] || 1)); g.lineTo(pts[i][0] + (pts[i+1][0]-pts[i][0])*f, pts[i][1] + (pts[i+1][1]-pts[i][1])*f); left -= len[i]; }
        g.strokeStyle = col; g.lineWidth = o.w || 2.4; g.globalAlpha = opacity*(o.alpha == null ? 1 : o.alpha); g.shadowColor = col; g.shadowBlur = 9; g.stroke(); g.shadowBlur = 0;
      };
      const arc = (cx, cy, rx, ry, a0, a1, n = 48) => Array.from({ length: n+1 }, (_, i) => { const a = a0 + (a1-a0)*i/n; return [cx + rx*Math.cos(a), cy + ry*Math.sin(a)]; });
      const d = {
        u,
        path: stroke,
        line: (x1, y1, x2, y2, o) => stroke([[x1,y1],[x2,y2]], o),
        ellipse: (x, y, rx, ry, o, a0 = 0, a1 = 2*Math.PI) => stroke(arc(x, y, rx, ry, a0, a1), o),
        circle: (x, y, r, o) => stroke(arc(x, y, r, r, -Math.PI/2, 1.5*Math.PI), o),
        rect: (x, y, w, h, r, o) => stroke([...arc(x+w-r, y+r, r, r, -Math.PI/2, 0, 6), ...arc(x+w-r, y+h-r, r, r, 0, Math.PI/2, 6), ...arc(x+r, y+h-r, r, r, Math.PI/2, Math.PI, 6), ...arc(x+r, y+r, r, r, Math.PI, 1.5*Math.PI, 6), [x+w-r, y]], o),
        arrow: (x1, y1, x2, y2, o) => { const a = Math.atan2(y2-y1, x2-x1), h = 9; stroke([[x1,y1],[x2,y2]], o); stroke([[x2 - h*Math.cos(a-0.5), y2 - h*Math.sin(a-0.5)], [x2,y2], [x2 - h*Math.cos(a+0.5), y2 - h*Math.sin(a+0.5)]], o); },
        cyl: (x, y, w, h, o) => { const rx = w/2, ry = w*0.17; d.ellipse(x, y, rx, ry, o); stroke([[x-rx,y], [x-rx,y+h], ...arc(x, y+h, rx, ry, Math.PI, 0, 24), [x+rx,y]], o); stroke(arc(x, y+h/2, rx, ry, Math.PI, 0, 24), { ...o, alpha: 0.6 }); },
        text(str, x, y, o = {}) {
          const at = o.in || 0, p = ramp(u, at, o.dur || 0.3); if (p <= 0 || rec) return;
          const size = o.size || 15, fam = o.font === "title" ? "'Oswald'" : o.font === "body" ? "'Inter'" : "'JetBrains Mono'";
          g.font = `${o.font === "title" ? 700 : o.weight || 400} ${size}px ${fam}`; g.letterSpacing = (o.spacing == null ? 3 : o.spacing) + "px"; g.textAlign = o.align || "center"; g.textBaseline = "middle";
          g.filter = opacity < 0.98 ? `blur(${((1-opacity)*7).toFixed(1)}px)` : "none"; g.fillStyle = C[o.color] || o.color || C.white; g.globalAlpha = opacity*p*(o.alpha == null ? 1 : o.alpha); g.shadowColor = g.fillStyle; g.shadowBlur = 6; g.fillText(str, x, y); g.shadowBlur = 0; g.filter = "none"; g.letterSpacing = "0px";
        },
      };
      // 3D: x right, y up, z towards the viewer. v = d.view({ cx, cy, yaw, pitch, scale }) then draw with v.*
      // ghost: true draws scenery that never turns into particles.
      d.view = ({ cx = 360, cy = 600, yaw = 0, pitch = 0.42, scale = 1, f = 900 } = {}) => {
        const cyw = Math.cos(yaw), syw = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
        const pr = ([x, y, z]) => { const x1 = x*cyw + z*syw, z1 = z*cyw - x*syw, y2 = y*cp - z1*sp, z2 = y*sp + z1*cp, k = f/(f - z2*scale); return [cx + x1*scale*k, cy - y2*scale*k, z2*scale]; };
        const path = (pts, o = {}) => { const q = pts.map(pr), z = q.reduce((n, a) => n + a[2], 0)/q.length; stroke(q, { ...o, alpha: (o.alpha == null ? 1 : o.alpha)*clamp(0.72 + z/320, 0.3, 1) }); };
        const at = ([x, y, z], a, b, axis) => axis === "x" ? [x, y + a, z + b] : axis === "z" ? [x + a, y + b, z] : [x + a, y, z + b];
        const v = {
          pr, path,
          line: (a, b, o) => path([a, b], o),
          ring: (c, r, o, axis = "y", a0 = 0, a1 = 2*Math.PI) => path(Array.from({ length: 41 }, (_, i) => { const a = a0 + (a1 - a0)*i/40; return at(c, r*Math.cos(a), r*Math.sin(a), axis); }), o),
          box: ([x, y, z], [w, h, dp], o = {}) => { const X = w/2, Y = h/2, Z = dp/2, loop = (yy) => [[x-X,yy,z-Z],[x+X,yy,z-Z],[x+X,yy,z+Z],[x-X,yy,z+Z],[x-X,yy,z-Z]]; path(loop(y+Y), o); path(loop(y-Y), o); for (const [a, b] of [[-X,-Z],[X,-Z],[X,Z],[-X,Z]]) path([[x+a,y-Y,z+b],[x+a,y+Y,z+b]], o); },
          cyl: ([x, y, z], r, h, o = {}) => { for (const k of [-0.5, 0, 0.5]) v.ring([x, y + k*h, z], r, k ? o : { ...o, alpha: 0.5*(o.alpha == null ? 1 : o.alpha) }); for (let i = 0; i < 2; i++) { const a = i*Math.PI - yaw; path([[x + r*Math.cos(a), y - h/2, z + r*Math.sin(a)], [x + r*Math.cos(a), y + h/2, z + r*Math.sin(a)]], o); } },
          arrow: (a, b, o) => { const p = pr(a), q = pr(b); d.arrow(p[0], p[1], q[0], q[1], o); },
          label: (str, pt, o) => { const q = pr(pt); d.text(str, q[0], q[1], o); },
          floor: (y, half, o = {}) => { for (let i = -3; i <= 3; i++) { const k = i*half/3; path([[k, y, -half], [k, y, half]], { alpha: 0.14, w: 1, ghost: true, ...o }); path([[-half, y, k], [half, y, k]], { alpha: 0.14, w: 1, ghost: true, ...o }); } },
        };
        return v;
      };
      return d;
    }

    // ---------- particles: the heart of the style ----------
    // A drawing never cuts or fades to the next one. Its lines turn to grain where they are, swell into a band,
    // loosen into a cloud that travels, tighten into a band on the next drawing, settle to grain, and turn solid.
    // x = frames from the scene change (negative before it). The same curve runs both ways.
    const P = Object.assign({ count: 2800, spread: 34, size: 1, length: 1 }, cfg.particles || {});
    const NP = P.count, cache = {};
    const curve = (keys, x) => { if (x <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (x <= keys[i][0]) { const [a, va] = keys[i-1], [b, vb] = keys[i]; return va + (vb - va)*ease((x - a)/(b - a)); } return keys[keys.length-1][1]; };
    const SPREAD = [[-24, 0.02], [-21, 0.07], [-18, 0.28], [-13, 0.8], [-9, 1], [-5, 0.95], [0, 0.6], [3, 0.3], [6, 0.06], [20, 0.02]];
    const SOLID_OLD = [[-25, 1], [-18, 0]], SOLID_NEW = [[5, 0], [11, 1]], DUST = [[-26, 0], [-22, 1], [8, 1], [15, 0]];
    function points(i, which) {
      if (i < 0 || i >= N) return cache["field" + i] || (cache["field" + i] = Array.from({ length: NP }, (_, n) => [360 + 330*(rnd(n+i)-0.5)*2*Math.sqrt(rnd(n*7+1)), 590 + 420*(rnd(n*3+i)-0.5)*2, C.white]));
      const key = i + which; if (cache[key]) return cache[key];
      const rec = { paths: [], limit: which === "first" ? 0.9 : 1e9 };
      const pose = which === "first" ? 0.25 : Math.max(0, end(i) - S[i].at - 29*P.length/30);
      S[i].draw(surface(pose, rec, 1), pose);
      const segs = []; let total = 0;
      for (const p of rec.paths) for (let j = 1; j < p.pts.length; j++) { const l = Math.hypot(p.pts[j][0]-p.pts[j-1][0], p.pts[j][1]-p.pts[j-1][1]); if (l) { segs.push([p.pts[j-1], p.pts[j], total, l, p.color]); total += l; } }
      const out = []; let s = 0;
      for (let n = 0; n < NP; n++) {
        if (!segs.length) { out.push([340 + 200*(rnd(n)-0.5), 590 + 200*(rnd(n+7)-0.5), C.white]); continue; }
        const at = (n + 0.5)/NP*total; while (s < segs.length-1 && segs[s][2] + segs[s][3] < at) s++;
        const [a, b, start, l, col] = segs[s], f = (at-start)/l; out.push([a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, col, (a[2] || 0) + ((b[2] || 0) - (a[2] || 0))*f]);
      }
      // left stays left and top stays top, so the cloud flows instead of churning
      const order = out.map((q, n) => [q[0] + 0.45*q[1] + 90*rnd(n*17), q]).sort((u, v) => u[0] - v[0]).map((u) => u[1]);
      return (cache[key] = order);
    }
    // from drawing i-1 (-1: loose dust) to drawing i (N: loose dust)
    function burst(i, x, mode) {
      const amt = curve(DUST, x); if (amt <= 0) return;
      const from = points(i-1, "last"), to = points(i, "first"), R = P.spread*curve(SPREAD, x);
      for (let n = 0; n < NP; n++) {
        const a = from[n], b = to[n], lag = rnd(n*2) - 0.5;
        const q = ease(clamp((x + 16 - lag*7)/17));
        const r = R*Math.sqrt(-2*Math.log(1 - 0.995*rnd(n*3+1)))*0.75, th = 6.283*rnd(n*5+2) + 0.035*x*(rnd(n*7) - 0.5)*6;
        let px = a[0] + (b[0]-a[0])*q + r*Math.cos(th), py = a[1] + (b[1]-a[1])*q + r*Math.sin(th);
        const mid = Math.sin(Math.PI*q);
        if (mode === "fall") py += mid*(120 + 260*rnd(n*13));
        else if (mode === "sweep") px += mid*(160 + 280*rnd(n*13));
        else if (mode === "vortex") { const an = mid*(1.6 + rnd(n*13)), dx = px - 340, dy = py - 590; px = 340 + dx*Math.cos(an) - dy*Math.sin(an); py = 590 + dx*Math.sin(an) + dy*Math.cos(an); }
        let depth = 1;
        if (mode === "orbit") {
          const an = (i % 2 ? 1 : -1)*1.7*mid, z0 = (a[3] || 0) + ((b[3] || 0) - (a[3] || 0))*q + mid*260*(rnd(n*13) - 0.5), dx = px - 360;
          const nx = dx*Math.cos(an) + z0*Math.sin(an), nz = z0*Math.cos(an) - dx*Math.sin(an);
          depth = (900 - z0)/(900 - nz); px = 360 + nx*depth; py = 600 + (py - 600)*depth; depth = 1 + (depth - 1)*2;
        }
        const k = rnd(n*9), size = clamp(depth, 0.5, 1.8)*P.size*(k > 0.94 ? 2.6 : k > 0.6 ? 1.8 : 1.25), col = q < 0.5 ? a[2] : b[2];
        const light = amt*(0.3 + 0.7*rnd(n*11))*(0.85 + 0.15*Math.sin(x*0.7 + n));
        g.fillStyle = col;
        if (k > 0.8) { g.globalAlpha = light*0.14; g.fillRect(px - size*1.6, py - size*1.6, size*3.2, size*3.2); }
        g.globalAlpha = light; g.fillRect(px - size/2, py - size/2, size, size);
      }
    }

    // ---------- words on top of the drawing (HTML) ----------
    const scramble = (text, p, seed) => [...text].map((c, i) => i < p*(text.length + 3) - 3 || c === " " ? c : i < p*(text.length + 3) ? GLYPHS[Math.floor(rnd(seed + i + Math.floor(p*40))*GLYPHS.length)] : "").join("");
    const meas = document.createElement("canvas").getContext("2d");
    const set = (el, html) => { if (el._h !== html) { el.innerHTML = html; el._h = html; } };
    function words(t) {
      const f = t*30;
      let i = 0; while (i + 1 < N && f >= S[i+1].at*30) i++;
      const sc = S[i], x = f - sc.at*30, out = i + 1 < N ? ramp(f, end(i)*30 - 26, 14) : 0;
      set($("#lf-handle"), cfg.handle);
      set($("#lf-count"), `${sc.section} · ${String(i+1).padStart(2, "0")}/${N}`);
      const k = $("#lf-kicker"); set(k, scramble(sc.kicker, i === 0 ? ramp(f, 2, 20) : ramp(x, -10, 28), i*31)); k.style.opacity = 1 - out;
      [0, 1].forEach((n) => {
        const el = $("#lf-t" + n), line = sc.title[n], p = i === 0 ? ramp(f, -6 + n*2, 16) : ramp(x, -2 + n*3, 18);
        if (!line) { el.style.opacity = 0; return; }
        set(el, line[0]); el.style.color = C[line[1]] || C.white;
        meas.font = "700 76px 'Oswald'"; const w = meas.measureText(line[0]).width, sx = line[2] && w ? line[2]/w : 1;
        const q = Math.min(p, 1 - out);
        el.style.opacity = q; el.style.filter = q < 1 ? `blur(${(1-q)*9}px)` : "none"; el.style.transform = `scaleX(${sx*(1 + 0.04*(1-q))})`;
      });
      // progress: one tick per scene, grouped by section
      const seg = $("#lf-bar").children;
      for (let n = 0; n < seg.length; n++) seg[n].firstChild.style.width = (n < i ? 100 : n > i ? 0 : 100*clamp((t - sc.at)/(end(i) - sc.at))) + "%";
      // captions: the whole line dim, the spoken word bright and underlined
      let c = -1; while (c + 1 < cfg.captions.length && f >= cfg.captions[c+1][0]) c++;
      const cap = $("#lf-cap");
      if (c < 0) { cap.style.opacity = 0; return i; }
      const [start, list] = cfg.captions[c]; let w = 0; while (w + 1 < list.length && f >= list[w+1][1]) w++;
      set(cap, list.map(([word], n) => `<span class="${n === w ? "on" : n < w ? "said" : ""}">${word}</span>`).join(" "));
      cap.style.opacity = ramp(f, start - 1, 5);
      return i;
    }

    function build() {
      const bar = $("#lf-bar"); if (bar.children.length) return;
      let x = 40; S.forEach((sc, i) => { if (i) x += sc.section === S[i-1].section ? 3 : 10; const w = (640 - 3*(N-1) - 7*(new Set(S.map((s) => s.section)).size - 1))/N;
        const e = document.createElement("i"); e.style.left = x + "px"; e.style.width = w + "px"; e.innerHTML = "<b></b>"; bar.appendChild(e); x += w; });
    }

    function render(t) {
      build();
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 720, 1280); g.lineCap = "round"; g.lineJoin = "round";
      // drifting dust
      g.fillStyle = "#fff"; for (let n = 0; n < 70; n++) { g.globalAlpha = 0.05 + 0.12*rnd(n*4); g.fillRect((rnd(n)*720 + t*4*(rnd(n+2)-0.5) + 720) % 720, (rnd(n+9)*1280 - t*6*rnd(n+3) + 12800) % 1280, 1.5, 1.5); }
      const i = words(t), f = t*30;
      g.setTransform(A.s, 0, 0, A.s, A.dx, A.dy);
      // solid lines <-> particles. length stretches or tightens the whole change
      let n = i; if (i + 1 < N && f >= S[i+1].at*30 - 26*P.length) n = i + 1;
      const x = (f - S[n].at*30)/P.length, mode = S[n].morph || cfg.morph || "swarm";
      const draw = (k, u, alpha) => { if (alpha > 0) S[k].draw(surface(u, null, alpha), u); };
      const ending = cfg.ending === "dissolve" ? (f - cfg.duration*30)/P.length : -1e3;   // the last drawing breaks up
      if (ending > -28) { const e = ending + 4; draw(N-1, t - S[N-1].at, curve(SOLID_OLD, e)); burst(N, e, mode); }
      else if (n === 0) {
        if (cfg.opening === "form") { const e = f/P.length - 20; burst(0, e, mode); draw(0, Math.max(0, (e - 5)/30), curve(SOLID_NEW, e)); }
        else draw(0, t, 1);
      } else if (x < 22) {
        draw(n-1, t - S[n-1].at, curve(SOLID_OLD, x));
        burst(n, x, mode);
        if (x > 5) draw(n, (x - 5)/30*P.length, curve(SOLID_NEW, x));
      } else draw(n, (x - 5)/30*P.length, 1);
      g.globalAlpha = 1; g.setTransform(1, 0, 0, 1, 0, 0);
    }
    const tl = gsap.timeline({ paused: true });
    tl.to({}, { duration: cfg.duration, ease: "none", onUpdate: () => render(tl.time()) }, 0);
    render(0);
    if (document.fonts) document.fonts.ready.then(() => render(tl.time()));
    window.__timelines["film"] = tl;
  }
  return { film, ramp, ease, clamp };
})();

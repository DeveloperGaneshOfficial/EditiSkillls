/* Dark 3D Explainer engine: the style only, no topic content.
   All coordinates are screen pixels (720x1280) as seen when the scene is at rest.
   cylinder(x, topY, baseY, r, color, {alpha, glow, rings})  upright cylinder standing on the floor
   box(x, baseY, w, topY, depth, color, {yaw, alpha})        box standing on the floor
   block(x, y, w, h, color, {depth, yaw, alpha})             floating box centred on x,y
   sphere(x, y, r, color, {alpha, glow})                     glowing ball
   ring(x, y, rx, ry, color, {width, alpha, from, to})       ellipse or arc (radians)
   tube(points, color, {width, alpha, progress})             glowing polyline [[x,y],..]
   flow(a, b, color, t, {n, speed, size})                    packets travelling a -> b
   packet(x, y, color, {size, alpha})                        one data square
   disc(x, baseY, r, color, strength)                        soft light on the floor */
window.DX = (() => {
  const F = 1758, TH = 22 * Math.PI / 180, DIST = 17.5, L = 30, MOVE = 1.4;
  const COL = { blue: [40,112,240], red: [214,48,60], green: [34,200,122], amber: [240,170,30], cyan: [28,200,220], purple: [140,92,240], grey: [104,116,144], slate: [40,48,76] };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = (p) => p < 0.5 ? 4*p*p*p : 1 - Math.pow(-2*p+2, 3) / 2;
  const ramp = (t, a, d = 0.3) => clamp((t - a) / d);
  const lerp = (t, pts) => { if (t <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) { const [a, va] = pts[i-1], [b, vb] = pts[i]; return va + (vb - va) * (t - a) / (b - a); } return pts[pts.length-1][1]; };
  const mix = (a, b, p) => a.map((v, i) => v + (b[i] - v) * p);
  const sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]];
  const dot = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
  const color = (c) => typeof c === "string" ? COL[c] : c;
  const rgba = (c, a, k = 1) => { c = color(c); return `rgba(${Math.min(255, c[0]*k)|0},${Math.min(255, c[1]*k)|0},${Math.min(255, c[2]*k)|0},${a})`; };

  function film(cfg) {
    const root = document.getElementById("w-canvas").parentElement;
    const g = root.querySelector("#w-canvas").getContext("2d"), tint = root.querySelector("#w-tint");
    const N = cfg.scenes.length, moves = cfg.moves, OUT = cfg.outro;
    let cam, SC = null, cur = 0;
    function makeCam(T, yaw, th, dist) {
      const s = Math.sin(yaw), c = Math.cos(yaw), st = Math.sin(th), ct = Math.cos(th), back = [ct*s, st, ct*c];
      return { C: [T[0]+back[0]*dist, T[1]+back[1]*dist, T[2]+back[2]*dist], fwd: [-back[0], -back[1], -back[2]], right: [c, 0, -s], up: [-st*s, ct, -st*c] };
    }
    const proj = (P) => { if (SC) P = [SC.c[0]+(P[0]-SC.c[0])*SC.k, P[1]*SC.k, SC.c[2]+(P[2]-SC.c[2])*SC.k]; const v = sub(P, cam.C), z = dot(v, cam.fwd); if (z < 1) return null; return [360 + F*dot(v, cam.right)/z, 640 - F*dot(v, cam.up)/z, z]; };
    const rest = (i) => makeCam([0, 0, -i*L], 0, TH, DIST);
    const ray = (i, px, py) => { const c = rest(i); return [c, [0,1,2].map((n) => c.fwd[n]*F + c.right[n]*(px-360) + c.up[n]*(640-py))]; };
    const onFloor = (i, px, py) => { const [c, d] = ray(i, px, py), t = -c.C[1]/d[1]; return [c.C[0]+d[0]*t, 0, c.C[2]+d[2]*t]; };
    const onPlane = (i, px, py, dz = 0) => { const [c, d] = ray(i, px, py), t = (-i*L + dz - c.C[2])/d[2]; return [c.C[0]+d[0]*t, c.C[1]+d[1]*t, -i*L + dz]; };
    const depthAt = (i, P) => { const c = rest(i); return dot(sub(P, c.C), c.fwd); };
    const heightFor = (i, b, topY) => { const c = rest(i), v = sub(b, c.C), k = (640 - topY)/F; return Math.max(0.02, (k*dot(v, c.fwd) - dot(v, c.up)) / (Math.cos(TH) + k*Math.sin(TH))); };

    // ---------- drawing ----------
    const path = (p, close = true) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); if (close) g.closePath(); };
    function hull(pts) { pts.sort((a, b) => a[0]-b[0] || a[1]-b[1]); const cr = (o,a,b) => (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); const half = (arr) => { const h = []; for (const p of arr) { while (h.length > 1 && cr(h[h.length-2], h[h.length-1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; }; return half(pts).concat(half(pts.slice().reverse())); }
    const circle = (c, y, r, n = 36) => Array.from({length: n}, (_, i) => proj([c[0]+r*Math.cos(i/n*2*Math.PI), y, c[2]+r*Math.sin(i/n*2*Math.PI)]));
    function seg(a, b, col, w, glow = 0) { const za = dot(sub(a, cam.C), cam.fwd), zb = dot(sub(b, cam.C), cam.fwd); if (za < 1.2 && zb < 1.2) return; const A = za < 1.2 ? mix(a, b, (1.2-za)/(zb-za)) : a, B = zb < 1.2 ? mix(b, a, (1.2-zb)/(za-zb)) : b; const p = proj(A), q = proj(B); if (!p || !q) return; g.strokeStyle = col; g.lineWidth = w; g.shadowColor = col; g.shadowBlur = glow; path([p, q], false); g.stroke(); g.shadowBlur = 0; }
    function poly(P, fill, stroke, lw = 1.5) { const p = P.map(proj); if (p.some((v) => !v)) return; path(p); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); } }
    function boxAt(b, w, h, d, yaw, col, alpha) {
      if (alpha <= 0) return;
      const c = Math.cos(yaw), s = Math.sin(yaw), P = (x, y, z) => [b[0]+x*c+z*s, b[1]+y, b[2]-x*s+z*c];
      const faces = [
        [[s,0,c], 0.8, [P(-w/2,0,d/2), P(w/2,0,d/2), P(w/2,h,d/2), P(-w/2,h,d/2)]],
        [[c,0,-s], 0.55, [P(w/2,0,d/2), P(w/2,0,-d/2), P(w/2,h,-d/2), P(w/2,h,d/2)]],
        [[-c,0,s], 0.65, [P(-w/2,0,-d/2), P(-w/2,0,d/2), P(-w/2,h,d/2), P(-w/2,h,-d/2)]],
        [[0,1,0], 1.15, [P(-w/2,h,d/2), P(w/2,h,d/2), P(w/2,h,-d/2), P(-w/2,h,-d/2)]]];
      g.save(); g.globalAlpha *= alpha;
      for (const [n, f, pts] of faces) if (dot(n, sub(cam.C, pts[0])) > 0) poly(pts, rgba(col, 1, f), rgba(col, 0.85, 1.6), 1.4);
      g.restore();
    }
    const scaleAt = (p) => DIST / p[2];
    const P2 = (x, y) => proj(onPlane(cur, x, y));
    const k = {
      ramp, ease, lerp, clamp,
      alpha(a, fn) { if (a <= 0) return; g.save(); g.globalAlpha *= a; fn(); g.restore(); },
      disc(x, baseY, r, col, a = 0.15) {
        const c3 = onFloor(cur, x, baseY), R = r*depthAt(cur, c3)/F, pts = circle(c3, 0.01, R), c = proj(c3);
        if (!c || pts.some((v) => !v)) return;
        const rx = Math.max(...pts.map((p) => Math.abs(p[0]-c[0]))), ry = Math.max(...pts.map((p) => Math.abs(p[1]-c[1])));
        g.save(); path(pts); g.clip(); g.translate(c[0], c[1]); g.scale(1, ry/Math.max(1, rx));
        const gr = g.createRadialGradient(0,0,0,0,0,rx*1.05); gr.addColorStop(0, rgba(col, a)); gr.addColorStop(0.7, rgba(col, a*0.7)); gr.addColorStop(1, rgba(col, a*0.2));
        g.fillStyle = gr; g.fillRect(-rx*1.2, -rx*1.2, rx*2.4, rx*2.4); g.restore();
      },
      cylinder(x, topY, baseY, r, col, { alpha = 1, glow = 22, rings = [0.36, 0.66] } = {}) {
        if (alpha <= 0) return;
        const b = onFloor(cur, x, baseY), R = r*depthAt(cur, b)/F, h = heightFor(cur, b, topY), bot = circle(b, 0, R), top = circle(b, h, R);
        if (bot.concat(top).some((v) => !v)) return;
        const sil = hull(bot.concat(top)), xs = sil.map((p) => p[0]), x0 = Math.min(...xs), x1 = Math.max(...xs);
        g.save(); g.globalAlpha *= alpha;
        const gr = g.createLinearGradient(x0, 0, x1, 0); gr.addColorStop(0, rgba(col, 1, 0.55)); gr.addColorStop(0.4, rgba(col, 1, 1.04)); gr.addColorStop(1, rgba(col, 1, 0.45));
        g.shadowColor = rgba(col, 0.9); g.shadowBlur = glow; path(sil); g.fillStyle = gr; g.fill(); g.shadowBlur = 0;
        path(top); g.fillStyle = rgba(col, 1, 1.18); g.fill(); g.strokeStyle = rgba(col, 0.9, 1.5); g.lineWidth = 1.5; g.stroke();
        for (const f of rings) { path(circle(b, h*f, R*1.005)); g.strokeStyle = rgba(col, 0.45, 1.7); g.stroke(); }
        g.restore();
      },
      box(x, baseY, w, topY, depth, col, { yaw = 0, alpha = 1 } = {}) {
        const b = onFloor(cur, x, baseY), u = depthAt(cur, b)/F;
        boxAt(b, w*u, heightFor(cur, b, topY), depth*u, yaw, col, alpha);
      },
      block(x, y, w, h, col, { depth = 40, yaw = 0.18, alpha = 1 } = {}) {
        const b = onPlane(cur, x, y + h/2), u = depthAt(cur, b)/F;
        boxAt(b, w*u, h*u/Math.cos(TH), depth*u, yaw, col, alpha);
      },
      sphere(x, y, r, col, { alpha = 1, glow = 22 } = {}) {
        const p = P2(x, y); if (!p || alpha <= 0) return; const R = r*scaleAt(p);
        g.save(); g.globalAlpha *= alpha; const gr = g.createRadialGradient(p[0]-R*0.35, p[1]-R*0.4, R*0.1, p[0], p[1], R);
        gr.addColorStop(0, rgba(col, 1, 1.5)); gr.addColorStop(0.55, rgba(col, 1, 1)); gr.addColorStop(1, rgba(col, 1, 0.5));
        g.shadowColor = rgba(col, 0.95); g.shadowBlur = glow; g.fillStyle = gr; g.beginPath(); g.arc(p[0], p[1], R, 0, 7); g.fill(); g.restore();
      },
      ring(x, y, rx, ry, col, { width = 3, alpha = 1, from = 0, to = 2*Math.PI } = {}) {
        if (alpha <= 0 || to <= from) return; const n = 48, pts = Array.from({length: n+1}, (_, i) => { const a = from + (to-from)*i/n; return onPlane(cur, x + rx*Math.cos(a), y + ry*Math.sin(a)); }).map(proj);
        if (pts.some((v) => !v)) return; g.save(); g.globalAlpha *= alpha; path(pts, false); g.strokeStyle = rgba(col, 0.95, 1.15); g.lineWidth = width; g.shadowColor = rgba(col, 1); g.shadowBlur = 12; g.stroke(); g.restore();
      },
      tube(points, col, { width = 4, alpha = 1, progress = 1 } = {}) {
        if (alpha <= 0 || progress <= 0) return; const P = points.map(([x, y]) => onPlane(cur, x, y)), total = (P.length-1)*progress;
        g.save(); g.globalAlpha *= alpha; for (let i = 0; i < total; i++) seg(P[i], mix(P[i], P[i+1], Math.min(1, total-i)), rgba(col, 0.9, 1.15), width, 10); g.restore();
      },
      packet(x, y, col, { size = 30, alpha = 1 } = {}) {
        const p = P2(x, y); if (!p || alpha <= 0) return; const s = size*scaleAt(p);
        g.save(); g.globalAlpha *= alpha; g.shadowColor = rgba(col, 1); g.shadowBlur = 12; g.fillStyle = rgba(col, 0.95, 1.15); g.beginPath(); g.roundRect(p[0]-s/2, p[1]-s*0.32, s, s*0.64, 3); g.fill(); g.restore();
      },
      flow(a, b, col, t, { n = 3, speed = 0.5, size = 24 } = {}) {
        k.tube([a, b], col, { width: 3, alpha: 0.6 });
        for (let i = 0; i < n; i++) { const p = (i/n + t*speed) % 1; k.packet(a[0]+(b[0]-a[0])*p, a[1]+(b[1]-a[1])*p, col, { size }); }
      },
    };

    // ---------- meshes (see assets.js) ----------
    k.mesh = (parts, x, y, size, col, { yaw = 0.5, pitch = 0, roll = 0, style = "solid", alpha = 1, explode = 0, build = 1, reflect = true, material } = {}) => {
      if (alpha <= 0 || build <= 0) return;
      const O = onPlane(cur, x, y), u = depthAt(cur, O)/F * size/200;
      const [cy, sy, cx, sx, cz, sz] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch), Math.cos(roll), Math.sin(roll)];
      const turn = ([a, b, c]) => { [a, b] = [a*cz - b*sz, a*sz + b*cz]; [a, c] = [a*cy + c*sy, -a*sy + c*cy]; [b, c] = [b*cx - c*sx, b*sx + c*cx]; return [a, b, c]; };
      if (DX.gl && (style === "solid" || style === "glass")) return lit(parts, O, u, turn, col, { style, alpha, explode, build, reflect, material });
      const view = cam.fwd.map((v) => -v), light = [-0.35, 0.8, 0.5], faces = [];
      parts.forEach((p, n) => {
        const q = clamp(build*parts.length - n); if (q <= 0) return;
        if (p.d && style === "solid" && dot(turn([0,0,1]), view) <= 0) return;
        const off = [p.c[0]*explode, p.c[1]*explode + (1 - ease(q))*90, p.c[2]*explode];
        const place = (v) => turn([v[0]+off[0], v[1]+off[1], v[2]+off[2]]).map((r, i) => O[i] + r*u);
        const V = p.v.map(place), C = place(p.c);
        for (const f of p.f) {
          const pts = f.map((i) => V[i]), mid = [0,1,2].map((i) => pts.reduce((s, v) => s + v[i], 0)/pts.length);
          // Newell normal, oriented away from the part's centre so winding never matters
          let nx = 0, ny = 0, nz = 0;
          pts.forEach((a, i) => { const b = pts[(i+1) % pts.length]; nx += (a[1]-b[1])*(a[2]+b[2]); ny += (a[2]-b[2])*(a[0]+b[0]); nz += (a[0]-b[0])*(a[1]+b[1]); });
          let N = [nx, ny, nz]; const L = Math.hypot(...N); if (!L) continue; N = N.map((v) => v/L);
          if (dot(N, sub(mid, C)) < 0) N = N.map((v) => -v);
          const front = dot(N, sub(cam.C, mid)) > 0;
          if (style === "solid" && !front) continue;
          const pr = pts.map(proj); if (pr.some((v) => !v)) continue;
          faces.push({ pr, z: dot(sub(mid, cam.C), cam.fwd) - (p.d || 0)*size*u*2, sh: 0.55 + 0.65*Math.max(0, dot(N, light)) + (front ? 0.05 : -0.2), col: p.col || col });
        }
      });
      faces.sort((a, b) => b.z - a.z);
      g.save(); g.globalAlpha *= alpha*Math.min(1, build*3);
      for (const f of faces) {
        path(f.pr);
        if (style === "solid") { g.fillStyle = rgba(f.col, 1, f.sh); g.fill(); g.strokeStyle = rgba(f.col, 0.55, 1.5); g.lineWidth = 1; g.stroke(); }
        else {
          if (style !== "wire") { g.fillStyle = rgba(f.col, style === "glass" ? 0.14 : 0.06, f.sh*1.3); g.fill(); }
          g.strokeStyle = rgba(f.col, style === "glass" ? 0.6 : 0.85, 1.4); g.lineWidth = style === "glass" ? 1.4 : 1; if (style === "holo") g.setLineDash([7, 4]); g.stroke(); g.setLineDash([]);
        }
      }
      g.restore();
    };
    // triangulate, smooth the normals (creases under ~50 degrees), and hand over to gl.js
    const normalsOf = new WeakMap();
    function localNormals(p) {
      if (p.n) return p.f.map((f) => f.map((i) => p.n[i]));
      let out = normalsOf.get(p); if (out) return out;
      const faceN = p.f.map((f) => { const pts = f.map((i) => p.v[i]); let n = [0,0,0];
        pts.forEach((a, i) => { const b = pts[(i+1) % pts.length]; n[0] += (a[1]-b[1])*(a[2]+b[2]); n[1] += (a[2]-b[2])*(a[0]+b[0]); n[2] += (a[0]-b[0])*(a[1]+b[1]); });
        const mid = [0,1,2].map((j) => pts.reduce((s, v) => s + v[j], 0)/pts.length), area = Math.hypot(...n)/2 || 1e-9; n = n.map((v) => v/(2*area));
        if (dot(n, sub(mid, p.c)) < 0) n = n.map((v) => -v); return { n, area }; });
      const around = p.v.map(() => []); p.f.forEach((f, j) => f.forEach((i) => around[i].push(faceN[j])));
      out = p.f.map((f, j) => f.map((i) => { const me = faceN[j].n, s = [0,0,0]; for (const q of around[i]) if (dot(q.n, me) > 0.62) for (let a = 0; a < 3; a++) s[a] += q.n[a]*q.area; const L = Math.hypot(...s) || 1; return s.map((v) => v/L); }));
      normalsOf.set(p, out); return out;
    }
    function lit(parts, O, u, turn, col, { style, alpha, explode, build, reflect, material }) {
      const data = [], box = [1e9, 1e9, -1e9, -1e9]; let low = 1e9, high = -1e9;
      const shrink = SC ? SC.k : 1;
      parts.forEach((p, n) => {
        const q = clamp(build*parts.length - n); if (q <= 0) return;
        const off = [p.c[0]*explode, p.c[1]*explode + (1 - ease(q))*90, p.c[2]*explode], normals = localNormals(p);
        const V = p.v.map((v) => { let w = turn([v[0]+off[0], v[1]+off[1], v[2]+off[2]]).map((r, i) => O[i] + r*u); if (SC) w = [SC.c[0]+(w[0]-SC.c[0])*SC.k, w[1]*SC.k, SC.c[2]+(w[2]-SC.c[2])*SC.k];
          const z = dot(sub(w, cam.C), cam.fwd); if (z > 1) { const x = 360 + F*dot(sub(w, cam.C), cam.right)/z, y = 640 - F*dot(sub(w, cam.C), cam.up)/z; box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y); }
          low = Math.min(low, w[1]); high = Math.max(high, w[1]); return w; });
        const c = color(p.col || col), mat = DX.gl.MAT[p.m || material || "plastic"];
        p.f.forEach((f, j) => { for (let t = 1; t < f.length-1; t++) for (const s of [0, t, t+1]) { const v = V[f[s]], nm = turn(normals[j][s]); data.push(v[0], v[1], v[2], nm[0], nm[1], nm[2], c[0]/255, c[1]/255, c[2]/255, mat[0], mat[1], mat[2]); } });
      });
      if (!data.length || box[2] < 0 || box[0] > 720 || box[3] < 0 || box[1] > 1280) return;
      g.save(); g.globalAlpha *= alpha*Math.min(1, build*3);
      DX.gl.draw(g, new Float32Array(data), data.length/12, cam, { floorY: low - (high-low)*0.02, size: Math.max(1e-3, 200*u*shrink), glass: style === "glass", reflect: reflect && style === "solid", box });
      g.restore();
    }
    k.asset = (name, x, y, size, col, opts = {}) => k.mesh(DX.assets[name](opts), x, y, size, col, opts);

    // ---------- camera ----------
    function solveOverview() {
      const A = [0, 1.5, 0], B = [0, 1.5, -(N-1)*L];
      const err = ([yaw, dist, tx, tz]) => { cam = makeCam([tx, 0, tz], yaw, 0.62, dist); const a = proj(A), b = proj(B); if (!a || !b) return 1e12; return (a[0]-590)**2 + (a[1]-835)**2 + (b[0]-145)**2 + (b[1]-475)**2; };
      let x = [0.7, 45*N, 0, -(N-1)*L/2], step = [0.2, 80, 20, 30];
      for (let it = 0; it < 600; it++) { let moved = false; for (let n = 0; n < 4; n++) for (const s of [1, -1]) { const y = x.slice(); y[n] += s*step[n]; if (err(y) < err(x)) { x = y; moved = true; } } if (!moved) step = step.map((v) => v*0.7); }
      return x;
    }
    const ov = OUT ? solveOverview() : null;
    function state(t) {
      let s = 0, p = 0, active = -1;
      moves.forEach((a, i) => { if (t >= a) { const q = clamp((t-a)/MOVE); s = i + ease(q); if (q < 1) { p = q; active = i; } } });
      const wob = active >= 0 ? Math.sin(Math.PI*p) : 0, side = active % 2 ? -1 : 1;
      // how the camera gets to the next scene: one name for the film, or one per move
      const kind = (Array.isArray(cfg.transition) ? cfg.transition[active] : cfg.transition) || "rail";
      let T = [0, 0, -s*L], yaw = 0, th = TH, dist = DIST + 5*(1 - ease(ramp(t, 0, 1.1)));
      if (kind === "rail") { T[0] = -2.2*wob*side; yaw = 0.42*wob*side; th += 0.05*wob; }
      else if (kind === "lift") { T[1] = 4*wob; th += 0.28*wob; }
      else if (kind === "dive") { dist -= 7*wob; th -= 0.1*wob; }
      else if (kind === "orbit") { yaw = 1.0*wob*side; dist += 4*wob; }
      if (active < 0 && t > 1.2) dist *= 1 - 0.015*Math.sin(t*0.45);
      const o = OUT ? ease(ramp(t, OUT, 1.8)) : 0;
      if (o > 0) { T = mix(T, [ov[2], 0, ov[3]], o); yaw += (ov[0]-yaw)*o; th += (0.62-th)*o; dist = Math.exp(Math.log(dist) + (Math.log(ov[1]) - Math.log(dist))*o); }
      return { s, p, active, o, T, yaw, th, dist };
    }
    function alphaOf(i, st) {
      if (st.o > 0) return i === N-1 ? 1 : ramp(st.o, 0.05, 0.4);
      if (st.active >= 0) { if (i === st.active) return 1 - ramp(st.p, 0.62, 0.25); if (i === st.active + 1) return ramp(st.p, 0.76, 0.24); return 0; }
      return Math.abs(i - st.s) < 0.1 ? 1 : 0;
    }
    function grid(st) {
      const sp = st.o > 0.5 ? 8 : 2, far = 56 + st.o*220, wide = 28 + st.o*60, x0 = Math.floor((st.T[0]-wide)/sp)*sp;
      const col = (z) => `rgba(92,112,170,${0.17*clamp(1 - (st.T[2]-z)/far) * (1 - 0.6*st.o)})`;
      for (let x = x0; x <= st.T[0]+wide; x += sp) for (let z = st.T[2] + 14 + st.o*100; z > st.T[2]-far; z -= 8) seg([x,0,z], [x,0,z-8], col(z), 1);
      for (let z = Math.floor((st.T[2] + 14 + st.o*100)/sp)*sp; z > st.T[2]-far; z -= sp) seg([st.T[0]-wide,0,z], [st.T[0]+wide,0,z], col(z), 1);
    }
    const RX = -0.4, rnd = (n) => { const x = Math.sin(n*127.1 + 311.7)*43758.5453; return x - Math.floor(x); };
    function rail(i, a) {
      const z0 = -i*L - 3, z1 = -(i+1)*L + 6;
      g.save(); g.globalAlpha = a;
      for (let z = z0; z > z1; z -= 0.8) if (z < cam.C[2]-3) seg([RX-1.6,0.06,z], [RX-0.3,0.06,z], rgba("blue", 0.3), 3);
      seg([RX, 0.6, z0], [RX, 0.6, z1], rgba("blue", 0.95, 1.6), 4, 12);
      for (let n = 0; n < 30; n++) { const p = proj([RX - 1 + 3*(rnd(n+i*50)-0.5), 0.3 + 1.6*rnd(n*3+i), z0 - (z0-z1)*rnd(n*7+i*9)]); if (p) { g.fillStyle = rgba("blue", 0.5, 1.6); g.fillRect(p[0], p[1], 40/p[2], 40/p[2]); } }
      g.restore();
    }

    const labels = [...root.querySelectorAll(".a[data-s]")].map((el) => ({ el, s: +el.dataset.s, at: el.dataset.at && el.dataset.at.split(",").map(Number), in: +el.dataset.in, out: el.dataset.out ? +el.dataset.out : 1e9,
      path: el.dataset.path && el.dataset.path.split(";").map((v) => { const [a, b] = v.split(":"); return [+a, ...b.split(",").map(Number)]; }) }));
    const bubbles = [...root.querySelectorAll(".bubble")].map((el) => ({ el, i: +el.dataset.i }));

    function render(t) {
      g.clearRect(0, 0, 720, 1280); g.lineCap = "round"; g.lineJoin = "round";
      const st = state(t); SC = null; cam = makeCam(st.T, st.yaw, st.th, st.dist);
      grid(st);
      const kindNow = (Array.isArray(cfg.transition) ? cfg.transition[st.active] : cfg.transition) || "rail";
      if (st.active >= 0 && kindNow === "rail") rail(st.active, ramp(st.p, 0.05, 0.25)*(1 - ramp(st.p, 0.85, 0.15)));
      if (st.o > 0) { g.globalAlpha = st.o; seg([0,0.1,3], [0,0.1,-N*L], rgba("blue", 0.6, 1.5), 1.5, 6); g.globalAlpha = 1; }
      for (let i = N-1; i >= 0; i--) {
        const a = alphaOf(i, st); if (a <= 0.001) continue;
        cur = i; g.save(); g.globalAlpha = a; SC = st.o > 0 ? { c: [0, 0, -i*L], k: 1 + 1.3*st.o } : null; cfg.scenes[i](t, k); SC = null; g.restore();
      }
      // cfg.between(t, k, progress, moveIndex): the video's own transition picture, drawn in screen space
      if (st.active >= 0 && cfg.between) { const keep = cam; cam = rest(0); cur = 0; g.save(); cfg.between(t, k, st.p, st.active); g.restore(); cam = keep; }
      for (const l of labels) {
        let a = alphaOf(l.s, st) * (1 - ramp(st.o, 0, 0.2)) * (st.active === l.s ? 1 - ramp(st.p, 0.2, 0.3) : 1) * ramp(t, l.in, 0.3) * (1 - ramp(t, l.out - 0.15, 0.15));
        let at = l.at;
        if (l.path) { const P0 = l.path; let j = P0.findIndex((v) => t < v[0]); if (j < 0) at = P0[P0.length-1].slice(1); else if (j === 0) at = P0[0].slice(1); else { const u = ease((t - P0[j-1][0]) / (P0[j][0] - P0[j-1][0])); at = [1, 2].map((n) => P0[j-1][n] + (P0[j][n] - P0[j-1][n]) * u); } }
        const P = a > 0.001 ? onPlane(l.s, at[0], at[1]) : null, p = P && proj(P);
        if (!p) { l.el.style.opacity = 0; continue; }
        l.el.style.opacity = a; l.el.style.transform = `translate(${p[0].toFixed(2)}px,${p[1].toFixed(2)}px) scale(${clamp(depthAt(l.s, P)/p[2], 0, 1.1).toFixed(4)})`;
      }
      for (const b of bubbles) {
        const start = moves[b.i], a = ramp(t, start, 0.15) * (1 - ramp(t, start + MOVE - 0.15, 0.15));
        const p = a > 0.001 ? proj([RX, 0.6 + 1.4*(1 - ramp(t, start, 0.6)), st.T[2] - 4]) : null;
        if (!p) { b.el.style.opacity = 0; continue; }
        b.el.style.opacity = a; b.el.style.transform = `translate(${p[0].toFixed(2)}px,${p[1].toFixed(2)}px)`;
        g.fillStyle = "#fff"; g.globalAlpha = a; g.shadowColor = "#9cc0ff"; g.shadowBlur = 16; g.beginPath(); g.arc(p[0]-17, p[1], 11, 0, 7); g.fill(); g.shadowBlur = 0; g.globalAlpha = 1;
      }
      const alarm = (cfg.alarms || []).reduce((m, [a, b]) => Math.max(m, ramp(t, a, 0.2)*(1 - ramp(t, b, 0.5))), 0);
      tint.style.opacity = alarm * (0.6 + 0.4*Math.sin(t*2.6));
    }
    const tl = gsap.timeline({ paused: true });
    tl.to({}, { duration: cfg.duration, ease: "none", onUpdate: () => render(tl.time()) }, 0);
    render(0);
    window.__timelines["world"] = tl;
  }

  // fixed cards: every .clip.c in the cards composition rises in at data-start and fades at its end
  function cards(duration) {
    const tl = gsap.timeline({ paused: true });
    document.querySelectorAll("[data-composition-id='cards'] .clip.c").forEach((el) => {
      const a = +el.dataset.start, end = a + +el.dataset.duration, inner = el.querySelector(".in");
      tl.fromTo(inner, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, a);
      if (end < duration) tl.to(inner, { opacity: 0, duration: 0.3, ease: "none" }, end - 0.31);
    });
    tl.to({}, { duration }, 0);
    document.querySelectorAll("[data-composition-id='cards'] [data-type]").forEach((el) => { const n = Math.max(1, el.textContent.length); tl.fromTo(el, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: n/28, ease: `steps(${n})` }, +el.dataset.type); });
    document.querySelectorAll("[data-composition-id='cards'] [data-fade]").forEach((el) => tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.25 }, +el.dataset.fade));
    return tl;
  }
  return { film, cards, ramp, lerp };
})();

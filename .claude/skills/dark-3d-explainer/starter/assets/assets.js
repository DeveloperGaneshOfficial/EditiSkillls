/* 3D asset library for Dark 3D Explainer. Topic-neutral.
   Every asset is a list of convex parts in "pixel units": x right, y up, z toward the viewer, about 200 across.
   Draw with k.asset(name, x, y, size, color, opts) or build your own parts with DX.shapes and k.mesh(parts, ...).
   opts: yaw, pitch, roll (radians) · style "solid" | "glass" | "wire" | "holo" · alpha
         explode 0..n (parts move apart) · build 0..1 (parts drop into place one by one) · any asset option (p, n ...)
   A part may carry its own colour (part.col); otherwise it takes the colour passed to k.asset. */
(() => {
const TAU = Math.PI * 2;
const part = (v, f, col) => { const c = [0,1,2].map((i) => v.reduce((s, p) => s + p[i], 0) / v.length); return { v, f, c, col }; };

// ---------- shape generators ----------
// frustum along y: n sides, bottom radius r1, top radius r2, height h, centred at `at`
function prism(n, r1, h, { r2 = r1, at = [0,0,0], col, turn = Math.PI / n } = {}) {
  if (n >= 10) n = Math.max(n, 32);
  const [x, y, z] = at, ring = (r, yy) => Array.from({ length: n }, (_, i) => [x + r*Math.cos(turn + i*TAU/n), y + yy, z + r*Math.sin(turn + i*TAU/n)]);
  const v = [...ring(r1, -h/2), ...ring(Math.max(r2, 0.01), h/2)], f = [];
  for (let i = 0; i < n; i++) f.push([i, (i+1)%n, (i+1)%n + n, i + n]);
  f.push([...Array(n).keys()], [...Array(n).keys()].map((i) => i + n));
  return part(v, f, col);
}
// box with chamfered edges; smoothed normals make the edges catch light
function box(w, h, d, at = [0,0,0], col, bevel = Math.min(7, Math.min(w, h, d)*0.16)) {
  const half = [w/2, h/2, d/2], v = [], id = {}, f = [];
  for (const sx of [-1,1]) for (const sy of [-1,1]) for (const sz of [-1,1]) for (let axis = 0; axis < 3; axis++) {
    const s = [sx,sy,sz]; id[s.join() + axis] = v.length;
    v.push([0,1,2].map((i) => at[i] + s[i]*(half[i] - (i === axis ? 0 : bevel))));
  }
  const V = (s, axis) => id[s.join() + axis];
  for (let axis = 0; axis < 3; axis++) for (const side of [-1,1]) {          // six faces
    const [a, b] = [0,1,2].filter((i) => i !== axis);
    f.push([[-1,-1],[1,-1],[1,1],[-1,1]].map(([p, q]) => { const s = [0,0,0]; s[axis] = side; s[a] = p; s[b] = q; return V(s, axis); }));
  }
  for (let axis = 0; axis < 3; axis++) {                                      // twelve edges (running along `axis`)
    const [a, b] = [0,1,2].filter((i) => i !== axis);
    for (const p of [-1,1]) for (const q of [-1,1]) { const s0 = [0,0,0], s1 = [0,0,0]; s0[a] = s1[a] = p; s0[b] = s1[b] = q; s0[axis] = -1; s1[axis] = 1; f.push([V(s0,a), V(s1,a), V(s1,b), V(s0,b)]); }
  }
  for (const sx of [-1,1]) for (const sy of [-1,1]) for (const sz of [-1,1]) f.push([0,1,2].map((axis) => V([sx,sy,sz], axis)));
  return part(v, f, col);
}
// convex 2D outline [[x,y],..] pushed out to a depth
function extrude(outline, depth, { at = [0,0,0], col } = {}) {
  const n = outline.length, v = [], f = [];
  for (const z of [-depth/2, depth/2]) outline.forEach(([x, y]) => v.push([x + at[0], y + at[1], z + at[2]]));
  for (let i = 0; i < n; i++) f.push([i, (i+1)%n, (i+1)%n + n, i + n]);
  f.push([...Array(n).keys()], [...Array(n).keys()].map((i) => i + n));
  return part(v, f, col);
}
// surface of revolution from a profile [[radius, y],..]
const lathe = (profile, n = 16, { at = [0,0,0], col } = {}) => profile.slice(1).map(([r, y], i) => prism(n, profile[i][0], y - profile[i][1], { r2: r, at: [at[0], at[1] + (y + profile[i][1])/2, at[2]], col }));
// bar of square section between two points
function beam(a, b, t = 10, col) {
  const d = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], L = Math.hypot(...d) || 1, u = d.map((q) => q / L);
  const ref = Math.abs(u[1]) > 0.9 ? [1,0,0] : [0,1,0];
  const cr = (p, q) => [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]];
  let s = cr(u, ref); s = s.map((q) => q / Math.hypot(...s) * t/2); const w = cr(u, s);
  const corner = (p, i, j) => [0,1,2].map((n) => p[n] + s[n]*i + w[n]*j);
  const v = [a, b].flatMap((p) => [corner(p,-1,-1), corner(p,1,-1), corner(p,1,1), corner(p,-1,1)]);
  return part(v, [[0,1,2,3], [4,5,6,7], [0,1,5,4], [1,2,6,5], [2,3,7,6], [3,0,4,7]], col);
}
// round tube of radius r along a list of points, with its own smooth normals
function tube(pts, r, col, sides = 14) {
  const unit = (a) => { const L = Math.hypot(...a) || 1; return a.map((q) => q/L); };
  const cr = (p, q) => [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]];
  const closed = Math.hypot(...pts[0].map((q, i) => q - pts[pts.length-1][i])) < 1e-6;
  const P = closed ? pts.slice(0, -1) : pts, m = P.length, v = [], n = [], f = []; let side = null;
  P.forEach((p, i) => {
    const prev = P[closed ? (i-1+m) % m : Math.max(0, i-1)], next = P[closed ? (i+1) % m : Math.min(m-1, i+1)];
    const t = unit(next.map((q, a) => q - prev[a]));
    let s = side ? side.map((q, a) => q - t[a]*(side[0]*t[0]+side[1]*t[1]+side[2]*t[2])) : cr(t, Math.abs(t[1]) > 0.9 ? [1,0,0] : [0,1,0]);
    s = side = unit(s); const w = cr(t, s);
    for (let k = 0; k < sides; k++) { const a = k*TAU/sides, d = s.map((q, j) => q*Math.cos(a) + w[j]*Math.sin(a)); n.push(d); v.push(p.map((q, j) => q + d[j]*r)); }
  });
  for (let i = 0; i < (closed ? m : m-1); i++) for (let k = 0; k < sides; k++) { const a = i*sides, b = ((i+1) % m)*sides, k1 = (k+1) % sides; f.push([a+k, b+k, b+k1, a+k1]); }
  if (!closed) f.push([...Array(sides).keys()], [...Array(sides).keys()].map((k) => (m-1)*sides + k));
  return { ...part(v, f, col), n };
}
const path = (pts, t, col) => [tube(pts, t/2, col)];
const circle3 = (r, n, plane = "xy", at = [0,0,0], from = 0, to = TAU) => Array.from({ length: n+1 }, (_, i) => { const a = from + (to-from)*i/n, c = r*Math.cos(a), s = r*Math.sin(a); const p = plane === "xy" ? [c, s, 0] : plane === "xz" ? [c, 0, s] : [0, s, c]; return p.map((q, j) => q + at[j]); });
const torus = (R, t, { n = 40, plane = "xy", at = [0,0,0], col, from, to } = {}) => [tube(circle3(R, Math.max(n, 40), plane, at, from, to), t/2, col)];
function ball(r, at = [0,0,0], col, seg = 8) {
  seg = Math.max(seg, 12);
  const profile = Array.from({ length: seg+1 }, (_, i) => { const a = -Math.PI/2 + Math.PI*i/seg; return [r*Math.cos(a), r*Math.sin(a)]; });
  return lathe(profile, seg*2, { at, col });
}
const gearTeeth = (n, r, size, depth, at, col, turn = 0) => Array.from({ length: n }, (_, i) => { const a = turn + i*TAU/n; return extrude([[-size/2,-size/2],[size/2,-size/2],[size/3,size/2],[-size/3,size/2]].map(([x, y]) => { const yy = y + r; return [x*Math.cos(a) - yy*Math.sin(a), x*Math.sin(a) + yy*Math.cos(a)]; }), depth, { at, col }); });
const grid = (nx, ny, nz, cell, gap, col) => { const out = [], o = (i, n) => (i - (n-1)/2) * (cell + gap); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (let l = 0; l < nz; l++) out.push(box(cell, cell, cell, [o(i,nx), o(j,ny), o(l,nz)], col)); return out; };

// details painted on a front face: drawn over their host, hidden when the front turns away. level 2 sits over level 1
const on = (level, ...parts) => parts.flat(Infinity).map((p) => ({ ...p, d: level }));
const face = (r, at, col) => extrude(circle3(r, 24).slice(1).map((q) => [q[0], q[1]]), 8, { at, col });

const mat = (name, ...parts) => parts.flat(Infinity).map((p) => ({ ...p, m: name }));
const cyl = (r, h, at, col, axis = "y", r2 = r) => { const p = prism(32, r, h, { r2, col }); const swap = (v) => axis === "x" ? [v[1], v[0], v[2]] : axis === "z" ? [v[0], v[2], v[1]] : v; return { ...p, v: p.v.map((v) => swap(v).map((q, i) => q + at[i])), c: [...at] }; };
const RED = [230,62,70], GREEN = [70,230,140], SKY = [120,200,255], BLACK = [22,24,32], SILVER = [200,208,222], WOOD = [150,100,62], LEAF = [52,160,88];
const wheel = (x, y, z, r = 30) => [...mat("rubber", cyl(r, 22, [x,y,z], BLACK, "z")), ...mat("metal", cyl(r*0.52, 26, [x,y,z], SILVER, "z"))];

// ---------- assets ----------
const W = [225,235,255], DARK = [34,44,72], GOLD = [240,180,40];
const A = {
  // solids
  cube: () => [box(150,150,150)],
  brick: () => [box(200,70,100), ...[-60,0,60].map((x) => prism(12, 20, 18, { at: [x,44,0] }))],
  hexColumn: () => [prism(6, 80, 190)],
  pyramid: () => [prism(4, 120, 170, { r2: 0 })],
  cone: () => [prism(20, 90, 180, { r2: 0 })],
  crystal: () => [prism(6, 70, 110, { r2: 0, at: [0,55,0] }), prism(6, 0.01, 90, { r2: 70, at: [0,-45,0] })],
  lowpolyBall: () => ball(100, [0,0,0], undefined, 6),
  torus: () => torus(85, 34, { plane: "xz", n: 20 }),
  capsule: () => [...lathe([[0.01,-110],[45,-90],[60,-55],[60,55],[45,90],[0.01,110]], 16)],
  // structures
  stairs: ({ n = 5 } = {}) => Array.from({ length: n }, (_, i) => box(200/n, 36*(i+1), 90, [-100 + (i+0.5)*200/n, -90 + 18*(i+1), 0])),
  barChart: ({ values = [0.3,0.55,0.45,0.8,1] } = {}) => [box(230,10,70,[0,-95,0],DARK), ...values.map((q, i) => box(30, 180*q, 40, [-88 + i*44, -90 + 90*q, 0]))],
  tower: ({ n = 5 } = {}) => Array.from({ length: n }, (_, i) => box(150 - i*18, 34, 150 - i*18, [0, -80 + i*40, 0])),
  plates: ({ n = 5 } = {}) => Array.from({ length: n }, (_, i) => box(180, 16, 130, [0, -70 + i*34, 0])),
  voxelCube: ({ n = 3 } = {}) => grid(n, n, n, 150/n - 6, 6),
  tileFloor: () => grid(5, 1, 4, 36, 8),
  arch: () => [box(34,170,50,[-80,-10,0]), box(34,170,50,[80,-10,0]), box(194,34,50,[0,92,0])],
  bridge: () => [box(240,14,70,[0,-10,0]), ...[-90,0,90].map((x) => box(18,70,60,[x,-50,0],DARK)), ...torus(90, 9, { from: 0, to: Math.PI, n: 12, at: [0,0,35] }), ...torus(90, 9, { from: 0, to: Math.PI, n: 12, at: [0,0,-35] })],
  conveyor: ({ p = 0 } = {}) => [box(250,16,80,[0,-20,0],DARK), prism(12,24,86,{at:[-125,-22,0]}), ...[0,1,2,3].map((i) => box(36,36,44,[-100 + ((i/4 + p) % 1)*200, 8, 0])), box(14,60,14,[-100,-58,0],DARK), box(14,60,14,[100,-58,0],DARK)],
  funnel: () => [...lathe([[20,-110],[20,-45],[105,60],[105,85]], 18)],
  hourglass: () => [...lathe([[75,-95],[12,0],[75,95]], 16), prism(16,90,16,{at:[0,-105,0],col:DARK}), prism(16,90,16,{at:[0,105,0],col:DARK})],
  pipeElbow: () => [...path([[-110,60,0],[0,60,0],[30,48,0],[48,30,0],[60,0,0],[60,-110,0]], 44), prism(16,34,14,{at:[60,-110,0],col:DARK})],
  // machines and devices
  gear: ({ p = 0 } = {}) => mat("metal", torus(52, 40, {}), gearTeeth(10, 80, 36, 40, [0,0,0], undefined, p)),
  serverRack: () => [...mat("metal", box(130,210,90,[0,0,0],DARK)), ...on(1, [0,1,2,3,4].map((i) => box(112,26,8,[0,72 - i*36,50]))), ...mat("led", [0,1,2,3,4].map((i) => box(9,9,6,[40,72 - i*36,57],[90,235,160])))],
  chip: () => [box(140,24,140,[0,0,0],DARK), box(74,12,74,[0,18,0]), ...[-48,-16,16,48].flatMap((q) => [box(30,8,11,[-84,0,q],W), box(30,8,11,[84,0,q],W), box(11,8,30,[q,0,-84],W), box(11,8,30,[q,0,84],W)])],
  monitor: () => [box(220,140,14,[0,30,0],DARK), ...mat("screen", box(196,116,4,[0,30,10])), box(20,40,14,[0,-60,0],DARK), box(100,12,60,[0,-84,0],DARK)],
  laptop: () => [box(200,12,130,[0,-55,30],DARK), box(170,4,70,[0,-47,20],W), box(200,130,10,[0,16,-34],DARK), ...mat("screen", box(180,108,4,[0,16,-27]))],
  phone: () => [box(100,200,16,[0,0,0],DARK), ...mat("screen", box(86,170,4,[0,4,11])), box(30,6,4,[0,-90,10],W)],
  robotHead: () => [box(150,110,100,[0,0,0]), ...on(1, box(30,26,8,[-34,12,54],W), box(30,26,8,[34,12,54],W), box(70,10,8,[0,-28,54],DARK)), beam([0,55,0],[0,95,0],8,W), ...ball(13,[0,103,0],GOLD,4)],
  dish: ({ p = 0 } = {}) => [...lathe([[10,-10],[60,10],[100,45]], 18, { at: [0,10,0] }), beam([0,0,0],[0,85,0],8,W), ...ball(12,[0,90,0],GOLD,4), box(20,90,20,[0,-55,0],DARK), box(100,14,70,[0,-102,0],DARK), ...torus(120 + 30*p, 4, { plane: "xz", n: 24, at: [0,60,0], col: W })],
  // objects
  document: () => [extrude([[-70,-95],[70,-95],[70,55],[30,95],[-70,95]], 12), ...on(1, [40,10,-20,-50].map((y) => box(96,9,4,[-4,y,9],W)))],
  folder: () => [box(190,130,14,[0,-6,-16]), box(76,22,14,[-55,70,-16]), box(160,110,6,[0,10,0],W), box(190,108,14,[0,-18,16])],
  envelope: () => [box(200,130,18), extrude([[-100,65],[100,65],[0,-12]], 6, { at: [0,0,13], col: W })],
  lock: ({ p = 0 } = {}) => [box(130,105,55,[0,-35,0]), ...torus(42, 20, { from: 0, to: Math.PI, n: 12, at: [0, 40 + 28*p, 0], col: W }), beam([-42,15,0],[-42,40+28*p,0],20,W), beam([42,15 + 28*p,0],[42,40+28*p,0],20,W), ...on(1, face(15,[0,-30,32],DARK))],
  key: () => [...torus(38, 18, { at: [-70,0,0], n: 16 }), box(140,18,18,[35,0,0]), box(16,36,16,[70,-24,0]), box(16,26,16,[100,-20,0])],
  shield: () => [extrude([[-90,70],[0,100],[90,70],[75,-30],[0,-105],[-75,-30]], 30), extrude([[-52,42],[0,60],[52,42],[42,-18],[0,-62],[-42,-18]], 8, { at: [0,0,22], col: W })],
  magnifier: () => [...torus(62, 18, { at: [-22,28,0] }), beam([22,-18,0],[92,-92,0],30,DARK)],
  flag: ({ p = 0 } = {}) => [beam([-70,-105,0],[-70,105,0],10,W), ...[0,1,2,3,4].map((i) => box(30,80,8,[-52 + i*30, 62 + 9*Math.sin(p*TAU + i), 12*Math.sin(p*TAU + i*0.9)]))],
  cloud: () => [...ball(58,[-55,-10,0]), ...ball(78,[10,18,0]), ...ball(52,[72,-14,0]), box(150,50,80,[0,-42,0])],
  globe: ({ p = 0 } = {}) => [...[0,1,2,3].flatMap((i) => circle3(100, 24, "xy").slice(1).map((q, j, all) => { const a = p*TAU + i*Math.PI/4, r = (v) => [v[0]*Math.cos(a), v[1], v[0]*Math.sin(a)]; return beam(r(j ? all[j-1] : [100,0,0]), r(q), 4); })), ...[-60,0,60].flatMap((y) => torus(Math.sqrt(1e4 - y*y), 4, { plane: "xz", at: [0,y,0] }))],
  atom: ({ p = 0 } = {}) => [...ball(32,[0,0,0],GOLD,6), ...torus(105,5,{plane:"xz"}), ...torus(105,5,{plane:"xy"}), ...torus(105,5,{plane:"yz"}), ...ball(14,[105*Math.cos(p*TAU),0,105*Math.sin(p*TAU)],W,4)],
  helix: ({ p = 0, n = 14 } = {}) => Array.from({ length: n }, (_, i) => { const a = i*0.55 + p*TAU, y = -105 + i*210/(n-1), q = [62*Math.cos(a), y, 62*Math.sin(a)], r = [-q[0], y, -q[2]]; return [beam(q, r, 7, W), box(22,22,22,q), box(22,22,22,r,GOLD)]; }).flat(),
  chain: () => [0,1,2,3].flatMap((i) => torus(34, 13, { plane: i % 2 ? "xz" : "xy", at: [-105 + i*70, 0, 0], n: 14 })),
  network: ({ p = 0 } = {}) => { const N = [[0,0,0],[-95,60,20],[90,70,-30],[-80,-70,-40],[85,-55,45],[0,100,30]]; return [...N.slice(1).map((q) => beam(N[0], q, 6, W)), beam(N[1],N[5],5,W), beam(N[4],N[2],5,W), ...N.flatMap((q, i) => ball(i ? 18 : 28, q, undefined, 4)), ...ball(9, N[1 + Math.floor(p*5) % 5].map((q) => q*((p*5) % 1)), GOLD, 4)]; },
  cabinet: ({ p = 0 } = {}) => [box(150,200,80,[0,0,-10],DARK), ...[0,1,2].flatMap((i) => [box(132,52,14,[0,60 - i*62, 36 + (i === 1 ? 60*p : 0)]), box(46,9,6,[0,60 - i*62, 46 + (i === 1 ? 60*p : 0)],W)])],
  vault: ({ p = 0 } = {}) => [box(200,200,90,[0,0,-20],DARK), ...on(1, face(80,[0,0,29])), ...on(2, torus(46,10,{at:[0,0,40],col:W}), [0,1,2].map((i) => { const a = i*Math.PI/3 + p*TAU; return beam([-44*Math.cos(a),-44*Math.sin(a),40],[44*Math.cos(a),44*Math.sin(a),40],9,W); }))],
  // places and people
  house: () => [box(150,100,110,[0,-45,0]), extrude([[-92,5],[92,5],[0,85]], 124, { col: GOLD }), ...on(1, box(32,55,6,[0,-68,58],DARK))],
  factory: () => [box(210,80,100,[0,-60,0]), ...[-70,0,70].map((x) => extrude([[-34,-20],[34,-20],[34,22]], 100, { at: [x,0,0] })), prism(10,16,120,{at:[78,45,-20],col:DARK}), ...ball(17,[78,125,-20],W,4)],
  building: () => [box(110,220,90), ...on(1, [0,1,2,3,4].flatMap((r) => [-30,0,30].map((x) => box(18,24,4,[x, 82 - r*40, 47], (r + x/30) % 2 ? GOLD : W))))],
  person: () => [prism(12,52,100,{r2:26,at:[0,-40,0]}), ...ball(36,[0,48,0])],
  rocket: ({ p = 0 } = {}) => [prism(14,36,120,{at:[0,0,0],col:W}), prism(14,36,60,{r2:0,at:[0,90,0]}), ...[-1,1].map((s) => extrude([[s*34,-20],[s*78,-78],[s*34,-60]], 12)), prism(10,4,50 + 25*p,{r2:24,at:[0,-88 - 12*p,0],col:GOLD})],
  scales: ({ p = 0 } = {}) => { const tilt = (p - 0.5)*60; return [box(100,14,60,[0,-100,0],DARK), beam([0,-95,0],[0,70,0],14,W), beam([-90,70+tilt,0],[90,70-tilt,0],10,W), ...[-1,1].flatMap((s) => { const y = 70 - s*tilt; return [beam([s*90,y,0],[s*90,y-60,0],4,W), prism(16,44,12,{at:[s*90,y-66,0]})]; })]; },
  clock: ({ p = 0 } = {}) => [...torus(90,18,{n:28}), ...on(1, face(78,[0,0,0],DARK)), ...on(2, beam([0,0,12],[56*Math.sin(p*TAU),56*Math.cos(p*TAU),12],9,W), beam([0,0,14],[36*Math.sin(p*TAU/12),36*Math.cos(p*TAU/12),14],11,GOLD))],
  database: () => [-62, 0, 62].flatMap((y) => [cyl(82, 52, [0,y,0]), ...mat("metal", cyl(85, 6, [0,y+27,0], SILVER)), ...mat("led", box(10,8,6,[0,y,83],GREEN), box(10,8,6,[18,y,81],SKY))]),
  router: ({ p = 0 } = {}) => [box(210,46,120,[0,-40,0],DARK), ...mat("rubber", [-80,80].map((x) => cyl(7,110,[x,35,-45],BLACK))), ...mat("led", [0,1,2,3,4].map((i) => box(10,8,5,[-60 + i*26,-40,62], (Math.floor(p*10) + i) % 3 ? GREEN : SKY))), ...torus(34 + 22*p, 4, { plane: "xy", from: 0.6, to: 2.5, at: [0,55,0], col: SKY }), ...torus(62 + 22*p, 4, { plane: "xy", from: 0.6, to: 2.5, at: [0,55,0], col: SKY })],
  satellite: () => [...mat("gold", box(70,90,70,[0,0,0],GOLD)), ...[-1,1].flatMap((s) => [...mat("metal", beam([s*35,0,0],[s*55,0,0],8,SILVER)), ...mat("screen", [0,1,2].map((i) => box(30,74,5,[s*(72 + i*33),0,0],[34,70,160])))]), ...lathe([[4,45],[30,60],[46,82]], 20, {}), ...mat("metal", cyl(3,40,[0,92,0],SILVER)), ...mat("led", ball(7,[0,114,0],RED))],
  drone: ({ p = 0 } = {}) => [box(80,30,80,[0,0,0],DARK), ...[[-1,-1],[1,-1],[-1,1],[1,1]].flatMap(([x, z]) => { const c = [x*86, 14, z*70], a = p*TAU*6 + x; return [...mat("metal", beam([x*30,0,z*30],[x*86,0,z*70],11,SILVER)), cyl(13,30,[x*86,4,z*70]), ...mat("rubber", beam([c[0]-48*Math.cos(a),22,c[2]-48*Math.sin(a)],[c[0]+48*Math.cos(a),22,c[2]+48*Math.sin(a)],7,BLACK))]; }), ...mat("screen", ball(16,[0,-20,38],SKY))],
  car: ({ p = 0 } = {}) => [box(230,52,110,[0,-30,0], undefined, 16), extrude([[-70,-4],[62,-4],[34,46],[-44,46]], 100), ...mat("screen", extrude([[-58,2],[-8,2],[-8,38],[-40,38]], 104, { col: [40,70,110] }), extrude([[2,2],[50,2],[30,38],[2,38]], 104, { col: [40,70,110] })), ...[-72,72].flatMap((x) => [...wheel(x,-58,56), ...wheel(x,-58,-56)]), ...mat("led", box(6,14,22,[116,-24,32],[255,240,200]), box(6,14,22,[116,-24,-32],[255,240,200]), box(6,14,22,[-116,-24,32],RED), box(6,14,22,[-116,-24,-32],RED))],
  truck: () => [box(150,110,100,[-40,8,0]), box(70,82,96,[78,-6,0],W,16), ...mat("screen", box(5,34,80,[114,12,0],[40,70,110])), box(250,14,70,[0,-52,0],DARK), ...[-85,-35,80].flatMap((x) => [...wheel(x,-66,50,26), ...wheel(x,-66,-50,26)])],
  windTurbine: ({ p = 0 } = {}) => [...mat("metal", cyl(11,190,[0,-20,-12],SILVER,"y",6), box(30,28,54,[0,80,-6],W)), ...mat("metal", ball(14,[0,80,26],SILVER)), ...[0,1,2].map((i) => { const a = p*TAU + i*TAU/3, c = Math.cos(a), s = Math.sin(a); return extrude([[-9,12],[9,12],[4,112],[-2,112]].map(([x,y]) => [x*c - y*s, x*s + y*c]), 7, { at: [0,80,26], col: W }); })],
  piston: ({ p = 0 } = {}) => { const a = p*TAU, pin = [34*Math.sin(a), -70 + 34*Math.cos(a), 0], top = -70 + 34*Math.cos(a) + Math.sqrt(120*120 - (34*Math.sin(a))**2); return [...mat("metal", cyl(55,56,[0,top,0],SILVER), cyl(58,6,[0,top+14,0],DARK), cyl(58,6,[0,top+2,0],DARK), beam([0,top,26],[pin[0],pin[1],26],18,SILVER), cyl(12,70,[0,top,0],DARK,"z"), cyl(14,60,[pin[0],pin[1],10],GOLD,"z")), ...mat("metal", cyl(40,20,[0,-70,-8],DARK,"z"))]; },
  battery: ({ p = 1 } = {}) => [...mat("metal", cyl(62,12,[0,-96,0],SILVER), cyl(62,12,[0,86,0],SILVER), cyl(22,18,[0,101,0],SILVER)), cyl(58,170,[0,-5,0],DARK), ...mat("led", [0,1,2,3].filter((i) => i < Math.ceil(p*4)).map((i) => box(56,28,10,[0,-62 + i*36,56],GREEN)))],
  bulb: ({ p = 1 } = {}) => [...mat(p > 0.5 ? "led" : "glass", lathe([[24,-34],[34,-10],[62,28],[66,55],[52,88],[26,104],[1,110]], 28, { col: p > 0.5 ? [255,214,110] : SKY })), ...mat("metal", cyl(27,52,[0,-60,0],SILVER), ...[-76,-62,-48].map((y) => torus(28,7,{ plane: "xz", at: [0,y,0], col: SILVER }))), ...mat("rubber", cyl(14,14,[0,-93,0],BLACK))],
  camera: () => [box(200,120,80,[0,-10,0],DARK,14), box(70,30,60,[-30,62,0],DARK,8), ...mat("metal", cyl(52,40,[18,-10,52],SILVER,"z"), cyl(12,12,[72,56,0],SILVER)), ...mat("rubber", cyl(42,30,[18,-10,80],BLACK,"z")), ...mat("screen", cyl(28,6,[18,-10,97],[40,90,180],"z")), ...mat("led", box(14,9,5,[-72,30,42],RED))],
  headphones: () => [...mat("metal", torus(84,14,{ from: 0, to: Math.PI, col: SILVER })), ...[-1,1].flatMap((s) => [cyl(44,36,[s*86,-18,0],undefined,"x"), ...mat("rubber", cyl(38,16,[s*62,-18,0],BLACK,"x")), ...mat("metal", cyl(22,8,[s*108,-18,0],SILVER,"x"))])],
  tree: () => [...mat("rubber", cyl(18,90,[0,-62,0],WOOD,"y",12)), ...mat("rubber", [[0,28,0,62],[-46,4,10,42],[46,8,-6,44],[10,68,4,42],[-20,20,42,38],[24,24,-40,40]].map(([x,y,z,r]) => ball(r,[x,y,z],LEAF)))],
  mug: ({ p = 0 } = {}) => [...lathe([[52,-80],[62,-72],[66,60],[60,62]], 32, { col: W }), cyl(58,4,[0,50,0],WOOD), ...torus(36,15,{ from: -Math.PI/2, to: Math.PI/2, at: [62,-8,0], col: W }), ...[-18,18].map((x, i) => tube([0,1,2,3,4,5,6].map((j) => [x + 9*Math.sin(j + p*TAU + i*2), 74 + j*10, 0]), 3, SKY))],
  book: () => [...mat("rubber", box(150,196,12,[0,0,26]), box(150,196,12,[0,0,-26]), box(14,196,64,[-72,0,0])), box(134,182,40,[4,0,0],W,2), ...mat("gold", box(80,12,4,[4,44,33],GOLD), box(56,8,4,[4,22,33],GOLD))],
  coins: ({ n = 6 } = {}) => mat("gold", ...[[-52,n],[48,Math.max(1,n-3)]].map(([x, m]) => Array.from({ length: m }, (_, i) => [cyl(50,17,[x + 4*Math.sin(i*2.1),-88 + i*21,0],GOLD), torus(36,4,{ plane: "xz", at: [x + 4*Math.sin(i*2.1),-79 + i*21,0], col: GOLD })]))),
  planet: ({ p = 0 } = {}) => [...ball(68,[0,0,0],undefined,20), ...[105,122].flatMap((r, i) => torus(r, i ? 6 : 14, { plane: "xz", col: i ? SKY : GOLD })).map((q) => ({ ...q, v: q.v.map(([x,y,z]) => [x, y + x*0.28, z]), n: q.n })), ...mat("metal", ball(14,[118*Math.cos(p*TAU), 118*Math.cos(p*TAU)*0.28 + 30, 118*Math.sin(p*TAU)],SILVER))],
  trophy: () => mat("gold", lathe([[14,-30],[30,-8],[62,20],[72,86],[66,88]], 32, { col: GOLD }), cyl(13,46,[0,-52,0],GOLD), cyl(44,14,[0,-80,0],GOLD), ...[-1,1].map((s) => torus(28,11,{ from: s > 0 ? -1.9 : 1.24, to: s > 0 ? 1.9 : 5.04, at: [s*66,48,0], col: GOLD }))).concat(mat("rubber", box(110,26,80,[0,-100,0],BLACK))),
  bell: ({ p = 0 } = {}) => mat("gold", lathe([[92,-55],[80,-44],[58,-10],[52,40],[34,70],[2,78]], 32, { col: GOLD }), torus(15,8,{ at: [0,90,0], col: GOLD }), ball(19,[30*Math.sin(p*TAU),-64,0],GOLD)),
  keyboard: () => [box(250,18,104,[0,-10,0],DARK,6), ...Array.from({ length: 3 }, (_, r) => Array.from({ length: 10 }, (_, c) => box(19,12,21,[-104 + c*23 + r*3, 3, -30 + r*25], W, 3))).flat(), box(108,12,20,[0,3,45],W,3)],
  speaker: ({ p = 0 } = {}) => [box(130,210,100,[0,0,0],DARK,12), ...mat("rubber", cyl(46,12,[0,-34,52],BLACK,"z")), ...mat("metal", torus(48,8,{ at: [0,-34,58], col: SILVER }), ball(17 + 5*p,[0,-34,56],SILVER), torus(22,6,{ at: [0,62,52], col: SILVER })), ...mat("rubber", cyl(19,8,[0,62,50],BLACK,"z"))],
  trafficLight: ({ p = 0 } = {}) => [box(78,190,60,[0,22,0],DARK,14), ...mat("metal", cyl(9,60,[0,-103,0],SILVER)), ...[[80,RED],[22,GOLD],[-36,GREEN]].flatMap(([y, c], i) => [...mat(Math.floor(p*3)%3 === i ? "led" : "screen", ball(23,[0,y,24], Math.floor(p*3)%3 === i ? c : c.map((q) => q*0.3))), ...torus(27,8,{ from: 0, to: Math.PI, at: [0,y,34], col: BLACK })])],
  fan: ({ p = 0 } = {}) => [...mat("metal", torus(100,16,{ col: SILVER }), cyl(27,30,[0,0,0],SILVER,"z")), ...[0,1,2,3,4,5,6].map((i) => { const a = p*TAU + i*TAU/7, c = Math.cos(a), s = Math.sin(a); return extrude([[-8,20],[16,24],[34,84],[-6,88]].map(([x,y]) => [x*c - y*s, x*s + y*c]), 8); }), ...[-1,1].map((q) => box(14,20,20,[q*108,0,-4],DARK))],
};
window.DX.shapes = { prism, box, extrude, lathe, beam, path, tube, torus, ball, grid, circle3, mat };
window.DX.assets = A;
})();

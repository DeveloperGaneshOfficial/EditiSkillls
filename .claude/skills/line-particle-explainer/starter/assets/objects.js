/* Detailed line-art objects for the Line Particle style. LF.obj.<name>(d, x, y, s, o): (x,y) is the centre, s the size (1 = about 200 px).
   o takes the usual stroke options (in, color, w, alpha). LF.fit(draw) centres and sizes a whole scene in the art area. */
(() => {
  const TAU = Math.PI*2;
  // pen: local coordinates around (x,y); c() adds a smooth curve through bezier segments
  const pen = (d, x, y, s, o = {}) => {
    const m = ([a, b]) => [x + a*s, y + b*s], opt = (more) => ({ ...o, ...more });
    const bez = (start, segs) => { const out = [start]; let p = start; for (const [c1, c2, e] of segs) { for (let i = 1; i <= 14; i++) { const t = i/14, u = 1 - t; out.push([0, 1].map((k) => u*u*u*p[k] + 3*u*u*t*c1[k] + 3*u*t*t*c2[k] + t*t*t*e[k])); } p = e; } return out; };
    return {
      p: (pts, more) => d.path(pts.map(m), opt(more)),
      c: (start, segs, more) => d.path(bez(start, segs).map(m), opt(more)),
      l: (a, b, c, e, more) => d.line(x + a*s, y + b*s, x + c*s, y + e*s, opt(more)),
      r: (a, b, w, h, rr, more) => d.rect(x + a*s, y + b*s, w*s, h*s, rr*s, opt(more)),
      o: (a, b, r, more) => d.circle(x + a*s, y + b*s, r*s, opt(more)),
      e: (a, b, rx, ry, more, a0, a1) => d.ellipse(x + a*s, y + b*s, rx*s, ry*s, opt(more), a0, a1),
    };
  };
  const faint = { alpha: 0.6, w: 1.6 };
  const obj = {
    // head, hair, neck, shoulders and arms
    person(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.c([-30, -62], [[[-32, -28], [-22, -6], [0, -4]], [[22, -6], [32, -28], [30, -62]]]);
      g.c([-34, -56], [[[-44, -100], [-4, -112], [14, -100]], [[40, -100], [42, -76], [33, -56]], [[24, -78], [6, -74], [-6, -86]], [[-12, -70], [-24, -68], [-34, -56]]]);
      g.p([[-13, -8], [-14, 14]]); g.p([[13, -8], [14, 14]]);
      g.c([-14, 14], [[[-50, 20], [-72, 28], [-78, 60]], [[-84, 90], [-86, 120], [-88, 140]]]); g.c([14, 14], [[[50, 20], [72, 28], [78, 60]], [[84, 90], [86, 120], [88, 140]]]);
      g.c([-14, 14], [[[-8, 34], [8, 34], [14, 14]]], faint); g.p([[-52, 66], [-56, 140]], faint); g.p([[52, 66], [56, 140]], faint); g.p([[-88, 140], [88, 140]]); },
    // side-on airliner flying right
    airliner(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.c([-108, -8], [[[-40, -18], [50, -18], [80, -16]], [[104, -12], [118, -2], [116, 4]], [[108, 14], [80, 16], [50, 16]], [[0, 16], [-60, 14], [-92, 6]], [[-102, 2], [-108, -4], [-108, -8]]]);
      g.p([[-104, -9], [-122, -58], [-102, -58], [-66, -15]]); g.p([[-98, 0], [-126, 10], [-112, 13], [-74, 6]]);
      g.p([[-8, 8], [-52, 62], [-32, 62], [34, 10]]); g.p([[-10, -15], [-34, -40], [-22, -40], [18, -16]], faint);
      g.r(-14, 24, 38, 15, 7); g.l(-2, 24, 2, 15);
      g.p([[92, -9], [102, -8], [108, -2], [96, -2], [92, -9]]); for (let i = 0; i < 11; i++) g.o(-62 + i*13, -3, 2.6, { w: 1.4 }); g.r(72, -8, 9, 18, 3, faint); },
    phone(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.r(-52, -104, 104, 208, 20); g.r(-45, -97, 90, 194, 14, faint); g.r(-17, -92, 34, 10, 5); g.l(55, -52, 55, -20); g.l(-55, -60, -55, -44); g.l(-55, -36, -55, -12);
      g.l(-18, 88, 18, 88); if (o && o.blank) return; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) g.r(-33 + c*25, -64 + r*28, 17, 17, 5, faint); g.r(-36, 28, 72, 22, 8); g.r(-36, 56, 72, 12, 5, faint); },
    laptop(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.r(-106, -92, 212, 132, 10); g.r(-97, -83, 194, 112, 4, faint); g.o(0, -87, 2, faint);
      g.l(-97, -66, 97, -66, faint); for (let i = 0; i < 3; i++) g.o(-86 + i*11, -74.5, 3, faint); for (let i = 0; i < 4; i++) g.l(-82, -48 + i*17, i % 2 ? 24 : 62, -48 + i*17, faint);
      g.p([[-106, 40], [-136, 84], [136, 84], [106, 40]]); g.c([-136, 84], [[[-132, 98], [-126, 98], [-112, 98]]]); g.p([[-112, 98], [112, 98]]); g.c([112, 98], [[[126, 98], [132, 98], [136, 84]]]);
      for (let r = 0; r < 3; r++) g.l(-96 - r*9, 48 + r*9, 96 + r*9, 48 + r*9, faint); for (let i = -4; i <= 4; i++) g.l(i*21, 45, i*25, 70, faint); g.p([[-30, 74], [30, 74], [33, 82], [-33, 82], [-30, 74]]); },
    // the model: a processor with pins and a small network inside
    chip(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.r(-70, -70, 140, 140, 18, { w: 3 }); g.r(-50, -50, 100, 100, 10, faint);
      for (let i = -2; i <= 2; i++) { const k = i*25; g.l(k, -70, k, -92); g.l(k, 70, k, 92); g.l(-70, k, -92, k); g.l(70, k, 92, k); }
      const N = [[-28, -24], [-28, 24], [2, 0], [30, -24], [30, 24]]; for (const [a, b] of [[0, 2], [1, 2], [2, 3], [2, 4], [0, 1], [3, 4]]) g.l(N[a][0], N[a][1], N[b][0], N[b][1], faint); for (const [a, b] of N) g.o(a, b, 7); },
    calendar(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.r(-100, -84, 200, 180, 14); g.l(-100, -40, 100, -40); for (const k of [-62, -20, 22, 64]) { g.c([k - 4, -80], [[[k - 10, -108], [k + 8, -110], [k + 6, -94]]]); g.o(k - 4, -80, 3); }
      for (let c = 1; c < 5; c++) g.l(-100 + c*40, -40, -100 + c*40, 96, faint); for (let r = 1; r < 4; r++) g.l(-100, -40 + r*34, 100, -40 + r*34, faint); g.p([[64, 96], [100, 62], [72, 66], [64, 96]]); },
    ticket(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.c([-160, -66], [[[-160, -72], [-156, -76], [-148, -76]]]); g.p([[-148, -76], [58, -76]]); g.c([58, -76], [[[60, -62], [80, -62], [82, -76]]]); g.p([[82, -76], [160, -76], [160, 76], [82, 76]]); g.c([82, 76], [[[80, 62], [60, 62], [58, 76]]]); g.p([[58, 76], [-160, 76], [-160, -66]]);
      for (let i = 0; i < 9; i++) g.l(70, -56 + i*13, 70, -49 + i*13, faint); g.l(-160, -44, 58, -44, faint);
      let bx = 94; for (const w of [3, 1, 2, 4, 1, 3, 1, 2, 3, 1, 2]) { g.l(bx, 26, bx, 62, { w: w*0.9 }); bx += w + 3; } },
    // Amsterdam canal house with a stepped gable
    canalHouse(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o);
      g.p([[-48, 100], [-48, -50], [-36, -50], [-36, -68], [-22, -68], [-22, -86], [-10, -86], [-10, -102], [10, -102], [10, -86], [22, -86], [22, -68], [36, -68], [36, -50], [48, -50], [48, 100], [-48, 100]]);
      g.o(0, -66, 9); g.l(-48, -50, 48, -50, faint); for (let r = 0; r < 3; r++) for (const k of [-31, 9]) { g.r(k, -38 + r*38, 22, 28, 3); g.l(k + 11, -38 + r*38, k + 11, -10 + r*38, faint); }
      g.c([-10, 100], [[[-10, 66], [10, 66], [10, 100]]]); g.l(0, 74, 0, 100, faint); },
    water(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); for (let r = 0; r < 2; r++) g.c([-120 + r*24, r*14], Array.from({ length: 4 }, (_, i) => { const a = -120 + r*24 + i*56; return [[a + 14, r*14 - 10], [a + 42, r*14 + 10], [a + 56, r*14]]; })); },
    cloud(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.c([-70, 26], [[[-106, 24], [-100, -30], [-56, -22]], [[-52, -66], [14, -76], [30, -34]], [[62, -58], [102, -26], [80, 2]], [[108, 8], [100, 30], [70, 26]]]); g.l(-70, 26, 70, 26); },
    rain(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); for (let i = 0; i < 5; i++) g.l(-44 + i*24, i % 2 ? 8 : -4, -56 + i*24, i % 2 ? 40 : 28); },
    sun(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.o(0, 0, 34); for (let i = 0; i < 10; i++) { const a = i*TAU/10; g.l(48*Math.cos(a), 48*Math.sin(a), (i % 2 ? 62 : 74)*Math.cos(a), (i % 2 ? 62 : 74)*Math.sin(a)); } },
    lens(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.o(-16, -16, 52, { w: 3.5 }); g.o(-16, -16, 42, faint); g.c([-46, -20], [[[-44, -38], [-32, -48], [-18, -48]]], faint); g.p([[20, 28], [28, 20], [74, 66], [76, 74], [68, 76], [20, 28]]); },
    padlock(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.r(-38, -8, 76, 62, 10, { w: 3 }); g.c([-24, -8], [[[-24, -62], [24, -62], [24, -8]]], { w: 3 }); g.c([-14, -8], [[[-14, -46], [14, -46], [14, -8]]], faint); g.o(0, 16, 8); g.p([[-4, 23], [-7, 40], [7, 40], [4, 23]]); },
    // books leaning on two shelves
    bookshelf(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.r(-92, -112, 184, 224, 4);
      for (const base of [-38, 36, 108]) { g.l(-92, base, 92, base); let k = -84; [[14, 56], [10, 48], [18, 62], [12, 52], [16, 58], [10, 44], [14, 60], [12, 50]].forEach(([w, h], i) => { if (k + w > 66) return; g.r(k, base - h, w, h, 2); g.l(k, base - h + 12, k + w, base - h + 12, faint); k += w + 3 + (i % 3 === 2 ? 4 : 0); }); g.p([[k + 4, base], [k + 20, base - 44], [k + 30, base - 40], [k + 14, base]]); } },
    door(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.r(-58, -130, 116, 260, 4); g.r(-48, -120, 96, 240, 2, faint); g.r(-34, -102, 68, 86, 3, faint); g.r(-34, 4, 68, 96, 3, faint); g.o(30, -6, 7); g.l(-48, -90, -40, -90); g.l(-48, 80, -40, 80); },
    database(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); for (let i = 0; i < 3; i++) { const t = -60 + i*40; g.e(0, t, 58, 18, i ? faint : undefined, 0, i ? Math.PI : TAU); g.o(34, t + 34, 3.5); } g.e(0, 60, 58, 18, {}, 0, Math.PI); g.l(-58, -60, -58, 60); g.l(58, -60, 58, 60); },
    // a window with a title bar; contents are up to the scene
    window(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.r(-90, -70, 180, 140, 10); g.l(-90, -44, 90, -44); for (let i = 0; i < 3; i++) g.o(-76 + i*14, -57, 4, faint); },
    dart(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.p([[0, 0], [-34, 16], [-28, 27], [0, 0]]); g.l(-31, 22, -112, 90, { w: 3.5 }); g.p([[-104, 83], [-138, 82], [-130, 106], [-104, 83]]); g.p([[-112, 90], [-110, 124], [-90, 108], [-112, 90]]); },
    clipboard(d, x, y, s = 1, o) { const g = pen(d, x, y, s, o); g.r(-150, -130, 300, 280, 18); g.p([[-52, -130], [-52, -146], [-26, -146]]); g.c([-26, -146], [[[-20, -174], [20, -174], [26, -146]]]); g.p([[26, -146], [52, -146], [52, -118], [-52, -118], [-52, -130]]); g.o(0, -150, 6); },
  };

  // centre a scene in the art area and size it to fill it, strokes and words together
  function fit(draw, { cx = 360, cy = 625, maxW = 600, maxH = 510, maxS = 1.18 } = {}) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    const see = (x, y) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); };
    const box = (x, y, rx, ry = rx) => { see(x - rx, y - ry); see(x + rx, y + ry); };
    const probe = { u: 30, path: (p) => p.forEach(([a, b]) => see(a, b)), line: (a, b, c, e) => { see(a, b); see(c, e); }, rect: (x, y, w, h) => { see(x, y); see(x + w, y + h); },
      circle: (x, y, r) => box(x, y, r), ellipse: (x, y, rx, ry) => box(x, y, rx, ry), arrow: (a, b, c, e) => { see(a, b); see(c, e); }, cyl: (x, y, w, h) => { see(x - w/2, y - w*0.17); see(x + w/2, y + h + w*0.17); },
      text: (str, x, y, o = {}) => { const size = o.size || 15, w = str.length*(size*0.6 + (o.spacing == null ? 3 : o.spacing)), left = o.align === "left" ? x : o.align === "right" ? x - w : x - w/2; see(left, y - size/2); see(left + w, y + size/2); } };
    draw(probe);
    const s = Math.min(maxS, maxW/(x1 - x0), maxH/(y1 - y0)), tx = cx - (x0 + x1)/2*s, ty = cy - (y0 + y1)/2*s, X = (v) => v*s + tx, Y = (v) => v*s + ty;
    return (d) => draw({ u: d.u,
      path: (p, o) => d.path(p.map(([a, b]) => [X(a), Y(b)]), o), line: (a, b, c, e, o) => d.line(X(a), Y(b), X(c), Y(e), o), rect: (x, y, w, h, r, o) => d.rect(X(x), Y(y), w*s, h*s, r*s, o),
      circle: (x, y, r, o) => d.circle(X(x), Y(y), r*s, o), ellipse: (x, y, rx, ry, o, a0, a1) => d.ellipse(X(x), Y(y), rx*s, ry*s, o, a0, a1), arrow: (a, b, c, e, o) => d.arrow(X(a), Y(b), X(c), Y(e), o),
      cyl: (x, y, w, h, o) => d.cyl(X(x), Y(y), w*s, h*s, o), text: (str, x, y, o = {}) => d.text(str, X(x), Y(y), { ...o, size: Math.max(19, (o.size || 15)*s) }) });
  }
  window.LF.obj = obj; window.LF.fit = fit;
})();

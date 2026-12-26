/* Flat Story engine. Topic content lives in content.js. */
(() => {
  const INK = "#1b2033", MUTED = "#676b78";
  const rect = (x, y, w, h, r, f, extra = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${extra}/>`;
  const circle = (x, y, r, f, extra = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${extra}/>`;
  const label = (x, y, s, size = 22, f = INK) => `<text x="${x}" y="${y}" font-size="${size}" fill="${f}" text-anchor="middle">${s}</text>`;
  const shadow = (x, y, rx) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${rx*0.14}" fill="${INK}" opacity="0.12"/>`;
  const card = (w, h, inner = "", r = 22) => rect(-w/2, -h/2 + 10, w, h, r, INK, 'opacity="0.10"') + rect(-w/2, -h/2, w, h, r, "#fff") + inner;
  const wire = (id, d, color, width = 7) => `<path id="${id}" d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>`;
  // the invisible square keeps (0,0) at the centre of the group, so scaling stays in place
  const at = (x, y, inner, id, cls = "") => `<g transform="translate(${x} ${y})"><g id="${id}" class="${cls}"><rect x="-700" y="-700" width="1400" height="1400" fill="none"/>${inner}</g></g>`;

  function film(C) {
    const tl = gsap.timeline({ paused: true }), root = document.getElementById("film"), stage = document.getElementById("stage");
    const h = { tl, INK, MUTED, rect, circle, label, shadow, card, wire, at };
    stage.innerHTML = C.art(h);
    const add = (cls) => { const e = document.createElement("div"); e.className = cls; root.appendChild(e); return e; };
    C.heads.forEach(([start, kicker, title, color], i) => {
      const e = add("head"), k = document.createElement("small"), b = document.createElement("b"); k.textContent = kicker; b.textContent = title; e.append(k, b); e.style.color = color;
      if (title.length > 14) b.style.fontSize = Math.max(44, Math.round(74 * 14 / title.length)) + "px";
      tl.fromTo(e, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out", immediateRender: true }, start);
      if (C.heads[i + 1]) tl.to(e, { opacity: 0, y: -26, duration: 0.3 }, C.heads[i + 1][0] - 0.3);
    });
    C.captions.forEach(([start, end, text], i) => {
      const e = add("cap"), words = text.split(" ").map((w) => { const s = document.createElement("span"); s.textContent = w; e.append(s, " "); return s; });
      tl.to(e, { opacity: 1, duration: 0.2 }, start);
      words.forEach((w, j) => tl.to(w, { color: INK, duration: 0.12 }, start + j * (end - start) / words.length));
      if (C.captions[i + 1]) tl.to(e, { opacity: 0, duration: 0.2 }, C.captions[i + 1][0] - 0.25);
    });
    const O = "50% 50%";
    h.pop = (sel, t) => tl.fromTo(sel, { scale: 0.3, opacity: 0, transformOrigin: O }, { scale: 1, opacity: 1, transformOrigin: O, duration: 0.55, ease: "back.out(1.6)", immediateRender: true }, t);
    h.fly = (sel, dx, dy, t) => tl.fromTo(sel, { x: dx, y: dy, scale: 0.4, opacity: 0, transformOrigin: O }, { x: 0, y: 0, scale: 1, opacity: 1, transformOrigin: O, duration: 0.8, ease: "power3.out", immediateRender: true }, t);
    h.leave = (sel, t) => tl.to(sel, { y: "+=90", opacity: 0, duration: 0.45, stagger: 0.06, ease: "power2.in" }, t);
    h.drawWire = (sel, t) => tl.to(sel, { strokeDashoffset: 0, duration: 0.6 }, t);
    C.motion(h);
    tl.to({}, { duration: 0.01 }, C.duration - 0.01);
    window.__timelines = window.__timelines || {};
    window.__timelines.film = tl;
  }
  window.FL = { film };
})();

// PLACEHOLDER: shows how the engine is used. Replace all of it with this topic's hero, pieces and beats.
window.CONTENT = {
  duration: 12,
  heads: [[0.1, "PLACEHOLDER", "THE HERO", "#2f5be0"], [4.0, "PLACEHOLDER", "SOMETHING JOINS", "#a25b00"], [8.0, "PLACEHOLDER", "THE BIGGER PICTURE", "#11753a"]],
  captions: [[0.2, 3.2, "One thing stays on screen from the first beat."], [4.2, 7.2, "Things happen to it, and it visibly changes."], [8.2, 10.8, "Then we pull back and see where it fits."]],
  art: (h) => h.wire("w1", "M360 620H170", "#1fa452") + h.wire("w2", "M360 620H550", "#1fa452")
    + h.at(170, 620, h.card(150, 150, h.circle(0, 0, 34, "#1fa452")), "left")
    + h.at(550, 620, h.card(150, 150, h.rect(-34, -34, 68, 68, 12, "#1fa452")), "right")
    + h.at(360, 620, h.shadow(0, 140, 120) + h.rect(-110, -110, 220, 220, 48, "#3b6cf6", 'id="skin"') + h.circle(0, 0, 40, "#fff"), "hero")
    + h.at(360, 870, h.card(220, 110, h.label(0, 8, "A PIECE", 24)), "piece"),
  motion: (h) => {
    h.pop("#hero", 0.2);
    h.fly("#piece", 0, 260, 4.6);
    h.tl.to("#skin", { attr: { fill: "#f59e0b" }, duration: 0.5 }, 5.6);
    h.leave("#piece", 7.4);
    h.tl.to("#hero", { scale: 0.6, transformOrigin: "50% 50%", duration: 0.9, ease: "power3.inOut" }, 8.0);
    h.pop("#left", 8.6); h.pop("#right", 8.9); h.drawWire("#w1", 9.3); h.drawWire("#w2", 9.3);
  },
};

// PLACEHOLDER: abstract shapes only. Replace every scene with pictures designed from your topic.
(() => {
  const two = (a, b, c) => [[a], [b, c]];
  window.CONTENT = {
    duration: 24, opening: "form", ending: "dissolve",
    scenes: [
      { at: 0, section: "PART 1", kicker: "KICKER LINE", title: two("HEADLINE", "GOES HERE"), draw: (d) => { d.circle(340, 590, 150); d.circle(340, 590, 90, { in: 0.3, color: "blue" }); d.text("LABEL", 340, 800, { size: 20, color: "grey", in: 0.6 }); } },
      { at: 6, section: "PART 1", kicker: "SECOND IDEA", title: two("LINES THAT", "DRAW", "blue"), draw: (d) => { for (let i = 0; i < 4; i++) d.rect(110 + i*120, 700 - i*80, 90, 80 + i*80, 10, { in: i*0.2 }); d.arrow(110, 760, 570, 760, { in: 1, color: "blue" }); } },
      { at: 12, section: "PART 2", kicker: "A PROBLEM", title: two("SOMETHING", "BREAKS", "red"), draw: (d) => { d.path([[340,420],[520,740],[160,740],[340,420]]); d.line(340, 520, 340, 640, { in: 0.6, color: "red", w: 5 }); d.circle(340, 688, 8, { in: 0.9, color: "red", w: 5 }); } },
      { at: 18, section: "PART 2", kicker: "THE END", title: two("ONE LAST", "PICTURE"), draw: (d) => { for (let i = 0; i < 6; i++) { const a = i*Math.PI/3; d.circle(340 + 160*Math.cos(a), 590 + 160*Math.sin(a), 34, { in: i*0.15 }); d.line(340, 590, 340 + 126*Math.cos(a), 590 + 126*Math.sin(a), { in: i*0.15 + 0.2, alpha: 0.6 }); } } },
    ],
    captions: [[15, [["Captions", 15], ["follow", 30], ["the", 40], ["voice.", 50]]], [195, [["One", 195], ["word", 215], ["at", 230], ["a", 240], ["time.", 250]]], [375, [["Spoken", 375], ["words", 395], ["stay", 410], ["grey.", 425]]], [555, [["Time", 555], ["them", 575], ["from", 590], ["audio.", 605]]]],
  };
})();

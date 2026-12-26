// PLACEHOLDER: shows the event types. Replace all of it with this topic's code, output and moves.
window.CONTENT = {
  duration: 10,
  handle: "@yourhandle",
  figure: [{ at: 0, walkIn: 260, dur: 1.4 }, { at: 1.5, pose: "crouch", dur: 0.35 }, { at: 6.0, pose: "stand", dur: 0.35 }, { at: 8.6, hop: 22, dur: 0.75 }],
  code: [
    { at: 1.9, line: 0, type: "x = 2", end: 2.4 },
    { at: 2.7, line: 1, type: "print(x * 3)", end: 3.7 },
    { at: 4.2, run: [1], hold: 0.8 },
    { at: 6.4, select: [[0, 4, 5]] }, { at: 6.8, line: 0, put: "x = 5" }, { at: 7.3, run: [1], hold: 0.8 },
  ],
  output: [
    { at: 4.3, how: "fly", text: "6", x: 186, y: 912, swap: 7.6 },
    { at: 7.35, how: "dot", text: "15", x: 186, y: 912 },
    { at: 8.6, text: "placeholder note", x: 360, y: 1030, size: 40, color: "yellow", dur: 0.35 },
  ],
};

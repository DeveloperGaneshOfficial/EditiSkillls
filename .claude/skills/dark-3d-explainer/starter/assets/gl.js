/* Per-pixel lit renderer for solid and glass meshes (WebGL, no libraries). Drawn off screen, then composited into the 2D canvas
   so meshes keep their place in the painter's order. Deterministic: output depends only on the inputs.
   part.m material: plastic (default) · metal · gold · rubber · screen (glows) · led (glows strongly) · glass */
window.DX.gl = (() => {
  const W = 720, H = 1280, F = 1758;
  const MAT = { plastic: [0.0, 0.34, 0], metal: [1.0, 0.3, 0], gold: [1.0, 0.24, 0], rubber: [0.0, 0.85, 0], screen: [0.0, 0.12, 0.75], led: [0.0, 0.5, 1.6], glass: [0.0, 0.08, 0] };
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const gl = cv.getContext("webgl", { antialias: true, alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true });
  if (!gl) return null;
  const VS = `attribute vec3 p, n, c, m; uniform vec3 C, R, U, Fw; uniform float mirror, floorY; varying vec3 P, N, K, M; varying float below, hgt;
    void main() { vec3 q = p, nn = n; if (mirror > 0.5) { q.y = 2.0*floorY - q.y; nn.y = -nn.y; }
      vec3 v = q - C; float z = dot(v, Fw), near = 1.0, far = 2000.0;
      gl_Position = vec4(dot(v, R)*${F}.0/360.0, dot(v, U)*${F}.0/640.0, (z*(far+near) - 2.0*far*near)/(far-near), z);
      P = q; N = nn; K = c; M = m; below = floorY - q.y; hgt = p.y - floorY; }`;
  const FS = `precision highp float; varying vec3 P, N, K, M; varying float below, hgt; uniform vec3 C; uniform float mirror, opacity, size, glassy;
    vec3 env(vec3 d, float rough) {
      float s = mix(40.0, 3.0, rough);
      vec3 c = mix(vec3(0.012,0.016,0.03), vec3(0.16,0.22,0.38), smoothstep(-0.35, 0.9, d.y));
      c += vec3(2.6,2.5,2.3) * pow(max(dot(d, normalize(vec3(-0.55,0.62,0.56))),0.0), s);       // key softbox
      c += vec3(0.5,0.8,1.5) * pow(max(dot(d, normalize(vec3(0.9,0.25,-0.25))),0.0), s*0.6);    // cool side strip
      c += vec3(0.9,0.55,0.3) * pow(max(dot(d, normalize(vec3(-0.8,0.1,-0.6))),0.0), s*0.8);    // warm back
      c += vec3(0.35) * exp(-pow((d.y-0.28)*mix(14.0,3.0,rough), 2.0));                          // horizon band
      return c; }
    void main() {
      vec3 n = normalize(N), v = normalize(C - P); if (dot(n, v) < 0.0) n = -n;
      float metal = M.x, rough = M.y, glow = M.z;
      vec3 base = pow(K, vec3(2.2));
      vec3 l = normalize(vec3(-0.45, 0.75, 0.55)), h = normalize(l + v);
      float nl = max(dot(n,l),0.0), nv = max(dot(n,v),0.001), nh = max(dot(n,h),0.0), a = max(rough*rough, 0.02), a2 = a*a;
      float D = a2 / (3.14159*pow(nh*nh*(a2-1.0)+1.0, 2.0));
      vec3 F0 = mix(vec3(0.04), base, metal), Fr = F0 + (1.0-F0)*pow(1.0-max(dot(h,v),0.0), 5.0);
      float ao = mix(0.55, 1.0, smoothstep(0.0, size*0.55, hgt));
      float hemi = 0.5 + 0.5*n.y;
      vec3 col = base*(1.0-metal) * (mix(vec3(0.07,0.07,0.1), vec3(0.34,0.4,0.55), hemi)*ao + vec3(1.35,1.28,1.18)*nl + vec3(0.12,0.2,0.4)*max(dot(n, vec3(0.85,0.1,-0.3)),0.0));
      col += Fr * min(D*0.25, 12.0) * nl * 1.6;
      vec3 Fe = F0 + (max(vec3(1.0-rough), F0)-F0)*pow(1.0-nv, 5.0);
      col += env(reflect(-v,n), rough) * Fe * mix(1.0, 1.5, metal) * ao;
      col += metal * base * (0.22 + 0.3*hemi + 0.55*nl + 0.5*pow(max(dot(n, normalize(vec3(0.6,0.2,0.75))),0.0), 6.0));
      col += vec3(0.25,0.4,0.85) * pow(1.0-nv, 3.0) * 0.35;                                       // rim
      if (glow > 0.0) col = base*glow*(1.0 + 0.5*smoothstep(-0.3,0.9,hgt/size)) + env(reflect(-v,n), 0.1)*0.06;
      col = col / (1.0 + col*0.28);
      col = pow(clamp(col*1.08, 0.0, 1.0), vec3(1.0/2.2));
      float al = opacity;
      if (glassy > 0.5) al *= clamp(0.16 + 0.8*pow(1.0-nv, 2.0) + dot(col, vec3(0.12)), 0.0, 1.0);
      if (mirror > 0.5) al *= 0.22 * (1.0 - smoothstep(0.0, size*0.55, below));
      gl_FragColor = vec4(col*al, al); }`;
  const shader = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const prog = gl.createProgram(); gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
  const loc = (n) => gl.getUniformLocation(prog, n), U = Object.fromEntries(["C","R","U","Fw","mirror","floorY","opacity","size","glassy"].map((n) => [n, loc(n)]));
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  ["p","n","c","m"].forEach((n, i) => { const a = gl.getAttribLocation(prog, n); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 3, gl.FLOAT, false, 48, i*12); });

  // tris: [{p, n, c (0-255), m (name)}] in world space
  function draw(g, data, count, cam, { floorY, size, glass = false, reflect = true, box }) {
    gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STREAM_DRAW);
    gl.uniform3fv(U.C, cam.C); gl.uniform3fv(U.R, cam.right); gl.uniform3fv(U.U, cam.up); gl.uniform3fv(U.Fw, cam.fwd);
    gl.uniform1f(U.floorY, floorY); gl.uniform1f(U.size, size); gl.uniform1f(U.opacity, 1); gl.uniform1f(U.glassy, glass ? 1 : 0);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const pass = (mirror) => { gl.uniform1f(U.mirror, mirror); gl.clear(gl.DEPTH_BUFFER_BIT); if (glass) gl.disable(gl.DEPTH_TEST); else gl.enable(gl.DEPTH_TEST); gl.drawArrays(gl.TRIANGLES, 0, count); };
    if (reflect) pass(1);
    pass(0);
    const [x0, y0, x1, y1] = box, x = Math.max(0, Math.floor(x0) - 2), y = Math.max(0, Math.floor(y0) - 2), w = Math.min(W, Math.ceil(x1) + 2) - x, h = Math.min(H, Math.ceil(y1 + (reflect ? (y1-y0)*0.6 : 0)) + 2) - y;
    if (w > 0 && h > 0) g.drawImage(cv, x, y, w, h, x, y, w, h);
  }
  return { draw, MAT };
})();

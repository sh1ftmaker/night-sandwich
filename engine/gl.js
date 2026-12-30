// The console's picture on WebGL 2: 320 x 240, corners on whole pixels, textures without perspective, 16-colour pages,
// 15-bit colour through the console's own 4 x 4 dither table, light in the corners only. No library.
//
// One vertex is 20 bytes (tools/lib.py pack): place 3 x s16, page, flags, texel 2 x s16 (1/32), normal 3 x s8, bone, colour (128 = as painted), the parent bone's share.
// The one liberty: there is a depth buffer. (The console sorted triangles; wrong sorting looks broken, not old.)
import { mul, perspective } from './math.js';

export const BONES = 24, STRIDE = 20;
const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec3 aPos; layout(location=1) in vec2 aPage; layout(location=2) in vec2 aUV; layout(location=3) in vec3 aN; layout(location=4) in float aBone; layout(location=5) in vec4 aCol;
uniform mat4 uVP; uniform mat4 uBones[${BONES}]; uniform mat4 uJoin[15]; uniform float uScale; uniform vec2 uGrid; uniform vec4 uFog; uniform float uWarp; uniform float uSnap;
uniform float uLit; uniform vec3 uAmb; uniform vec3 uDir[3]; uniform vec3 uLight[3]; uniform vec4 uSwap[2]; uniform vec2 uScroll; uniform float uBase; uniform vec3 uGain;
out vec4 vUV; out vec3 vCol; out float vFog;
void main() {
  int b = int(aBone); mat4 M = uBones[b]; if (aCol.a > 0.0 && b < 15) M = M * (1.0 - aCol.a) + uJoin[b] * aCol.a; // near a joint a corner goes partly with the parent
  vec4 w = M * vec4(aPos * uScale, 1.0); vec4 p = uVP * w; float depth = p.w;
  if (p.w > 0.05 && uSnap > 0.0) { vec2 g = uGrid / uSnap; p.xy = (floor(p.xy / p.w * g) + 0.5) / g * p.w; }
  gl_Position = p;
  vec2 uv = aUV / 32.0; float page = aPage.x;
  for (int i = 0; i < 2; i++) if (abs(page - uSwap[i].x) < 0.5) { page = uSwap[i].y; uv += uSwap[i].zw; break; }
  if (abs(page - uScroll.x) < 0.5) uv.y += uScroll.y;
  // Carried times the depth and divided by it again, the texel runs straight across the screen, as the console did it. Nearer than
  // 2.5 m it goes over to the true way: games cut such triangles smaller for the same reason.
  float q = mix(1.0, max(depth, 2.5), uWarp); vUV = vec4(uv / 128.0 * q, page + uBase, q);
  vec3 c = aCol.rgb * 255.0 / 128.0; bool glow = mod(aPage.y, 2.0) > 0.5;
  if (uLit > 0.5 && !glow) {
    vec3 n = normalize(mat3(M) * aN), l = uAmb * (0.86 + 0.14 * n.y);
    for (int i = 0; i < 3; i++) l += uLight[i] * max(0.0, dot(n, uDir[i]) * 0.8 + 0.2);
    c *= min(l, vec3(1.32));
  }
  vCol = c * uGain; vFog = clamp((depth - uFog.x) * uFog.y, 0.0, uFog.z);
}`;
const FS = `#version 300 es
precision highp float; precision highp int; precision highp sampler2DArray;
in vec4 vUV; in vec3 vCol; in float vFog; uniform sampler2DArray uPages; uniform vec3 uFogCol; uniform float uAdd; uniform float uDeep; out vec4 o;
const int D[16] = int[16](-4, 0, -3, 1, 2, -2, 3, -1, -3, 1, -4, 0, 3, -1, 2, -2);
void main() {
  vec4 t = texture(uPages, vec3(vUV.xy / vUV.w, floor(vUV.z + 0.5))); if (t.a < 0.5) discard;
  vec3 c = min(t.rgb * vCol, 1.0); c = uAdd > 0.5 ? c * (1.0 - vFog) : mix(c, uFogCol, vFog);
  if (uDeep < 0.5) { ivec2 p = ivec2(gl_FragCoord.xy) & 3; c = floor(clamp(c * 255.0 + float(D[p.y * 4 + p.x]), 0.0, 255.0) / 8.0) / 31.0; }
  o = vec4(c, 1.0);
}`;
const PVS = `#version 300 es
out vec2 u; void main() { vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.0; u = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`;
const PFS = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D uPic, uUI; uniform vec2 uSize, uOut; uniform float uTube, uFade; out vec4 o;
vec3 at(vec2 p) { vec4 t = texture(uUI, vec2(p.x, 1.0 - p.y)); return mix(texture(uPic, p).rgb * uFade, t.rgb, t.a); }
void main() {
  vec2 p = u;
  if (uTube < 0.5) { o = vec4(at((floor(p * uSize) + 0.5) / uSize), 1.0); return; }
  vec2 c = p * 2.0 - 1.0; p = (c * (1.0 + 0.018 * c.yx * c.yx)) * 0.5 + 0.5;                       // an old set: a curved glass, a soft beam, lines
  if (p.x < 0.0 || p.y < 0.0 || p.x > 1.0 || p.y > 1.0) { o = vec4(0.0, 0.0, 0.0, 1.0); return; }
  vec2 s = p * uSize; float y = floor(s.y) + 0.5, x = s.x - 0.5, f = fract(x); f = f * f * (3.0 - 2.0 * f);
  vec3 a = at(vec2(floor(x) + 0.5, y) / uSize), b = at(vec2(floor(x) + 1.5, y) / uSize), k = mix(a, b, f);
  float d = abs(fract(s.y) - 0.5) * 2.0; k *= mix(1.0, 1.0 - 0.36 * d * d, step(700.0, uOut.y)); k *= 1.16 - 0.22 * dot(c, c) * 0.5;
  o = vec4(k, 1.0);
}`;

export function createGL(canvas, { pages, mesh }) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, preserveDrawingBuffer: true, powerPreference: 'low-power' });
  if (!gl) throw new Error('This game needs WebGL 2.');
  const program = (v, f) => {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n.replace('[0]', '')] = gl.getUniformLocation(p, n); }
    return { p, u };
  };
  const main = program(VS, FS), show = program(PVS, PFS);

  // ---- texture pages: 4 palettes of 16 colours (one for each 64 x 64), then 128 x 128 four-bit texels
  const count = new DataView(pages).getUint32(0, true), PB = 128 + 8192;
  const LAYERS = Math.min(gl.getParameter(gl.MAX_ARRAY_TEXTURE_LAYERS), count + 120); let layers = count; // room for the figures that come later
  function unpack(pages, count) {
    const head = new DataView(pages.buffer, pages.byteOffset), raw = pages, px = new Uint8Array(count * 128 * 128 * 4);
  for (let k = 0; k < count; k++) {
    const at = 4 + k * PB;
    for (let i = 0; i < 16384; i++) {
      const x = i & 127, y = i >> 7, b = raw[at + 128 + (i >> 1)], c = x & 1 ? b >> 4 : b & 15, q = (y >> 6) * 2 + (x >> 6);
      const v = head.getUint16(at + q * 32 + c * 2, true), o = (k * 16384 + i) * 4;
      px[o] = (v & 31) * 255 / 31; px[o + 1] = (v >> 5 & 31) * 255 / 31; px[o + 2] = (v >> 10 & 31) * 255 / 31; px[o + 3] = c ? 255 : 0;
    }
  }
    return px;
  }
  const near = (t) => { gl.texParameteri(t, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(t, gl.TEXTURE_MAG_FILTER, gl.NEAREST); };
  const pageTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D_ARRAY, pageTex); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.RGBA8, 128, 128, LAYERS); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, 0, 128, 128, count, gl.RGBA, gl.UNSIGNED_BYTE, unpack(new Uint8Array(pages), count)); near(gl.TEXTURE_2D_ARRAY);

  // ---- geometry: one lasting buffer, one filled anew every picture
  function layout(buffer) {
    const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    [[0, 3, gl.SHORT, false, 0], [1, 2, gl.UNSIGNED_BYTE, false, 6], [2, 2, gl.SHORT, false, 8], [3, 3, gl.BYTE, true, 12], [4, 1, gl.UNSIGNED_BYTE, false, 15], [5, 4, gl.UNSIGNED_BYTE, true, 16]]
      .forEach(([i, n, t, norm, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, norm, STRIDE, o); });
    return v;
  }
  const still = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, still); gl.bufferData(gl.ARRAY_BUFFER, mesh, gl.STATIC_DRAW); const stillVAO = layout(still);
  const MAXV = 15000, live = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, live); gl.bufferData(gl.ARRAY_BUFFER, MAXV * STRIDE, gl.DYNAMIC_DRAW); const liveVAO = layout(live);
  const lb = new ArrayBuffer(MAXV * STRIDE), S = new Int16Array(lb), U8 = new Uint8Array(lb), S8 = new Int8Array(lb);
  let nv = 0, from = 0;

  // ---- the little picture
  let W = 320, H = 240; const pic = gl.createTexture(), depth = gl.createRenderbuffer(), fbo = gl.createFramebuffer(), ui = gl.createTexture();
  function size(w, h) {
    W = w; H = h; gl.bindTexture(gl.TEXTURE_2D, pic); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); near(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.bindRenderbuffer(gl.RENDERBUFFER, depth); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, pic, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depth);
  }
  size(W, H);
  gl.bindTexture(gl.TEXTURE_2D, ui); near(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));

  const one = new Float32Array(BONES * 16); for (let i = 0; i < BONES; i++) one[i * 16] = one[i * 16 + 5] = one[i * 16 + 10] = one[i * 16 + 15] = 1;
  const PARENT = [0, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 10, 0, 12, 13], join = new Float32Array(15 * 16), nowhere = new Float32Array([-9, 0, 0, 0, -9, 0, 0, 0]), planes = new Float32Array(24); let vp = null, cam = null, straight = null;
  const api = {
    gl, order: true, gain: [1, 1, 1], warp: 1, snap: 1, tube: 0, fade: 1, tris: 0, get width() { return W; }, get height() { return H; }, size,

    /** Begin a picture. box: [x, y, w, h] of the little picture, for a second view in it (a portrait). */
    begin(camera, { fov = 0.96, near: n = 0.15, far = 260, fog = [24, 1 / 58, 0.9], fogColor = [0.17, 0.10, 0.33], box = null, clear = [0, 0, 0] } = {}) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); const b = box ? [box[0], H - box[1] - box[3], box[2], box[3]] : [0, 0, W, H];
      gl.viewport(...b); gl.enable(gl.SCISSOR_TEST); gl.scissor(...b); gl.clearColor(...clear, 1); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      cam = camera; straight = mul(perspective(fov, b[2] / b[3], n, far), camera.view); gl.useProgram(main.p); const u = main.u; api.mirror(null); gl.uniform3fv(u.uGain, api.gain); gl.uniform2f(u.uGrid, b[2] / 2, b[3] / 2); gl.uniform4f(u.uFog, ...fog, 0); gl.uniform3f(u.uFogCol, ...fogColor);
      gl.uniform1f(u.uWarp, api.warp); gl.uniform1f(u.uSnap, api.snap); gl.uniform1f(u.uDeep, 0); gl.uniform2f(u.uScroll, -9, 0); gl.uniform4fv(u.uSwap, nowhere);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, pageTex); gl.enable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); if (!box) api.tris = 0; nv = from = 0; api.mode('solid');
    },
    mode(m) {
      const u = main.u; gl.uniform1f(u.uAdd, m === 'solid' || m === 'back' ? 0 : 1); gl.depthMask(m === 'solid'); m === 'back' ? gl.disable(gl.DEPTH_TEST) : gl.enable(gl.DEPTH_TEST);
      if (m === 'add') { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE); }
      else if (m === 'take') { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_REVERSE_SUBTRACT); gl.blendFunc(gl.ONE, gl.ONE); } else gl.disable(gl.BLEND);
    },
    /** From here on everything stands on its head under the plane at height y, as a wet floor shows it; null: upright again. */
    mirror(y) {
      vp = y === null ? straight : mul(straight, new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * y, 0, 1])); gl.frontFace(y === null ? gl.CCW : gl.CW); gl.uniformMatrix4fv(main.u.uVP, false, vp);
      for (let i = 0; i < 6; i++) { const r = i >> 1, s = i & 1 ? -1 : 1; for (let k = 0; k < 4; k++) planes[i * 4 + k] = vp[k * 4 + 3] + s * vp[k * 4 + r]; }
    },
    /** What is drawn next lies flush on something, l deep: it wins by l pixels' worth of its own slope. 0: ordinary again. */
    layer(l) { if (l && api.order) { gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1.5 * l * api.order, -3 * l * api.order); } else gl.disable(gl.POLYGON_OFFSET_FILL); },
    scroll(page, v) { gl.uniform2f(main.u.uScroll, page, v); },
    fog(f) { gl.uniform4f(main.u.uFog, ...f, 0); },
    sees(lo, hi) {
      for (let i = 0; i < 24; i += 4) { const x = planes[i] > 0 ? hi[0] : lo[0], y = planes[i + 1] > 0 ? hi[1] : lo[1], z = planes[i + 2] > 0 ? hi[2] : lo[2]; if (planes[i] * x + planes[i + 1] * y + planes[i + 2] * z + planes[i + 3] < 0) return false; }
      return true;
    },
    /** share: under 1 what was drawn before shines through (a wet floor over its mirror picture). */
    world(chunks, share = 1) {
      const u = main.u; gl.uniform3fv(u.uGain, api.gain); if (share < 1) { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendColor(0, 0, 0, share); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); } gl.bindVertexArray(stillVAO); gl.uniform1f(u.uScale, 1 / 128); gl.uniform1f(u.uLit, 0); gl.uniformMatrix4fv(u.uBones, false, one); gl.enable(gl.CULL_FACE);
      for (const c of chunks) if (api.sees(c.lo, c.hi)) { api.layer(c.layer); gl.drawArrays(gl.TRIANGLES, c.first, c.count); api.tris += c.count / 3; }
      api.layer(0); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND);
    },
    /** One of tools/vrm/cast.sh's files: its own pages and corners. Gives a part for body(); its swaps count in its own pages. */
    figure(file) {
      const h = new DataView(file), [a, b, c] = [0, 4, 8].map((i) => h.getUint32(i, true)), info = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 12, a))), pg = new Uint8Array(file, 12 + a, b), base = layers;
      if (layers + info.pages > LAYERS) throw new Error('no room for more texture pages'); layers += info.pages;
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, pageTex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, base, 128, 128, info.pages, gl.RGBA, gl.UNSIGNED_BYTE, unpack(pg, info.pages));
      const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(file, 12 + a + b, c), gl.STATIC_DRAW); return { ...info, first: 0, base, vao: layout(buf) };
    },
    /** A body: bones (BONES matrices), light { amb, dir[9], col[9] }, swap: up to two [page, other page, texels x, y], lift: it lies flush on something (layer). */
    body(part, bones, light, swap = [], lift = 0) {
      const u = main.u; gl.uniform3fv(u.uGain, api.gain); gl.bindVertexArray(part.vao || stillVAO); gl.uniform1f(u.uBase, part.base || 0); gl.uniform1f(u.uScale, 1 / 1024); gl.uniform1f(u.uLit, 1); gl.uniformMatrix4fv(u.uBones, false, bones);
      if (part.bind) { for (let b = 0; b < 15; b++) mul(bones.subarray(PARENT[b] * 16, PARENT[b] * 16 + 16), part.bind[b], join.subarray(b * 16, b * 16 + 16)); gl.uniformMatrix4fv(u.uJoin, false, join); }
      gl.uniform3fv(u.uAmb, light.amb); gl.uniform3fv(u.uDir, light.dir); gl.uniform3fv(u.uLight, light.col); const s = nowhere.slice(); swap.forEach((w, i) => s.set(w, i * 4)); gl.uniform4fv(u.uSwap, s);
      gl.enable(gl.CULL_FACE); for (const [f, n, l] of part.layers || [[0, part.count, 0]]) { api.layer(l + lift); gl.drawArrays(gl.TRIANGLES, part.first + f, n); } api.layer(0); gl.disable(gl.CULL_FACE); api.tris += part.count / 3; gl.uniform4fv(u.uSwap, nowhere); gl.uniform1f(u.uBase, 0);
    },
    // ---- made anew every picture: sky, halos, shadows, sparks. Colour 0..2, texels, metres.
    vertex(p, u, v, page, c, glow = 1) {
      if (nv >= MAXV) return; const a = nv * 10, b = nv * 20;
      S[a] = p[0] * 128; S[a + 1] = p[1] * 128; S[a + 2] = p[2] * 128; U8[b + 6] = page; U8[b + 7] = glow; S[a + 4] = u * 32; S[a + 5] = v * 32; S8[b + 12] = 0; S8[b + 13] = 127; S8[b + 14] = 0; U8[b + 15] = 0;
      U8[b + 16] = Math.max(0, Math.min(255, c[0] * 128)); U8[b + 17] = Math.max(0, Math.min(255, c[1] * 128)); U8[b + 18] = Math.max(0, Math.min(255, c[2] * 128)); U8[b + 19] = 0; nv++;
    },
    quad(P, uv, page, c, c2 = c) { const T = [[uv[0], uv[3]], [uv[2], uv[3]], [uv[2], uv[1]], [uv[0], uv[1]]]; for (const i of [0, 1, 2, 0, 2, 3]) api.vertex(P[i], T[i][0], T[i][1], page, i < 2 ? c : c2); },
    sprite(p, r, uv, page, c, spin = 0) {
      const { right: R, up: U, eye } = cam, d = [eye[0] - p[0], eye[1] - p[1], eye[2] - p[2]], l = Math.hypot(...d), t = Math.min(0.35, l * 0.3) / (l || 1), q = p.map((v, i) => v + d[i] * t), cs = Math.cos(spin) * r, sn = Math.sin(spin) * r;
      api.quad([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => { const a = x * cs - y * sn, b = x * sn + y * cs; return [q[0] + R[0] * a + U[0] * b, q[1] + U[1] * b, q[2] + R[2] * a + U[2] * b]; }), uv, page, c);
    },
    flush(m = 'solid') {
      const n = nv - from; if (!n) return; const u = main.u; api.mode(m); gl.uniform3f(u.uGain, 1, 1, 1); gl.bindVertexArray(liveVAO); gl.bindBuffer(gl.ARRAY_BUFFER, live); gl.bufferSubData(gl.ARRAY_BUFFER, from * STRIDE, U8, from * STRIDE, n * STRIDE);
      gl.uniform1f(u.uScale, 1 / 128); gl.uniform1f(u.uLit, 0); gl.uniformMatrix4fv(u.uBones, false, one); api.layer(m === 'take' ? 2 : 0); gl.drawArrays(gl.TRIANGLES, from, n); api.layer(0); api.tris += n / 3; from = nv; api.mode('solid');
    },
    ui(source) { gl.bindTexture(gl.TEXTURE_2D, ui); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source); },
    present() {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.viewport(0, 0, canvas.width, canvas.height); gl.useProgram(show.p); const u = show.u;
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, ui); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, pic); gl.uniform1i(u.uPic, 0); gl.uniform1i(u.uUI, 1);
      gl.uniform2f(u.uSize, W, H); gl.uniform2f(u.uOut, canvas.width, canvas.height); gl.uniform1f(u.uTube, api.tube); gl.uniform1f(u.uFade, api.fade); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
  };
  return api;
}

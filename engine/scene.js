// What is not a model: the sky, halos round the lamps, shadows, and the light on whoever walks there. Colours come from world.sky.
import { clamp } from './math.js';

export function createScene(g, world) {
  const P = world.pages, K = world.sky, FOG = K.fog;
  return {
    /** A dome of three bands round the camera, and world.sky.backdrop, a painted picture on two pages. */
    sky(cam) {
      const e = cam.eye, n = 10, ring = (h, r) => (i) => { const a = i / n * Math.PI * 2; return [clamp(e[0] + Math.sin(a) * r, -250, 250), e[1] + h, clamp(e[2] + Math.cos(a) * r, -250, 250)]; };
      const A = ring(-30, 100), B = ring(12, 100), C = ring(60, 90), D = ring(110, 20);
      for (let i = 0; i < n; i++) for (const [lo, hi, c0, c1, v0, v1] of [[A, B, K.low, K.low, 128, 100], [B, C, K.low, K.mid, 100, 50], [C, D, K.mid, K.top, 50, 0]]) g.quad([lo(i + 1), lo(i), hi(i), hi(i + 1)], [i * 90, v1 * 2, i * 90 + 90, v0 * 2], P.stars, c0, c1);
      g.fog([999, 0, 0]); g.flush('back');
      if (K.backdrop) { const b = K.backdrop, h = b.w / 2, c = [1.02, 0.95, 1.12]; [[-h, 0], [0, h]].forEach(([a, z], i) => g.quad([[a, b.y, b.z], [z, b.y, b.z], [z, b.y + b.h, b.z], [a, b.y + b.h, b.z]], [0, 0, 128, 128], P[b.pages[i]], c)); g.flush('back'); }
      g.fog(FOG);
    },
    halos(cam, t) {
      const f = cam.fwd, e = cam.eye;
      for (let i = 0; i < world.halos.length; i++) {
        const h = world.halos[i], d = (h[0] - e[0]) * f[0] + (h[1] - e[1]) * f[1] + (h[2] - e[2]) * f[2]; if (d < 0.6 || d > 70) continue;
        const k = 0.24 + 0.03 * Math.sin(t * 2.3 + i * 1.7); g.sprite(h, h[3], [1, 1, 63, 63], P.fx, [h[4] * k * 2, h[5] * k * 2, h[6] * k * 2]);
      }
    },
    /** The console lit a figure by a flat light and three with a direction: the three strongest lamps near it. */
    lightAt(p, out, tint) {
      const o = out || { amb: new Float32Array(3), dir: new Float32Array(9), col: new Float32Array(9) }, best = [];
      for (const l of world.lamps) { const dx = l[0] - p[0], dy = l[1] - p[1] - 1.3, dz = l[2] - p[2], d = Math.hypot(dx, dy, dz); if (d < l[6]) { const k = (1 - d / l[6]) ** 1.2; best.push([k * (l[3] + l[4] + l[5]), k, l, dx / d, dy / d, dz / d]); } }
      best.sort((a, b) => b[0] - a[0]); o.amb.set(K.ambient); o.dir.fill(0); o.col.fill(0);
      for (let i = 0; i < 3; i++) { const b = best[i]; if (!b) continue; o.dir.set([b[3], b[4], b[5]], i * 3); for (let k = 0; k < 3; k++) o.col[i * 3 + k] = b[2][3 + k] * b[1] * 0.95; }
      if (tint) for (let k = 0; k < 3; k++) { o.amb[k] *= tint[k]; for (let i = 0; i < 3; i++) o.col[i * 3 + k] *= tint[k]; }
      return o;
    },
    shadow(p, y, r) { g.quad([[p[0] - r, y + 0.05, p[2] + r], [p[0] + r, y + 0.05, p[2] + r], [p[0] + r, y + 0.05, p[2] - r], [p[0] - r, y + 0.05, p[2] - r]], [65, 1, 127, 63], P.fx, [0.26, 0.26, 0.22]); },
  };
}

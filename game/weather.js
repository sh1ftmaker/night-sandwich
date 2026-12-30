// Rain, splashes, light lying on wet ground, drips and wet footprints: all made anew every picture.
import { clamp } from '../engine/math.js';

const N = 330, R = 11, H = 9, frac = (x) => x - Math.floor(x);
export function createWeather(stage) {
  const P = stage.world.pages, W = P.wet, seed = Array.from({ length: N }, () => [Math.random(), Math.random(), Math.random(), 0.8 + Math.random() * 0.5]), hits = [], prints = [];
  const DRY = [[-2.2, 2.2, 1.7, 5, 2.7], [6.05, 8.2, -48.2, -43.8, 2.4], [-6.3, 6.3, -103, -98.5, 2.9]], dry = (x, z, y) => DRY.some((d) => x > d[0] && x < d[1] && z > d[2] && z < d[3] && y < d[4]) || x > 8.2 || x < -8.1 || z < -101.2 || z > 4;
  const wx = {
    prints, hits, drop: null, sign: 1, heavy: 1,
    /** A splash at a place: size in metres. */
    splash(x, y, z, r = 0.2, life = 0.28) { if (hits.length < 90) hits.push({ x, y, z, r, t: 0, life }); },
    step(b, foot, wet) { const o = (foot ? 14 : 11) * 16, B = b.rig.bones, x = B[o + 12], z = B[o + 14]; if (wet) wx.splash(x, stage.ground.at(x, z), z, 0.24, 0.3); return [x, z]; },
    print(x, z, yaw, side) { prints.push({ x, z, yaw, side, t: stage.time }); if (prints.length > 70) prints.shift(); },
    draw(g, v, place) {
      const e = v.eye, t = stage.time, dt = 1 / 30;
      if (place === 2 && wx.heavy) {
        // what the lamps do to a wet street: a long smear towards whoever looks
        for (const h of stage.world.halos) { if (Math.abs(h[0]) > 60 || h[1] > 20) continue; const dx = h[0] - e[0], dz = h[2] - e[2], d = Math.hypot(dx, dz); if (d > 60 || d < 0.5) continue; const s = e[1] / (e[1] + h[1]); smear(g, e, e[0] + dx * s, e[2] + dz * s, dx / d, dz / d, 0.32, clamp(d * s * 0.42, 0.7, 5), [h[4] * 0.34, h[5] * 0.34, h[6] * 0.34]); }
        for (const [x, c] of [[-2.4, [0.1, 0.5, 0.25]], [0, [0.5, 0.55, 0.55]], [2.4, [0.55, 0.13, 0.1]]]) { const dz = -99 - e[2], s = e[1] / (e[1] + 4), dx = x - e[0], d = Math.hypot(dx, dz); if (dz < -2) smear(g, e, e[0] + dx * s, e[2] + dz * s, dx / d, dz / d, 0.8, clamp(d * s * 0.3, 1, 7), c.map((q) => q * 0.42 * wx.sign)); }
        // rain
        for (let i = 0; i < N; i++) {
          const s = seed[i], x = e[0] + (frac(s[0] - e[0] / (2 * R)) - 0.5) * 2 * R, z = e[2] + (frac(s[1] - e[2] / (2 * R)) - 0.5) * 2 * R, y = frac(s[2] - t * 1.35 * s[3]) * H, d = Math.hypot(x - e[0], z - e[2]); if (d < 0.35 || dry(x, z, y)) continue;
          const w = Math.max(0.008, d * 0.0023), l = 0.62 * s[3], k = clamp(1.25 - d / R, 0.15, 1) * 0.4, c = [0.62 * k, 0.72 * k, k], rx = v.right[0] * w, rz = v.right[2] * w; g.quad([[x - rx, y, z - rz], [x + rx, y, z + rz], [x + rx + 0.03, y + l, z + rz], [x - rx + 0.03, y + l, z - rz]], [8, 8, 9, 9], P.plain, c, [c[0] * 0.3, c[1] * 0.3, c[2] * 0.3]);
        }
        for (let i = 0; i < 4; i++) { const a = Math.random() * 6.28, d = 0.8 + Math.random() ** 0.7 * 9, x = e[0] + v.fwd[0] * 4 + Math.sin(a) * d, z = e[2] + v.fwd[2] * 4 + Math.cos(a) * d; if (!dry(x, z, 0)) wx.splash(x, stage.ground.at(x, z), z, 0.05 + Math.random() * 0.06, 0.2); }
        // the sign can be seen through any weather
        const d = Math.hypot(e[0], e[2] + 101), far = clamp((d - 25) / 40, 0, 1); if (far > 0) { const k = far * 0.62 * wx.sign; g.fog([999, 0, 0]); g.quad([[-4.6, 3.15, -100.8], [4.6, 3.15, -100.8], [4.6, 5.75, -100.8], [-4.6, 5.75, -100.8]], [0, 0, 128, 64], P.martsign, [k, k, k]); g.sprite([-0.6, 4.6, -100.4], 9, [1, 1, 63, 63], P.fx, [0.1 * k, 0.42 * k, 0.24 * k]); g.sprite([1.2, 3.4, -100.4], 8, [1, 1, 63, 63], P.fx, [0.5 * k, 0.16 * k, 0.13 * k]); g.sprite([0, 1.6, -100], 9, [1, 1, 63, 63], P.fx, [0.3 * k, 0.36 * k, 0.36 * k]); g.flush('add'); g.fog(stage.world.sky.fog); }
      }
      for (let i = hits.length; i--;) { const h = hits[i], f = Math.floor((h.t += dt) / h.life * 4); if (f > 3) { hits.splice(i, 1); continue; } g.sprite([h.x, h.y + h.r * 0.55, h.z], h.r, [f * 32 + 0.5, 1, f * 32 + 31.5, 26], W, [1, 1, 1]); const q = h.r * 1.5; g.quad([[h.x - q, h.y + 0.012, h.z + q], [h.x + q, h.y + 0.012, h.z + q], [h.x + q, h.y + 0.012, h.z - q], [h.x - q, h.y + 0.012, h.z - q]], [f * 32 + 0.5, 32.5, f * 32 + 31.5, 63.5], W, [0.55, 0.6, 0.7]); }
      const D = wx.drop; if (D && D.place === place) { D.t += dt; const y = D.top - 4.9 * D.t * D.t; if (y < D.y) { if (!D.hit) { D.hit = true; D.land?.(); wx.splash(D.x, D.y, D.z, 0.09); } if (D.t > D.every) { D.t = 0; D.hit = false; } } else g.sprite([D.x, y, D.z], 0.045, [72, 100, 88, 124], W, [0.9, 0.95, 1]); }
      g.flush('add');
      if (place === 3) { for (const p of prints) { const a = 0.21 * clamp(1.4 - (t - p.t) / 70, 0, 1), s = Math.sin(p.yaw), c = Math.cos(p.yaw), at = (x, z) => [p.x + x * c + z * s, 0.02, p.z - x * s + z * c]; g.quad([at(0.075, -0.1), at(-0.075, -0.1), at(-0.075, 0.2), at(0.075, 0.2)], p.side ? [104, 68, 120, 97] : [104, 68, 120, 97], W, [a, a * 0.8, a * 0.6]); } g.flush('take'); }
    },
  };
  function smear(g, e, x, z, dx, dz, w, l, c) {
    const y = 0.075, nx = -dz * w, nz = dx * w, a = [x - dx * l - nx, y, z - dz * l - nz], b = [x - dx * l + nx, y, z - dz * l + nz], d = [x + dx * l - nx, y, z + dz * l - nz], f = [x + dx * l + nx, y, z + dz * l + nz]; if ([a, d].some((p) => p[2] < -101 || p[2] > 3.9)) c = c.map((q) => q * 0.4); g.quad([a, b, f, d], [1, 65, 63, 127], W, c);
  }
  return wx;
}

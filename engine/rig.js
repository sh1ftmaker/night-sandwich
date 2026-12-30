// From the 15 simulated bodies straight to the bones of a figure: every corner of a model belongs to one of them. On top of that only the
// head held up (the trained controllers walk with it bowed, they were trained that way) and hair that swings from it.
import { BONES } from './gl.js';
import { axis, between, clamp, compose, qmul, rot } from './math.js';

export const heading = (d, o = 0) => { const f = rot([d[o + 3], d[o + 4], d[o + 5], d[o + 6]], [1, 0, 0]); return Math.atan2(f[0], f[2]); };
const LIFT = { mascot: 16 * Math.PI / 180, guest: 18 * Math.PI / 180 };
const HIP = { mascot: 1.14, guest: 0.9739 }; // how high the simulated hips stand
const turned = (v) => [v[2], v[1], -v[0]]; // a model facing +z, into a body that faces +x
const Y = 1;

const PARENT = [-1, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 10, 0, 12, 13]; // pelvis, torso, head, arms, legs
export class Rig {
  constructor(model, kind) {
    this.m = model; this.kind = kind; this.bones = new Float32Array(BONES * 16); this.fix = 1; this.yaw = 0; this.look = 0; this.nod = 0; this.head = [0, 0, 0]; this.headQ = [0, 0, 0, 1]; this.hair = []; this.d = null;
    // A figure with its own proportions takes the turns of the simulated limbs, and its joints sit where its own are: the people of
    // tools/figures.py and every converted VRM (tools/vrm).
    if (kind === 'mascot' || model.pages || model.own) { this.d = new Float32Array(105); this.join = model.rest.map((p, i) => (i ? turned(p.map((x, k) => x - model.rest[PARENT[i]][k])) : p)); this.tall = model.rest[0][1] / HIP[kind]; const y = -model.rest[11][1]; this.sole = (model.sole || [0.27, -0.13]).map((x) => [x, y, 0]); }
    const h = model.hair || {}, head = model.rest[2];
    for (const [a, b, len] of [[15, 16, 0.62], [17, 18, 0.6], [19, 20, 0.6]]) if (h[a]) {
      const down = (p, q) => { const v = q.map((x, i) => x - p[i]), l = Math.hypot(...v); return { dir: v.map((x) => x / l), len: l }; };
      this.hair.push({ i: a, off: turned(h[a].map((x, k) => x - head[k])), next: h[b].map((x, k) => x - h[a][k]), ...down(h[a], h[b]), tip: null, was: null, child: { i: b, dir: [0, -1, 0], len, tip: null, was: null } });
    }
  }

  /** Arms laid round somebody, drawn over what the simulated arms do. to: a place for the hand of bones 3-5 and one for 6-8, out: where the
   *  elbows go, k: 0 the body's own arms .. 1 there. After pose(). */
  reach(to, out, k) {
    const d = this.src, B = this.bones; if (!d || k <= 0) return;
    const at = (i) => { const o = this.at + i * 7; return [d[o], d[o + 1], d[o + 2]]; }, turn = (i) => { const o = this.at + i * 7; return [d[o + 3], d[o + 4], d[o + 5], d[o + 6]]; };
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], len = (v) => Math.hypot(...v) || 1e-6, unit = (v) => { const l = len(v); return v.map((x) => x / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    for (const s of [0, 1]) {
      const i = 3 + s * 3, S = at(i), E0 = at(i + 1), H0 = at(i + 2), a = len(sub(E0, S)), b = len(sub(H0, E0));
      let v = sub(H0.map((x, n) => x + (to[s][n] - x) * k), S), l = clamp(len(v), Math.abs(a - b) + 0.02, (a + b) * 0.995); const dir = unit(v), H = S.map((x, n) => x + dir[n] * l);
      const own = unit(sub(E0, S)), p0 = own.map((x, n) => x * (1 - k) + out[s][n] * k), f = dot(p0, dir), pole = unit(p0.map((x, n) => x - dir[n] * f)); // the elbow, square to the way to the hand
      const c = (a * a + l * l - b * b) / (2 * l), h = Math.sqrt(Math.max(0, a * a - c * c)), E = S.map((x, n) => x + dir[n] * c + pole[n] * h);
      const r1 = between(own, unit(sub(E, S))), r2 = qmul(between(rot(r1, unit(sub(H0, E0))), unit(sub(H, E))), r1);
      compose(B, i * 16, S, qmul(r1, turn(i))); compose(B, (i + 1) * 16, E, qmul(r2, turn(i + 1))); compose(B, (i + 2) * 16, H, qmul(r2, turn(i + 2)));
    }
  }

  /** d, o: 15 x (place, quaternion) in the game's frame. floor: height under the feet. */
  pose(d, o, dt, fallen, floor) {
    const B = this.bones; this.src = d; this.at = o;
    if (this.d) {
      const w = this.d; for (let i = 0; i < 105; i++) w[i] = d[o + i]; w[1] = floor + (w[1] - floor) * this.tall; d = w; o = 0;
      for (let i = 1; i < 15; i++) { const k = PARENT[i] * 7, r = rot([w[k + 3], w[k + 4], w[k + 5], w[k + 6]], this.join[i]); for (let a = 0; a < 3; a++) w[i * 7 + a] = w[k + a] + r[a]; }
      let low = 0; for (const f of [11, 14]) { const k = f * 7, q = [w[k + 3], w[k + 4], w[k + 5], w[k + 6]]; for (const c of this.sole) low = Math.min(low, w[k + 1] + rot(q, c)[1] - floor); } // her thick soles stay on the street
      if (low < 0) for (let i = 0; i < 15; i++) w[i * 7 + 1] -= low;
    }
    for (let i = 0; i < 15; i++) { const k = o + i * 7; compose(B, i * 16, [d[k], d[k + 1], d[k + 2]], [d[k + 3], d[k + 4], d[k + 5], d[k + 6]]); }
    this.src = d; this.at = o;
    const q = [d[o + 17], d[o + 18], d[o + 19], d[o + 20]], p = [d[o + 14], d[o + 15], d[o + 16]], f = rot([d[o + 3], d[o + 4], d[o + 5], d[o + 6]], [1, 0, 0]);
    if (f[0] * f[0] + f[2] * f[2] > 0.09) this.yaw = Math.atan2(f[0], f[2]);
    this.fix += clamp((fallen ? 0 : 1) - this.fix, -dt * 3, dt * 3);
    const y = this.yaw, hq = qmul(axis(0, 1, 0, this.look * this.fix), qmul(axis(Math.cos(y), 0, -Math.sin(y), (this.nod - LIFT[this.kind]) * this.fix), q));
    compose(B, 32, p, hq); this.head = p; this.headQ = hq;
    if (!this.hair.length) return;
    // hair: a chain of two from the head, held to its length, kept out of her body and off the floor
    const face = rot(hq, [1, 0, 0]), hy = Math.hypot(face[0], face[2]) > 0.3 ? Math.atan2(face[0], face[2]) : y, base = axis(0, 1, 0, hy);
    const n = Math.max(1, Math.min(3, Math.round(dt * 60))), h = dt / n;
    for (const s of this.hair) {
      let root = rot(hq, s.off).map((v, k) => v + p[k]);
      for (const e of [s, s.child]) {
        const want = rot(base, e.dir);
        if (!e.tip || Math.hypot(e.tip[0] - root[0], e.tip[2] - root[2]) > 3) { e.tip = root.map((v, k) => v + want[k] * e.len); e.was = e.tip.slice(); }
        for (let c = 0; c < n; c++) {
          const t = e.tip, w = e.was;
          for (let k = 0; k < 3; k++) { const v = (t[k] - w[k]) * 0.93; w[k] = t[k]; t[k] += v + (k === Y ? -9 * h * h : 0) + (root[k] + want[k] * e.len - t[k]) * (fallen ? 0.004 : 0.05); }
          for (const [b, r, up] of [[1, 0.2, 0.1], [0, 0.27, 0.0]]) { // her chest and hips
            const b7 = o + b * 7, x = t[0] - d[b7], yy = t[1] - d[b7 + 1] - up, z = t[2] - d[b7 + 2], l = Math.hypot(x, yy * 0.8, z); if (l < r && l > 1e-4) { t[0] += x / l * (r - l); t[2] += z / l * (r - l); }
          }
          if (t[1] < floor + 0.06) t[1] = floor + 0.06;
          const v = t.map((x, k) => x - root[k]), l = e.len / (Math.hypot(...v) || 1); for (let k = 0; k < 3; k++) t[k] = root[k] + v[k] * l;
        }
        const dir = e.tip.map((v, k) => (v - root[k]) / e.len), hqq = qmul(between(want, dir), base);
        compose(B, e.i * 16, root, hqq); if (e === s) root = rot(hqq, s.next).map((v, k) => v + root[k]);
      }
    }
  }
}

/** The model standing in its T, for looking at: the same numbers the physics would send. */
export function tpose(model, at = [0, 0, 0], yaw = 0) {
  const d = new Float32Array(105), q = axis(0, 1, 0, yaw - Math.PI / 2), r = axis(0, 1, 0, yaw);
  model.rest.forEach((p, i) => { const w = rot(r, p); d.set([w[0] + at[0], w[1] + at[1], w[2] + at[2], ...q], i * 7); });
  return d;
}

// People who act instead of balancing: the same figures as the simulated ones, posed by hand, a little stiffly, as in 1998.
// const p = new Puppet(stage, 'rick', place, x, z, yaw); p.set('crouch'); p.to(x, z, speed); p.look = [yaw, pitch]; p.mood = 3
// A pose: y height of the hips (1 standing), hip/chest/head [forward, turn, lean], R L arms [forward, out, twist, elbow], r l legs [forward, out, knee, foot].
import { Rig } from '../engine/rig.js';
import { axis, clamp, qmul, wrap } from '../engine/math.js';

const X = (a) => axis(1, 0, 0, a), Y = (a) => axis(0, 1, 0, a), Z = (a) => axis(0, 0, 1, a), BACK = Y(-Math.PI / 2), PI = Math.PI;
const turn = ([p, y, r]) => qmul(qmul(Y(y), X(p)), Z(r));
const base = { y: 0.9, hip: [0, 0, 0], chest: [0.03, 0, 0], head: [0, 0, 0], R: [0.05, 0.13, 0, 0.22], L: [0.05, 0.13, 0, 0.22], r: [0, 0.04, 0, null], l: [0, 0.04, 0, null] }, pose = (o) => ({ ...base, ...o });
export const POSES = {
  stand: base,
  droop: pose({ chest: [0.1, 0, 0], head: [0.06, 0, 0] }),
  up: pose({ head: [-0.55, 0, 0], chest: [-0.06, 0, 0] }),
  down: pose({ head: [0.62, 0, 0], chest: [0.12, 0, 0] }),
  press: pose({ R: [1.35, 0.05, 0, 0.25], chest: [0.06, 0.15, 0] }),
  take: pose({ R: [1.2, 0.0, 0, 0.35], chest: [0.12, 0.2, 0] }),
  crouch: pose({ y: 0.3, hip: [0.25, 0, 0], chest: [0.4, 0, 0], head: [-0.25, 0, 0], R: [1.15, 0.1, 0, 0.5], L: [0.95, 0.25, 0, 0.9], r: [1.9, 0.2, 2.3, null], l: [1.7, 0.25, 2.25, null] }),
  crouchup: pose({ y: 0.3, hip: [0.1, 0, 0], chest: [0.1, 0, 0], head: [-0.4, 0, 0], R: [0.6, 0.2, 0, 1.1], L: [0.6, 0.25, 0, 1.1], r: [1.9, 0.2, 2.3, null], l: [1.7, 0.25, 2.25, null] }),
  clip: pose({ L: [0.35, 0.05, 0, 1.45], R: [0.45, 0.02, 0, 1.55], head: [0.18, 0, 0] }),
  clipup: pose({ L: [0.35, 0.05, 0, 1.45], R: [0.1, 0.1, 0, 0.3], head: [-0.2, 0, 0] }),
  hold: pose({ R: [0.3, 0.12, 0, 1.45] }),
  sit: pose({ y: 0.5, chest: [0.12, 0, 0], R: [0.55, 0.1, 0, 0.75], L: [0.55, 0.1, 0, 0.75], r: [1.5, 0.12, 1.5, null], l: [1.5, 0.12, 1.5, null] }),
  sitbrolly: pose({ y: 0.5, chest: [0.16, 0, 0], head: [0.05, 0, 0], R: [0.5, 0.02, 0, 1.0], L: [0.5, 0.1, 0, 0.85], r: [1.5, 0.1, 1.5, null], l: [1.5, 0.1, 1.5, null] }),
  floor: pose({ y: 0.17, hip: [-0.12, 0, 0], chest: [0.12, 0, 0], R: [0.45, 0.25, 0, 1.2], L: [0.1, 0.5, 0, 0.3], r: [1.5, 0.22, 0.25, 0.1], l: [1.62, 0.26, 0.5, 0.1] }),
  curb: pose({ y: 0.24, hip: [0, 0, 0], chest: [0.42, 0, 0], head: [0.3, 0, 0], R: [1.0, 0.0, 0, 0.9], L: [1.0, 0.0, 0, 0.9], r: [1.75, 0.18, 1.9, null], l: [1.75, 0.18, 1.9, null] }),
  read: pose({ chest: [0.06, 0, 0], head: [0.3, 0, 0], L: [0.75, -0.1, 0, 1.2], R: [0.72, 0, 0, 1.15] }),
  lean: pose({ chest: [0.28, 0, 0], head: [-0.1, 0, 0], R: [0.8, 0.35, 0, 0.4], L: [0.8, 0.35, 0, 0.4] }),
  phone: pose({ R: [0.55, 0.0, 0, 1.55], L: [0.5, 0, 0, 1.7], head: [0.35, 0, 0], chest: [0.08, 0, 0] }),
  eat: pose({ R: [1.15, 0.02, 0, 2.0], head: [0.1, 0, 0], L: [0.1, 0.12, 0, 0.3] }),
  snack: pose({ R: [0.75, 0.02, 0, 1.5], head: [0.1, 0, 0] }),
  step: pose({ y: 0.9, hip: [0.06, 0, 0], chest: [0.08, 0, 0], head: [0.4, 0, 0], r: [0.42, 0.04, 0.15, null], l: [-0.12, 0.04, 0.1, null], R: [0.2, 0.4, 0, 0.5], L: [0.2, 0.4, 0, 0.5] }),
  hop: pose({ y: 0.9, hip: [0.02, 0, 0.05], chest: [0.05, 0, -0.08], r: [0.75, 0.06, 1.35, 0.3], l: [0.02, 0.0, 0.06, null], R: [0.4, 0.9, 0, 0.5], L: [0.4, 0.9, 0, 0.5] }),
  reachout: pose({ y: 0.88, chest: [0.3, 0, 0], R: [1.5, 0.12, 0, 0.1], L: [0.2, 0.5, 0, 0.6], r: [0.5, 0.04, 0.5, null], l: [-0.3, 0.04, 0.2, null] }),
  puff: pose({ hip: [0.35, 0, 0], chest: [0.4, 0, 0], head: [-0.3, 0, 0], R: [0.75, 0.1, 0, 0.35], L: [0.75, 0.1, 0, 0.35], r: [0.6, 0.12, 0.5, null], l: [0.6, 0.12, 0.5, null] }),
  point: pose({ R: [1.5, 0.05, 0, 0.05], L: [0.35, 0.05, 0, 1.45], chest: [0, 0.2, 0] }),
  shrug: pose({ R: [0.4, 0.45, 0, 1.3], L: [0.4, 0.45, 0, 1.3], head: [0, 0, 0.15] }),
  scared: pose({ R: [1.9, 0.6, 0, 0.6], L: [1.9, 0.6, 0, 0.6], head: [-0.2, 0, 0] }),
};
const KEYS = ['hip', 'chest', 'head', 'R', 'L', 'r', 'l'], copy = (p) => Object.fromEntries(Object.entries(p).map(([k, v]) => [k, Array.isArray(v) ? v.slice() : v]));

/** Eyes that blink and a mouth that moves, on any figure with a page of faces. */
export function faces(b, page, dt) {
  b.blink = (b.blink ?? Math.random() * 3) - dt; if (b.blink < -0.13) b.blink = 1.4 + Math.random() * 3.4;
  b.talk = Math.max(0, (b.talk || 0) - dt); b.jaw = (b.jaw || 0) + dt; let m = b.mood || 0; if (b.talk > 0) m = b.jaw * 7 % 1 < 0.55 ? (b.loud ? 3 : 1) : 0; else if (!m && b.blink < 0) m = 2; b.swap = m ? [[page, page, (m & 1) * 64, (m >> 1) * 64]] : [];
}

export class Puppet {
  constructor(stage, name, place, x, z, yaw = 0, o = {}) {
    const m = stage.world.bodies[o.model || name]; Object.assign(this, { puppet: true, stage, name, place, model: m, kind: 'guest', id: `p-${name}`, rig: new Rig(m, 'guest'), buf: new Float32Array(105), pos: [x, 0, z], yaw, face: yaw, have: true, down: false, speed: 0, tint: null, swap: [], extras: [], look: [0, 0], lift: null, phase: 0, goal: null, t: Math.random() * 9, girth: 0.8, snap: 9, hidden: false }, o);
    this.page = stage.world.pages[`face_${name}`]; this.rig.fix = 0; this.want = POSES[o.pose || 'stand']; this.now = copy(this.want); this.legs = 0; stage.cast.push(this); this.pose(0);
  }
  get floor() { return this.lift ?? this.stage.ground.at(this.pos[0], this.pos[2]); }
  /** Where the mouth is, for sound and cameras. */
  get mouth() { return this.rig.head; }
  set(p, now = false) { this.want = typeof p === 'string' ? POSES[p] : pose(p); if (now) this.now = copy(this.want); return this; }
  at(x, z, yaw = this.yaw, lift = null) { this.pos = [x, 0, z]; this.yaw = this.face = yaw; this.goal = null; this.speed = 0; this.lift = lift; return this; }
  /** Walks there (over 2.2 m/s: runs). Gives something a script can wait for. */
  to(x, z, speed = 1.3, yaw = null) { this.goal = { x, z, speed, yaw }; const g = this.goal, f = () => this.goal !== g; f.end = () => { this.at(x, z, yaw ?? Math.atan2(x - this.pos[0], z - this.pos[2]), this.lift); }; return f; }
  /** Carried along from outside (the race): it runs as fast as it is moved. */
  drive(x, z, dt) { const dx = x - this.pos[0], dz = z - this.pos[2], v = Math.hypot(dx, dz) / Math.max(dt, 0.001); this.pos[0] = x; this.pos[2] = z; this.speed += (Math.min(v, 5) - this.speed) * Math.min(1, dt * 8); if (v > 0.5) this.face = Math.atan2(dx, dz); this.driven = 2; }
  say(seconds, loud) { this.talk = seconds; this.loud = loud; }

  pose(dt) {
    this.t += dt; const G = this.goal, n = this.now, w = this.want;
    if (G) { const dx = G.x - this.pos[0], dz = G.z - this.pos[2], d = Math.hypot(dx, dz), s = G.speed * dt; if (d <= s) { this.pos[0] = G.x; this.pos[2] = G.z; this.goal = null; this.speed = 0; if (G.yaw !== null) this.face = G.yaw; } else { this.pos[0] += dx / d * s; this.pos[2] += dz / d * s; this.face = Math.atan2(dx, dz); this.speed = G.speed; } } else if (this.driven) this.driven--; else this.speed = 0;
    this.yaw += wrap(this.face - this.yaw) * Math.min(1, dt * 11);
    const k = dt ? 1 - Math.exp(-dt * this.snap) : 1; n.y += (w.y - n.y) * k; for (const q of KEYS) for (let i = 0; i < w[q].length; i++) if (w[q][i] === null || n[q][i] === null) n[q][i] = w[q][i]; else n[q][i] += (w[q][i] - n[q][i]) * k;
    // legs that walk or run: few pictures of it, big movements
    const v = this.speed, run = v > 2.2, tall = this.rig.tall || 1; this.legs += ((v > 0.15 ? 1 : 0) - this.legs) * Math.min(1, dt * 12); let P = n, hop = 0;
    if (this.legs > 0.02) {
      this.phase += v * dt * 2 * PI / ((run ? 2.5 : 1.35) * tall); const ph = Math.floor(this.phase * 2.6) / 2.6, a = this.legs, S = Math.sin(ph), C = Math.cos(ph), A = run ? 1.0 : 0.48, mix = (x, y) => x + (y - x) * a; P = copy(n); P.y = mix(n.y, 0.9);
      const leg = (s, c, q) => [mix(q[0], A * s + (run ? 0.25 : 0)), mix(q[1], 0.03), mix(q[2], (run ? 0.35 : 0.08) + (run ? 1.35 : 0.75) * Math.max(0, c)), run ? -0.15 * a : mix(0, -0.12 * s)]; P.r = leg(S, C, n.r); P.l = leg(-S, -C, n.l);
      if (run) { P.R = [mix(n.R[0], -1.05 * S + 0.1), mix(n.R[1], 0.16), 0, mix(n.R[3], 1.5)]; P.L = [mix(n.L[0], 1.05 * S + 0.1), mix(n.L[1], 0.16), 0, mix(n.L[3], 1.5)]; P.chest = [mix(n.chest[0], 0.2), 0.22 * S * a, 0]; P.hip = [0.1 * a, -0.12 * S * a, 0.05 * C * a]; hop = Math.abs(C) * 0.09 * a * tall; }
      else if (!this.busyhands) { P.R = [mix(n.R[0], -0.5 * S), n.R[1], 0, n.R[3]]; P.L = [mix(n.L[0], 0.5 * S), n.L[1], 0, n.L[3]]; P.chest = [n.chest[0], 0.1 * S * a, 0]; }
      const step = Math.floor(this.phase / PI); if (step !== this.lastStep) { this.lastStep = step; if (v > 0.3) this.onstep?.(step & 1); }
    }
    const br = Math.sin(this.t * 1.7) * 0.018, q0 = qmul(Y(this.yaw), turn(P.hip)), q1 = qmul(q0, turn([P.chest[0] + br, P.chest[1], P.chest[2]])), nod = this.talk > 0 ? Math.sin(this.t * 13) * 0.045 : 0, q2 = qmul(q1, turn([P.head[0] + this.look[1] + nod, P.head[1] + this.look[0], P.head[2]]));
    const arm = (a, s) => { const u = qmul(q1, qmul(qmul(X(-a[0]), Z(s * (PI / 2 - a[1]))), X(a[2]))), f = qmul(u, Y(s * a[3])); return [u, f, f]; }, leg = (a, s) => { const u = qmul(q0, qmul(Z(-s * a[1]), X(-a[0]))), f = qmul(u, X(a[2])); return [u, f, qmul(f, X(a[3] ?? a[0] - a[2] - P.hip[0]))]; };
    const Q = [q0, q1, q2, ...arm(P.R, 1), ...arm(P.L, -1), ...leg(P.r, 1), ...leg(P.l, -1)], b = this.buf, fl = this.floor + hop; Q.forEach((q, i) => { b.set(this.pos, i * 7); b.set(qmul(q, BACK), i * 7 + 3); }); b[1] = fl + P.y * 0.9739 * (run ? 1 : 1); this.pos[1] = fl;
    this.rig.pose(b, 0, dt, true, this.sits ? fl - 9 : fl); if (this.sits) this.seat(fl); this.after?.(this); if (this.page !== undefined) faces(this, this.page, dt);
  }
  /** Sitting on something: `sits` is how high the hips are over the floor; the feet hang where they like. */
  seat(fl) { const B = this.rig.bones, dy = fl + this.sits - B[13]; for (let i = 0; i < 15; i++) B[i * 16 + 13] += dy; this.rig.head = [this.rig.head[0], this.rig.head[1] + dy, this.rig.head[2]]; }
  // The same calls a simulated body has, so the game can go on without the simulation.
  go(speed, yaw, dt) { this.goal = null; this.speed += (Math.min(speed, 3.3) - this.speed) * Math.min(1, dt * 7); if (this.speed < 0.05) this.speed = 0; this.driven = 2; this.face = yaw; const p = this.stage.ground.walk(this.pos.slice(), this.pos[0] + Math.sin(this.yaw) * this.speed * dt, this.pos[2] + Math.cos(this.yaw) * this.speed * dt, 0.3); this.pos[0] = p[0]; this.pos[2] = p[2]; }
  place_(x, z, yaw) { this.at(x, z, yaw); }
}
export const near = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
export { clamp };

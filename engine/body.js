// One physical character: a trained controller in a simulated body (physics/) with a PS1 figure on it: steering, ground and walls.
import { OFF_DOWN, OFF_UP, OFF_VEL, STRIDE } from './physics/physics.js';
import { Rig, heading } from './rig.js';
import { axis, clamp, qmul, wrap } from './math.js';

const RADIUS = { mascot: 0.45, guest: 0.36 };

export class Body {
  constructor(phys, ground, model, kind, pos, yaw, opt = {}) {
    this.phys = phys; this.ground = ground; this.model = model; this.kind = kind; this.rig = new Rig(model, kind); this.swap = opt.swap || []; this.fixed = opt.fixed || null; this.hero = !!opt.hero;
    this.buf = new Float32Array(STRIDE); this.have = false; this.pos = [pos[0], ground.at(pos[0], pos[2]), pos[2]]; this.yaw = yaw; this.speed = 0; this.down = false; this.floor = this.pos[1];
    this.sent = [-1, 0]; this.wallT = 0; this.slow = 0; this.kick = 0; this.moveT = 0; this.off = 0; this.sentFloor = this.pos[1]; this.plane = null; this.sx = this.sz = 0; this.tx = this.tz = 0; this.held = false; this.sureT = 0; this.isSteady = false;
    this.id = phys.spawn(kind, { pos: this.pos, yaw, hero: this.hero });
  }

  /** Take this frame's bodies from the physics, keep out of the walls, tell it the ground. */
  read(state, dt) {
    const r = state.row(this.id); if (r < 0) return; const o = r * STRIDE, b = this.buf; for (let i = 0; i < STRIDE; i++) b[i] = state.data[o + i];
    if (this.jump > 0) { if (Math.hypot(b[0] - this.pos[0], b[2] - this.pos[2]) > 3) { this.jump -= dt; return; } this.jump = 0; } this.have = true; this.down = b[OFF_DOWN] > 0 || b[OFF_UP] > 0; this.yaw = heading(b); this.speed = Math.hypot(b[OFF_VEL], b[OFF_VEL + 2]); const x = b[0], z = b[2];
    if (this.fixed) { this.pos[0] = x; this.pos[2] = z; return; }
    const R = RADIUS[this.kind], safe = this.ground.walk(this.pos.slice(), x, z, R), err = Math.hypot(safe[0] - x, safe[2] - z);
    if ((this.wallT -= dt) <= 0) { // the edge a little ahead of the body: the physics stops it there
      this.wallT = 1 / 30; const tx = x + b[OFF_VEL] * 0.2, tz = z + b[OFF_VEL + 2] * 0.2, e = this.ground.walk(safe.slice(), tx, tz, R), ex = e[0] - tx, ez = e[2] - tz, l = Math.hypot(ex, ez);
      if (l > 0.03) { this.phys.wall(this.id, e[0], e[2], ex / l, ez / l, this.kind === 'guest' ? R : 0); this.walled = true; } else if (this.walled) { this.phys.wall(this.id, null); this.walled = false; }
    }
    this.pos = safe;
    if (err > 0.9 && (this.off += dt) > 0.5) { this.phys.teleport(this.id, safe, this.yaw); this.off = 0; } else if (err <= 0.9) this.off = 0;
    this.lay(safe[1], x, z);
    if (this.moveT > 0) { this.moveT -= dt; if (this.down) this.moveT = 0; }
  }

  /** Somewhere else at once. */
  place(x, z, yaw) { this.pos = [x, this.ground.at(x, z), z]; this.jump = 2; this.have = false; this.phys.reset(this.id, this.pos, yaw); this.sentFloor = 1e9; this.plane = null; this.sent = [-1, 0]; this.lay(this.pos[1], x, z); }
  wear(model) { this.model = model; this.rig = new Rig(model, this.kind); }

  lay(h, x, z) {
    this.floor = h;
    if (!this.phys.slopes[this.kind]) { if (Math.abs(h - this.sentFloor) > 0.01) { this.phys.setGround(this.id, h); this.sentFloor = h; } return; }
    const rise = (a, b) => clamp((a - b) / 0.6, -0.1, 0.1), at = this.ground.at, p = this.plane; // a tenth is the steepest they have learnt
    const u = rise(at(x + 0.3, z), at(x - 0.3, z)), s = rise(at(x, z + 0.3), at(x, z - 0.3));
    if (p && Math.abs(h - (p.h + p.u * (x - p.x) + p.s * (z - p.z))) < 0.01 && Math.abs(s - p.s) + Math.abs(u - p.u) < 0.01) return;
    this.phys.setGround(this.id, h, x, z, u, s); this.plane = { h, x, z, u, s };
  }

  /** Walk that fast that way (m/s, yaw). Nought: stand, facing it. */
  go(speed, yaw, dt) {
    if (this.moveT > 0) { if (speed > 0.3) this.act(null); else return; }
    if (speed > 0.6 && !this.down && this.speed < 0.45) this.slow += dt; else this.slow = 0; // now and then one starts with a shuffle: a short hurry cures it
    if (this.slow > 0.9) { this.kick = 0.35; this.slow = 0; } if (this.kick > 0) { this.kick -= dt; speed = 2.6; }
    if (Math.abs(speed - this.sent[0]) < 0.04 && Math.abs(wrap(yaw - this.sent[1])) < 0.03) return;
    this.phys.command(this.id, { speed, yaw }); this.sent = [speed, yaw];
  }

  /** A whole-body move from motion capture, done by the body itself: wave, bow, laugh, cheer, dance, sway. Its seconds, or 0. */
  act(what) {
    if (!what) { this.phys.move(this.id, null); this.moveT = 0; return 0; }
    const fit = (this.phys.moves[this.kind] || []).filter((m) => m.as === what && m.name !== this.last); if (!fit.length || this.down || this.speed > 0.7) return 0;
    const m = fit[Math.floor(Math.random() * fit.length)]; this.phys.move(this.id, m.name); this.last = m.name; return this.moveT = m.seconds;
  }

  /** Arms round somebody: `ahead` 0 out to the sides .. 1.57 straight ahead, `sink` how far they point down, elbows bent. */
  arms(a, sink = 0.2, bend = 0.8) {
    if (a === null) { this.phys.arms(this.id, null); return; } const out = [];
    for (const s of [1, -1]) { const q = qmul(axis(0, 1, 0, sink), axis(0, 0, 1, s * a)), l = Math.hypot(q[0], q[1], q[2]) || 1e-6, w = 2 * Math.atan2(l, q[3]) / l; out.push(q[0] * w, q[1] * w, q[2] * w, s * bend); }
    this.phys.arms(this.id, out);
  }

  /** Kept from falling: while held, while waving or dancing and a moment after (as in the park). */
  sure(dt) { this.sureT = this.moveT > 0 ? 1 : this.sureT - dt; const on = this.held || (this.sureT > 0 && !this.down); if (on !== this.isSteady) { this.isSteady = on; this.phys.steady(this.id, on); } }

  /** Drawn a little off from where the body is (tx, tz): simulated bodies cannot stand as near as a hug is. */
  pose(dt) { const k = Math.min(1, dt * 4), b = this.buf; this.sx += (this.tx - this.sx) * k; this.sz += (this.tz - this.sz) * k; if (this.have) for (let i = 0; i < 15; i++) { b[i * 7] += this.sx; b[i * 7 + 2] += this.sz; } this.sure(dt); if (this.have) { this.rig.pose(this.buf, 0, dt, this.down, this.floor); this.after?.(this); } }
}

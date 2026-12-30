// People with somewhere to go: body.path = [[x, z], ...]. They walk it round, rest, wave, step out of each other's way, and hurry off after a fall.
import { wrap } from './math.js';

export function stroll(cast, dt, busy = () => false) {
  for (const b of cast) {
    if (!b.path || busy(b)) continue;
    b.leg ??= 0; b.rest ??= 0; b.pace ??= 1 + Math.random() * 0.35; b.scared = (b.scared || 0) - dt;
    if (b.down) { b.scared = 3; continue; }
    const w = b.path[b.leg % b.path.length], dx = w[0] - b.pos[0], dz = w[1] - b.pos[2];
    if (b.rest > 0) { b.rest -= dt; if (b.greet !== undefined && (b.greet -= dt) < 0) { b.act(['wave', 'laugh', 'sway', 'cheer'][Math.floor(Math.random() * 4)]); b.greet = undefined; } b.go(0, b.yaw, dt); continue; }
    if (Math.hypot(dx, dz) < 1.2) { b.leg = (b.leg + 1) % b.path.length; if (Math.random() < 0.5) { b.rest = 3 + Math.random() * 6; b.greet = 1.2; } continue; }
    let yaw = Math.atan2(dx, dz);
    for (const o of cast) if (o !== b) { const ex = o.pos[0] - b.pos[0], ez = o.pos[2] - b.pos[2], e = Math.hypot(ex, ez), a = wrap(Math.atan2(ex, ez) - yaw); if (e < 2 && Math.abs(a) < 0.9) yaw -= Math.sign(a || 1) * (2 - e) * 0.6; }
    b.go(b.scared > 0 ? 2.1 : b.pace, yaw, dt);
  }
}

// Where one can walk, all of it from data/world.json (tools/world.py writes it):
//   areas   the outer edge: { x0, x1, z0, z1 } or { x, z, r }. Together they are the walkable place; let neighbours overlap by a metre or more.
//   floors  how high: { x0, x1, z0, z1, y, sx, sz }, y at x0, z0 and its rise a metre each way. The highest one counts, 0 where there is none.
//   solid   what stands in it: ['c', x, z, radius] or ['b', x, z, half width, half depth, yaw]
export function createGround(world) {
  const areas = world.areas, floors = world.floors || [];
  const solid = world.solid.map((s) => (s[0] === 'c' ? { r: s[3], x: s[1], z: s[2] } : { x: s[1], z: s[2], w: s[3], d: s[4], c: Math.cos(s[5]), s: Math.sin(s[5]) }));

  /** The nearest place inside any area, r from its edge. */
  function clampIn(p, r) {
    let best = null, bd = Infinity;
    for (const a of areas) {
      let x, z;
      if (a.r) { const dx = p[0] - a.x, dz = p[2] - a.z, d = Math.hypot(dx, dz), k = d > a.r - r ? (a.r - r) / d : 1; x = a.x + dx * k; z = a.z + dz * k; }
      else { x = Math.max(a.x0 + r, Math.min(a.x1 - r, p[0])); z = Math.max(a.z0 + r, Math.min(a.z1 - r, p[2])); }
      const d = Math.hypot(x - p[0], z - p[2]); if (d < 1e-9) return; if (d < bd) { bd = d; best = [x, z]; }
    }
    if (best) { p[0] = best[0]; p[2] = best[1]; }
  }

  const g = {
    solid, // a game may push { x, z, r } of its own, and move or take them out again
    at(x, z) {
      let y = -Infinity;
      for (const f of floors) if (x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1) y = Math.max(y, f.y + (f.sx || 0) * (x - f.x0) + (f.sz || 0) * (z - f.z0));
      return y === -Infinity ? 0 : y;
    },
    /** Pushes p out of whatever it is in. */
    collide(p, r) {
      for (let k = 0; k < 3; k++) {
        let hit = false;
        for (const o of solid) {
          const dx = p[0] - o.x, dz = p[2] - o.z;
          if (o.r) { const d = Math.hypot(dx, dz), m = o.r + r; if (d < m) { const f = m / (d || 1e-6); p[0] = o.x + dx * f; p[2] = o.z + dz * f; hit = true; } continue; }
          let x = dx * o.c - dz * o.s, z = dx * o.s + dz * o.c; const qx = Math.max(-o.w, Math.min(o.w, x)), qz = Math.max(-o.d, Math.min(o.d, z)), ex = x - qx, ez = z - qz, d = Math.hypot(ex, ez);
          if (d >= r) continue;
          if (d > 1e-5) { x = qx + ex / d * r; z = qz + ez / d * r; } else if (o.w - Math.abs(x) < o.d - Math.abs(z)) x = Math.sign(x || 1) * (o.w + r); else z = Math.sign(z || 1) * (o.d + r);
          p[0] = o.x + x * o.c + z * o.s; p[2] = o.z - x * o.s + z * o.c; hit = true;
        }
        clampIn(p, r); if (!hit) break;
      }
      return p;
    },
    /** Walks p towards x, z in steps, sliding along what is in the way. */
    walk(p, x, z, r) { const dx = x - p[0], dz = z - p[2], n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.18)); for (let i = 0; i < n; i++) { p[0] += dx / n; p[2] += dz / n; g.collide(p, r); } p[1] = g.at(p[0], p[2]); return p; },
    free(x, z, r) { const p = g.collide([x, 0, z], r); return Math.abs(p[0] - x) + Math.abs(p[2] - z) < 1e-3; },
  };
  return g;
}

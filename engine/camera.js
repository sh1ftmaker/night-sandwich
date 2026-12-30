// Behind the player on a boom, never inside a wall. Set cam.shot = () => ({ eye, at }) to frame something else; null gives it back.
import { clamp, lookAt } from './math.js';

export function createCamera(stage) {
  const { pad, ground } = stage;
  const cam = {
    yaw: Math.PI, tilt: 0.16, far: 3.5, max: 4.5, roof: Infinity, at: [0, 1.5, 0], eye: [0, 2, 4], shot: null, view: lookAt([0, 2, 4], [0, 1.5, 0]),
    /** At once behind somebody. */
    behind(b) { const p = b.pos; cam.yaw = b.yaw; cam.at = [p[0], p[1] + 1.6, p[2]]; cam.eye = [p[0] - Math.sin(cam.yaw) * 5, p[1] + 2.8, p[2] - Math.cos(cam.yaw) * 5]; },
    follow(b, dt) {
      let want, at;
      if (cam.shot) ({ at, eye: want } = cam.shot());
      else {
        cam.yaw += pad.look + pad.turn * dt * 2.2; cam.tilt = clamp(cam.tilt + pad.tilt, -0.25, 0.9); cam.far = clamp(cam.far * pad.zoom, 1.1, cam.max);
        if (Math.abs(pad.x) > 0.3 && pad.device !== 'touch' && !pad.look && !pad.turn) cam.yaw -= pad.x * dt * 0.75;
        const p = b.pos, h = b.have ? b.buf[1] - b.floor : 1; at = [p[0], p[1] + 0.55 + clamp(h, 0.3, 1.05) * 0.95, p[2]];
        const c = Math.cos(cam.tilt) * cam.far, q = ground.walk([p[0], 0, p[2]], p[0] - Math.sin(cam.yaw) * c, p[2] - Math.cos(cam.yaw) * c, 0.3);
        want = [q[0], Math.min(cam.roof, Math.max(ground.at(q[0], q[2]) + 0.35, at[1] + (Math.sin(cam.tilt) * cam.far + 0.3) * clamp(Math.hypot(q[0] - p[0], q[2] - p[2]) / Math.max(c, 0.1), 0.3, 1))), q[2]];   // a short boom is a low one
      }
      const k = 1 - Math.exp(-dt * (cam.shot ? 5 : 9)); for (let i = 0; i < 3; i++) { cam.at[i] += (at[i] - cam.at[i]) * k; cam.eye[i] += (want[i] - cam.eye[i]) * k; }
      cam.view = lookAt(cam.eye, cam.at);
    },
    /** Two people from whichever side has more room. */
    pair(a, b, back = 2.8, up = 0.4) {
      const yaw = Math.atan2(b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]), mid = () => [(a.pos[0] + b.pos[0]) / 2, 0, (a.pos[2] + b.pos[2]) / 2], l = back * (stage.lay.tall ? 1.5 : 1);
      const from = (m, s) => ground.walk(m.slice(), m[0] + Math.cos(yaw) * s * l - Math.sin(yaw) * 0.9, m[2] - Math.sin(yaw) * s * l - Math.cos(yaw) * 0.9, 0.3);
      let best = 1, room = -1; for (const s of [1, -1]) { const m = mid(), q = from(m, s), r = Math.hypot(q[0] - m[0], q[2] - m[2]); if (r > room + 0.2) { room = r; best = s; } }
      return () => { const m = mid(), q = from(m, best), y = ground.at(m[0], m[2]); return { at: [m[0], y + 1.4, m[2]], eye: [q[0], y + 1.4 + up, q[2]] }; };
    },
  };
  return cam;
}

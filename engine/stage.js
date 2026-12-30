// Everything a game stands on: picture, sound, pad, ground, camera, and the people, who are simulated bodies (body.js, physics/).
//   const stage = await createStage({ canvas, data, songs, key })
//   await stage.people({ max: 12, kinds: ['guest', 'mascot'] })          loads the physics; 'guest' alone loads less
//   const b = stage.add('hero', 'guest', [x, z], yaw, { hero: true })    a model from data/world.json, or one from stage.figure('id')
//   stage.props.push({ part, p, q, s, extras })                           a thing: a model from data/world.json that follows no body
//   a prop's flush: 1 when it lies against a wall or a table (a shut door, a coin), so the two do not flicker
//   stage.place = 2; stage.mirror = { y, share }                          only that place is drawn; its wet floors (t['wet'] in the builder) mirror it
//   stage.run({ update(dt), paint() })                                    30 pictures a second: update the game, then draw menus with stage.ui
import { BONES, createGL } from './gl.js';
import { createScene } from './scene.js';
import { createGround } from './ground.js';
import { createUI } from './ui.js';
import { createInput } from './input.js';
import { createSound } from './sound.js';
import { createCamera } from './camera.js';
import { Body } from './body.js';
import { axis, compose, lookAt } from './math.js';
import { createPhysics } from './physics/physics.js';

export async function createStage({ canvas, data, songs = {}, key = 'ps1-base' }) {
  const get = (f, k) => fetch(new URL(f, data)).then((r) => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r[k](); });
  const [pages, mesh, world] = await Promise.all([get('pages.bin', 'arrayBuffer'), get('mesh.bin', 'arrayBuffer'), get('world.json', 'json')]);
  let save = {}; try { save = JSON.parse(localStorage.getItem(key)) || {}; } catch { /* private window */ }
  const opt = save.opt = Object.assign({ tube: 1, wobble: 1, music: 7, sound: 9 }, save.opt), P = world.pages, cast = [], sparks = [], lights = {}, figures = {};
  const g = createGL(canvas, { pages, mesh }), scene = createScene(g, world), ground = createGround(world), ui = createUI(world.font, 320, 240), pad = createInput(canvas), snd = createSound(new URL('voice/', data), songs);
  const lay = { W: 320, H: 240, tall: false, top: 0, bottom: 0, thumb: 0 }, safe = document.getElementById('safe');

  // 320 x 240 lying down. Standing up (a phone) the picture fills the screen: about 240 dots wide, as tall as it takes, each dot whole pixels.
  function fit() {
    const iw = innerWidth, ih = innerHeight, dpr = Math.min(devicePixelRatio || 1, 2); let w, h, W = 320, H = 240; if (!iw || !ih) return; lay.tall = ih > iw * 1.1;
    if (lay.tall) { const n = Math.max(1, Math.round(iw * dpr / 240)); W = Math.ceil(iw * dpr / n); H = Math.ceil(ih * dpr / n); w = W * n / dpr; h = H * n / dpr; }
    else { const s = Math.min(iw / 4, ih / 3); w = s * 4; h = s * 3; const n = Math.floor(w * dpr / 320); if (n >= 2 && n * 320 > w * dpr * 0.86) { w = n * 320 / dpr; h = n * 240 / dpr; } }
    canvas.style.width = `${w}px`; canvas.style.height = `${h}px`; canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); if (W !== g.width || H !== g.height) g.size(W, H); if (W !== ui.w || H !== ui.h) ui.size(W, H);
    const c = getComputedStyle(safe), k = W / w; lay.W = W; lay.H = H; lay.top = lay.tall ? Math.round(parseFloat(c.paddingTop) * k) : 0; lay.bottom = lay.tall ? Math.round(parseFloat(c.paddingBottom) * k) : 0; lay.thumb = Math.round(150 * k); // thumb: what stands in the middle keeps clear of the stick
  }
  let settle = 0; const refit = () => { fit(); clearTimeout(settle); settle = setTimeout(fit, 350); }; addEventListener('resize', refit); addEventListener('orientationchange', refit); fit();

  let game = null, last = 0, drawn = 0;
  const stage = {
    g, ui, pad, snd, scene, ground, world, lay, cast, opt, save, phys: null, props: [], place: null, indoor: false, mirror: null, inset: null, time: 0, fps: 30, portrait: null, fade: 1,
    keep() { try { localStorage.setItem(key, JSON.stringify(save)); } catch { /* private window */ } },
    /** The settings take effect. */
    apply() { g.tube = opt.tube; g.snap = opt.wobble; g.warp = opt.wobble ? 1 : 0; snd.volume('music', opt.music / 10); snd.volume('sound', opt.sound / 10); },
    async people({ max = 12, kinds = ['guest', 'mascot'] } = {}) { stage.phys = await createPhysics({ maxBodies: max, kinds }); stage.phys.loadMoves(); },
    /** tint: [r, g, b] over the whole figure. swap: up to two [page, page instead, texels x, y], by page name: other clothes, another face. */
    add(model, kind, [x, z], yaw = 0, { swap = [], tint = null, ...o } = {}) {
      const m = typeof model === 'string' ? world.bodies[model] : model; if (!m) throw new Error(`no model called ${model}`); const n = (v) => (typeof v === 'string' ? P[v] : v);
      const b = new Body(stage.phys, ground, m, kind, [x, 0, z], yaw, { ...o, swap: swap.map(([a, c, u = 0, v = 0]) => [n(a), n(c), u, v]) }); b.tint = tint; cast.push(b); return b;
    },
    remove(b) { const i = cast.indexOf(b); if (i < 0) return; cast.splice(i, 1); stage.phys.despawn(b.id); delete lights[b.id]; },
    /** A converted VRM: data/cast/<id>.bin (tools/vrm/cast.sh). Works on either kind of body. */
    figure: (id) => (figures[id] ||= get(`cast/${id}.bin`, 'arrayBuffer').then((f) => g.figure(f))),
    /** Little hearts or sparks over a place. */
    sparkle(p, n = 6, kind = 'spark') { const r = (k) => (Math.random() - 0.5) * k; for (let i = 0; i < n; i++) sparks.push({ p: [p[0] + r(0.7), p[1] + 0.4 + r(0.4), p[2] + r(0.7)], v: [r(0.8), 0.7 + Math.random() * 0.7, r(0.8)], t: 0, life: 1 + Math.random() * 0.6, kind }); },
    run(what) { game = what; last = drawn = performance.now(); requestAnimationFrame(frame); },
  };
  const cam = stage.cam = createCamera(stage); stage.apply();

  function frame(now) {
    requestAnimationFrame(frame); if (now - drawn < 1000 / 30 - 4) return;
    stage.fps += (1000 / Math.max(now - drawn, 1) - stage.fps) * 0.05; drawn = now; const dt = Math.min(0.1, (now - last) / 1000); last = now;
    stage.time += dt; pad.poll(); ui.clear();
    try {
      const st = stage.phys?.frame(now); if (st) for (const b of cast) if (!b.puppet) b.read(st, dt);
      stage.portrait = null; game.update(dt); for (const b of cast) if (st || b.puppet) b.pose(dt);
      for (let i = sparks.length; i--;) { const s = sparks[i]; s.t += dt; for (let k = 0; k < 3; k++) s.p[k] += s.v[k] * dt; if (s.t > s.life) sparks.splice(i, 1); }
      game.paint?.(); draw();
    } finally { pad.end(); }
  }
  function draw() {
    const v = cam.view; g.fade = stage.fade; g.begin(v, { fov: (v.fov || 0.96) * (lay.tall ? 1.25 : 1), near: v.near || 0.15, fog: world.sky.fog, fogColor: world.sky.fogColor }); if (!stage.indoor) scene.sky(v);
    const here = (o) => stage.place === null || typeof o.place !== 'number' || o.place === stage.place, all = world.chunks.filter(here), dry = all.filter((c) => !c.wet), wet = all.filter((c) => c.wet), M = stage.mirror;
    g.scroll(P.water, Math.floor(stage.time * 40) % 128); if (M) { g.mirror(M.y); g.world(dry); figures3d(v, here); g.mirror(null); g.scroll(P.water, Math.floor(stage.time * 40) % 128); g.world(wet, M.share); } else g.world(wet); g.world(dry); g.scroll(-9, 0); figures3d(v, here);
    for (const b of cast) if (b.have && !b.hidden && here(b) && !b.noShadow) scene.shadow(b.buf, b.floor, (b.kind === 'mascot' ? 0.75 : 0.5) * (b.girth || 1)); g.flush('take');
    game.draw?.(g, v);
    if (here({ place: stage.halos ?? undefined })) scene.halos(v, stage.time); for (const s of sparks) { const k = 1 - s.t / s.life, h = s.kind === 'heart'; g.sprite(s.p, 0.11, h ? [65, 65, 127, 127] : [1, 65, 63, 127], P.fx, h ? [k * 1.1, k * 0.5, k * 0.8] : [k * 1.4, k * 1.3, k]); } g.flush('add');
    const f = stage.portrait; if (f?.body.have) {
      const h = f.body.rig, y = h.yaw + 0.25, p = h.head, L = lights[f.body.id] || scene.lightAt(f.body.pos), far = f.body.kind === 'mascot' ? 1.9 : 1.6;
      g.begin(lookAt([p[0] + Math.sin(y) * far, p[1] + 0.05, p[2] + Math.cos(y) * far], [p[0], p[1], p[2]]), { box: f.box, fov: 0.5, near: 0.4, fog: [999, 0, 0], clear: [0.2, 0.08, 0.3] }); g.body(f.body.model, h.bones, { amb: [0.82, 0.76, 0.86], dir: L.dir, col: L.col.map((x) => x * 0.4) }, f.body.swap);
    }
    const I = stage.inset; if (I) { // a thing by itself in a little window: { part, box, turn, far, clear }
      const w = g.gain; g.gain = [1, 1, 1]; g.begin(lookAt([0, I.far * 0.42, I.far], [0, I.y || 0, 0]), { box: I.box, fov: 0.5, near: 0.05, fog: [999, 0, 0], clear: I.clear || [0.05, 0.06, 0.13] }); compose(still, 0, [0, 0, 0], axis(0, 1, 0, I.turn)); g.body(I.part, still, { amb: [0.85, 0.85, 0.9], dir: [0.4, 0.7, 0.6, 0, 1, 0, 0, 1, 0], col: [0.5, 0.45, 0.4, 0, 0, 0, 0, 0, 0] }); g.gain = w;
    }
    g.ui(ui.canvas); g.present();
  }
  const still = new Float32Array(BONES * 16), one = [0, 0, 0, 1];
  function figures3d(v, here) {
    for (const o of stage.props) if (!o.hidden && here(o)) {
      const p = o.p, r = o.r || 1.6; if (!g.sees([p[0] - r, p[1] - r, p[2] - r], [p[0] + r, p[1] + r, p[2] + r])) continue; const m = o.m ||= new Float32Array(BONES * 16); compose(m, 0, p, o.q || one); if (o.s && o.s !== 1) for (let i = 0; i < 11; i++) if (i % 4 < 3) m[i] *= o.s;
      o.light = scene.lightAt([p[0], p[1] - 1, p[2]], o.light, o.tint); g.body(o.part, m, o.light, o.swap || [], o.flush);
    }
    for (const b of cast) if (b.have && !b.hidden && here(b)) {
      const p = b.pos, r = 1.2; if (Math.hypot(p[0] - v.eye[0], p[2] - v.eye[2]) > 46 || !g.sees([p[0] - r, p[1] - 0.2, p[2] - r], [p[0] + r, p[1] + 2.6, p[2] + r])) continue;
      lights[b.id] = scene.lightAt(p, lights[b.id], b.tint); g.body(b.model, b.rig.bones, lights[b.id], b.swap); for (const x of b.extras || []) g.body(x, b.rig.bones, lights[b.id], [], 1); // extras: what is held or worn, built on the same bones
    }
  }
  document.addEventListener('visibilitychange', () => snd.pause(document.hidden));
  return stage;
}

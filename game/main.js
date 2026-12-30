// NIGHT SANDWICH: the loop round the story. What is said and shown is in story.js, the places are built by level.py, the people by people.py.
// Address options: ?at=lobby street race won mart sandwich end credits (home: the opening) starts there, ?look shows numbers, ?touch=1 thumbs, ?nophysics lets a puppet play you.
import { createStage } from '../engine/stage.js';
import { createMenu, settings } from '../engine/menu.js';
import { axis, clamp, ease, lookAt, qmul, wrap } from '../engine/math.js';
import { Puppet, faces } from './puppet.js';
import { createWeather } from './weather.js';
import { createSounds } from './sounds.js';
import { SONGS } from './songs.js';
import { COLOR, HALL, KITCHEN, LOBBY, MART, STREET, createStory } from './story.js';

const ask = new URLSearchParams(location.search), stage = await createStage({ canvas: document.getElementById('tv'), data: new URL('../data/', import.meta.url), songs: SONGS, key: 'night-sandwich' });
const { pad, ui, snd, cam, lay, world, ground, g } = stage, X = world.X, P = world.pages, A = {}, T = {}, flags = {}, audio = createSounds(snd), wx = createWeather(stage);
let screen = 'load', since = 0, hero = null, menu = null, failed = '', ready = false, goal = null, bars = 0, wide = false, line = null, bark = null, item = null, page = null, timers = [], aim = null, foot = null, slowTime = 0, saved = null, brightness = 1, fader = null, walkTo = null, reachAt = null, reachK = 0, solidN = ground.solid.length, downFor = 0, hint = 0;

// ---- everybody and everything
for (const [n, p, x, z, yaw, o] of [['you', HALL, 0, 0, 0, { hidden: true }], ['bell', HALL, 0, 0, 0, { extras: ['glasses'] }], ['dennis', HALL, 0, 0, 0, {}], ['rick', STREET, 2, -12, 0, { girth: 1.1 }], ['terry', STREET, 2, -14, 0, {}], ['paul', STREET, 5, -13, 0, { girth: 0.6 }], ['graham', STREET, 7, -46, 0, {}], ['mel', MART, 4, 2, 0, {}]]) A[n] = new Puppet(stage, n, p, X[p] + x, z, yaw, { ...o, extras: (o.extras || []).map((k) => world.bodies[k]) });
const thing = (key, place, part = key) => { stage.props.push(T[key] = { part: world.bodies[part], place, p: [0, 0, 0], q: [0, 0, 0, 1], s: 1, hidden: true }); };
for (const k of ['lift_l', 'lift_r', 'button', 'door_b', 'ladder', 'finger']) thing(k, HALL); for (const k of ['fridge_home', 'cupboard', 'moth']) thing(k, KITCHEN); thing('bucket', LOBBY); thing('cat', LOBBY); thing('cat_head', LOBBY); for (const k of ['butter', 'bottle', 'cowboy', 'chair', 'chalk', 'smokes', 'sock', 'strap']) thing(k, STREET); thing('chalk2', STREET, 'chalk'); thing('flop', STREET, 'flipflop'); for (const k of ['hotdog', 'sandwich', 'fridgedoor', 'grab', 'coins', 'coin', 'note']) thing(k, MART);

for (const k of ['lift_l', 'lift_r', 'button', 'door_b', 'fridge_home', 'cupboard', 'fridgedoor', 'coins', 'coin', 'note', 'chalk', 'chalk2']) T[k].flush = 2;

const AIR = [{ indoor: true, fog: [14, 1 / 60, 0.5], fogColor: [0.06, 0.06, 0.06], ambient: [0.5, 0.52, 0.48], roof: 2.45, max: 2.7 }, { indoor: true, fog: [30, 1 / 90, 0.3], fogColor: [0.1, 0.08, 0.06], ambient: [0.6, 0.54, 0.46], roof: 2.8, max: 3.2, mirror: { y: 0, share: 0.82 } }, { indoor: false, fog: [9, 1 / 72, 0.93], fogColor: [0.115, 0.115, 0.19], ambient: [0.46, 0.5, 0.68], roof: Infinity, max: 4.2, mirror: { y: 0.03, share: 0.6 } }, { indoor: true, fog: [40, 1 / 90, 0.2], fogColor: [0.8, 0.85, 0.85], ambient: [0.92, 0.95, 0.94], gain: 0.74, roof: 2.75, max: 3.2, mirror: { y: 0, share: 0.74 } }, { indoor: true, fog: [14, 1 / 60, 0.4], fogColor: [0.06, 0.05, 0.05], ambient: [0.62, 0.58, 0.5], roof: 2.4, max: 2.7 }];
const K = world.sky, light = (k = 1) => { g.gain = Array(3).fill(k * (AIR[stage.place]?.gain || 1)); }, setAir = (a) => { a.fog.forEach((v, i) => { K.fog[i] = v; }); K.fogColor = a.fogColor; K.ambient = a.ambient; };

// ---- what the story may ask for
const G = {
  stage, snd, A, T, X, wx, audio, flags, skip: false, shake: 0, slow: 1, black: false, lens: 0, beam: 0, flick: 0, credits: 0, catmood: 0,
  get hero() { return hero; }, me: () => (A.you.hidden && hero ? hero : A.you),
  sfx(n, k = 1, at = null, r = 1) { if (!G.skip) snd.sound(n, k, at, at && cam.view, r); },
  tween(time, f, curve = ease) { const w = (dt, t) => { const k = Math.min(1, t / time); f(curve(k)); return k >= 1; }; w.end = () => f(1); return w; },
  /** A line. In a cutscene a subtitle that goes by itself, in play a box that waits. */
  say(who, text, o = {}) {
    let first = true; const w = (dt, t) => {
      if (first) { first = false; const b = who === 'YOU' ? G.me() : { 'MRS. BELL': A.bell, DENNIS: A.dennis, RICK: A.rick, TERRY: A.terry, 'LITTLE PAUL': A.paul, GRAHAM: A.graham, MEL: A.mel }[who]; line = { who, text, loud: o.loud, shown: 0, body: b, cut: wide, letters: text.replace(/[^a-z0-9]/gi, '').length, hold: o.time ?? 0.75 + text.length * 0.052 }; }
      const l = line; if (!l) return true; const before = Math.floor(l.shown / 3), full = l.shown >= text.length; l.shown = Math.min(text.length, l.shown + dt * (l.loud ? 52 : 32)); if (l.letters && l.shown < text.length && Math.floor(l.shown / 3) > before) { if (!o.far && !o.muffled) audio.voice(who, l.loud); else snd.sound('va', 0.18, null, null, who === 'DENNIS' ? 0.62 : 1.9); l.body.talk = 0.16; l.body.loud = l.loud; }
      if (l.cut) { if (t < l.hold) return false; line = null; return true; }
      if (pad.hit('a') || pad.hit('tap')) { if (!full) l.shown = text.length; else { line = null; snd.sound('tick', 0.25); return true; } } return false;
    }; w.end = () => { line = null; }; return w;
  },
  /** Cut to a view: { eye, at, fov }, or a function that gives one every picture. o: { to, time } drifts to another. */
  shot(v, o = {}) { aim = { f: typeof v === 'function' ? v : null, v: typeof v === 'function' ? v() : v, to: o.to, time: o.time || 1, t: 0 }; G.view(0); }, endshot() { aim = null; },
  view(dt) {
    if (!aim) return; aim.t += dt; let v = aim.f ? aim.f() : aim.v; if (aim.to) { const k = ease(aim.t / aim.time), m = (a, b) => a + (b - a) * k; v = { eye: v.eye.map((x, i) => m(x, aim.to.eye[i])), at: v.at.map((x, i) => m(x, aim.to.at[i])), fov: m(v.fov, aim.to.fov) }; }
    const s = G.shake, r = () => (Math.random() - 0.5) * 2 * s; cam.view = lookAt([v.eye[0] + r(), v.eye[1] + r(), v.eye[2] + r()], [v.at[0] + r(), v.at[1] + r(), v.at[2]]); cam.view.fov = v.fov; cam.view.near = 0.05;
  },
  /** A cutscene begins: bars, no player. And ends: the player stands there again. */
  *open() { wide = true; wx.prints.length = 0; if (hero) { if (!A.you.hidden) A.you.hidden = true; hero.hidden = true; } G.reach(null); },
  *close(x, z, yaw) { G.put(x, z, yaw); yield () => hero.have; for (const p of [A.you, A.rick, A.terry, A.paul, A.dennis]) { p.mood = 0; p.look = [0, 0]; } A.you.lift = null; G.shake = 0; G.slow = 1; G.lens = 0; G.black = false; light(); A.you.hidden = true; hero.hidden = false; aim = null; wide = false; cam.behind(hero); cam.follow(hero, 9); },
  put(x, z, yaw) { if (hero.puppet) hero.place_(x, z, yaw); else hero.place(x, z, yaw); hero.yaw = hero.faceTo = yaw; walkTo = null; },
  face(p) { const q = hero.pos; hero.faceTo = Math.atan2(p[0] - q[0], p[2] - q[2]); }, walk(x, z) { walkTo = [x, z]; },
  /** Your right hand goes there, for so many seconds; null: back. */
  reach(p, time = 1) { if (p) reachAt = { p, t: time }; else if (reachAt) reachAt.t = 0; },
  go(p) { stage.place = stage.halos = p; const a = AIR[p]; stage.indoor = a.indoor; stage.mirror = a.mirror || null; cam.roof = a.roof; cam.max = a.max; cam.far = Math.min(cam.far, a.max); if (p === STREET) cam.far = 3.6; setAir(a); light(); audio.go(p, 1); }, light, air(o) { setAir({ ...AIR[stage.place], ...o }); }, quiet(k) { audio.go(stage.place, k); },
  fade(to, time = 0.3) { let from = null; const w = (dt, t) => { from ??= brightness; brightness = from + (to - from) * Math.min(1, t / time); return t >= time; }; w.end = () => { brightness = to; }; return w; },
  after(t, f) { timers.push({ t, f }); },
  objective(text, old = null) { goal = { text, old, t: 0 }; if (!G.skip) snd.sound('scrib', 0.4); },
  *acquired(name, part, o = {}) { item = { name, part: world.bodies[part], far: o.far || 0.7, t: 0 }; if (o.sound) G.sfx(o.sound, 0.8); audio.prize(o.big); yield (dt, t) => t > (o.big ? 2.9 : 2.2) || (t > 0.7 && (pad.hit('a') || pad.hit('tap'))); item = null; },
  paper(sheets, tone = '#f6efd6') { let i = 0; page = { lines: sheets[0], tone, n: 1, of: sheets.length }; const w = (dt, t) => { if (t < 0.15 || !(pad.hit('a') || pad.hit('tap') || pad.hit('b'))) return false; snd.sound('wrap', 0.3); if (++i >= sheets.length || pad.hit('b')) { page = null; return true; } page = { ...page, lines: sheets[i], n: i + 1 }; return false; }; w.end = () => { page = null; }; return w; },
  solids(l) { ground.solid.length = solidN; for (const [x, z, r] of l) ground.solid.push({ x, z, r }); },
  cat(place, x, y, z, yaw) { Object.assign(T.cat, { place, p: [x, y, z], q: axis(0, 1, 0, yaw), hidden: false }); Object.assign(T.cat_head, { place, p: [x + Math.sin(yaw) * 0.25, y + 0.2, z + Math.cos(yaw) * 0.25], q: qmul(axis(0, 1, 0, yaw), axis(1, 0, 0, 0.18)), fwd: yaw, hidden: false }); },
  race(z) { flags.race = true; R = { z, bottle: z + 0.6, t: 0, n: 0, wait: 0, stuck: false }; }, checkpoint(k) { saved = k; flags.last = k; }, title() { go('title'); },
};
let R = { z: 0 }; const story = createStory(G), { sets, spots } = story;

// ---- one scene at a time
const run = { it: null, w: null, t: 0,
  start(f, cut) { run.it = f.call(null); run.w = null; run.t = 0; run.cut = cut; hint = cut ? 2.6 : 0; },
  update(dt) {
    if (!run.it) return; for (let n = 0; n < 4000; n++) {
      if (!run.w) { const r = run.it.next(); if (r.done) { run.it = null; G.skip = false; if (!wide) { aim = null; if (hero && hero.have) { hero.hidden = false; const q = hero.pos; if (Math.hypot(cam.at[0] - q[0], cam.at[2] - q[2]) > 3) { cam.behind(hero); cam.follow(hero, 9); } } } return; } const v = r.value; run.w = typeof v === 'number' ? (d, t) => t >= v : v; run.t = 0; }
      if (G.skip && run.w.end) { run.w.end(); run.w = null; continue; } run.t += dt; if (run.w(dt, G.skip ? 1e9 : run.t)) { run.w = null; if (!G.skip) dt = 0; } else return;
    }
  } };

// ---- walking about
const reachArm = (b) => { const r = reachAt; reachK += ((r && r.t > 0 ? 1 : 0) - reachK) * 0.25; if (reachK < 0.02 || !b.rig.src) return; const s = b.rig.src, o = b.rig.at + 8 * 7, y = b.yaw, right = [-Math.cos(y) * 0.6, -0.7, Math.sin(y) * 0.6], left = [Math.cos(y) * 0.6, -0.7, -Math.sin(y) * 0.6]; b.rig.reach([(r || reachArm).p || [0, 0, 0], [s[o], s[o + 1], s[o + 2]]], [right, left], reachK * 0.999); };
function spot() { let best = null, bd = 9; const p = hero.pos; for (const s of spots) { if (s.place !== stage.place || (s.when && !s.when())) continue; const at = typeof s.at === 'function' ? s.at() : s.at, d = Math.hypot(s.x - p[0], s.z - p[2]); if (d > s.r) continue; const off = Math.abs(wrap(Math.atan2(at[0] - p[0], at[2] - p[2]) - hero.yaw)), k = d + (off > 1.9 ? 1.1 : off * 0.35); if (k < bd) { bd = k; best = s; } } return best; }
function begin(s) { if (s.cut) run.start(s.cut, true); else run.start(s.run.bind(s), false); foot = null; }
function play(dt) {
  if (reachAt && (reachAt.t -= dt) <= 0) { if (reachK < 0.03) reachAt = null; } if (reachAt) reachArm.p = reachAt.p;
  const l = Math.hypot(pad.x, pad.y); let v = 0;
  if (run.it) { if (walkTo) { const dx = walkTo[0] - hero.pos[0], dz = walkTo[1] - hero.pos[2]; if (Math.hypot(dx, dz) > 0.3) { v = 1.5; hero.faceTo = Math.atan2(dx, dz); } else walkTo = null; } }
  else if (l > 0.2 && !hero.down) { hero.faceTo = cam.yaw + Math.atan2(-pad.x, pad.y); v = (pad.run || flags.race ? 3.4 : 1.9) * Math.min(1, l); }
  hero.go(v, hero.faceTo ?? hero.yaw, dt);
  downFor = hero.down ? downFor + dt : 0; if (downFor > 6) { G.put(hero.pos[0], hero.pos[2], hero.yaw); downFor = 0; }
  if (!run.it) {
    foot = hero.down ? null : spot(); if (foot && (pad.hit('a') || pad.hit('tap'))) { snd.sound('ok', 0.35); begin(foot); return; }
    if (stage.place === STREET && !flags.race && !flags.raced && hero.pos[2] < -16) { run.start(story.cuts.three, true); return; }
    if (flags.race && hero.pos[2] < -87.5) { run.start(story.cuts.four, true); return; }
    if (stage.place === STREET && flags.raced && hero.pos[2] < -99.9 && Math.abs(hero.pos[0]) < 1) { run.start(story.enter, false); return; }
    if (stage.place === MART && flags.paid && hero.pos[2] > 4.35 && Math.abs(hero.pos[0] - X[MART]) < 0.9 && l > 0.2) { run.start(story.cuts.six, true); return; }
    if (pad.hit('start')) menu = createMenu(stage, 'PAUSED', [{ name: 'Go on' }, ...settings(stage), { name: 'Back to the title', do: () => go('title') }]);
  }
  steps();
}
/** One foot slaps, the other pats. */
function steps() {
  const b = hero; if (!b.have || b.down) return; const L = b.rig.bones[14 * 16 + 13] - b.floor, Rr = b.rig.bones[11 * 16 + 13] - b.floor, now = L < Rr ? 1 : 0; if (b.speed < 0.35 || Math.abs(L - Rr) < 0.035 || now === b.foot) return; b.foot = now; const bare = flags.race && !now, wet = stage.place === STREET;
  snd.sound(bare ? 'pat' : 'flop', bare ? 0.75 : 0.42, null, null, 0.92 + Math.random() * 0.16); const [x, z] = wx.step(b, now, wet); if (stage.place === MART) wx.print(x, z, b.yaw, now);
}
/** The boats keep a little ahead of you, whatever you do; if you stop they go round the bend. */
function regatta(dt) {
  if (!flags.race) return; R.t += dt; const me = hero.pos[2], want = me - 6.2, v = R.z < me - 21 ? 0.12 : clamp(3.0 + (R.z - want) * 1.15, 0.9, 5); R.z = Math.max(-91, R.z - v * dt); const w = (a, b) => Math.sin(R.t * a + b) * 0.55;
  T.butter.p = [3.16 + Math.sin(R.t * 3) * 0.03, 0, R.z + w(0.8, 0)]; T.flop.hidden = false; T.flop.p = [3.22 + Math.sin(R.t * 2.3) * 0.04, 0.01, R.z - 0.35 + w(0.61, 2)]; if (Math.abs(T.flop.p[2] - T.butter.p[2]) < 0.34) T.flop.p[0] += 0.1;
  if (!R.stuck) { R.bottle = Math.min(R.bottle, Math.max(R.z + 0.75 + w(0.5, 4) * 0.5, -50.4)); if (R.bottle <= -50.35) R.stuck = 1; } else if (R.stuck === 1 && me < -58) R.stuck = 2; else if (R.stuck === 2) R.bottle = Math.max(R.bottle - 2.2 * dt, me + 6);
  T.bottle.p = [3.24, 0, R.bottle]; A.rick.drive(2.2 + Math.sin(R.t * 1.3) * 0.12, T.butter.p[2] + 0.9, dt); A.paul.drive(5.1, R.z + 2.4, dt); if (R.stuck === 1) { A.terry.goal || A.terry.at(2.35, -50.3, Math.PI / 2); A.terry.set('crouch'); } else { A.terry.set('stand'); A.terry.drive(1.7, R.bottle + (R.stuck ? 1.2 : 2.0), dt); }
  A.rick.mood = 0; const b = story.barks[R.n]; if ((R.wait -= dt) < 0 && b && R.z < b[0] && !line) { R.n++; R.wait = 1.9; bark = { who: b[1], text: b[2], t: 1.75 }; const q = b[1] === 'RICK' ? A.rick : b[1] === 'TERRY' ? A.terry : A.paul; q.say(0.9, true); for (let i = 0; i < 4; i++) G.after(i * 0.1, () => audio.voice(b[1], true)); }
}

function go(s) {
  screen = s; since = stage.time; run.it = run.w = null; G.skip = false; line = bark = item = page = aim = menu = goal = null; wide = false; timers = []; Object.assign(G, { shake: 0, slow: 1, black: false, lens: 0, beam: 0, flick: 0, credits: 0, catmood: 0 }); g.gain = [1, 1, 1]; brightness = 1; wx.heavy = 1; wx.drop = null; wx.prints.length = 0;
  if (s === 'title') { for (const k in flags) delete flags[k]; for (const p of Object.values(A)) { p.hidden = false; p.mood = 0; p.look = [0, 0]; p.lift = null; p.busyhands = false; } A.you.hidden = true; if (hero) hero.hidden = true; for (const k in T) T[k].hidden = true; sets.regatta(); flags.bob = true; pan.n = -1; tour(); snd.music('home'); }
}
// Behind the title: slow pans through the five places. [what is set up, from, to, brightness]
const PANS = [
  [() => { G.go(KITCHEN); for (const [k, p] of [['fridge_home', [-1.98, 0.1, -1.05]], ['cupboard', [-0.95, 1.42, -1.4]]]) Object.assign(T[k], { hidden: false, p: [X[KITCHEN] + p[0], p[1], p[2]], q: [0, 0, 0, 1], s: 1 }); }, { eye: [1.9, 1.75, 2.0], at: [1.4, 1.0, -1.6], fov: 0.95 }, { eye: [1.5, 1.45, 1.2], at: [-1.5, 1.05, -1.2], fov: 0.9 }, 0.62],
  [() => sets.hall(), { eye: [-0.7, 1.9, 6.8], at: [0.5, 1.2, -2], fov: 0.92 }, { eye: [0.2, 1.1, 2.4], at: [0, 1.15, -8], fov: 0.86 }, 0.75],
  [() => sets.lobby(), { eye: [3.6, 2.4, 3.2], at: [-2.4, 0.6, -1.5], fov: 1.0 }, { eye: [0.2, 1.3, 2.7], at: [-4.35, 0.6, -2.5], fov: 0.86 }, 0.72],
  [() => G.go(STREET), { eye: [1.2, 0.7, -27], at: [2.0, 5.2, 0], fov: 0.95 }, { eye: [0.6, 1.5, -19.5], at: [2.6, 1.9, 0], fov: 0.92 }, 1],
  [() => sets.mart(), { eye: [-2.6, 1.0, 3.6], at: [-2.6, 1.1, -4], fov: 0.95 }, { eye: [-0.4, 1.85, 0.6], at: [3.8, 1.1, 2.2], fov: 0.95 }, 0.55]];
const pan = { n: -1, len: 7.5 };
function tour() {
  const t = stage.time - since, n = Math.floor(t / pan.len) % PANS.length; if (n !== pan.n) { pan.n = n; const [set, a, b] = PANS[n]; set(); if (snd.on) audio.go(stage.place, 0.5); const at = (v) => { const ox = X[stage.place]; return { eye: [v.eye[0] + ox, v.eye[1], v.eye[2]], at: [v.at[0] + ox, v.at[1], v.at[2]], fov: v.fov }; }; G.shot(at(a), { to: at(b), time: pan.len }); }
  light(PANS[n][3]); const k = t % pan.len; pan.fade = clamp(Math.min(k, pan.len - k) * 2.5, 0, 1);
}
/** A new evening, or from some way into it. */
function start(at) {
  go('play'); snd.music(null); for (const k in flags) delete flags[k]; A.you.hidden = true; hero.hidden = false; hero.extras = story.FLOPS; const N = Math.PI;
  const put = (p, x, z, yaw) => { G.go(p); G.put(X[p] + x, z, yaw); cam.behind(hero); cam.far = Math.min(3.2, cam.max); cam.follow(hero, 9); }; const far = { ...flags };
  sets.regatta(); sets.mart(); sets.hall();
  if (!at || at === 'home') { put(HALL, 0.62, 3, N / 2); run.start(story.cuts.zero, true); return; }
  if (at === 'hall') { put(HALL, 0.62, 3, N / 2); cam.yaw = 2.6; run.start(function* () { brightness = 0; yield () => hero.have; yield 0.5; G.sfx('key', 0.9); yield 0.5; yield G.fade(1, 0.7); G.objective('Get a sandwich.'); hint = 9; }, false); return; }
  G.objective('Get a sandwich.'); if (at === 'lobby') { sets.lobby(); put(LOBBY, -2.5, 2.4, N); } if (at === 'street') put(STREET, 0, 0.6, N); if (at === 'race') { put(STREET, 4.35, -16.6, N); hero.extras = [story.FLOPS[0]]; G.race(-27); snd.music('chase'); G.objective('Get your flip-flop.', 'Get a sandwich.'); }
  if (at === 'won') { put(STREET, 4.35, -96.2, N); sets.after(); } if (at === 'mart') { sets.after(); sets.mart(); put(MART, 1, 2.8, N); snd.music('muzak'); } if (at === 'sandwich' || at === 'end') { sets.after(); flags.sandwich = true; flags.paid = at === 'end'; T.sandwich.hidden = true; sets.mart(); put(MART, 0.6, 1.5, 0); snd.music('muzak'); G.objective(at === 'end' ? 'Go home.' : 'Pay for the sandwich.'); }
  if (at === 'credits') run.start(function* () { wide = true; yield* story.cuts.credits(); }, true);
  saved = at;
}
const sound = () => { try { const first = !snd.on; snd.start(); if (first) { stage.apply(); audio.go(stage.place ?? STREET, 1); if (screen === 'title') snd.music('home'); } } catch (e) { console.warn('no sound:', e.message); } };
addEventListener('touchend', sound); addEventListener('click', sound); addEventListener('keydown', sound);

// ---- the player: a simulated body, or where that cannot be, a puppet
(async () => {
  const simple = () => { hero = new Puppet(stage, 'you', undefined, 0, 0, 0, { id: 'hero', hidden: true }); hero.after = reachArm; hero.sure = () => {}; };
  if (ask.has('nophysics')) simple(); else try { await stage.people({ max: 2, kinds: ['guest'] }); hero = stage.add('you', 'guest', [0, -3], 0, { hero: true }); hero.hidden = true; hero.after = (b) => { reachArm(b); }; } catch (e) { console.warn('no simulation, a puppet plays you:', e.message); simple(); }
  ready = true;
})();

go('title');
stage.run({
  update(dt) {
    sound.on = snd.on; const cut = wide && run.it; pad.show(screen === 'play' && !run.it && !menu, screen === 'play' && !menu); audio.tick(dt); hint -= dt;
    if (ready && hero.page === undefined) hero.page = P.face_you; if (hero && !hero.puppet) faces(hero, P.face_you, dt);
    for (let i = timers.length; i--;) if ((timers[i].t -= dt) <= 0) timers.splice(i, 1)[0].f(); if (goal) goal.t += dt; if (item) item.t += dt; if (bark && (bark.t -= dt) < 0) bark = null; bars += ((wide ? 1 : 0) - bars) * Math.min(1, dt * 16);
    T.sock.q = qmul(axis(0, 1, 0, -Math.PI / 2), axis(0, 0, 1, stage.time * 3.4)); { const a = stage.time * 3.4, r = 0.42 + 0.12 * Math.sin(a * 1.7); T.sock.p = [7.98, 1.5 + Math.cos(a) * r, -31.1 + Math.sin(a) * r]; } T.hotdog.q = qmul(axis(0, 1, 0, Math.PI / 2), axis(1, 0, 0, stage.time * 1.3));
    T.cat_head.swap = G.catmood ? [[P.biscuit, P.biscuit, G.catmood === 1 ? 64 : 0, G.catmood === 2 ? 64 : 0]] : []; const t = stage.time; wx.sign = t % 5.3 > 5.05 || t % 7.1 > 7.0 ? 0.35 : 1;
    if (stage.place === HALL && !cut) { const f = t % 6.4; const k = f > 5.7 && f % 0.16 > 0.07 ? 0.62 : 1; if (k < 1 && g.gain[0] === 1) snd.sound('buzz', 0.25); g.gain = [k, k, k]; } else if (!cut) light();
    if (screen === 'title') { tour(); G.view(dt); bobbing(dt); if (ready && hero && stage.time - since > 0.5 && (hero.puppet || hero.have) && (ask.has('at') && !go.once || ask.has('skip') && !go.once || ['a', 'tap', 'start'].some(pad.hit))) { const first = !go.once; go.once = true; snd.sound('ok', 0.5); start(first ? ask.get('at') : null); } return; }
    if (menu) return; if (cut && pad.hit('start') && !G.skip) { G.skip = true; line = null; }
    const k = dt * (cut ? G.slow : 1); if (screen === 'play') { if (!wide) play(dt); else hero.go?.(0, hero.faceTo ?? hero.yaw, dt); run.update(dt); } if (screen !== 'play') return; if (!wide) regatta(dt); if (!wide || flags.bob) bobbing(k);
    if (aim) G.view(dt); else if (hero.have) { cam.view.fov = undefined; cam.follow(hero, dt); }
  },
  draw(gl, v) {
    if (stage.place === HALL && G.black) return; if (G.flick) { gl.quad([[-3.6, 21.3, 3.9], [-5.3, 21.3, 3.9], [-5.3, 22.9, 3.9], [-3.6, 22.9, 3.9]], [4, 4, 40, 40], P.plain, [0.05, 0.05, 0.09]); gl.flush(); }
    if (G.beam) { const s = T.sandwich.p, a = 0.8 + 0.2 * Math.sin(stage.time * 2); gl.sprite([X[MART] + 0.15, 1.12, -4.75], 0.8, [1, 1, 63, 63], P.fx, [0.13 * a, 0.17 * a, 0.2 * a]); for (let i = 0; i < 7; i++) { const x = X[MART] + 0.15 + (i - 3) * 0.11, q = 0.06 + 0.035 * Math.sin(stage.time * 1.3 + i * 2); gl.quad([[x + (i - 3) * 0.06 - 0.05, 0.71, -4.72], [x + (i - 3) * 0.06 + 0.05, 0.71, -4.72], [x + 0.03, 1.74, -4.72], [x - 0.03, 1.74, -4.72]], [8, 8, 40, 40], P.plain, [0, 0, 0], [q, q * 1.1, q * 1.15]); } if (!T.sandwich.hidden) for (let i = 0; i < 4; i++) { const f = (stage.time * 0.09 + i * 0.27) % 1; gl.sprite([s[0] - 0.05 + i * 0.035, s[1] + 0.07 - f * 0.15, s[2] + 0.06], 0.004, [72, 100, 88, 124], P.wet, [0.8, 0.9, 1]); } gl.flush('add'); }
    wx.draw(gl, v, stage.place);
  },
  paint,
});

/** Boats that have nothing better to do. */
function bobbing() { const t = stage.time, on = (o, k, y = Math.PI) => { if (o.hidden || !(flags.race || (!flags.raced && stage.place === STREET && !wide))) return; o.p[1] = Math.sin(t * 5 + k) * 0.018 + 0.005; o.q = qmul(axis(0, 1, 0, y + Math.sin(t * 2.1 + k) * 0.16), axis(0, 0, 1, Math.sin(t * 4.3 + k * 2) * 0.13)); }; on(T.butter, 0); on(T.bottle, 2); on(T.flop, 4); if (wide && flags.bob) { T.butter.p[1] = T.butter.p[1] < -0.02 ? T.butter.p[1] : Math.sin(t * 5) * 0.014; } }

// ================================================================ what is written on the glass
const shade = (t, x, y, c, z = 1) => ui.text(t, x, y, c, z), dim = 'rgba(6,8,20,0.72)';
function box(x, y, w, h) { ui.rect(x, y, w, h, dim); ui.rect(x, y, w, 1, '#8a94b0'); ui.rect(x, y + h - 1, w, 1, '#3c4460'); ui.rect(x, y, 1, h, '#8a94b0'); ui.rect(x + w - 1, y, 1, h, '#3c4460'); }
function paint() {
  const { W, H } = lay, thumbs = pad.device === 'touch', foot0 = H - lay.bottom, top = lay.top, t = stage.time; stage.inset = null; stage.fade = G.black ? 0 : brightness;
  if (G.black) ui.rect(0, 0, W, H, '#000000');
  if (screen === 'title') {
    const y = (H >> 3) + top; stage.fade = pan.fade ?? 1; ui.mid('NIGHT', y, '#ffe9b0', 4); ui.mid('SANDWICH', y + 34, '#ffb03c', 4); ui.mid('11:43 PM.  Absolutely pissing down.', y + 72, '#c8d4ee');
    if (!ready) ui.mid('GETTING DRESSED' + '.'.repeat(Math.floor(t * 3) % 4), foot0 - 40, '#ffffff'); else if (t % 1 < 0.65) ui.mid(thumbs ? 'TAP TO GO OUT' : 'PRESS ENTER TO GO OUT', foot0 - 40, '#ffffff'); ui.mid('(you should really stay in)', foot0 - 27, '#8a96b8'); return;
  }
  if (G.credits) { credits(W, H); return; }
  if (G.lens) for (let i = 0; i < 9; i++) { const f = (t * (0.5 + i * 0.07) + i * 0.37) % 1, x = (i * 71 + 23 + Math.floor(t * (0.5 + i * 0.07) + i * 0.37) * 57) % W, y = 34 + (i * 47) % 140 + f * 26, r = 2 + i % 4, a = 0.5 * (1 - f); ui.rect(x - r, y - r + 1, r * 2, r * 2 - 1, `rgba(190,214,250,${a * 0.55})`); ui.rect(x - r + 1, y - r, r * 2 - 2, r * 2 + 1, `rgba(190,214,250,${a * 0.55})`); ui.rect(x - r + 1, y - r + 1, 2, 2, `rgba(255,255,255,${a * 1.6})`); }
  const bar = Math.round((lay.tall ? 0.24 : 0.135) * H * bars); if (bars > 0.02) { ui.rect(0, 0, W, bar, '#000000'); ui.rect(0, H - bar, W, bar, '#000000'); }
  if (ask.has('look')) ui.text(`${Math.round(stage.fps)} fps ${Math.round(g.tris)} tri ${snd.voices} v ${hero?.pos.map((x) => x.toFixed(1))} ${hero?.speed.toFixed(1)}`, 4, H - 10, '#ffffff');
  if (line) {
    if (line.cut) { const l = ui.wrap(line.text, W - 60), y = foot0 - (lay.tall ? bar - 14 : 26) - (l.length - 1) * 5; l.forEach((s, i) => ui.mid(s, y + i * 11, line.loud ? '#ffffff' : '#f4f4f4')); }
    else { const words = ui.wrap(line.text, W - 48), h = 22 + words.length * 11, y = foot0 - 10 - h; box(14, y, W - 28, h); ui.rect(20, y - 5, ui.width(line.who) + 8, 11, '#10142a'); ui.text(line.who, 24, y - 3, COLOR[line.who]); let left = Math.floor(line.shown); words.forEach((l, i) => { if (left > 0) ui.text(l.slice(0, left), 24, y + 11 + i * 11, '#ffffff'); left -= l.length + 1; }); if (line.shown >= line.text.length && t % 0.8 < 0.5) ui.hand(W - 26, foot0 - 21); }
  } else if (bark && !wide) { const s = `${bark.who}: `, w = ui.width(s + bark.text), y = foot0 - 46 - (lay.tall ? lay.thumb * 0.7 : 0), x = (W - w) / 2; ui.text(bark.text, ui.text(s, x, y, COLOR[bark.who]), y, '#ffffff'); }
  if (wide) { if (hint > 0) ui.text(thumbs ? 'menu: skip' : `${pad.label('start')}: skip`, W - (thumbs ? 104 : 54), top + 5, '#5c6478'); return; }
  if (menu) { if (!menu.update()) menu = null; return; }
  if (goal && !run.it) { const s = goal.text, x = 10, y = top + 10, both = goal.old && goal.t < 5; let yy = y; ui.rect(x - 4, y - 4, Math.max(ui.width(s), both ? ui.width(goal.old) : 0) + 20, both ? 28 : 16, 'rgba(6,8,20,0.5)'); if (goal.old) { const w = ui.width(goal.old), k = clamp((goal.t - 0.4) * 2.2, 0, 1); if (goal.t < 5) { ui.text(goal.old, x + 10, yy, '#8a90a4'); ui.rect(x + 9, yy + 4, Math.round((w + 2) * k), 1, '#ff6a4a'); yy += 12; } } if (!goal.old || goal.t > 0.9) { const p = goal.t % 1 < 0.5 && goal.t < 3 ? '#ffe060' : '#ffffff'; ui.hand(x, yy); ui.text(s, x + 10, yy, p); } }
  if (page) { const w = Math.min(W - 40, 196), h = 40 + page.lines.length * 13, x = (W - w) >> 1, y = (H - h) >> 1; ui.rect(x + 3, y + 3, w, h, 'rgba(0,0,0,0.6)'); ui.rect(x, y, w, h, page.tone); ui.rect(x, y, w, 2, '#ffffff'); ui.rect(x, y + h - 2, w, 2, '#b8a888'); ui.rect((W >> 1) - 2, y + 4, 5, 5, '#d83028'); page.lines.forEach((l, i) => { const hand = l[0] === '~', s = hand ? l.slice(1) : l; ui.mid(s, y + 18 + i * 13, hand ? '#2850a8' : '#33291e', 1, true); }); ui.mid(`${page.n}/${page.of}  ${thumbs ? 'tap' : pad.label('a')}`, y + h + 5, '#c8d0e4'); return; }
  if (item) { const s = `Acquired: ${item.name}`, w = Math.max(ui.width(s) + 24, 110), h = 92, x = (W - w) >> 1, y = (H - h) >> 1; box(x, y, w, h); const bx = (W >> 1) - 30; ui.hole(bx, y + 8, 60, 58); stage.inset = { part: item.part, box: [bx, y + 8, 60, 58], turn: item.t * 2.4, far: item.far, y: 0 }; ui.mid(s, y + 74, item.t % 0.5 < 0.25 && item.t < 1.5 ? '#ffffff' : '#ffe060'); return; }
  if (foot && !run.it) { const s = `${pad.label('a')}   ${typeof foot.label === 'function' ? foot.label() : foot.label}`, w = ui.width(s) + 18, y = foot0 - 24 - (thumbs && lay.tall ? lay.thumb : 0); box((W - w) >> 1, y - 5, w, 18); ui.mid(s, y, '#ffffff'); }
  if (hint > 0 && !run.it && hero && stage.place === HALL && !foot) { ui.mid(thumbs ? 'stick: walk, push far to run' : pad.device === 'pad' ? 'stick: walk    A: look, talk' : 'WASD walk    SHIFT run    E look, talk', foot0 - 40, '#c8d4ee'); ui.mid(thumbs ? 'drag: look    tap: talk' : pad.device === 'pad' ? 'right stick: look round' : 'drag the mouse to look round', foot0 - 28, '#8a96b8'); }
}
const ROLL = [['NIGHT SANDWICH', 2], ['THE END', 1], '', ['YOU', 0], 'A genuinely good sport.', '', ['MRS. BELL', 0], 'Still waiting.', '', ['DENNIS', 0], 'Currently between floors.', '', ['RICK', 0], 'His bath is cold.', '', ['TERRY', 0], 'Has looked up flip-flops.', '', ['LITTLE PAUL', 0], 'Race control.', '', ['GRAHAM', 0], 'His bus came at 11:20.', '', ['MEL', 0], 'Saw the whole thing.', '', ['BISCUIT', 0], 'Has three homes.', '', '', 'Movement: CMU Graphics Lab', 'Motion Capture Database', '(NSF EIA-0196217) and', '100STYLE by I. Mason,', 'S. Starke and T. Komura', '(CC BY 4.0)', 'MimicKit, PhysX,', 'ONNX Runtime Web', '', '', 'No cats were petted', 'without consequences.'];
const photo = () => { const { W, H, tall } = lay, w = tall ? W - 40 : 142, h = Math.round(w * 0.75); return [tall ? 20 : W - w - 14, tall ? lay.top + 30 : (H - h) >> 1, w, h]; }; G.photo = photo;
function credits(W, H) {
  const tall = lay.tall, [x, y, w, h] = photo(), c = G.credits; for (const r of [[0, 0, W, y], [0, y + h, W, H - y - h], [0, y, x, h], [x + w, y, W - x - w, h]]) ui.rect(...r, '#000000');
  for (const r of [[x - 5, y - 5, w + 10, 5], [x - 5, y + h, w + 10, 16], [x - 5, y, 5, h], [x + w, y, 5, h]]) ui.rect(...r, '#ece6d4'); ui.text('1st place', x + 4, y + h + 4, '#5a5040', 1, true); stage.fade = clamp(c, 0, 1);
  const cx = tall ? W / 2 : (W - w - 20) / 2, y1 = tall ? y + h + 24 : 0; let yy = H + 6 - c * 17.5; if (yy + ROLL.length * 12 + 40 < H / 2 + 20) yy = H / 2 + 20 - ROLL.length * 12 - 40; for (const r of ROLL) { const [s, k] = Array.isArray(r) ? r : [r, -1]; if (yy > y1 && yy < H) ui.text(s, cx - ui.width(s) / 2, yy, k === 2 ? '#ffb03c' : k === 1 ? '#ffffff' : k === 0 ? COLOR[s] || '#ff9c4a' : '#b8c0d4'); yy += k === 0 ? 11 : 13; }
}
globalThis.game = { stage, G, A, T, flags, run, start, go, story, get screen() { return screen; }, get hero() { return hero; }, get ready() { return ready; }, get line() { return line; }, get wide() { return wide; }, get race() { return R; }, get foot() { return foot; } };

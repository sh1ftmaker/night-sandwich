// NIGHT SANDWICH: who says what, what the camera does, what can be poked. Each scene is a generator; what it yields is waited for:
// a number (seconds), a function(dt, t) that says when it is done, or one of the G.* below (game/main.js). G.skip makes all waits pass at once.
import { axis, qmul, ease } from '../engine/math.js';
import { near } from './puppet.js';

export const HALL = 0, LOBBY = 1, STREET = 2, MART = 3, KITCHEN = 4;
const PI = Math.PI, E = PI / 2, Wt = -PI / 2, N = PI, S = 0;                                   // yaws: east, west, north, south
const yaw = (a) => axis(0, 1, 0, a), YOU = 'YOU', BELL = 'MRS. BELL', DEN = 'DENNIS', RICK = 'RICK', TERRY = 'TERRY', PAUL = 'LITTLE PAUL', GRAHAM = 'GRAHAM', MEL = 'MEL';
export const COLOR = { YOU: '#ffe9b0', 'MRS. BELL': '#ffb0d0', DENNIS: '#9cc4ff', RICK: '#7ab8ff', TERRY: '#90e0a8', 'LITTLE PAUL': '#ffe04a', GRAHAM: '#c0c8d8', MEL: '#ffa080' };

export function createStory(G) {
  const { stage, snd, A, T, wx, X } = G, F = G.flags, H = X[0], B = X[1], M = X[3], say = G.say, sfx = G.sfx, tween = G.tween, shot = G.shot, all = (...w) => { w = w.map((f) => (typeof f === 'number' ? ((n) => { let t = 0; const g = (dt) => (t += dt) >= n; return g; })(f) : f)); const done = w.map(() => false), g = (dt, t) => { w.forEach((f, i) => { if (!done[i] && f(dt, t)) done[i] = true; }); return done.every(Boolean); }; g.end = () => w.forEach((f, i) => { if (!done[i]) f.end ? f.end() : f(0, 1e9); }); return g; };
  const you = A.you, both = (f) => { you.extras = f; if (G.hero) G.hero.extras = f; }, part = (n) => stage.world.bodies[n];
  const FLOPS = [part('flop_l'), part('flop_r')];
  /** Head and shoulders of somebody, from in front and a little to the side. */
  const close = (p, { side = 0.35, far = 1.25, up = 0, fov = 0.55, dy = 0 } = {}) => { p.pose(0.001); const h = p.rig.head, a = p.yaw + side; return { eye: [h[0] + Math.sin(a) * far, h[1] + 0.12 + up, h[2] + Math.cos(a) * far], at: [h[0], h[1] + 0.13 + dy, h[2]], fov }; };
  /** Over your shoulder at whoever you talk to. */
  const over = (p, o = {}) => { const me = G.me().pos, h = p.rig.head, a = Math.atan2(me[0] - h[0], me[2] - h[2]) + (o.side ?? 0.5), far = o.far ?? 1.9; return { eye: [h[0] + Math.sin(a) * far, Math.max(0.5, h[1] + (o.up ?? 0.28)), h[2] + Math.cos(a) * far], at: [h[0], h[1] + (o.dy ?? 0.02), h[2]], fov: o.fov ?? 0.7 }; };
  const face = (p) => G.face(p.pos ? p.pos : p), at = (p, k = 1) => { p.at(...k); };
  const reset = (q, p, o = {}) => Object.assign(T[q], { p, hidden: false, q: [0, 0, 0, 1], s: 1 }, o), hide = (...n) => n.forEach((k) => { T[k].hidden = true; });

  // ================================================================ where everybody is
  const sets = {
    hall() { G.go(HALL); reset('lift_l', [H, 0, -8.05], { place: HALL }); reset('lift_r', [H, 0, -8.05], { place: HALL }); reset('button', [H + 1.17, 1.17, -7.98]); reset('door_b', [H - 1.42, 0, 0.5], { q: yaw(E) }); A.bell.at(H - 1.98, -0.02, E); A.bell.hidden = false; A.bell.set('stand', true); reset('ladder', [H + 0.42, 0, -9.25]); A.dennis.hidden = true; T.ladder.hidden = true; },
    lobby() {
      G.go(LOBBY); A.dennis.place = LOBBY; A.dennis.hidden = false; A.dennis.sits = 0.17; A.dennis.at(B - 2.15, 5.5, N); A.dennis.set('floor', true); A.dennis.extras = [part('held_tube')]; reset('ladder', [B - 3.05, 0.2, 5.6], { place: LOBBY, q: qmul(yaw(0.5), axis(0, 0, 1, 1.45)) });
      F.bucket ??= 1.2; reset('bucket', [B + F.bucket, 0, 1.0]); G.cat(LOBBY, B - 4.35, 0.44, -2.5, E); drip();
    },
    regatta() {
      A.rick.at(2.45, -12.2, E); A.rick.set('crouch', true); A.terry.at(2.4, -14.2, E); A.terry.set('crouch', true); A.paul.at(4.95, -13.2, Wt); A.paul.set('clip', true); A.graham.at(7.42, -46.3, Wt); A.graham.set('sitbrolly', true); A.graham.sits = 0.55;
      for (const k of ['rick', 'terry', 'paul', 'graham']) { A[k].hidden = false; A[k].place = STREET; } A.rick.sits = A.terry.sits = null; A.terry.extras = [part('poncho')]; A.rick.extras = []; A.paul.extras = [part('held_clip')]; A.graham.extras = [part('held_brolly')];
      reset('butter', [3.21, 0, -12.1]); reset('bottle', [3.21, 0, -14.1]); reset('cowboy', [2.86, 0, -11.25], { q: yaw(-2.2) }); reset('chair', [5.9, 0.06, -11.2], { q: yaw(-1.9) }); reset('chalk', [2.9, 0.0, -92]); reset('chalk2', [3.62, 0.06, -92]); reset('smokes', [3.24, 0, -50.6], { q: yaw(0.6) }); hide('flop'); reset('sock', [7.98, 1.42, -31.15]); G.solids([[2.45, -12.2, 0.4], [2.4, -14.2, 0.4], [4.95, -13.2, 0.35], [5.9, -11.2, 0.4]]);
    },
    after() {                                                         // the race is run
      A.rick.at(3.62, -93.1, Wt); A.rick.sits = 0.22; A.rick.set('curb', true); A.terry.at(1.7, -95.2, E); A.terry.set('phone', true); A.terry.extras = [part('poncho'), part('held_phone')]; A.paul.at(5.0, -94.4, Wt - 0.5); A.paul.extras = [part('held_clip'), part('held_env')]; A.paul.set('clipup', true);
      reset('butter', [3.0, 0.02, -93.1], { q: yaw(0.4) }); reset('bottle', [2.75, 0.02, -97.2], { q: axis(0, 0, 1, PI), p: [2.75, 0.12, -97.2] }); hide('flop'); G.solids([[3.5, -93.1, 0.4], [1.7, -95.2, 0.35], [5.0, -94.4, 0.3]]); F.race = false; F.raced = true; both(FLOPS);
    },
    mart() { G.go(MART); A.mel.at(M + 3.95, 2.5, Wt); A.mel.set('read', true); A.mel.extras = [part('held_mag')]; A.mel.hidden = false; reset('hotdog', [M + 2.95, 1.235, 1.5]); if (!F.sandwich) reset('sandwich', [M + 0.15, 0.815, -4.62]); reset('fridgedoor', [M - 0.75, 0.7, -4.27]); G.cat(MART, M - 5.45, 0.96, -3.72, E - 0.2); hide('coins', 'coin', 'note'); },
  };
  function drip() { const b = F.bucket; wx.drop = { place: LOBBY, x: B + (F.moved ? b + 0.36 : b), z: 1.0, y: F.moved ? 0.01 : 0.26, top: 3.05, t: 0.3, every: 1.35, land: () => sfx(F.moved ? 'drip' : 'plop', 0.5, [B + b, 0, 1]) }; }

  // ================================================================ cutscenes
  function* zero() {                                                  // TWELVE MINUTES EARLIER, THE KITCHEN
    const K = X[KITCHEN], C = Math.PI; yield* G.open(); G.go(KITCHEN); G.black = true; you.place = KITCHEN; you.hidden = false; you.extras = FLOPS; you.at(K - 0.45, 1.75, N); you.set('droop', true);
    const f = reset('fridge_home', [K - 1.98, 0.1, -1.05]), c = reset('cupboard', [K - 0.95, 1.42, -1.4]), m = reset('moth', [K - 0.6, 1.66, -1.55]), fridge = (k) => { f.q = yaw(-1.75 * k); }, cup = (k) => { c.q = yaw(-1.95 * k); }; m.hidden = true;
    // 1. the kitchen, the light, the stomach
    yield 0.7; shot({ eye: [K + 1.75, 1.62, 2.05], at: [K - 0.75, 0.98, -0.75], fov: 0.95 }); G.black = false; G.light(0.16); yield 0.5; sfx('tick', 0.6); for (const [k, t] of [[1, 0.06], [0.2, 0.22], [1, 0.05], [0.25, 0.3]]) { G.light(k); yield t; } G.light(); sfx('buzz', 0.3); yield 0.5;
    const w = you.to(K - 0.5, 0.35, 1.1, N); you.onstep = () => sfx('flop', 0.45); yield w; you.onstep = null; yield 0.3;
    shot({ eye: [K - 0.3, 1.5, -1.1], at: [K - 0.5, 1.53, 0.35], fov: 0.66 }, { to: { eye: [K - 0.33, 1.52, -0.9], at: [K - 0.5, 1.57, 0.35], fov: 0.6 }, time: 7 }); yield 0.4; sfx('rumble', 1); you.look = [0, 0.4]; yield 1.8; you.look = [0, 0]; yield say(YOU, "I haven't eaten since the toast."); yield 0.8; yield say(YOU, 'The toast was Sunday.'); yield 0.4;
    // 2. the fridge, from both sides
    you.at(K - 1.35, -0.32, N); you.set('stand', true); you.hidden = true; shot({ eye: [K - 1.42, 1.25, 0.55], at: [K - 1.55, 1.1, -1.05], fov: 0.72 }, { to: { eye: [K - 1.5, 1.14, -0.1], at: [K - 1.55, 1.1, -1.05], fov: 0.66 }, time: 1.6 }); yield 1.9;
    const inside = { eye: [K - 1.6, 1.21, -1.62], at: [K - 1.42, 1.4, -0.32], fov: 1.02 }, see = { eye: [K - 1.3, 1.42, -0.15], at: [K - 1.55, 1.02, -1.5], fov: 0.72 }; you.hidden = false; shot(inside); yield 0.2; sfx('press', 0.5); yield tween(0.6, fridge); you.set('down'); yield 1.1;
    you.hidden = true; shot(see); yield 1.5; yield say(YOU, "Someone's had the butter."); yield 0.8; yield say(YOU, 'They took the tub.'); yield 0.3; you.hidden = false; sfx('shut', 0.6); fridge(0);
    // 3. the cupboard
    you.at(K - 0.5, -0.62, N); you.set('stand', true); shot({ eye: [K - 0.6, 1.72, -1.74], at: [K - 0.5, 1.5, -0.6], fov: 1.05 }); yield 0.25; sfx('creak', 0.5); m.hidden = false; const fly = (k) => { m.p = [K - 0.6 + 0.12 * Math.sin(k * 9) + 0.35 * k, 1.64 + 0.32 * k + 0.05 * Math.sin(k * 21), -1.5 + 1.75 * k]; m.q = qmul(yaw(0.5 * Math.sin(k * 11)), axis(0, 0, 1, Math.sin(k * 60) * 0.7)); };
    yield tween(0.55, cup); sfx('wrap', 0.25); you.look = [0, -0.12]; yield tween(1.8, (k) => { fly(k); you.look = [-0.15 * k, -0.12 - 0.35 * k]; }, (k) => k); m.hidden = true; yield 0.5; you.look = [0, 0]; yield say(YOU, "Even he's going out."); yield 0.5; sfx('shut', 0.4); cup(0);
    // 4. everybody looks twice
    you.at(K - 1.35, -0.32, N); shot(inside); sfx('press', 0.5); yield tween(0.35, fridge); yield 1.0; you.set('down'); yield 0.9; yield say(YOU, 'Worth checking.'); yield 0.3; sfx('shut', 0.6); fridge(0);
    // 5. it is decided
    you.at(K + 0.75, -0.7, N); you.set('stand', true); shot({ eye: [K + 1.5, 1.55, -1.62], at: [K + 0.75, 1.55, -0.7], fov: 0.8 }); sfx('thunder', 0.5); yield 1.2; sfx('rumble', 0.9); yield 1.7; yield say(YOU, 'Right.'); yield 0.3; yield say(YOU, 'Sandwich.'); yield 0.3; you.at(K + 0.75, -0.7, S); shot({ eye: [K + 1.75, 1.62, -0.95], at: [K - 0.35, 1.0, 1.9], fov: 0.85 }); const o = you.to(K - 0.35, 1.75, 1.6, S); you.onstep = () => sfx('flop', 0.45); yield o; you.onstep = null; yield 0.2; sfx('tick', 0.6); G.light(0.14); yield 0.35; G.black = true; sfx('shut', 0.9); yield 0.8;
    // and out
    hide('fridge_home', 'cupboard', 'moth'); you.set('stand', true); you.look = [0, 0]; sets.hall(); yield G.fade(0, 0.01); yield* G.close(H + 0.62, 3, E); stage.cam.yaw = 2.6; stage.cam.follow(G.hero, 9); sfx('key', 0.9); yield 0.6; yield G.fade(1, 0.6); G.objective('Get a sandwich.');
  }

  function* one() {                                                   // GOING DOWN
    yield* G.open(); you.place = HALL; you.hidden = false; you.at(H - 0.4, -6.35, N); you.set('stand', true); you.extras = FLOPS;
    A.dennis.place = HALL; A.dennis.hidden = false; A.dennis.sits = null; A.dennis.at(H + 0.42, -9.08, S, 0.265); A.dennis.set('hold', true); A.dennis.extras = [part('held_tube')]; reset('ladder', [H + 0.42, 0, -9.28], { place: HALL });
    // 1. a finger
    const bx = H + 1.17, z = -7.78; T.finger.hidden = false; T.finger.place = HALL; T.finger.q = qmul(yaw(-0.05), axis(1, 0, 0, -0.1)); shot({ eye: [bx - 0.5, 1.33, -7.6], at: [bx + 0.03, 1.16, -7.95], fov: 0.5 }, { to: { eye: [bx - 0.46, 1.29, -7.66], at: [bx + 0.02, 1.17, -7.97], fov: 0.42 }, time: 2 });
    const push = (k) => { T.finger.p = [bx + 0.0, 1.155, z + 0.3 - k * 0.36]; T.button.p = [bx, 1.17, -7.98 - Math.max(0, k * 0.36 - 0.3 + 0.0) * 0 - Math.max(0, k - 0.72) * 0.42]; }; push(0);
    yield tween(0.65, (k) => push(k * 0.72)); sfx('press', 0.9); yield tween(0.75, (k) => push(0.72 + k * 0.28)); sfx('creak', 0.4); yield 0.45; T.finger.hidden = true;
    // 2. the wait
    shot({ eye: [H, 1.34, -2.5], at: [H, 1.2, -8], fov: 0.82 }); sfx('groan', 0.9); yield 2.3; sfx('ding', 0.7); yield 0.5; sfx('slide', 0.6); yield tween(0.8, (k) => { T.lift_l.p[0] = H - 0.92 * k; T.lift_r.p[0] = H + 0.92 * k; }); yield 0.5;
    yield say(DEN, "Evenin'."); yield 0.35; yield say(YOU, "Evenin'."); yield 0.3;
    // 3. inside
    const inside = () => { you.at(H - 0.5, -8.9, S); }; const w = you.to(H - 0.45, -8.75, 1.6, S); yield all(w, 0.9); inside();
    shot({ eye: [H + 0.02, 0.3, -8.16], at: [H + 0.02, 1.42, -9.5], fov: 1.22 }); A.dennis.look = [-0.5, -0.1]; yield 0.35; sfx('slide', 0.6); yield 0.75; sfx('shut', 0.8); T.lift_l.p[0] = T.lift_r.p[0] = H; stage.g.gain = [0.8, 0.8, 0.86];
    yield say(DEN, 'Which floor?'); you.look = [0.5, 0]; yield say(YOU, 'Ground.'); yield say(DEN, 'Good.'); A.dennis.look = you.look = [0, 0]; yield 0.75;
    sfx('fall', 1); A.dennis.mood = you.mood = 3; A.dennis.set('scared'); you.set('scared'); G.shake = 0.07; G.after(0.12, () => {}); const up = tween(0.42, (k) => { you.lift = k * 0.32; A.dennis.lift = 0.265 + k * 0.3; stage.g.gain = Array(3).fill(k * 9 % 1 > 0.5 ? 0.35 : 1); }); yield all(up, say(DEN, 'OH-', { time: 0.42, loud: true }));
    G.black = true; G.shake = 0; stage.g.gain = [1, 1, 1]; yield 0.8; sfx('clunk', 1.4); yield 1.5; sfx('ding', 0.7); yield 0.7; you.lift = null; A.dennis.lift = null; you.mood = A.dennis.mood = 0; you.set('stand', true); A.dennis.look = [0, 0];
    sets.lobby(); reset('lift_l', [B - 2.5 + 0.95, 0, 4.55], { place: LOBBY, q: yaw(PI) }); reset('lift_r', [B - 2.5 - 0.95, 0, 4.55], { place: LOBBY, q: yaw(PI) }); yield* G.close(B - 2.5, 2.4, N); G.checkpoint('lobby');
  }

  function* two() {                                                   // A BEAUTIFUL EVENING
    yield* G.open(); wx.drop = null; sets.regatta(); G.go(STREET); you.place = STREET; you.hidden = false; you.at(0, 3.7, N); you.set('stand', true); you.extras = FLOPS; G.put(0, 0.5, N);
    // 1. the tower
    shot({ eye: [0.9, 0.32, -23], at: [0.3, 13.2, 4], fov: 1.12 }, { to: { eye: [0.9, 0.32, -22], at: [0.3, 14.2, 4], fov: 1.12 }, time: 4 }); yield 1.4; sfx('slide', 0.3); const w = you.to(0, 2.3, 0.9, N); yield all(w, 2.1);
    // 2. you
    you.set('up'); shot({ eye: [0.55, 1.5, 0.55], at: [0, 1.5, 2.3], fov: 0.72 }, { to: { eye: [0.5, 1.5, 0.85], at: [0, 1.52, 2.3], fov: 0.66 }, time: 3 }); yield 1.4; yield say(YOU, "It's easing off."); yield 0.6;
    // 3. what you see
    G.air({ fog: [14, 1 / 95, 0.86] }); shot({ eye: [0.4, 1.62, 1.4], at: [0, 2.7, -100], fov: 0.62 }, { to: { eye: [0.4, 1.62, 1.0], at: [0, 3.1, -100], fov: 0.145 }, time: 2.2 }); snd.notes?.('vibes', [[0.9, 79, 1], [1.1, 84, 1.4]], 0.4); yield 3.1; G.air();
    // 4. one step
    you.at(0, 1.35, N); you.set('down', true); you.set('stand', true); shot({ eye: [0.75, 0.3, 0.05], at: [0.0, 0.1, 1.0], fov: 0.62 }); yield 0.7; you.set('step'); you.snap = 4; yield 0.55; const f = you.rig.bones; sfx('flop', 1); sfx('splosh', 0.9); wx.splash(f[11 * 16 + 12], 0.06, f[11 * 16 + 14], 0.42, 0.45); wx.splash(f[11 * 16 + 12] + 0.12, 0.06, f[11 * 16 + 14] - 0.1, 0.3, 0.55); yield 0.7; you.snap = 9; yield say(YOU, 'That was my good foot.'); yield 0.7;
    yield* G.close(0, 0.6, N); G.checkpoint('street');
  }

  function* three() {                                                 // A LATE ENTRY
    yield* G.open(); snd.music(null); you.place = STREET; you.hidden = false; you.at(4.05, -13.9, N); you.set('stand', true); you.extras = FLOPS; A.paul.at(4.95, -14.6, Wt); G.put(4.4, -18.6, N); T.bottle.hidden = true;
    // 1. low down
    const w = you.to(4.05, -16.75, 1.15, N); you.onstep = () => sfx('flop', 0.75); const foot = () => { const b = you.rig.bones; return [b[11 * 16 + 12], b[11 * 16 + 13], b[11 * 16 + 14]]; };
    shot(() => ({ eye: [2.75, 0.2, you.pos[2] - 0.55], at: [4.05, 0.2, you.pos[2] - 0.1], fov: 0.62 })); yield w; you.onstep = null; sfx('shut', 0.35); you.set('reachout', true); G.shake = 0.03; yield 0.18; G.shake = 0;
    // 2. slowly
    const f = foot(); you.extras = [FLOPS[0]]; const flop = reset('flop', [f[0], 0.12, f[2]]); G.audio.sting(); G.slow = 0.35; you.set('hop'); const a = [f[0] - 0.05, 0.16, f[2]], b = [3.21, 0.01, -16.6];
    shot(() => ({ eye: [2.45, 0.32, -17.55], at: [flop.p[0], flop.p[1] + 0.05, flop.p[2]], fov: 0.5 })); yield tween(2.7, (k) => { flop.p = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + Math.sin(k * PI) * 0.55, a[2] + (b[2] - a[2]) * k]; flop.q = qmul(yaw(k * 3.14), axis(1, 0, 0, -k * PI * 4)); }, (k) => k); sfx('splosh', 0.8); wx.splash(3.21, 0.02, -16.6, 0.16, 0.5); G.slow = 1; yield 0.5;
    // 3. everybody looks
    A.rick.set('crouchup', true); A.rick.mood = 3; shot(close(A.rick, { side: 0.3, far: 1.05 })); yield 0.62; A.terry.set('crouchup', true); A.terry.mood = 3; shot(close(A.terry, { side: -0.3, far: 1.05 })); yield 0.62; A.paul.set('clip', true); A.paul.look = [0, 0.18]; shot(close(A.paul, { side: 0.25, far: 1.0, fov: 0.6 })); yield 0.8; A.paul.look = [0, -0.22]; yield say(PAUL, 'Late entry.'); yield 0.25; A.rick.mood = A.terry.mood = 0;
    // 4. from above
    T.butter.p = [3.12, 0, -16.1]; T.bottle.p = [3.3, 0, -16.75]; T.bottle.hidden = false; A.rick.at(2.45, -15.7, E); A.terry.at(2.4, -17.0, E); A.rick.set('crouch', true); A.terry.set('crouch', true); F.bob = true; flop.q = yaw(PI);
    shot({ eye: [3.2, 3.2, -16.28], at: [3.2, 0, -16.42], fov: 0.62 }, { to: { eye: [3.2, 2.4, -16.3], at: [3.2, 0, -16.42], fov: 0.62 }, time: 2.4 }); T.butter.q = T.bottle.q = yaw(PI); yield tween(1.2, (k) => { flop.p = [3.34 - 0.04 * k, 0.01, -15.4 - 1.05 * k]; }); yield say(YOU, 'Hang on-', { time: 0.7 }); sfx('peep', 0.9); A.paul.extras = [part('held_clip'), part('whistle')]; yield 0.75;
    shot(close(A.paul, { side: 0.15, far: 0.95, fov: 0.62 })); A.paul.set('point', true); A.paul.extras = [part('held_clip')]; yield say(PAUL, 'GO!', { loud: true, time: 0.8 });
    // 5. a long way down the street
    snd.music('chase'); you.at(4.35, -16.4, N); you.set('hop', true); you.look = [0, 0]; shot({ eye: [3.3, 1.5, -6.6], at: [3.35, 0.55, -40], fov: 0.38 }); A.rick.at(2.35, -16.6, N); A.terry.at(2.0, -17.6, N); A.rick.set('stand'); A.terry.set('stand'); A.paul.at(5.3, -12.6, N); let z = -17.2; const v = 5.2;
    const run = (t) => { let k = 0; const g = (dt) => { z -= v * dt; k += dt; T.butter.p = [3.15, 0, z]; flop.p = [3.2, 0.01, z - 0.45]; T.bottle.p = [3.24, 0, z + 0.5]; A.rick.drive(2.3, z + 1.2, dt); A.terry.drive(1.75, z + 2.3, dt); if (k > 1.4 || F.paulruns) { F.paulruns = true; A.paul.drive(5.05 - Math.min(0.5, Math.max(0, -A.paul.pos[2] - 13) * 0.1), A.paul.pos[2] - 4.4 * dt, dt); } return k >= t; }; g.end = () => {}; return g; };
    yield run(0.7); yield all(run(1.5), say(RICK, "COME ON, DARLIN'!", { loud: true, time: 1.45 })); yield all(run(1.7), say(TERRY, "SHE'S PULLING LEFT AGAIN!", { loud: true, time: 1.6 })); yield all(run(1.7), say(PAUL, "YOU'RE DOING REALLY GOOD!", { loud: true, time: 1.6 })); yield run(0.4);
    F.paulruns = false; G.race(-27); both([FLOPS[0]]); yield* G.close(4.35, -16.6, N); G.objective('Get your flip-flop.', 'Get a sandwich.'); G.checkpoint('race');
  }

  function* four() {                                                  // PHOTO FINISH
    yield* G.open(); F.race = false; you.place = STREET; you.hidden = false; you.extras = [FLOPS[0]]; G.put(4.3, -96.0, N); const flop = reset('flop', [3.14, 0.01, -84], { q: yaw(PI) }), tub = T.butter; for (const p of [A.rick, A.terry, A.paul]) { p.mood = 0; p.look = [0, 0]; p.set('stand', true); } T.bottle.hidden = true; F.bob = true; A.terry.at(1.6, -80, N); you.at(5.0, -80, N);
    // 1. in the gutter
    let z = -83, k = 0; const run = (time, after) => { let t = 0; return (dt) => { t += dt; k += dt; z -= 3.1 * dt; flop.p = [3.12, 0.01, z - 0.12 + Math.sin(k * 2.1) * 0.16]; tub.p = [3.32, 0, z - 0.1 - Math.sin(k * 2.1) * 0.16]; tub.q = yaw(PI); A.rick.drive(2.25, z + 0.9, dt); you.drive(4.6, z + 2.6, dt); A.terry.drive(1.6, z + 3.4, dt); A.paul.drive(5.4, z + 3.2, dt); after?.(t); return t >= time; }; };
    G.lens = 1; shot(() => ({ eye: [3.24, 0.17, z - 1.25], at: [3.22, 0.13, z], fov: 0.85 })); yield run(2.4);
    // 2. Rick
    G.lens = 0; A.rick.mood = 3; shot(() => ({ eye: [-0.35, 1.25, A.rick.pos[2] - 0.35], at: [2.3, 1.12, A.rick.pos[2]], fov: 0.72 })); yield all(run(2.1), say(RICK, 'COME ON, YOU BEAUTIFUL LITTLE-', { loud: true, time: 2.0 }));
    // 3. three drops
    A.rick.mood = 0; tub.p = [3.3, 0, -90.6]; flop.p = [3.1, 0.01, -90.95]; shot({ eye: [2.8, 0.66, -89.95], at: [3.28, 0.06, -90.6], fov: 0.5 }, { to: { eye: [2.84, 0.6, -90.02], at: [3.28, 0.04, -90.6], fov: 0.46 }, time: 3 }); stage.mirror = null; for (const d of [0.5, 0.55, 0.5]) { yield d; sfx('plop', 1); wx.splash(tub.p[0] + (Math.random() - 0.5) * 0.08, 0.07, tub.p[2], 0.045, 0.25); }
    yield tween(1.5, (q) => { tub.p = [3.3, -0.13 * q, -90.6 - 0.08 * q]; tub.q = qmul(yaw(PI), axis(1, 0, 0, q * 0.45)); }); A.rick.at(2.4, -89.4, 2.6); A.rick.set('droop', true); A.terry.at(1.0, -83.5, 2.8); A.terry.set('stand', true); stage.mirror = { y: 0.03, share: 0.6 }; T.butter.hidden = true; shot(close(A.rick, { side: 0.2, far: 1.1 })); yield 0.3; yield say(RICK, '...tub.'); yield 0.4;
    // 4. the line
    A.paul.at(4.7, -92.3, Wt); A.paul.set('clip', true); A.rick.at(2.2, -88.5, N); shot({ eye: [1.95, 0.42, -92.9], at: [3.25, 0.12, -91.95], fov: 0.72 }); snd.music(null); G.audio.heaven(); yield tween(2.6, (q) => { flop.p = [3.2, 0.01, -90.6 - 2.7 * q]; flop.q = yaw(PI + 0.12 * Math.sin(q * 6)); }, (q) => q); A.paul.extras = [part('held_clip'), part('whistle')]; sfx('peep', 1); yield 0.5; A.paul.extras = [part('held_clip')]; A.paul.set('point', true); shot(close(A.paul, { side: 0.2, far: 1.05, fov: 0.62 })); yield say(PAUL, 'SHOE!', { loud: true }); yield 0.3;
    // 5. everybody
    flop.p = [3.18, 0.01, -96.5]; flop.q = yaw(PI + 0.5); you.at(4.15, -96.2, Wt); you.set('hop', true); you.set('puff'); A.rick.at(2.0, -94.7, 1.9); A.rick.set('puff', true); A.terry.at(1.5, -96.1, 1.4); A.terry.set('puff', true); A.paul.at(5.0, -95.0, Wt - 0.4); A.paul.set('clip', true); shot({ eye: [1.6, 1.35, -89.8], at: [2.9, 1.75, -99.5], fov: 0.8 }); yield 1.9;
    const bot = reset('bottle', [3.15, 0.1, -90.5], { q: qmul(yaw(PI), axis(0, 0, 1, PI)) }); yield tween(3.2, (q) => { bot.p = [3.12, 0.1, -90.7 - 4.4 * q]; bot.q = qmul(yaw(PI + q * 1.5), axis(0, 0, 1, PI)); }, (q) => q); A.terry.set('stand'); you.set('stand'); yield say(TERRY, 'Six months I trained for this.'); yield say(YOU, 'Mine fell off.'); yield 0.5;
    A.rick.set('stand'); yield A.rick.to(2.55, -96.4, 0.9, E); A.rick.set('lean'); A.terry.at(1.2, -95.0, 1.4); shot({ eye: [5.2, 1.35, -99.2], at: [3.1, 1.0, -96.2], fov: 0.72 }); yield 0.6; yield say(RICK, 'Can I have a look at the bottom of that?'); yield 1.5;
    F.bob = false; sets.after(); yield* G.close(4.0, -97.3, -0.1); yield* G.acquired('Right Flip-Flop', 'flipflop', { big: true, far: 0.72 }); G.objective('Get a sandwich.'); G.checkpoint('won');
  }

  function* five() {                                                  // THE SANDWICH
    yield* G.open(); G.quiet(0.35); you.place = MART; you.hidden = false; you.at(M + 0.15, -3.45, N); you.set('down', true); you.extras = FLOPS; G.put(M + 0.15, -3.3, N); const door = T.fridgedoor; you.set('stand', true);
    // 1. from inside
    shot({ eye: [M + 0.42, 1.0, -4.93], at: [M + 0.12, 1.32, -3.4], fov: 1.05 }); yield 0.5; sfx('press', 0.5); yield tween(0.8, (k) => { door.q = yaw(-1.75 * k); }); you.set('down'); yield 1.0;
    // 2. it
    const s = T.sandwich.p; G.beam = 1; G.light(0.62); shot({ eye: [s[0] - 0.12, 1.32, s[2] + 1.75], at: [s[0], s[1] + 0.06, s[2]], fov: 0.62 }, { to: { eye: [s[0], s[1] + 0.09, s[2] + 0.62], at: [s[0], s[1] + 0.01, s[2]], fov: 0.5 }, time: 4.4 }); you.hidden = true; yield 0.4; G.audio.heaven(); yield 4.6;
    // 3. the hand
    const h = T.grab; h.hidden = false; h.place = MART; h.q = qmul(yaw(-0.12), axis(1, 0, 0, -0.12)); const go = (k) => { h.p = [s[0] + 0.03, s[1] + 0.05, s[2] + 0.62 - 0.4 * k]; }; go(0); shot({ eye: [s[0] - 0.62, s[1] + 0.3, s[2] + 0.52], at: [s[0] + 0.02, s[1] + 0.01, s[2] + 0.1], fov: 0.55 });
    yield tween(0.9, (k) => go(k * 0.72)); yield say(MEL, "That's a good one."); yield say(YOU, "It's the only one."); yield 0.5; yield say(MEL, 'Still.'); yield tween(0.5, (k) => go(0.72 + 0.28 * k)); sfx('wrap', 0.4); const y0 = s.slice(); yield tween(0.6, (k) => { h.p = [y0[0] + 0.03, y0[1] + 0.05 + k * 0.12, y0[2] + 0.22 + k * 0.7]; T.sandwich.p = [y0[0], y0[1] + k * 0.12, y0[2] + k * 0.7]; });
    h.hidden = true; T.sandwich.hidden = true; G.beam = 0; G.light(); F.sandwich = true; door.q = [0, 0, 0, 1]; you.set('stand', true); G.quiet(1); yield* G.close(M + 0.15, -3.2, S); yield* G.acquired('Chicken & Mayo Sandwich', 'sandwich', { far: 0.62 }); G.objective('Pay for the sandwich.'); G.checkpoint('sandwich');
  }

  function* six() {                                                   // THE LONG WAY HOME
    yield* G.open(); snd.music(null); G.go(STREET); G.solids([]); for (const k of ['rick', 'terry', 'paul']) A[k].hidden = true; hide('butter', 'bottle', 'flop', 'chair', 'cowboy', 'chalk', 'chalk2'); you.place = STREET; you.hidden = false; you.extras = [...FLOPS, part('held_sandwich')]; you.at(0, -100.9, S); you.set('snack', true); you.busyhands = true; sfx('chime', 0.5);
    // 1. out
    shot({ eye: [-2.2, 1.2, -87.5], at: [0.2, 2.3, -101], fov: 0.86 }); const w = you.to(0.3, -99.2, 0.85, S); yield all(w, 3.0); sfx('wrap', 0.5);
    // 2. a bite
    shot({ eye: [1.15, 1.42, -97.5], at: [0.3, 1.36, -99.2], fov: 0.66 }); yield 1.1; you.set('eat'); yield 0.45; sfx('crunch', 1.1); you.mood = 1; yield 0.22; you.mood = 2; you.set('snack'); for (let i = 0; i < 3; i++) { you.mood = 1; yield 0.16; you.mood = 2; yield 0.22; } yield 1.0; you.mood = 0; yield say(YOU, 'Bit dry.'); yield 1.2;
    // 3. home
    you.hidden = true; G.air({ fog: [30, 1 / 190, 0.74] }); shot({ eye: [0.3, 1.6, -98.6], at: [0, 15.5, 4], fov: 0.5 }, { to: { eye: [0.3, 1.6, -98.3], at: [-1.5, 18.5, 4], fov: 0.3 }, time: 3.6 }); yield 1.2; for (const [on, t] of [[1, 0.08], [0, 0.12], [1, 0.25], [0, 0.07], [1, 0.1], [0, 0.6], [1, 0.12]]) { G.flick = on; yield t; } G.flick = 0; yield 0.9; G.air(); you.hidden = false;
    // 4. down
    shot(close(you, { side: 0.12, far: 1.2, up: -0.12 })); yield 0.7; you.look = [0, 0.4]; yield 0.9;
    // 5. pip
    shot({ eye: [0.72, 0.26, -98.2], at: [0.32, 0.1, -99.1], fov: 0.5 }); yield 1.1; sfx('pip', 1); you.extras = [part('flop_l_bust'), FLOPS[1], part('held_sandwich')]; const b = you.rig.bones, p = [b[14 * 16 + 12], 0.12, b[14 * 16 + 14] + 0.05], st = reset('strap', p.slice()); yield tween(0.55, (k) => { st.p = [p[0] + 0.32 * k, p[1] + Math.sin(k * PI) * 0.22 - 0.05 * k, p[2] + 0.2 * k]; st.q = axis(0.6, 0.3, 0.74, k * 9); }, (k) => k); yield 0.7;
    // 6. across the road
    shot({ eye: [-1.4, 1.35, -84.5], at: [0.3, 1.9, -100], fov: 0.5 }); yield 5; yield say(PAUL, "WE'RE DOING ANOTHER ONE IF YOU WANT!", { loud: true, far: true }); yield 0.5; G.black = true; yield 0.7; sfx('peep', 0.7); yield 1.4; you.look = [0, 0]; you.busyhands = false; hide('strap');
    yield* credits();
  }
  function* credits() {
    // the winner, on the blue folding chair
    G.skip = false; G.checkpoint(null); G.go(STREET); for (const p of Object.values(A)) p.hidden = true; if (G.hero) G.hero.hidden = true; reset('chair', [5.6, 0.06, -10.6], { q: yaw(-2.2) }); reset('flop', [5.6, 0.56, -10.6], { q: qmul(yaw(-2.2), qmul(axis(1, 0, 0, 1.2), yaw(PI))) }); T.flop.p = [5.545, 0.66, -10.64]; wx.heavy = 0;
    shot(() => { const [x, y, w, h] = G.photo(), L = stage.lay, d = 2.12, f = 2 * d * Math.tan((L.tall ? 0.28 : 0.24)) / L.H, r = (x + w / 2 - L.W / 2) * f, u = (L.H / 2 - y - h / 2) * f; return { eye: [3.95, 1.0, -11.95], at: [5.58 + 0.64 * r, 0.62 - u, -10.6 - 0.77 * r], fov: 0.48 }; }); snd.music('home'); G.credits = 0.001; G.black = false; yield (dt) => { G.credits += dt; return G.credits > 34 || (G.credits > 2 && (stage.pad.hit('a') || stage.pad.hit('tap'))); }; G.credits = 0; G.black = true; wx.heavy = 1; snd.music(null); yield 1.2;
    // and Dennis
    sets.hall(); hide('flop'); A.dennis.hidden = false; A.dennis.place = HALL; A.dennis.at(H + 0.0, -9.05, S); A.dennis.sits = 0.8; A.dennis.set('sit', true); A.dennis.extras = [part('held_tube')]; reset('ladder', [H, 0, -9.12], { place: HALL }); T.door_b.q = yaw(E); shot({ eye: [H, 1.34, -3.2], at: [H, 1.2, -8], fov: 0.78 }); G.black = false; yield 2.2; sfx('ding', 0.7); yield 0.4; sfx('slide', 0.6);
    const doors = (k) => { T.lift_l.p[0] = H - 0.92 * k; T.lift_r.p[0] = H + 0.92 * k; }; yield tween(0.8, doors); yield 1.0; A.dennis.look = [0, -0.1]; yield say(DEN, 'Oh, good. Eight.'); yield 0.5; A.dennis.set({ y: 0.6, chest: [0.45, 0, 0], r: [1.2, 0.12, 1.2, null], l: [1.2, 0.12, 1.2, null] }); sfx('slide', 0.6); yield tween(0.7, (k) => doors(1 - k)); sfx('shut', 0.8); yield 0.8; yield say(DEN, 'Ah, shit.', { muffled: true }); yield 0.4; G.black = true; yield 1.6;
    A.dennis.sits = null; for (const p of Object.values(A)) p.hidden = false; you.hidden = true; G.title();
  }

  // ================================================================ things to poke
  const spots = [
    // ---- the corridor
    { place: HALL, x: H + 1.4, z: 3, r: 1.15, label: 'Your door', at: [H + 1.4, 1, 3], *run() { face([H + 1.4, 0, 3]); const n = F.door = (F.door || 0) + 1; if (n === 1) yield say(YOU, 'Did I lock it?'); if (n === 2) yield say(YOU, '...'); G.reach([H + 1.36, 0.98, 3.34], 0.8); yield 0.25; sfx('rattle', 0.8); yield 0.55; if (n < 3) yield say(YOU, 'Yep.'); } },
    { place: HALL, x: H - 1.4, z: 0, r: 1.3, label: 'Apartment 8B', at: [H - 1.4, 1, 0], *run() {
      face([H - 1.4, 0, 0]); const b = A.bell, door = (k) => { T.door_b.q = yaw(E - 0.34 * k); }; b.at(H - 1.78, -0.1, 2.17); const view = { eye: [H - 0.3, 1.5, -1.12], at: [H - 1.5, 1.38, -0.29], fov: 0.5 }; G.hero.hidden = true;
      const n = F.bell = (F.bell || 0) + 1; if (n > 1) { shot(view); sfx('creak', 0.4); yield tween(0.5, door); yield say(BELL, "And don't tell him I called it a little boat."); yield 0.3; sfx('shut', 0.6); yield tween(0.18, (k) => door(1 - k)); yield 0.5; return; }
      door(1); shot(view); yield 0.4; yield say(BELL, 'Psst.'); yield say(YOU, 'Hey, Mrs. Bell.'); yield say(BELL, 'You going downstairs?'); yield say(YOU, 'Yeah.'); yield say(BELL, "Would you have a look and see if my Richard's down there?"); yield say(YOU, "What's he doing downstairs?"); yield say(BELL, "He's got himself a little boat."); yield say(YOU, 'How little?'); yield say(BELL, 'It had butter in it on Sunday.'); yield 1.2; yield say(BELL, "He's sixty-four years old."); yield 1.2; yield say(BELL, "Tell him his bath's getting cold."); yield 0.3; sfx('shut', 0.7); yield tween(0.18, (k) => door(1 - k)); yield 0.6; F.told = true;
    } },
    { place: HALL, x: H + 1.0, z: -3.4, r: 1.1, label: 'Doormat', at: [H + 0.95, 0, -3.4], *run() { face([H + 1.4, 0, -3.4]); shot({ eye: [H - 0.35, 1.7, -3.4], at: [H + 1.0, 0.0, -3.4], fov: 0.75 }); yield 0.9; yield say(YOU, 'Fair enough.'); } },
    { place: HALL, x: H + 0.6, z: -7.6, r: 1.5, label: 'Call the elevator', at: [H + 1.17, 1.2, -7.9], cut: one },
    // ---- the lobby
    { place: LOBBY, x: B - 2.4, z: 4.6, r: 1.5, label: 'Dennis', at: [B - 2.2, 0.8, 5.2], *run() {
      const d = A.dennis; face(d); shot({ eye: [B - 3.0, 1.15, 3.55], at: [B - 2.2, 0.78, 5.5], fov: 0.72 }); const n = F.dennis = (F.dennis || 0) + 1; if (n === 1) { yield say(YOU, 'You alright?'); yield say(DEN, 'Yeah, yeah.'); d.look = [0, -0.6]; yield 1.1; yield say(DEN, 'That was a new one.'); yield 0.5; d.look = [0, 0]; } else { yield say(DEN, 'You taking the stairs back up?'); yield say(YOU, 'Probably.'); yield say(DEN, 'Yeah. Me too.'); }
    } },
    { place: LOBBY, get x() { return B + (F.bucket ?? 1.2); }, z: 1.0, r: 1.25, get label() { return F.leak ? 'Move the bucket' : 'Leaking ceiling'; }, at: () => T.bucket.p, *run() {
      face(T.bucket.p); if (!F.leak) { F.leak = 1; shot({ eye: [B + 2.6, 1.5, 2.6], at: [B + 1.15, 0.7, 0.95], fov: 0.75 }); yield 2.6; yield say(YOU, 'Getting pretty full.'); return; }
      shot({ eye: [B + F.bucket + 1.2, 1.15, 2.4], at: [B + F.bucket + 0.1, 0.3, 0.95], fov: 0.72 }); const a = F.bucket, b = a - 0.36 < -1.5 ? 1.2 : a - 0.36; G.reach([B + a, 0.35, 1], 1); yield 0.3; sfx('creak', 0.4); wx.drop.t = 0.4; yield tween(0.6, (k) => { T.bucket.p[0] = B + a + (b - a) * k; }); F.bucket = b; F.moved = true; F.moves ??= 0; drip(); wx.drop.t = 0; yield 1.3; yield say(YOU, F.moves++ ? "I'm making it worse." : "Now there's two problems.");
    } },
    { place: LOBBY, x: B - 4.2, z: -2.5, r: 1.35, label: 'Pet Biscuit', at: [B - 4.2, 0.7, -2.5], *run() { yield* bite(); } },
    { place: LOBBY, x: B + 1.6, z: 4.5, r: 1.35, label: 'Noticeboard', at: [B + 1.6, 1.5, 4.4], *run() {
      face([B + 1.6, 0, 4.6]); yield G.paper([['ANNUAL BUILDING', 'BARBECUE', '', 'Postponed due to weather.'], ['HAS ANYONE SEEN MY', 'BLUE FOLDING CHAIR?', '', "I KNOW IT'S IN THE", 'BUILDING.'], ['PLEASE STOP', 'FEEDING BISCUIT', '', 'He has a home.', 'He has food.', 'He is lying to you.'], ['ELEVATOR SERVICE', '', 'Wednesday, 9 AM - 12 PM', 'Thank you for your patience.', '', '~WHICH WEDNESDAY?']]);
    } },
    { place: LOBBY, x: B + 0.6, z: -4.2, r: 1.35, label: 'Go outside', at: [B + 0.6, 1.2, -4.4], cut: two },
    // ---- the regatta
    { place: STREET, x: 2.45, z: -12.2, r: 1.7, label: 'Rick', when: () => !F.race && !F.raced, at: () => A.rick.pos, *run() {
      const r = A.rick; face(r); if (F.rick) { yield* told(r); return; } F.rick = true; r.set('crouch'); shot({ eye: [3.75, 0.8, -13.3], at: [2.75, 0.72, -12.15], fov: 0.8 }); yield 0.3; yield say(RICK, "Hold on. Hold on. Don't step there."); yield say(YOU, "Why, what's there?"); yield say(RICK, 'The start line.'); yield 0.5; r.set('crouch'); yield say(RICK, "She's sitting a little heavy at the back."); yield say(YOU, "She's a butter tub."); yield 0.6; yield say(RICK, "Don't listen to him, darlin'."); r.set('crouchup'); yield say(RICK, 'Had to take the gentleman out.');
      const c = T.cowboy.p; shot({ eye: [2.42, 0.32, -11.62], at: [c[0], 0.075, c[2]], fov: 0.42 }); yield 1.7; yield say(YOU, "How'd he take it?"); shot(over(r, { side: 0.4, far: 1.5 })); yield say(RICK, "Hasn't said a word. That's how I know he's upset."); if (F.told && !F.bath) yield* told(r); r.set('crouch');
    } },
    { place: STREET, x: 2.4, z: -14.2, r: 1.6, label: 'Terry', when: () => !F.race && !F.raced, at: () => A.terry.pos, *run() {
      const t = A.terry; face(t); t.set('crouchup'); const front = { eye: [4.05, 0.95, -13.55], at: [2.6, 0.82, -14.15], fov: 0.72 }; shot(front); const n = F.terry = (F.terry || 0) + 1;
      if (n > 1) { yield say(YOU, "Isn't yours a shampoo bottle?"); yield say(TERRY, 'Anti-dandruff.'); yield 1.1; yield say(TERRY, 'Less drag.'); if (n > 2) { yield say(YOU, 'You said.'); yield say(TERRY, "I'll say it again at the finish."); } yield 0.4; t.set('crouch'); return; } yield say(TERRY, 'You seen his boat?'); yield say(YOU, 'The butter tub?'); shot({ eye: [2.35, 0.42, -12.75], at: [3.21, 0.12, -12.1], fov: 0.5 }); yield say(TERRY, "That's last year's tub. We agreed. Fresh tub every season."); shot(front); yield say(YOU, 'Did you get it in writing?'); yield say(TERRY, 'Course I got it in writing.'); yield tween(1.3, (k) => { t.look = [Math.sin(k * 13) * 0.35 * (1 - k), 0]; }); yield say(TERRY, 'It was on the lid.'); t.look = [0, 0]; yield 0.4; t.set('crouch');
    } },
    { place: STREET, x: 4.95, z: -13.2, r: 1.6, label: 'Little Paul', when: () => !F.race && !F.raced, at: () => A.paul.pos, *run() {
      const p = A.paul; face(p); p.face = Math.atan2(G.me().pos[0] - p.pos[0], G.me().pos[2] - p.pos[2]); shot(over(p, { side: 0.45, far: 1.7, up: 0.12 })); if (F.paul) { yield say(YOU, "What'd you write?"); yield* wrote(p); return; } F.paul = true; yield say(PAUL, 'Are you entering?'); yield say(YOU, 'Entering what?'); yield say(PAUL, 'The race.'); yield say(YOU, "I haven't got a boat."); yield say(PAUL, 'Okay.'); p.look = [0, 0.3]; sfx('scrib', 0.7); yield 0.7; sfx('scrib', 0.7); yield 0.9; p.look = [0, 0]; yield say(YOU, "What'd you write?"); yield* wrote(p);
    } },
    { place: STREET, x: 5.9, z: -11.2, r: 1.0, label: 'Blue folding chair', when: () => !F.race && !F.raced, at: [5.9, 0.6, -11.2], *run() { face([5.9, 0, -11.2]); yield 0.4; yield say(YOU, "Well, it's not in the building."); } },
    // ---- the street
    { place: STREET, x: 7.1, z: -46.3, r: 1.9, label: 'The man at the bus stop', at: () => A.graham.pos, *run() {
      const g = A.graham; face(g); const n = F.graham = (F.graham || 0) + 1; shot({ eye: [5.35, 1.45, -47.6], at: [7.3, 1.12, -46.3], fov: 0.7 }); if (!F.race && n === 1 && !F.raced) { yield 0.8; yield say(YOU, 'Waiting long?'); yield say(GRAHAM, "I've got a job interview at nine."); yield say(YOU, 'In the morning?'); yield 0.7; yield say(GRAHAM, 'That was the idea.'); F.graham = 0; return; }
      if (n === 1) { yield say(GRAHAM, 'Was that a shoe?'); yield say(YOU, "Yeah, that's mine."); yield say(GRAHAM, "It's quicker than the bus."); yield tween(0.8, (k) => { g.look = [0, Math.sin(k * PI * 2) * 0.14]; }); g.look = [0, 0]; yield say(GRAHAM, F.raced ? 'You were in second.' : "You're in second."); } else { yield say(YOU, "You know your umbrella's closed?"); yield say(GRAHAM, 'Yeah.'); yield 1.5; yield say(GRAHAM, "There's a spider in there."); yield 0.6; }
    } },
    { place: STREET, x: 7.8, z: -31.15, r: 1.7, label: 'Laundromat', at: [8, 1.4, -31.15], *run() { face([8.2, 0, -31.15]); shot({ eye: [5.6, 1.5, -30.4], at: [8.1, 1.45, -31.15], fov: 0.72 }, { to: { eye: [6.3, 1.5, -30.9], at: [8.1, 1.45, -31.15], fov: 0.72 }, time: 7 }); yield 1.8; yield say(YOU, 'There he goes.'); yield (dt) => stage.pad.hit('a') || stage.pad.hit('tap') || Math.hypot(stage.pad.x, stage.pad.y) > 0.3; } },
    // ---- after the race
    { place: STREET, x: 5.0, z: -94.4, r: 1.7, label: 'Little Paul', when: () => F.raced, at: () => A.paul.pos, *run() {
      const p = A.paul; face(p); p.face = Math.atan2(G.me().pos[0] - p.pos[0], G.me().pos[2] - p.pos[2]); shot(over(p, { side: 0.45, far: 1.7, up: 0.12 })); if (F.coins) { yield say(PAUL, "Next year you'll need a boat."); return; } p.set({ R: [1.25, 0.05, 0, 0.2], L: [0.35, 0.05, 0, 1.45], head: [-0.25, 0, 0] }); yield 0.4; yield say(PAUL, "Here's your winnings."); yield say(YOU, "There's money?"); yield say(PAUL, 'Two dollars.'); yield say(YOU, 'Hey. Big time.'); yield say(PAUL, "It's mostly in fives."); yield say(YOU, 'Five dollar notes?'); yield 0.6; yield say(PAUL, 'How much do you think two dollars is?'); F.coins = true; p.extras = [part('held_clip')]; p.set('clipup'); G.endshot(); yield* G.acquired('40 Wet Coins', 'coins', { far: 0.75, sound: 'coins' });
    } },
    { place: STREET, x: 3.4, z: -93.1, r: 1.6, label: 'Rick', when: () => F.raced, at: () => A.rick.pos, *run() { face(A.rick); shot({ eye: [2.0, 0.95, -94.3], at: [3.35, 0.62, -93.1], fov: 0.72 }); yield 0.7; yield say(RICK, "Should've left the little bloke in."); yield 0.8; if (F.told && !F.bath) yield* told(A.rick); } },
    { place: STREET, x: 1.7, z: -95.2, r: 1.6, label: 'Terry', when: () => F.raced, at: () => A.terry.pos, *run() { const t = A.terry; face(t); t.set('stand'); t.face = Math.atan2(G.me().pos[0] - t.pos[0], G.me().pos[2] - t.pos[2]); shot(over(t, { side: -0.4, far: 1.8 })); yield say(TERRY, "Where'd you get those?"); yield say(YOU, 'The flip-flops?'); yield say(TERRY, "Don't play dumb. That's a racing sole."); yield say(YOU, 'They were two for one at the pharmacy.'); t.set('phone'); yield 0.5; for (let i = 0; i < 5; i++) { sfx('tick', 0.3); yield 0.17; } yield say(TERRY, 'Two... for... one.'); yield 0.5; } },
    { place: STREET, x: 0, z: -100.6, r: 1.5, label: 'Quicky Mart', when: () => F.raced, at: [0, 1.2, -101], *run() { yield* enter(); } },
    // ---- the shop
    { place: MART, x: M + 2.6, z: 1.5, r: 1.1, label: 'Hot dog', at: [M + 2.9, 1.2, 1.5], *run() { face([M + 3, 0, 1.5]); G.hero.hidden = true; shot({ eye: [M + 2.25, 1.62, 1.95], at: [M + 2.97, 1.22, 1.48], fov: 0.5 }); yield 1.0; yield say(YOU, "How long's this one been going?"); mel(); yield say(MEL, 'What day is it?'); yield say(YOU, 'Tuesday.'); yield say(MEL, 'Yeah, leave that one.'); melback(); } },
    { place: MART, x: M - 5.3, z: 2.6, r: 1.5, label: 'Slush machine', at: [M - 5.4, 1.3, 2.6], *run() { face([M - 5.6, 0, 2.6]); shot({ eye: [M - 3.9, 1.6, 2.9], at: [M - 5.4, 1.32, 2.6], fov: 0.72 }); yield 0.9; yield say(YOU, "What's the difference between these?"); mel(); yield say(MEL, "Left one's colder."); melback(); } },
    { place: MART, x: M - 3.6, z: 4.6, r: 1.5, label: 'Magazines', at: [M - 3.6, 1, 4.6], *run() { face([M - 3.6, 0, 4.8]); yield G.paper([['~LOCAL', '~FISHING MONTHLY', '', 'Where have all the fish gone?'], ['~LOCAL', '~FISHING MONTHLY', 'SPECIAL EDITION', '', "We've found the fish!"]], '#bfe4f0'); } },
    { place: MART, x: M - 5.3, z: -3.5, r: 1.5, label: () => (F.cat ? 'Pet Biscuit' : 'Biscuit'), at: [M - 5.4, 1.1, -3.7], *run() { if (F.cat) { yield* bite(); if (F.cat === 1) { F.cat = 2; mel(); shot({ eye: [M + 1.8, 1.55, 1.6], at: [M + 3.95, 1.5, 2.5], fov: 0.6 }); yield say(MEL, 'Yeah, he does that.'); melback(); } return; }
      F.cat = 1; face([M - 5.45, 0, -3.72]); G.catmood = 1; shot({ eye: [M - 4.1, 1.5, -2.95], at: [M - 5.4, 1.12, -3.7], fov: 0.66 }); yield 0.8; yield say(YOU, 'How the hell did you get here?'); mel(); yield say(MEL, 'You know him?'); yield say(YOU, 'Yeah, he lives in my building.'); yield say(MEL, 'He told me he was between places.'); shot({ eye: [M + 1.7, 1.55, 1.5], at: [M + 3.95, 1.45, 2.5], fov: 0.62 }); A.mel.set('lean'); A.mel.face = -2.4; yield 1.3; yield say(MEL, 'I bought him a bed.'); melback(); G.catmood = 0; } },
    { place: MART, x: M + 0.15, z: -4.2, r: 1.5, label: 'Sandwiches', when: () => !F.sandwich, at: [M + 0.15, 1.2, -4.3], cut: five },
    { place: MART, x: M + 2.6, z: 2.7, r: 1.35, label: 'Pay', when: () => F.sandwich && !F.paid, at: () => A.mel.pos, *run() {
      const m = A.mel, C = [M + 2.98, 1.045, 2.62]; face(m); mel(); reset('sandwich', [M + 2.95, 1.15, 3.0], { q: yaw(-E + 0.3) }); yield 0.3; shot({ eye: [M + 1.75, 1.72, 1.75], at: [M + 3.75, 1.38, 2.6], fov: 0.72 }); yield say(MEL, 'Two bucks.'); yield 0.3;
      if (F.coins) {
        shot({ eye: [M + 2.3, 1.75, 2.05], at: [C[0], 1.02, C[2]], fov: 0.66 }); const c = reset('coins', C.slice(), { s: 0.1 }); sfx('coins', 1); G.after(0.5, () => sfx('coins', 0.9)); G.after(1.1, () => sfx('coins', 0.7)); yield tween(1.5, (k) => { c.s = 0.2 + 0.95 * k; }); const o = reset('coin', [C[0], 1.07, C[2] - 0.1]); sfx('roll', 0.8);
        yield tween(1.7, (k) => { o.p = [C[0] - 0.05 - 0.12 * k, 1.066, C[2] - 0.1 - 0.62 * k]; o.q = qmul(yaw(E + 0.2), axis(0, 0, 1, k * 22)); }, (k) => k); shot({ eye: [M + 1.75, 1.72, 1.75], at: [M + 3.75, 1.38, 2.6], fov: 0.66 }); m.look = [0.7, 0.3]; hide('coin'); sfx('drip', 0.5); yield 1.7; m.look = [0, 0]; yield say(MEL, 'You win the boat thing?'); yield say(YOU, 'My shoe did.'); yield say(MEL, 'Good on it.');
      } else { shot({ eye: [M + 2.2, 1.75, 2.0], at: [C[0], 1.02, C[2]], fov: 0.66 }); const n = reset('note', [C[0] - 0.4, 1.1, C[2]]); sfx('wrap', 0.5); yield tween(0.7, (k) => { n.p = [C[0] - 0.4 + 0.4 * k, 1.1 - 0.045 * k, C[2]]; }); yield 0.7; shot({ eye: [M + 1.75, 1.72, 1.75], at: [M + 3.75, 1.38, 2.6], fov: 0.66 }); yield say(MEL, 'You know that little kid owes you two dollars?'); yield say(YOU, 'What for?'); yield say(MEL, 'You won the boat thing. I had ten on the shampoo.'); }
      F.paid = true; hide('coins', 'note', 'sandwich'); melback(); G.objective('Go home.');
    } },
    { place: MART, x: M + 0, z: 4.7, r: 1.25, label: 'Leave', when: () => F.paid, at: [M, 1.2, 4.9], cut: six },
  ];
  function* told(r) { if (!F.told || F.bath) { r.set('crouch'); shot(over(r, { side: 0.4, far: 1.6 })); yield say(RICK, "Don't step there."); return; } F.bath = true; if (!F.raced) r.set('crouchup'); shot(over(r, { side: 0.4, far: 1.55 })); yield say(YOU, "Your wife's looking for you."); yield say(RICK, "What's she want?"); yield say(YOU, "Your bath's getting cold."); r.look = [0, 0.75]; yield 1.7; r.look = [0, 0]; yield say(RICK, "Tell her I've started without it."); if (!F.raced) r.set('crouch'); }
  function* wrote(p) { yield 0.5; p.set('clip'); const c = p.rig.head; yield say(PAUL, "Hasn't got a boat."); yield 0.9; }
  function mel() { A.mel.look = [0, 0]; A.mel.face = Math.atan2(G.me().pos[0] - A.mel.pos[0], G.me().pos[2] - A.mel.pos[2]); A.mel.set({ L: [0.3, 0, 0, 1.2], R: [0.1, 0.12, 0, 0.3] }); }
  function melback() { A.mel.face = Wt; A.mel.look = [0, 0]; A.mel.set('read'); }
  /** The same every time. */
  function* bite() {
    const h = T.cat_head, p = h.p.slice(), f = h.fwd, y = f; face(p); shot({ eye: [p[0] + Math.sin(f + 0.75) * 1.25, p[1] + 0.42, p[2] + Math.cos(f + 0.75) * 1.25], at: [p[0] + Math.sin(f) * 0.12, p[1] - 0.02, p[2] + Math.cos(f) * 0.12], fov: 0.6 }); const hand = [p[0] + Math.sin(f) * 0.24, p[1] + 0.16, p[2] + Math.cos(f) * 0.24]; G.reach(hand, 1.5); yield 0.95; G.catmood = 2; sfx('yowl', 0.6);
    yield tween(0.09, (k) => { h.p = [p[0] + Math.sin(y) * 0.13 * k, p[1] + 0.07 * k, p[2] + Math.cos(y) * 0.13 * k]; }, (k) => k); sfx('chomp', 1); G.shake = 0.02; G.reach(null); yield 0.12; G.shake = 0; const m = G.me(); m.mood = 3; yield say(YOU, 'Ow!', { loud: true }); m.mood = 0; yield tween(0.35, (k) => { h.p = [p[0] + Math.sin(y) * 0.13 * (1 - k), p[1] + 0.07 * (1 - k), p[2] + Math.cos(y) * 0.13 * (1 - k)]; }); G.catmood = 0; h.p = p; sfx('mrr', 0.3); yield 0.7;
  }
  function* enter() {
    sfx('slide', 0.5); yield G.fade(0, 0.3); snd.music(null); G.audio.go(MART, 1); sets.mart(); G.solids([]); G.put(M, 4.0, N); you.place = MART; yield () => G.hero.have; sfx('chime', 0.8); shot({ eye: [M - 2.4, 2.2, 1.2], at: [M + 1.7, 0.9, 3.6], fov: 0.95 }); yield G.fade(1, 0.25); snd.music('muzak'); G.walk(M + 1.55, 2.75); yield 1.6; mel(); shot({ eye: [M + 1.9, 1.6, 3.7], at: [M + 3.9, 1.5, 2.5], fov: 0.62 });
    yield say(MEL, 'Hey, stranger.'); yield say(YOU, 'Hey, Mel.'); yield say(MEL, 'Bit wet?'); yield say(YOU, 'Little bit.'); shot({ eye: [M + 2.3, 2.35, 1.0], at: [M + 0.7, 0, 3.9], fov: 0.8 }); yield 2.3; shot({ eye: [M + 1.9, 1.6, 3.7], at: [M + 3.9, 1.5, 2.5], fov: 0.62 }); yield 0.7; yield say(MEL, 'Beautiful.'); yield 0.5; melback(); G.objective('Get a sandwich.'); G.checkpoint('mart');
  }
  // ---- shouted along the way, by where the boats are
  const barks = [[-30, RICK, 'Easy! Easy!'], [-35.5, TERRY, 'Get away from mine!'], [-39, RICK, "I'm not touching it!"], [-42.5, TERRY, 'WITH YOUR FOOT, RICK!'], [-46, PAUL, 'NO FEET!'], [-51.2, TERRY, 'Oh, for crying out loud.'], [-55.5, RICK, 'Bad luck, mate!'], [-58.5, TERRY, 'Shut up!']];
  return { sets, spots, barks, cuts: { zero, one, two, three, four, five, six, credits }, enter, FLOPS, near };
}

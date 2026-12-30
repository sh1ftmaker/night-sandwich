// The starter game: a square to walk round, people to talk to and to knock over. This folder is yours to change; engine/ knows nothing about it.
// Address options: ?skip goes straight in, ?look shows numbers, ?touch=1 thumbs.
import { createStage } from '../engine/stage.js';
import { createTalk } from '../engine/talk.js';
import { createMenu, settings } from '../engine/menu.js';
import { stroll } from '../engine/crowd.js';
import { clamp, lookAt, wrap } from '../engine/math.js';
import { SONGS } from './songs.js';

const TITLE = 'PS1 BASE', ask = new URLSearchParams(location.search);
const stage = await createStage({ canvas: document.getElementById('tv'), data: new URL('../data/', import.meta.url), songs: SONGS, key: 'ps1-base' });
const { pad, ui, snd, cam, lay, world, cast, ground } = stage;
let screen = 'title', since = 0, player, big, talk = null, menu = null, ready = false, failed = '', downFor = 0;

// ---- who is here. 'guest' is the 1.8 m body, 'mascot' the big heavy one; both walk, fall and get up by themselves.
async function people() {
  await stage.people({ max: 12 });
  const [x, z, yaw] = world.spawn; player = stage.add('hero', 'guest', [x, z], yaw, { hero: true });
  big = stage.add('big', 'mascot', world.big, 0); big.name = 'BRICK';
  const who = ['woman', 'man', 'gold', 'teal', 'coat', 'wine'], names = ['ADA', 'BO', 'CLEO', 'DEV', 'ELI', 'FAY'];
  world.paths.forEach((path, k) => { for (let j = 0; j < 2; j++) { const i = k * 2 + j, b = stage.add(who[i], 'guest', path[j * 2]); b.path = path; b.leg = j * 2 + 1; b.name = names[i]; } });
  ready = true;
}
people().catch((e) => { failed = e.message; console.error(e); });

const WORDS = (b) => (b === big ? {
  start: { text: 'I weigh 110 kilos and I have good balance. Go on, push me.', ask: [['Maybe I will.', 'dare'], ['Can you dance?', 'dance'], ['See you.', 'bye']] },
  dare: { text: 'Take a run at it. You will need one.' }, dance: { text: 'Can I dance. Watch.', do: () => { dancer = b; } }, bye: { text: 'Mind your step.' },
} : {
  start: () => ({ text: b.fell ? 'You pushed me over! I saw you.' : 'Hello. Nice evening for a walk, is it not?', ask: [[b.fell ? 'Sorry about that.' : 'It is.', 'nice'], ['Dance with me?', 'dance'], ['See you.', 'bye']] }),
  nice: { text: 'All right then.', do: () => { b.fell = false; stage.sparkle(b.rig.head, 5, 'heart'); snd.sound('heart', 0.5); } }, dance: { text: 'Why not!', do: () => { dancer = b; } }, bye: { text: 'Bye now.', do: () => { waver = b; } },
}); let dancer = null, waver = null;

// ---- what the player can do
function nearest(reach, ahead = 4) { let best = null, bd = reach; for (const b of cast) if (b !== player && b.have && !b.down) { const dx = b.pos[0] - player.pos[0], dz = b.pos[2] - player.pos[2], d = Math.hypot(dx, dz); if (d < bd && Math.abs(wrap(Math.atan2(dx, dz) - player.yaw)) < ahead) { bd = d; best = b; } } return best; }
const to = (a, b) => Math.atan2(b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]);
function startTalk(b) { b.act(null); player.act(null); cam.shot = cam.pair(player, b); talk = createTalk(stage, b, b.name, WORDS(b), () => { talk = null; cam.shot = null; if (dancer) { dancer.want = { act: 'dance', t: 2 }; player.wish = { act: 'dance', t: 2 }; } if (waver) waver.want = { act: 'wave', t: 1 }; dancer = waver = null; }); }
let armsBack = 0;
function push() {
  player.arms(1.45, 0.05, 0.1); armsBack = 0.38; const b = nearest(1.8, 1); if (!b) return;
  const x = Math.sin(player.yaw), z = Math.cos(player.yaw), k = 125 * (1 + 0.3 * player.speed); stage.phys.impulse(b.id, 'torso', [x * k, 12, z * k]); snd.sound('thud', 0.8, b.pos, cam.view); // newton seconds: they balance well, so standing it only staggers them, on the run it can knock them over
}
/** A move as soon as the body stands still enough for it; given up after t seconds. */
function wish(b, k, dt) { const w = b[k]; if (!w) return false; if (b.act(w.act) || (w.t -= dt) < 0) b[k] = null; return true; }

function play(dt) {
  if (talk) { const b = talk.body; talk.update(dt); player.go(0, to(player, b), dt); b.go(0, to(b, player), dt); if (talk && (b.down || player.down)) talk.end(); }
  else {
    const l = Math.hypot(pad.x, pad.y);
    if (l > 0.2 && !player.down) { player.wish = null; player.face = cam.yaw + Math.atan2(-pad.x, pad.y); player.go((pad.run ? 3.4 : 1.9) * Math.min(1, l), player.face, dt); } else player.go(0, player.face ?? player.yaw, dt);
    const b = nearest(2.4), tap = pad.hit('tap');
    if (!player.down) { if ((pad.hit('a') || tap) && b) startTalk(b); else if (pad.hit('b')) push(); else if (pad.hit('x') || (tap && pad.device === 'touch')) player.act('wave'); else if (pad.hit('y')) player.act('dance'); }
    if (pad.hit('start')) menu = createMenu(stage, 'PAUSE', [{ name: 'Go on' }, ...(pad.device === 'touch' ? [{ name: 'Push', do: push }, { name: 'Dance', do: () => player.act('dance') }] : []), ...settings(stage), { name: 'Back to the title', do: () => go('title') }]);
  }
  if (armsBack > 0 && (armsBack -= dt) <= 0) player.arms(null);
  wish(player, 'wish', dt);
  stroll(cast, dt, (b) => { if (b.down) b.fell = true; if (talk?.body === b) return true; if (b.want) { b.go(0, to(b, player), dt); wish(b, 'want', dt); return true; } return b.moveT > 0; });
  if (talk?.body !== big && !wish(big, 'want', dt) && !(big.moveT > 0)) big.go(0, Math.hypot(big.pos[0] - player.pos[0], big.pos[2] - player.pos[2]) < 9 ? to(big, player) : big.yaw, dt);
  downFor = player.down ? downFor + dt : 0; if (downFor > 7) { stage.phys.reset(player.id, player.pos, player.yaw); downFor = 0; } // stuck on the ground: up again
  for (const b of cast) if (b.have) { // steps and falls, heard where they are
    const L = b.buf[11 * 7 + 1], R = b.buf[14 * 7 + 1], foot = L < R ? 1 : 0; if (b.speed > 0.6 && !b.down && foot !== b.foot && Math.min(L, R) - b.floor < 0.3) { b.foot = foot; snd.sound('step', 0.45, b.pos, cam.view, b.kind === 'mascot' ? 0.7 : 1); }
    if (b.down && !b.was) snd.sound('thud', 1, b.pos, cam.view); b.was = b.down;
  }
}

function go(s) { screen = s; since = stage.time; talk?.end(); if (s === 'play') { cam.behind(player); snd.music('plaza'); } }
const sound = () => { try { const first = !snd.on; snd.start(); if (first) { stage.apply(); if (screen === 'play') snd.music('plaza'); } } catch (e) { console.warn('no sound:', e.message); } };
addEventListener('touchend', sound); addEventListener('click', sound); addEventListener('keydown', sound); // browsers start sound only inside a press

stage.run({
  update(dt) {
    pad.show(screen === 'play' && !talk && !menu, screen === 'play' && !talk && !menu);
    if (screen === 'title') {
      if (ready) stroll(cast, dt); const t = stage.time * 0.08, r = 11; cam.view = lookAt([Math.sin(t) * r, 3.2, Math.cos(t) * r], [0, 1.6, 0]);
      const all = ready && player.have; if (all && (ask.has('skip') || (stage.time - since > 0.4 && ['a', 'tap', 'start'].some(pad.hit)))) { snd.sound('save', 0.5); go('play'); } return;
    }
    if (!menu) play(dt); if (screen === 'play') cam.follow(player, dt); stage.fade = clamp((stage.time - since) * 1.5, 0, 1);
  },
  paint() {
    const { W, H } = lay, thumbs = pad.device === 'touch', foot = H - lay.bottom, head = lay.top + (lay.tall ? 30 : 0), k = pad.label;
    if (screen === 'title') {
      stage.fade = 1; ui.mid(TITLE, (H >> 2) + lay.top, '#ffe08a', 4); if (failed) { ui.mid('The people would not wake up:', H - 60, '#ffffff'); ui.wrap(failed, W - 20).slice(0, 2).forEach((l, i) => ui.mid(l, H - 48 + i * 11, '#ff9ad0')); return; }
      if (!ready) ui.mid('NOW LOADING' + '.'.repeat(Math.floor(stage.time * 3) % 4), foot - 54, '#ffffff'); else if (stage.time % 1 < 0.65) ui.mid(thumbs ? 'TAP TO START' : 'PRESS START', foot - 54, '#ffffff'); return;
    }
    if (ask.has('look')) ui.text(`${Math.round(stage.fps)} fps  ${Math.round(stage.g.tris)} tri  ${snd.voices} v`, 4, 4 + lay.top, '#ffffff');
    if (menu) { if (!menu.update()) menu = null; return; } if (talk) { talk.paint(); return; }
    const b = nearest(2.4); if (b && !player.down) { const s = `${k('a')}  Talk to ${b.name[0]}${b.name.slice(1).toLowerCase()}`, w = ui.width(s) + 16, y = foot - 21 - (thumbs && lay.tall ? lay.thumb : 0); ui.box((W - w) / 2, y - 5, w, 17); ui.mid(s, y, '#ffffff'); }
    if (stage.time - since < 9) { ui.mid(thumbs ? 'stick: walk, push far to run' : pad.device === 'pad' ? 'stick: walk   A: talk   B: push' : 'WASD walk   SHIFT run   mouse look', head + 26, '#d8c8f0'); ui.mid(thumbs ? 'drag: look   tap: talk, wave' : `${k('b')} push   ${k('x')} wave   ${k('y')} dance   ${k('start')} menu`, head + 38, '#d8c8f0'); }
  },
});
globalThis.game = { stage, go, push, startTalk, get screen() { return screen; }, get player() { return player; }, get big() { return big; }, get talk() { return talk; }, get ready() { return ready; }, get failed() { return failed; } }; // for the console and tools/check.mjs

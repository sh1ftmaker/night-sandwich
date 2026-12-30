// Sound the console's way: short samples at a low rate, 24 voices at most, one echo for everything. Songs are notes, not recordings
// (music.js; the game's own are in game/songs.js), and every instrument is a little loop made here.
import { compose } from './music.js';

const RATE = 22050, C = 261.6256;
// [loop?, harmonics, attack, hold level, release, level, echo] : one cycle rendered at C4, or a struck note with its decay
const BAND = {
  upright: [0, [1, 0.6, 0.25, 0.1], 0.5, 0.95], guitar: [0, [1, 0.7, 0.5, 0.35, 0.2, 0.12], 0.45, 0.42], harp: [0, [1, 0.4, 0.2, 0.08], 1.0, 0.5], vibes: [0, [1, 0, 0, 0.45, 0, 0, 0, 0, 0, 0.08], 1.3, 0.62], musicbox: [0, [1, 0, 0.35, 0, 0, 0.25], 0.9, 0.55],
  celesta: [0, [1, 0.2, 0, 0.3], 0.8, 0.5], bell: [0, [1, 0.5, 0.3, 0.25, 0.2], 2.2, 0.4], glock: [0, [1, 0, 0.3, 0, 0.2], 0.8, 0.4],
  accordion: [1, [1, 0.8, 0.55, 0.45, 0.3, 0.25, 0.15, 0.1], 0.05, 0.27], flute: [1, [1, 0.3, 0.08], 0.06, 0.42], choir: [1, [1, 0.55, 0.3, 0.05, 0.12], 0.25, 0.26], strings: [1, [1, 0.6, 0.45, 0.35, 0.25, 0.2, 0.15], 0.3, 0.2], cello: [1, [1, 0.7, 0.5, 0.3, 0.2, 0.15], 0.15, 0.34],
  brass: [1, [0.7, 1, 0.9, 0.75, 0.6, 0.45, 0.35, 0.25, 0.18, 0.12], 0.03, 0.34], tuba: [0, [1, 0.8, 0.5, 0.3, 0.15], 0.4, 0.8], organ: [1, [1, 0.6, 0, 0.5, 0, 0, 0, 0.25], 0.02, 0.3],
};

/** base: where the recordings are. SONGS: the game's songs by name. */
/** snd.ready = (tools) => {} runs once sound has started: a game adds its own samples there (game/sounds.js). */
export function createSound(base, SONGS = {}) {
  let ac = null, out, echo, music, voices = 0, vol = { music: 0.7, sound: 0.9 }, song = null, timer = 0, speech = null; const S = {}, clips = new Map();
  const make = (len, f) => { const b = ac.createBuffer(1, Math.max(1, Math.floor(len * RATE)), RATE), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.round(f(i / RATE, i, d.length) * 127) / 127; return b; };
  const noise = (len, k) => { let l = 0; return make(len, (t) => { const n = Math.random() * 2 - 1; l += (n - l) * k; return (k < 0.5 ? l * 2 : n - l) * Math.exp(-t * 5 / len) * 0.8; }); };
  function start() {
    if (ac) { ac.resume(); return; } ac = new (window.AudioContext || window.webkitAudioContext)();
    const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 9500; out = ac.createGain(); out.connect(lp); lp.connect(comp); comp.connect(ac.destination);
    const wet = ac.createConvolver(), ir = ac.createBuffer(2, Math.floor(ac.sampleRate * 1.4), ac.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let l = 0; for (let i = 0; i < d.length; i++) { l += ((Math.random() * 2 - 1) - l) * 0.25; d[i] = i < 1000 ? 0 : l * Math.exp(-i / ac.sampleRate * 4); } } wet.buffer = ir;
    echo = ac.createGain(); echo.gain.value = 0.5; echo.connect(wet); wet.connect(out); music = ac.createGain(); music.gain.value = vol.music; music.connect(out); const send = ac.createGain(); send.gain.value = 0.35; music.connect(send); send.connect(echo);
    for (const [n, [loop, h, a]] of Object.entries(BAND)) {
      const sum = h.reduce((x, y) => x + y, 0), wave = (t) => h.reduce((v, k, i) => v + k * Math.sin(2 * Math.PI * C * (i + 1) * t), 0) / sum;
      if (!loop) S[n] = make(a * 1.6, (t) => wave(t) * Math.exp(-t * 3.2 / a) * Math.min(1, t * 400)); else { const len = Math.round(64 * RATE / C), f = 64 * RATE / len / C; S[n] = make((len + 0.5) / RATE, (t) => wave(t * f)); } // exactly 64 cycles in whole samples: any remainder is a jump at every turn, heard as the note struck again and again
    }
    S.shaker = noise(0.07, 0.8); S.brush = noise(0.2, 0.55); S.hat = noise(0.05, 0.9); S.snare = noise(0.16, 0.4); S.crash = noise(1.2, 0.7); S.wood = make(0.08, (t) => Math.sin(2 * Math.PI * 880 * t) * Math.exp(-t * 60)); S.kick = make(0.22, (t) => Math.sin(2 * Math.PI * (48 * t + 9 * (1 - Math.exp(-t * 30)))) * Math.exp(-t * 16));
    S.tick = make(0.03, (t) => Math.sign(Math.sin(2 * Math.PI * 1320 * t)) * 0.4 * Math.exp(-t * 90)); S.ok = make(0.22, (t) => Math.sin(2 * Math.PI * (t < 0.07 ? 880 : 1320) * t) * 0.6 * Math.exp(-t * 11)); S.no = make(0.2, (t) => Math.sign(Math.sin(2 * Math.PI * (t < 0.08 ? 330 : 247) * t)) * 0.3 * Math.exp(-t * 12));
    S.blip = make(0.035, (t) => Math.sin(2 * Math.PI * 620 * t) * 0.5 * (1 - t / 0.035)); S.boing = make(0.4, (t) => Math.sin(2 * Math.PI * (180 * t + 14 * Math.sin(t * 40) * Math.exp(-t * 7))) * Math.exp(-t * 7)); S.heart = make(0.6, (t) => [1047, 1319, 1568, 2093].reduce((v, f, i) => v + (t > i * 0.07 ? Math.sin(2 * Math.PI * f * t) * Math.exp(-(t - i * 0.07) * 9) : 0), 0) * 0.35);
    S.step = noise(0.05, 0.16); S.thud = make(0.25, (t) => (Math.sin(2 * Math.PI * 70 * t) + (Math.random() - 0.5) * 0.7) * Math.exp(-t * 18)); S.bang = noise(0.9, 0.2); S.save = make(0.7, (t) => [523, 659, 784].reduce((v, f, i) => v + (t > i * 0.12 ? Math.sin(2 * Math.PI * f * t) * Math.exp(-(t - i * 0.12) * 6) : 0), 0) * 0.35);
    timer = setInterval(sequence, 60); api.ready?.({ ac, S, make, noise, out, echo, RATE });
  }
  function play(b, { at = ac.currentTime, rate = 1, gain = 1, pan = 0, dur = 0, attack = 0.004, release = 0.12, loop = false, to = out, wet = 0 } = {}) {
    if (voices >= 24) return null; voices++; const s = ac.createBufferSource(), g = ac.createGain(), p = ac.createStereoPanner(); s.buffer = b; s.playbackRate.value = rate; s.loop = loop; p.pan.value = pan;
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(gain, at + attack); if (dur) { g.gain.setValueAtTime(gain, Math.max(at + attack, at + dur)); g.gain.linearRampToValueAtTime(0, at + Math.max(attack, dur) + release); }
    s.connect(g); g.connect(p); p.connect(to); if (wet) { const w = ac.createGain(); w.gain.value = wet; p.connect(w); w.connect(echo); }
    s.start(at); if (dur) s.stop(at + Math.max(attack, dur) + release + 0.02); s.onended = () => { voices--; s.disconnect(); g.disconnect(); p.disconnect(); }; return s;
  }
  function sequence() {
    if (!song || ac.state !== 'running') return; const spb = 60 / SONGS[song.id].bpm; if (ac.currentTime > song.t0 + (song.ev[song.i]?.beat ?? 0) * spb + 1) song.t0 += ac.currentTime - (song.t0 + (song.ev[song.i]?.beat ?? 0) * spb); // the page slept: go on, do not catch up
    for (;;) {
      const e = song.ev[song.i]; if (!e) { song.t0 += song.beats * spb; const c = compose(SONGS[song.id], ++song.pass, song.id); song.ev = c.events; song.beats = c.beats; song.i = 0; continue; }
      const t = song.t0 + e.beat * spb; if (t > ac.currentTime + 0.25) return; song.i++;
      const b = BAND[e.inst], mix = SONGS[song.id].mix[e.ch] || {}, opt = { at: Math.max(t, ac.currentTime), pan: mix.pan || 0, to: music };
      if (b) { const k = e.vel * (mix.gain || 1) * b[3]; play(S[e.inst], b[0] ? { ...opt, rate: 2 ** ((e.midi - 60) / 12), gain: k, dur: e.dur * spb, attack: Math.min(b[2], e.dur * spb * 0.5), release: 0.16, loop: true } : { ...opt, rate: 2 ** ((e.midi - 60) / 12), gain: k, dur: Math.max(e.dur * spb, 0.4), release: 0.3 }); }
      else if (S[e.inst]) play(S[e.inst], { ...opt, gain: e.vel * (mix.gain || 1) * 0.5 });
    }
  }
  const api = {
    start, vol, get on() { return !!ac; }, get voices() { return voices; }, get context() { return ac; }, get out() { return out; },
    volume(k, v) { vol[k] = v; if (music && k === 'music') music.gain.linearRampToValueAtTime(v * (speech ? 0.45 : 1), ac.currentTime + 0.1); },
    music(id) { if (!ac || song?.id === id) return; if (!SONGS[id]) { song = null; return; } const c = compose(SONGS[id], 0, id); song = { id, pass: 0, ev: c.events, beats: c.beats, i: 0, t0: ac.currentTime + 0.15 }; },
    /** Notes at once or in a row, on an instrument of the band: [[seconds from now, midi, seconds long, loud], ...]. */
    notes(inst, list, gain = 1) { const b = BAND[inst]; if (!ac || !b) return; for (const [t, m, d, v = 1] of list) play(S[inst], { at: ac.currentTime + t, rate: 2 ** ((m - 60) / 12), gain: b[3] * v * gain * vol.sound, dur: d, attack: b[0] ? Math.min(b[2], d * 0.4) : 0.004, release: 0.25, loop: !!b[0], wet: 0.5 }); },
    /** A sound at a place, as heard from the camera. */
    sound(n, gain = 1, at = null, cam = null, rate = 1) {
      if (!ac || !S[n]) return; let pan = 0; if (at && cam) { const d = [at[0] - cam.eye[0], at[1] - cam.eye[1], at[2] - cam.eye[2]], l = Math.hypot(...d); gain *= Math.min(1, 4 / (l + 1)); pan = (d[0] * cam.right[0] + d[2] * cam.right[2]) / (l + 1) * 0.8; if (gain < 0.03) return; }
      play(S[n], { gain: gain * vol.sound, pan, rate, wet: 0.3 });
    },
    /** One of her recordings. Gives { talking } that turns false when it is over. */
    say(file, gain = 1) {
      const line = { talking: true, loud: 0 }; if (!ac) { line.talking = false; return line; }
      if (!clips.has(file)) clips.set(file, fetch(new URL(`${file}.m4a`, base)).then((r) => r.arrayBuffer()).then((b) => ac.decodeAudioData(b)));
      clips.get(file).then((b) => {
        if (speech) try { speech.stop(); } catch { /* over already */ } speech = ac.createBufferSource(); const me = speech, g = ac.createGain(), an = ac.createAnalyser(); an.fftSize = 256; const d = new Uint8Array(256); g.gain.value = 1.5 * gain * vol.sound; me.buffer = b; me.connect(g); g.connect(an); an.connect(out); const w = ac.createGain(); w.gain.value = 0.25; g.connect(w); w.connect(echo); me.start(); music.gain.linearRampToValueAtTime(vol.music * 0.45, ac.currentTime + 0.15);
        line.level = () => { an.getByteTimeDomainData(d); let m = 0; for (const x of d) m = Math.max(m, Math.abs(x - 128)); return m / 128; };
        me.onended = () => { line.talking = false; if (speech === me) { speech = null; music.gain.linearRampToValueAtTime(vol.music, ac.currentTime + 0.4); } };
      }).catch(() => { line.talking = false; }); return line;
    },
    hush() { if (speech) try { speech.stop(); } catch { /* over already */ } },
    pause(on) { if (ac) on ? ac.suspend() : ac.resume(); },
  };
  return api;
}

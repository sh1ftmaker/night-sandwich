// The noises of a wet Tuesday, all made here. The rain never stops; it only gets further away.
const TAU = Math.PI * 2, exp = Math.exp, sin = Math.sin, rnd = () => Math.random() * 2 - 1, sq = (x) => Math.sign(sin(x));
export const VOICE = { YOU: ['va', 1.0], 'MRS. BELL': ['vb', 1.55], DENNIS: ['va', 0.7], RICK: ['va', 0.82], TERRY: ['vc', 0.92], 'LITTLE PAUL': ['vb', 1.95], GRAHAM: ['vc', 0.72], MEL: ['vb', 1.1] };
//             rain gain, its lowpass, gutter, hum, tv, fridge, traffic, compressor
const PLACES = [[0.22, 420, 0, 0.055, 0.2, 0, 0, 0], [0.3, 900, 0, 0.02, 0, 0, 0.02, 0.09], [0.62, 7000, 0.22, 0, 0, 0, 0.11, 0], [0.12, 380, 0, 0.05, 0, 0.11, 0, 0.03], [0.26, 460, 0, 0.045, 0.05, 0.1, 0, 0]];

export function createSounds(snd) {
  let A = null, place = 0, inside = 1, dog = 3;
  snd.ready = ({ ac, S, make, out }) => {
    const hiss = (len, f, k = 1) => { let l = 0; return make(len, (t) => { l += (rnd() - l) * k; return l * f(t); }); };
    S.rumble = make(1.7, (t) => { const a = 58 + 16 * sin(TAU * 1.9 * t) + 9 * sin(TAU * 5.3 * t); return (sin(TAU * a * t) + 0.5 * sin(TAU * a * 2.02 * t)) * (0.55 + 0.45 * sin(TAU * (9 + 5 * t) * t)) * Math.min(1, t * 9) * Math.min(1, (1.7 - t) * 3) * 0.9; });
    S.flop = make(0.17, (t) => (sin(TAU * (210 * t - 380 * t * t)) * exp(-t * 26) * 0.7 + rnd() * exp(-t * 60) * 0.7 + (t > 0.055 ? rnd() * exp(-(t - 0.055) * 70) * 0.4 : 0)));
    let a = 0; S.pat = make(0.13, (t) => { a += (rnd() - a) * 0.25; return a * 2 * exp(-t * 34) + sin(TAU * 120 * t) * exp(-t * 45) * 0.4; });
    let b = 0; S.splosh = make(0.55, (t) => { b += (rnd() - b) * (0.5 - t * 0.6); return b * 1.7 * exp(-t * 7) + sin(TAU * (260 + 500 * t) * t) * exp(-t * 14) * 0.35; });
    S.ding = make(1.3, (t) => (sin(TAU * 1318 * t) + 0.4 * sin(TAU * 2640 * t) + 0.2 * sin(TAU * 3950 * t)) * exp(-t * 3.6) * 0.5);
    S.key = make(0.5, (t) => [0, 0.07, 0.19, 0.34].reduce((v, s, i) => v + (t > s ? (rnd() * 0.6 + sin(TAU * [3100, 2500, 1900, 420][i] * t)) * exp(-(t - s) * (i === 3 ? 30 : 75)) * [0.4, 0.4, 0.5, 0.9][i] : 0), 0));
    S.rattle = make(0.42, (t) => { const u = t * 9 % 1 / 9; return (rnd() * 0.7 + sin(TAU * 640 * t) * 0.5) * exp(-u * 48) * (t < 0.36 ? 0.85 : 0); });
    S.creak = make(0.5, (t) => sq(TAU * (90 + 60 * sin(t * 7)) * t) * 0.22 * sin(Math.PI * t / 0.5)); S.shut = make(0.28, (t) => (sin(TAU * 82 * t) + rnd() * 0.6) * exp(-t * 20));
    S.slide = hiss(0.75, (t) => sin(Math.PI * t / 0.75) * 1.3, 0.2); S.groan = make(2.3, (t) => (sq(TAU * (46 + 9 * sin(t * 2.4)) * t) * 0.3 + sin(TAU * (232 + 40 * sin(t * 1.7) + 18 * sin(t * 9)) * t) * 0.35 + rnd() * 0.08) * Math.min(1, t * 3) * Math.min(1, (2.3 - t) * 4));
    S.fall = make(1.0, (t) => (sin(TAU * (520 - 330 * t) * t) * 0.35 + rnd() * 0.3) * Math.min(1, t * 9)); S.clunk = make(1.2, (t) => (sin(TAU * 61 * t) * 1.1 + sin(TAU * 143 * t) * 0.6 + sin(TAU * 377 * t) * 0.35 + rnd() * exp(-t * 20)) * exp(-t * 5)); S.press = make(0.16, (t) => (t < 0.02 ? rnd() : sin(TAU * 190 * t)) * exp(-t * 25)); S.buzz = make(0.12, (t) => (sq(TAU * 100 * t) * 0.3 + rnd() * 0.2) * (t < 0.09 ? 1 : 0));
    S.peep = make(0.95, (t) => (sin(TAU * 2950 * t + 5 * sin(TAU * 38 * t)) * 0.6 + rnd() * 0.18) * Math.min(1, t * 60) * Math.min(1, (0.95 - t) * 12)); S.chomp = make(0.2, (t) => (rnd() * 0.8 + sq(TAU * 150 * t) * 0.3) * exp(-t * 26)); S.mrr = make(0.6, (t) => sq(TAU * 27 * t) * sin(TAU * (330 - 170 * t) * t) * 0.35 * sin(Math.PI * t / 0.6)); S.yowl = make(0.32, (t) => sin(TAU * (640 + 900 * t * (0.32 - t) * 8) * t) * 0.5 * sin(Math.PI * t / 0.32));
    S.crunch = make(0.75, (t) => { const u = t * 11 % 1 / 11, q = Math.floor(t * 11); return Math.round(rnd() * 5) / 5 * exp(-u * (40 + q * 6)) * (1 - t) * 0.95; }); S.pip = make(0.16, (t) => sin(TAU * (900 + 3400 * t) * t) * exp(-t * 22) * 0.8); S.drip = make(0.16, (t) => sin(TAU * (900 + 2200 * t) * t) * exp(-t * 32) * 0.7); S.plop = make(0.26, (t) => sin(TAU * (300 + 1300 * t) * t) * exp(-t * 15) * 0.9); S.chime = make(1.1, (t) => (sin(TAU * 784 * t) * exp(-t * 4) + (t > 0.24 ? sin(TAU * 622 * t) * exp(-(t - 0.24) * 4) : 0)) * 0.42);
    const pings = Array.from({ length: 44 }, () => [Math.random() ** 0.7 * 1.1, 2400 + Math.random() * 4200]); S.coins = make(1.5, (t) => pings.reduce((v, [s, f]) => v + (t > s && t - s < 0.13 ? sin(TAU * f * t) * exp(-(t - s) * 34) * 0.2 : 0), 0)); S.roll = make(1.7, (t) => sin(TAU * (3100 + 300 * sin(t * (14 + t * 16))) * t) * 0.13 * (1.7 - t)); S.wrap = make(0.7, (t) => rnd() * (sin(t * 61) * sin(t * 23) > 0.25 ? 0.5 : 0.05) * (1 - t)); S.scrib = make(0.6, (t) => rnd() * 0.3 * Math.max(0, sin(t * 52)));
    S.bark = make(0.24, (t) => (sq(TAU * (390 - 500 * t) * t) * 0.4 + rnd() * 0.25) * sin(Math.PI * Math.min(1, t / 0.22))); S.thunder = hiss(3, (t) => 5 * exp(-t * 1.4) * Math.min(1, t * 4), 0.02); S.gulp = make(0.3, (t) => sin(TAU * (190 - 260 * t) * t) * exp(-t * 9)); S.timp = make(1.2, (t) => (sin(TAU * (74 - 6 * t) * t) + 0.4 * sin(TAU * 111 * t)) * exp(-t * 3.8));
    // voices: three throats, no words
    for (const [n, f, h] of [['va', 132, [1, 0.8, 0.9, 0.5, 0.3, 0.1]], ['vb', 165, [1, 0.5, 0.2, 0.35, 0.3]], ['vc', 118, [0.7, 0.5, 0.9, 0.8, 0.25, 0.3, 0.2]]]) S[n] = make(0.095, (t) => h.reduce((v, k, i) => v + k * sin(TAU * f * (i + 1) * (1 + 0.35 * sin(t * 30)) * t), 0) * 0.3 * sin(Math.PI * t / 0.095));
    // ---- what is always there
    const loop = (buf, type, freq, q = 0.5) => { const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = buf; s.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = 0; s.connect(f); f.connect(g); g.connect(out); s.start(0, Math.random() * buf.duration); return { f, g }; };
    const white = make(4, () => rnd() * 0.7), RND = Array.from({ length: 200 }, () => Math.random()), tv = make(7, (t) => { const w = Math.floor(t * 6.5), r = RND[w % 200], tune = t % 7 > 5.2; return tune ? sq(TAU * [523, 659, 784, 1047, 784, 659][Math.floor(t * 8) % 6] * t) * 0.35 + rnd() * 0.5 : (r > 0.22 ? sq(TAU * (120 + r * 120 + 25 * sin(t * 21)) * t) * 0.6 * Math.abs(sin(t * 20.4)) : 0); });
    A = { ac, rain: loop(white, 'lowpass', 400), gutter: loop(white, 'bandpass', 560, 0.9), hum: loop(make(1, (t) => (sq(TAU * 100 * t) * 0.3 + sin(TAU * 200 * t) * 0.3 + sq(TAU * 300 * t) * 0.1)), 'highpass', 90), tv: loop(tv, 'lowpass', 620), fridge: loop(make(2, (t) => sin(TAU * 60 * t) * 0.6 + sin(TAU * 119.5 * t) * 0.35 + rnd() * 0.08), 'lowpass', 900), traffic: loop(white, 'lowpass', 130), comp: loop(make(1, (t) => sin(TAU * 50 * t) * 0.6 + sq(TAU * 25 * t) * 0.2), 'lowpass', 240) }; api.go(place, 1);
  };
  const api = {
    /** The noise of a place. quiet: 0..1, how much of it is heard. */
    go(p, quiet = inside) { place = p; inside = quiet; if (!A) return; const t = A.ac.currentTime, v = PLACES[p], k = quiet * snd.vol.sound, set = (n, x) => n.g.gain.setTargetAtTime(x * k, t, 0.09); set(A.rain, v[0]); A.rain.f.frequency.setTargetAtTime(v[1], t, 0.07); [['gutter', 2], ['hum', 3], ['tv', 4], ['fridge', 5], ['traffic', 6], ['comp', 7]].forEach(([n, i]) => set(A[n], v[i])); },
    /** The dog has been at it for twenty minutes. */
    tick(dt) { if ((dog -= dt) < 0) { dog = 2.6 + Math.random() * 4; if (place === 2 && inside > 0.5) { snd.sound('bark', 0.1, null, null, 0.94); setTimeout(() => snd.sound('bark', 0.08, null, null, 0.88), 330); } } },
    voice(who, loud) { const v = VOICE[who]; if (v) snd.sound(v[0], loud ? 0.62 : 0.4, null, null, v[1] * (0.9 + Math.random() * 0.24) * (loud ? 1.18 : 1)); },
    sting() { snd.notes('brass', [[0, 48, 1.7], [0, 54, 1.7], [0, 60, 1.7], [0, 63, 1.7], [0.02, 66, 1.7]], 1.1); snd.notes('strings', [[0, 72, 1.9], [0, 78, 1.9], [0, 81, 1.9]], 1.3); snd.sound('timp', 1); },
    heaven() { snd.notes('choir', [[0, 60, 3.6], [0.08, 67, 3.6], [0.16, 72, 3.5], [0.25, 76, 3.4], [0.35, 79, 3.3], [0.5, 84, 3]], 1.25); snd.notes('harp', [60, 64, 67, 72, 76, 79, 84, 88, 91].map((m, i) => [0.1 + i * 0.09, m, 0.8]), 0.5); },
    prize(big) { const T = big ? [[0, 67, 0.11], [0.12, 67, 0.11], [0.24, 67, 0.11], [0.36, 72, 0.3], [0.68, 70, 0.14], [0.84, 72, 0.9]] : [[0, 72, 0.1], [0.11, 76, 0.1], [0.22, 79, 0.45]]; snd.notes('brass', T.flatMap(([t, m, d]) => [[t, m, d], [t, m - 5, d, 0.8], [t, m - 12, d, 0.8]]), 1.0); if (big) { snd.sound('timp', 0.9); snd.notes('bell', [[0.84, 84, 1.2], [0.9, 91, 1.2]], 0.6); } },
  };
  return api;
}

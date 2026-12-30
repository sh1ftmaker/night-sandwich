// Three tunes: one to run after a shoe, one to buy a sandwich by, one to go home to. Instruments: BAND in engine/sound.js, and kick, snare, hat, brush, wood, crash.
import { bassNote, fifthNote, voicing } from '../engine/theory.js';

const chase = {
  bpm: 176, beats: 4, form: 'AABA', jitter: 0.008, mix: { lead: { gain: 0.95, pan: 0.1 }, two: { gain: 0.7, pan: -0.3 }, keys: { gain: 0.55, pan: 0.3 }, bass: { gain: 1.1 }, drums: { gain: 0.85 } },
  sections: {
    A: [['F', 'C5:0.5 C5:0.5 F5:1 C5:0.5 D5:0.5 C5:1'], ['F', 'A4:0.5 C5:0.5 F5:0.5 A5:0.5 G5:1 F5:1'], ['C7', 'G5:0.5 G5:0.5 E5:1 C5:0.5 D5:0.5 E5:1'], ['F', 'F5:0.5 E5:0.5 F5:0.5 G5:0.5 A5:1 r:1'], ['Bb', 'D5:0.5 D5:0.5 F5:1 D5:0.5 F5:0.5 Bb5:1'], ['F', 'A5:0.5 G5:0.5 F5:0.5 D5:0.5 C5:1 A4:1'], ['G7', 'B4:0.5 D5:0.5 G5:0.5 F5:0.5 D5:1 B4:1'], ['C7 F', 'C5:0.5 D5:0.5 E5:0.5 G5:0.5 F5:1 r:1']],
    B: [['Dm', 'D5:0.25 E5:0.25 F5:0.5 D5:0.5 A5:0.5 F5:1 D5:1'], ['A7', 'C#5:0.5 E5:0.5 A5:0.5 G5:0.5 E5:1 C#5:1'], ['Dm', 'D5:0.5 F5:0.5 A5:0.5 D6:0.5 A5:1 F5:1'], ['A7', 'E5:0.5 E5:0.5 F5:0.5 E5:0.5 C#5:2'], ['Bb', 'D5:0.5 F5:0.5 Bb5:1 A5:0.5 G5:0.5 F5:1'], ['F', 'C5:0.5 F5:0.5 A5:1 G5:0.5 F5:0.5 C5:1'], ['G7', 'D5:0.5 D5:0.5 F5:0.5 F5:0.5 G5:0.5 G5:0.5 B5:1'], ['C7', 'C6:1 r:0.5 C5:0.5 C5:0.5 C5:0.5 C5:1']],
  },
  arrange(b) {
    for (const n of b.melody) { b.add('lead', b.sec === 'B' && b.pass % 2 ? 'accordion' : 'brass', n.beat, n.midi, n.dur * 0.7, 0.85); if (b.bar > 7) b.add('two', 'brass', n.beat, n.midi - 12, n.dur * 0.6, 0.5); }
    for (const s of b.segs) for (let t = 0; t < s.len; t++) { b.add('bass', 'tuba', s.start + t, t % 2 ? fifthNote(s.chord, 34) : bassNote(s.chord, 34), 0.5, 0.95); for (const v of voicing(s.chord, 62, 3)) b.add('keys', 'accordion', s.start + t + 0.5, v, 0.22, 0.6); }
    for (let t = 0; t < 4; t++) { b.add('drums', 'kick', t, 60, 0.2, 0.9); b.add('drums', 'snare', t + 0.5, 60, 0.1, 0.75); b.add('drums', 'wood', t + 0.25, 60, 0.1, t % 2 ? 0.7 : 0.35); b.add('drums', 'hat', t + 0.75, 60, 0.1, 0.5); } if (b.i === 7) for (let t = 0; t < 8; t++) b.add('drums', 'snare', 2 + t / 4, 60, 0.1, 0.4 + t * 0.06); if (b.i === 0) b.add('drums', 'crash', 0, 60, 0.5, 0.6);
  },
};
const muzak = {
  bpm: 108, beats: 4, form: 'AAB', jitter: 0.012, mix: { lead: { gain: 0.5, pan: 0.15 }, keys: { gain: 0.32, pan: -0.25 }, bass: { gain: 0.6 }, drums: { gain: 0.28 } },
  sections: {
    A: [['Cmaj7', 'G5:1.5 E5:0.5 E5:1 D5:1'], ['Am7', 'E5:1.5 C5:0.5 C5:2'], ['Dm7', 'F5:1.5 D5:0.5 D5:1 C5:1'], ['G7', 'B4:3 r:1'], ['Em7', 'G5:1.5 B5:0.5 B5:1 A5:1'], ['A7', 'G5:1 E5:1 C#5:2'], ['Dm7 G7', 'F5:1 A5:1 G5:1 F5:1'], ['Cmaj7', 'E5:3 r:1']],
    B: [['Fmaj7', 'A5:2 G5:1 F5:1'], ['Em7', 'G5:2 E5:2'], ['Dm7', 'F5:1 E5:1 D5:1 A4:1'], ['Cmaj7', 'C5:3 r:1'], ['Fmaj7', 'A5:2 C6:1 A5:1'], ['Em7 A7', 'G5:2 E5:2'], ['Dm7', 'D5:1 F5:1 A5:1 F5:1'], ['G7sus4 G7', 'G5:3 r:1']],
  },
  arrange(b) {
    const lead = ['organ', 'vibes', 'flute'][b.pass % 3]; for (const n of b.melody) b.add('lead', lead, n.beat, n.midi, n.dur * 0.9, 0.7);
    for (const s of b.segs) { for (const t of [0, 1.5, 2.5].filter((x) => x < s.len)) for (const v of voicing(s.chord, 60, 4)) b.add('keys', 'guitar', s.start + t, v, 0.5, 0.4); b.add('bass', 'upright', s.start, bassNote(s.chord), 1.3, 0.7); if (s.len > 2) { b.add('bass', 'upright', s.start + 1.5, bassNote(s.chord), 0.4, 0.4); b.add('bass', 'upright', s.start + 2, fifthNote(s.chord), 1.3, 0.6); } }
    for (let t = 0; t < 8; t++) b.add('drums', 'hat', t / 2, 60, 0.1, t % 2 ? 0.3 : 0.5); for (const t of [0, 1.5, 3]) b.add('drums', 'wood', t, 60, 0.1, 0.4);
  },
};
const home = {
  bpm: 76, beats: 3, form: 'AAB', swing: 0.58, jitter: 0.02, mix: { lead: { gain: 0.7, pan: 0.1 }, keys: { gain: 0.42, pan: -0.2 }, bass: { gain: 0.8 }, drums: { gain: 0.3 } },
  sections: {
    A: [['Fmaj7', 'A4:1 C5:1 E5:1'], ['Dm7', 'D5:2 C5:1'], ['Gm7', 'Bb4:1 D5:1 F5:1'], ['C7', 'E5:3'], ['Fmaj7', 'F5:1 E5:1 C5:1'], ['Bbmaj7', 'D5:2 F5:1'], ['Gm7 C7', 'G5:1.5 E5:1.5'], ['F', 'F5:3']],
    B: [['Bbmaj7', 'F5:1 G5:1 A5:1'], ['Am7', 'G5:2 E5:1'], ['Gm7', 'D5:1 F5:1 Bb5:1'], ['C7', 'A5:1 G5:2'], ['Bbmaj7', 'D5:1 F5:1 A5:1'], ['Am7 D7', 'G5:1.5 F#5:1.5'], ['Gm7 C7', 'F5:1 E5:1 D5:1'], ['F', 'C5:3']],
  },
  arrange(b) {
    const quiet = b.pass === 0 && b.bar < 8; for (const n of b.melody) b.add('lead', b.sec === 'B' ? 'accordion' : 'vibes', n.beat, n.midi, n.dur * 0.95, 0.6);
    for (const s of b.segs) { const v = voicing(s.chord, 58, 4); b.add('bass', 'upright', s.start, bassNote(s.chord), 1.2, 0.7); for (let t = 1; t < s.len; t++) for (const m of v) b.add('keys', 'guitar', s.start + t, m, 0.7, 0.36); }
    if (!quiet) { b.add('drums', 'brush', 1, 60, 0.2, 0.5); b.add('drums', 'brush', 2, 60, 0.2, 0.4); }
  },
};
export const SONGS = { chase, muzak, home };

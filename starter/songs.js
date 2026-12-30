// The game's songs. One short tune to start from. Instruments: the names in BAND in engine/sound.js, plus kick, snare, hat, brush, wood, crash.
import { bassNote, fifthNote, voicing } from '../engine/theory.js';

const plaza = {
  bpm: 96, beats: 4, form: 'AABA', jitter: 0.012, mix: { lead: { gain: 0.8, pan: 0.1 }, keys: { gain: 0.45, pan: -0.25 }, bass: { gain: 0.9 }, drums: { gain: 0.5 } },
  sections: {
    A: [['Cmaj7', 'E5:1 G5:0.5 A5:0.5 G5:2'], ['Am7', 'E5:1 C5:0.5 D5:0.5 E5:2'], ['Fmaj7', 'A4:0.5 C5:0.5 E5:1 D5:1 C5:1'], ['G7sus4 G7', 'D5:3 r:1']],
    B: [['Fmaj7', 'A5:1.5 G5:0.5 E5:2'], ['Em7', 'G5:1.5 E5:0.5 D5:2'], ['Dm7', 'F5:1 E5:0.5 D5:0.5 C5:1 A4:1'], ['G7', 'B4:1 D5:1 G5:2']],
  },
  arrange(b) {
    const lead = ['flute', 'musicbox', 'accordion', 'vibes'][b.pass % 4]; for (const n of b.melody) b.add('lead', lead, n.beat, n.midi, n.dur, 0.6);
    for (const s of b.segs) { const v = voicing(s.chord, 60, 4); for (let t = 0; t < s.len * 2; t++) b.add('keys', 'guitar', s.start + t / 2, v[[0, 2, 1, 3][t % 4]], 0.5, 0.45); b.add('bass', 'upright', s.start, bassNote(s.chord), 1.4, 0.7); if (s.len > 2) b.add('bass', 'upright', s.start + 2, fifthNote(s.chord), 1.4, 0.55); }
    if (b.pass || b.bar > 3) for (let t = 0; t < 4; t++) { b.add('drums', t % 2 ? 'brush' : 'kick', t, 60, 0.2, t % 2 ? 0.4 : 0.6); b.add('drums', 'hat', t + 0.5, 60, 0.1, 0.25); }
  },
};
export const SONGS = { plaza };

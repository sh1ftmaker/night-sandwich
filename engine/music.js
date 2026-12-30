// From a written song to notes. A song: { bpm, beats a bar, form: 'AAB', sections: { A: [[chords, melody], ...] }, mix, arrange(bar), swing, jitter }.
// Chords: 'Am7 D9' share the bar. Melody: 'F#5:2 r:0.5 A5:0.5', name and beats, r a rest. See game/songs.js.
import { hashString, parseBar, parseChord, seeded } from './theory.js';

const parsed = new Map();
function bars(song) {
  let list = parsed.get(song); if (list) return list; list = [];
  for (const sec of song.form) song.sections[sec].forEach(([chords, melody], i) => {
    const names = chords.split(' '), len = song.beats / names.length, mel = parseBar(melody);
    if (Math.abs(mel.length - song.beats) > 1e-6) throw new Error(`bar ${sec}${i + 1} "${melody}" is ${mel.length} beats, not ${song.beats}`);
    list.push({ sec, i, melody: mel.notes, segs: names.map((n, j) => ({ chord: parseChord(n), start: j * len, len })) });
  });
  parsed.set(song, list); return list;
}
const swung = (x, s) => { const w = Math.floor(x + 1e-6), f = Math.max(0, x - w); return w + (f < 0.5 ? f * (s / 0.5) : s + (f - 0.5) * ((1 - s) / 0.5)); };

/** Once through the song. pass counts up, so arrange() can play it differently each time. Gives { beats, events by time }. */
export function compose(song, pass = 0, name = '') {
  const list = bars(song), rng = seeded(hashString(name) + (pass % 8) * 7919), events = [], spb = 60 / song.bpm;
  list.forEach((bar, index) => song.arrange({
    pass, rng, bar: index, ...bar, len: song.beats, next: list[(index + 1) % list.length].segs[0].chord,
    add(ch, inst, beat, midi, dur, vel) {
      let start = index * song.beats + beat, end = start + dur; if (song.swing) { start = swung(start, song.swing); end = swung(end, song.swing); }
      const human = song.jitter ? (rng() - 0.5) * (song.jitter / spb) : 0;
      events.push({ beat: Math.max(0, start + human), ch, inst, midi, dur: Math.max(0.05, end - start), vel: Math.max(0.02, Math.min(1, vel * (0.94 + rng() * 0.12))) });
    },
  }));
  return { beats: list.length * song.beats, events: events.sort((a, b) => a.beat - b.beat) };
}

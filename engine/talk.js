// A conversation in a text box, with the speaker's portrait. Steps by name; the first is 'start':
//   { text, ask: [[words, next step], ...] }  or  { text, next }  or  { text } which ends it. do(): runs when the step begins.
// A step may be a function that gives one, so it can depend on what happened. const t = createTalk(stage, body, name, steps); t.update(dt); t.paint()
export function createTalk(stage, body, name, steps, onEnd = () => {}) {
  const { pad, snd, ui, lay } = stage; let s = null, shown = 0, pick = 0, rows = [], gap = 11;
  const t = {
    body, over: false,
    end() { if (t.over) return; t.over = true; stage.portrait = null; onEnd(); },
    step(k) { const v = steps[k]; if (!v) { t.end(); return; } s = typeof v === 'function' ? v() : v; shown = pick = 0; rows = []; s.do?.(); },
    update(dt) {
      if (t.over) return; const n = Math.floor(shown), len = s.text.length; shown = Math.min(len, shown + dt * 32); if (Math.floor(shown) > n && n % 3 === 0) snd.sound('blip', 0.25);
      const full = shown >= len, p = pad.spot(lay.W, lay.H), row = p && full && s.ask ? rows.findIndex((y) => Math.abs(p[1] - y) <= gap / 2) : -1; if (row >= 0) pick = row;
      if (pad.hit('a') || row >= 0 || (pad.hit('tap') && !(full && s.ask))) { if (!full) shown = len; else if (s.ask) { snd.sound('ok', 0.5); t.step(s.ask[pick][1]); } else if (s.next) t.step(s.next); else t.end(); }
      else if (full && s.ask) { const l = s.ask.length, d = (pad.hit('down') ? 1 : 0) - (pad.hit('up') ? 1 : 0); if (d) { pick = (pick + l + d) % l; snd.sound('tick', 0.4); } if (pad.hit('b')) t.end(); }
    },
    paint() {
      if (t.over) return; const { W, H } = lay, foot = H - lay.bottom, thumbs = pad.device === 'touch', full = shown >= s.text.length, words = ui.wrap(s.text, W - 34), asks = s.ask && full ? s.ask : [], n = words.length;
      gap = thumbs ? 17 : 11; const h = Math.max(46, 24 + n * 11 + (asks.length ? 5 + asks.length * gap : 0)), y = foot - 6 - h;
      ui.box(8, y, W - 16, h); ui.box(14, y - 61, 60, 60, 1); ui.hole(17, y - 58, 54, 54); stage.portrait = { body, box: [17, y - 58, 54, 54] };
      ui.box(78, y - 16, ui.width(name) + 14, 15, 1); ui.text(name, 85, y - 12, '#ffffff');
      let left = Math.floor(shown); words.forEach((l, i) => { if (left > 0) ui.text(l.slice(0, left), 17, y + 9 + i * 11); left -= l.length + 1; });
      rows = asks.map((_, i) => y + 14 + n * 11 + i * gap + (gap >> 1)); asks.forEach(([w], i) => { if (i === pick) ui.hand(20, rows[i] - 4); ui.text(w, 30, rows[i] - 4, i === pick ? '#ffe08a' : '#b8a8d8'); });
      if (full && !s.ask && stage.time % 0.8 < 0.5) ui.hand(W - 20, foot - 18);
    },
  };
  t.step('start'); return t;
}

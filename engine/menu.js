// A list over the picture. Items: { name, do() } to choose, or { name, value() -> text, turn(-1 or 1) } to set. menu.update() gives false once closed.
export function createMenu(stage, title, items) {
  const { pad, snd, ui, lay } = stage; let pick = 0, old = false;
  return {
    update() {
      const thumbs = pad.device === 'touch', n = items.length, gap = thumbs ? 21 : 17, w = Math.min(210, lay.W - 12), h = 40 + n * gap, x = (lay.W - w) >> 1, y0 = (lay.H - h) >> 1;
      const d = (pad.hit('down') ? 1 : 0) - (pad.hit('up') ? 1 : 0); if (d) { pick = (pick + n + d) % n; snd.sound('tick', 0.4); }
      const p = pad.spot(lay.W, lay.H), over = p && p[0] > x && p[0] < x + w ? Math.floor((p[1] - y0 - 28) / gap) : -1, on = over >= 0 && over < n; if (on) pick = over;
      const it = items[pick], yes = pad.hit('a') || on; let open = !(pad.hit('b') || (pad.hit('start') && old)); old = true;
      if (it.turn) { const t = pad.hit('left') || (on && p[0] < x + 116) ? -1 : pad.hit('right') || yes ? 1 : 0; if (t) { it.turn(t); stage.apply(); stage.keep(); snd.sound('tick', 0.4); } }
      else if (yes) { snd.sound('ok', 0.4); open = false; it.do?.(); }
      ui.box(x, y0, w, h); ui.mid(title, y0 + 9, '#ffe08a');
      items.forEach((o, i) => { const y = y0 + 28 + i * gap + ((gap - 9) >> 1); if (i === pick) ui.hand(x + 10, y); ui.text(o.name, x + 20, y, i === pick ? '#ffffff' : '#b8a8d8'); if (o.value) ui.text(o.value(), x + 116, y, '#ff9ad0'); });
      return open;
    },
  };
}

/** The settings every game here has. */
export function settings(stage) {
  const o = stage.opt, bar = (k) => ({ value: () => '|'.repeat(o[k]) + '.'.repeat(10 - o[k]), turn: (d) => { o[k] = Math.max(0, Math.min(10, o[k] + d)); } }), W = [1, 0.5, 0];
  return [{ name: 'Picture', value: () => (o.tube ? 'OLD SET' : 'SHARP'), turn: () => { o.tube = o.tube ? 0 : 1; } }, { name: 'Wobble', value: () => ['FULL', 'LIGHT', 'OFF'][W.indexOf(o.wobble)], turn: (d) => { o.wobble = W[(W.indexOf(o.wobble) + 3 + d) % 3]; } }, { name: 'Music', ...bar('music') }, { name: 'Sound', ...bar('sound') }];
}

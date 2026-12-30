// Keys, mouse, game pad and thumbs, all into one pad: a stick, a camera stick and buttons that are `hit` once.
// Thumbs: the stick stays in the bottom left corner, pushed far the
// player runs; anywhere else a drag looks and a tap is the action; two fingers on the right zoom; a quick nod or shake of the view is yes or no.
const KEYS = { KeyE: 'a', Enter: 'a', Space: 'a', KeyF: 'b', Backspace: 'b', KeyR: 'x', KeyC: 'y', Escape: 'start', KeyP: 'start' };
const PAD = { 0: 'a', 1: 'b', 2: 'x', 3: 'y', 9: 'start', 4: 'l', 5: 'r' };
const STICK_R = 54, GRAB = 1.9, DEAD = 0.14, RUN_AT = 0.85, LOOK = 0.0056, TAP_PX = 12, TAP_MS = 320, STROKE = 0.07, REVERSE = 0.02, QUICK = 0.34;

/** One axis of a drag, cut into strokes that go one way. */
function strokes() {
  let dir = 0, amp = 0, back = 0, start = 0, cross = 0, last = 0; const done = [], close = (t) => { if (dir && amp > 0.008) done.push({ dir, amp, time: t - start, end: t, cross }); while (done.length > 4) done.shift(); dir = 0; };
  return { done, reset() { dir = 0; done.length = 0; }, feed(d, other, t) {
    if (t - last > 0.14 && dir) close(last); if (!d) { cross += Math.abs(other); return; } last = t; const s = Math.sign(d); if (!dir) { dir = s; amp = back = cross = 0; start = t; }
    if (s === dir) { amp += Math.abs(d); back = 0; cross += Math.abs(other); } else if ((back += Math.abs(d)) > REVERSE) { close(t); dir = s; amp = back; back = 0; start = t; cross = Math.abs(other); }
  }, end(t) { close(t); } };
}

export function createInput(canvas) {
  const ask = new URLSearchParams(location.search).get('touch'), down = new Set(), hit = new Set(), was = {};
  const pad = { x: 0, y: 0, run: false, turn: 0, look: 0, tilt: 0, zoom: 1, touch: ask === '1' || (ask !== '0' && matchMedia('(pointer: coarse)').matches), device: 'keys', at: null, walks: false, held: false, gesture: () => {} };
  addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey) return; if (!e.repeat) { down.add(e.code); if (KEYS[e.code]) hit.add(KEYS[e.code]); if (/^(Arrow|Key[WASD])/.test(e.code)) hit.add({ ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right' }[e.code]); } pad.device = 'keys'; if (/^(Arrow|Space|Backspace)/.test(e.code)) e.preventDefault(); });
  addEventListener('keyup', (e) => down.delete(e.code)); addEventListener('blur', () => { down.clear(); drop(); });

  // ---- a mouse: drag to look, click to choose
  let drag = null;
  canvas.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch') return; drag = { id: e.pointerId, x: e.clientX, y: e.clientY, far: 0 }; try { canvas.setPointerCapture(e.pointerId); } catch { /* gone already */ } });
  canvas.addEventListener('pointermove', (e) => { if (drag?.id !== e.pointerId) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; pad.look -= dx * 0.006; pad.tilt += dy * 0.004; drag.far += Math.abs(dx) + Math.abs(dy); drag.x = e.clientX; drag.y = e.clientY; });
  const up = (e) => { if (drag?.id !== e.pointerId) return; if (drag.far < 6 && e.type === 'pointerup') { hit.add('tap'); pad.at = [e.clientX, e.clientY]; } drag = null; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);

  // ---- thumbs
  const menu = document.getElementById('menu'), ring = document.getElementById('stick'), knob = ring.firstElementChild, T = { x: 0, y: 0, run: false }, vertical = strokes(), sideways = strokes(); let stick = null, look = null, pinch = null, told = -9;
  menu.addEventListener('click', () => { hit.add('start'); pad.device = 'touch'; });
  function feed() {
    if (!stick) { T.x = T.y = 0; T.run = false; ring.classList.remove('held', 'run'); knob.style.transform = ''; return; }
    const dx = stick.x - stick.cx, dy = stick.y - stick.cy, l = Math.hypot(dx, dy) || 1, raw = Math.min(1, l / STICK_R), walk = raw <= DEAD ? 0 : Math.min(1, (raw - DEAD) / (RUN_AT - DEAD)), k = Math.min(1, STICK_R / l);
    T.x = dx / l * walk; T.y = -dy / l * walk; T.run = raw >= RUN_AT; knob.style.transform = `translate(${dx * k}px, ${dy * k}px)`; ring.classList.add('held'); ring.classList.toggle('run', T.run);
  }
  function drop() { stick = look = pinch = null; feed(); }
  const span = () => Math.max(12, Math.hypot(look.x - pinch.x, look.y - pinch.y)), stop = (e) => { if (e.target !== menu && e.cancelable) e.preventDefault(); };
  function read(t) {
    const v = vertical.done, s = sideways.done, tell = (g) => { vertical.reset(); sideways.reset(); if (t - told < 0.45) return; told = t; pad.gesture(g); };
    if (v.length >= 2) { const [a, b] = v.slice(-2); if (t - b.end < 0.3 && b.end - a.end < 0.5 && a.dir !== b.dir && Math.min(a.amp, b.amp) > STROKE && Math.min(a.amp, b.amp) / Math.max(a.amp, b.amp) > 0.4 && Math.max(a.time, b.time) < QUICK && a.cross + b.cross < (a.amp + b.amp) * 0.45) { tell('nod'); return; } }
    if (s.length >= 3) { const [a, b, c] = s.slice(-3), h = pad.held, sum = a.amp + b.amp + c.amp; if (t - c.end < 0.3 && c.end - a.end < (h ? 1.3 : 0.85) && a.dir !== b.dir && b.dir !== c.dir && Math.min(a.amp, b.amp, c.amp) > STROKE * 1.2 && Math.max(a.time, b.time, c.time) < (h ? 0.5 : QUICK) && (h || Math.abs(a.dir * a.amp + b.dir * b.amp + c.dir * c.amp) < b.amp * 1.1) && a.cross + b.cross + c.cross < sum * (h ? 0.7 : 0.4)) tell('shake'); }
  }
  addEventListener('touchstart', (e) => {
    pad.touch = true; pad.device = 'touch'; stop(e); if (e.target === menu) return;
    for (const t of e.changedTouches) {
      if (!stick && pad.walks) { const r = ring.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2; if (Math.hypot(t.clientX - cx, t.clientY - cy) <= STICK_R * GRAB) { stick = { id: t.identifier, cx, cy, x: t.clientX, y: t.clientY }; feed(); continue; } }
      if (look && !pinch && look.x0 >= innerWidth / 2 && t.clientX >= innerWidth / 2) { look.moved = Infinity; pinch = { id: t.identifier, x: t.clientX, y: t.clientY }; } else if (!look) look = { id: t.identifier, x: t.clientX, y: t.clientY, x0: t.clientX, y0: t.clientY, t0: e.timeStamp, moved: 0 };
    }
  }, { passive: false });
  addEventListener('touchmove', (e) => {
    stop(e); const before = pinch && span(), now = e.timeStamp / 1000;
    for (const t of e.changedTouches) {
      if (stick?.id === t.identifier) { stick.x = t.clientX; stick.y = t.clientY; feed(); } else if (look?.id === t.identifier) {
        const dx = (t.clientX - look.x) * LOOK, dy = (t.clientY - look.y) * LOOK; look.x = t.clientX; look.y = t.clientY; look.moved = Math.max(look.moved, Math.hypot(t.clientX - look.x0, t.clientY - look.y0));
        if (!pinch) { pad.look -= dx; pad.tilt += dy; vertical.feed(dy, dx, now); sideways.feed(dx, dy, now); read(now); }
      } else if (pinch?.id === t.identifier) { pinch.x = t.clientX; pinch.y = t.clientY; }
    }
    if (pinch) pad.zoom *= before / span();
  }, { passive: false });
  const lift = (e) => {
    stop(e); const now = e.timeStamp / 1000;
    for (const t of e.changedTouches) {
      if (stick?.id === t.identifier) { stick = null; feed(); } else if (look?.id === t.identifier) {
        if (pinch) { Object.assign(look, pinch); pinch = null; continue; } vertical.end(now); sideways.end(now); read(now);
        if (look.moved < TAP_PX && e.timeStamp - look.t0 < TAP_MS && e.type === 'touchend') { hit.add('tap'); pad.at = [t.clientX, t.clientY]; } look = null;
      } else if (pinch?.id === t.identifier) pinch = null;
    }
  };
  addEventListener('touchend', lift, { passive: false }); addEventListener('touchcancel', lift, { passive: false });
  document.addEventListener('gesturestart', (e) => e.preventDefault()); document.addEventListener('contextmenu', (e) => { if (pad.touch) e.preventDefault(); }); document.addEventListener('visibilitychange', () => { if (document.hidden) drop(); }); addEventListener('orientationchange', drop);

  /** What shows: the stick while the guest can walk, the menu button while the game runs. */
  pad.show = (walks, menus) => { if (!walks && pad.walks) { stick = null; feed(); } pad.walks = walks; ring.classList.toggle('on', pad.touch && walks); menu.classList.toggle('on', pad.touch && menus); };
  /** Where the last tap was in a picture of w x h, or null. */
  pad.spot = (w, h) => { if (!hit.has('tap') || !pad.at) return null; const r = canvas.getBoundingClientRect(); return [(pad.at[0] - r.left) / r.width * w, (pad.at[1] - r.top) / r.height * h]; };
  pad.poll = () => {
    const k = (...c) => c.some((x) => down.has(x)); let x = (k('KeyD', 'ArrowRight') ? 1 : 0) - (k('KeyA', 'ArrowLeft') ? 1 : 0), y = (k('KeyW', 'ArrowUp') ? 1 : 0) - (k('KeyS', 'ArrowDown') ? 1 : 0), run = k('ShiftLeft', 'ShiftRight'); pad.turn = (k('KeyQ') ? 1 : 0) - (k('KeyX') ? 1 : 0);
    const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } if (stick) { x = T.x; y = T.y; run = T.run; }
    for (const g of navigator.getGamepads?.() || []) if (g) {
      const dz = (v) => (Math.abs(v) < 0.18 ? 0 : v); if (dz(g.axes[0]) || dz(g.axes[1])) { x = dz(g.axes[0]); y = -dz(g.axes[1]); run = Math.hypot(x, y) > 0.9; pad.device = 'pad'; } pad.look -= dz(g.axes[2] || 0) * 0.09; pad.tilt += dz(g.axes[3] || 0) * 0.04;
      for (const [i, n] of [[12, 'up'], [13, 'down'], [14, 'left'], [15, 'right'], ...Object.entries(PAD)]) { const p = !!g.buttons[i]?.pressed; if (p && !was[i]) { hit.add(n); pad.device = 'pad'; } was[i] = p; } pad.turn += (g.buttons[4]?.pressed ? 1 : 0) - (g.buttons[5]?.pressed ? 1 : 0);
    }
    pad.x = x; pad.y = y; pad.run = run;
  };
  pad.hit = (b) => hit.has(b); pad.end = () => { hit.clear(); pad.look = pad.tilt = 0; pad.zoom = 1; pad.at = null; }; pad.press = (b) => hit.add(b); pad.keys = down;
  pad.label = (b) => (pad.device === 'pad' ? { a: 'A', b: 'B', x: 'X', y: 'Y', start: 'START' } : pad.device === 'touch' ? { a: 'TAP', b: 'B', x: 'X', y: 'Y', start: 'MENU' } : { a: 'E', b: 'F', x: 'R', y: 'C', start: 'ESC' })[b];
  if (pad.touch) pad.device = 'touch';
  return pad;
}

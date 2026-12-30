// Letters, boxes and menus, drawn dot by dot into a second little picture that lies over the first.
export function createUI(font, W, H) {
  const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: false }), cache = new Map(); cv.width = W; cv.height = H;
  const widths = font.map((g, i) => (i === 0 ? 4 : 1 + g.reduce((m, b, k) => (b ? k + 1 : m), 1) - Math.max(0, g.findIndex((b) => b)))), lead = font.map((g) => Math.max(0, g.findIndex((b) => b)));
  const code = (ch) => { const i = ch.charCodeAt(0) - 32; return i >= 0 && i < 95 ? i : 31; };
  function glyph(i, col, z, flat) {
    const k = `${i}${col}${z}${flat}`; let g = cache.get(k); if (g) return g; g = document.createElement('canvas'); g.width = 7 * z; g.height = 9 * z; const x = g.getContext('2d');
    for (const [ox, oy, f] of flat ? [[0, 0, col]] : [[1, 1, '#07060c'], [0, 0, col]]) { x.fillStyle = f; font[i].forEach((b, a) => { for (let j = 0; j < 8; j++) if (b >> j & 1) x.fillRect((a - lead[i] + ox) * z, (j + oy) * z, z, z); }); } cache.set(k, g); return g;
  }
  const ui = {
    canvas: cv, get w() { return cv.width; }, get h() { return cv.height; }, dirty: true, size(w, h) { cv.width = w; cv.height = h; ui.dirty = true; },
    clear() { c.clearRect(0, 0, cv.width, cv.height); ui.dirty = true; },
    width: (t, z = 1) => [...t].reduce((s, ch) => s + widths[code(ch)] * z, 0),
    text(t, x, y, col = '#ffffff', z = 1, flat = false) { for (const ch of t) { const i = code(ch); c.drawImage(glyph(i, col, z, flat), Math.round(x), Math.round(y)); x += widths[i] * z; } return x; },
    mid(t, y, col, z = 1, flat = false) { ui.text(t, (cv.width - ui.width(t, z)) / 2, y, col, z, flat); },
    rect(x, y, w, h, col) { c.fillStyle = col; c.fillRect(x, y, w, h); },
    hole(x, y, w, h) { c.clearRect(x, y, w, h); },
    /** The blue window every such game had: a gradient in bands, a light edge, a shadow. */
    box(x, y, w, h, hue = 0) {
      ui.rect(x + 2, y + 2, w, h, 'rgba(8,4,20,1)'); const n = 10, A = hue ? [122, 24, 92] : [46, 32, 122], B = hue ? [44, 10, 52] : [16, 10, 54];
      for (let i = 0; i < n; i++) { const t = i / (n - 1), y0 = Math.round(y + h * i / n), y1 = Math.round(y + h * (i + 1) / n); ui.rect(x, y0, w, y1 - y0, `rgb(${A.map((a, k) => Math.round(a + (B[k] - a) * t))})`); }
      for (const [d, col] of [[0, '#2a1a44'], [1, '#ffe08a'], [2, '#a0663a']]) { ui.rect(x + d, y + d, w - d * 2, 1, col); ui.rect(x + d, y + h - 1 - d, w - d * 2, 1, col); ui.rect(x + d, y + d, 1, h - d * 2, col); ui.rect(x + w - 1 - d, y + d, 1, h - d * 2, col); }
    },
    wrap(t, w) { const out = []; let l = ''; for (const word of t.split(' ')) { const n = l ? `${l} ${word}` : word; if (ui.width(n) > w && l) { out.push(l); l = word; } else l = n; } out.push(l); return out; },
    heart(x, y, on) { const P = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']; P.forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') ui.rect(x + i, y + j, 1, 1, on ? (j < 2 && i < 3 && i > 0 ? '#ffd0ea' : '#ff5fae') : '#4a3a6a'); })); },
    hand(x, y) { ['1000', '1100', '1110', '1111', '1110', '1100', '1000'].forEach((r, j) => [...r].forEach((b, i) => { if (b === '1') ui.rect(x + i, y + j, 1, 1, '#ffe08a'); })); },
  };
  return ui;
}

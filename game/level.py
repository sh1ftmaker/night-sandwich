"""The five places of NIGHT SANDWICH, far apart on one map: the corridor on eight, the lobby, the street, the shop, your kitchen. After a change: sh build.sh
x east, y up, z south. The street runs north (-z) from the tower to the shop. game/main.js and game/story.js know the places by these numbers."""
import math
import numpy as np
from lib import rgb, GLOW
from paint import paint
import people as cast_, props

FIGURE = 1100
HALL, LOBBY, STREET, MART, KITCHEN = 0, 1, 2, 3, 4
X = {HALL: -220, LOBBY: -130, STREET: 0, MART: 130, KITCHEN: 220}
LAMPS = [(4.35, -10, 1), (-4.35, -26, -1), (4.35, -42, 1), (-4.35, -57, -1), (4.35, -72, 1), (-4.35, -86, -1)]


def place(x): return HALL if x < -175 else LOBBY if x < -65 else KITCHEN if x > 175 else MART if x > 65 else STREET
def textures(P): paint(P)
def people(P): return {**cast_.cast(P), **props.things(P)}


class Kit:
    """Walls, pictures and boxes in a place's own coordinates."""
    def __init__(s, w, ox): s.w, s.m, s.ox = w, w.m, ox
    def wall(s, a, b, y0, y1, page, uv=None, n=(1, 1), col=(1, 1, 1), flags=0, tile=40, off=0.0):
        """From a to b (x, z), left to right for who looks at it. Without uv it is papered, `tile` texels a metre, in lengths of one page."""
        a, b = np.array([a[0] + s.ox, a[1]], float), np.array([b[0] + s.ox, b[1]], float); L = np.linalg.norm(b - a); d = (b - a) / L; out = np.array([-d[1], d[0]]) * off; a, b = a + out, b + out
        Q = lambda p, y: (p[0], y, p[1])
        if uv: s.m.quad(Q(a, y0), Q(b, y0), Q(b, y1), Q(a, y1), uv, page, n, col=col, flags=flags); return
        step = 128 / tile; k = max(1, math.ceil(L / step - 1e-6)); h = (y1 - y0) * tile
        for i in range(k):
            t0, t1 = i * step, min(L, (i + 1) * step); s.m.quad(Q(a + d * t0, y0), Q(a + d * t1, y0), Q(a + d * t1, y1), Q(a + d * t0, y1), (0, 128 - h, (t1 - t0) * tile, 128) if h <= 128 else (0, 0, (t1 - t0) * tile, h), page, (max(1, n[0]), max(1, n[1])), col=col, flags=flags)
    def flat(s, x0, x1, z0, z1, y, page, down=False, col=(1, 1, 1), cell=1.6, flags=0, uv=None, wet=0):
        n = len(s.m.t); nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell)); w, d = (x1 - x0) / nx, (z1 - z0) / nz; ox = s.ox
        for i in range(nx):
            for j in range(nz):
                a, b, c, e = ox + x0 + i * w, ox + x0 + (i + 1) * w, z0 + j * d, z0 + (j + 1) * d; u, v = (i * w * 40) % 128, (j * d * 40) % 128; t = uv or (u, v, u + w * 40, v + d * 40)
                if down: s.m.quad((a, y, c), (b, y, c), (b, y, e), (a, y, e), t, page, col=col, flags=flags)
                else: s.m.quad((a, y, e), (b, y, e), (b, y, c), (a, y, c), t, page, col=col, flags=flags)
        if wet:
            for t in s.m.t[n:]: t['wet'] = 1
    def box(s, x, y, z, w, h, d, page='plain', col='#ffffff', yaw=0, uv=(4, 4, 40, 40), k=1.0, solid=False, **o):
        s.m.box((s.ox + x, y, z), (w, h, d), page, uv, yaw, tuple(rgb(col) * k), **o)
        if solid: s.w.box(s.ox + x, z, w, d, yaw)
    def solid(s, x, z, w, d): s.w.box(s.ox + x, z, w, d)
    def post(s, x, z, r): s.w.post(s.ox + x, z, r)
    def light(s, x, y, z, col, power=1.0, halo=0, r=9.0): s.w.light((s.ox + x, y, z), col, power, halo, r)
    def ground(s, x0, x1, z0, z1): s.w.floors.append(dict(x0=s.ox + x0, x1=s.ox + x1, z0=z0, z1=z1, y=0, sx=0, sz=0)); s.w.area(s.ox + x0, s.ox + x1, z0, z1)
    def tube(s, x, y, z, along='z', l=1.2, power=1.0, col='#e8f4e0', r=6.5):
        w, d = (.16, l) if along == 'z' else (l, .16); s.box(x, y - .05, z, w + .12, .05, d + .1, col='#8a9088'); s.box(x, y - .09, z, w * .7, .05, d, col='#f4fff0', k=1.7, flags=GLOW); s.light(x, y - .5, z, col, power, 0, r)


def cabin(k, x, z, face):
    """The lift, 2 x 1.9 m, its open side at z towards face (1 south, -1 north). Its ceiling is missing: Dennis has it."""
    zb = z - face * 1.9; m = k.m; a, b = (x - 1.0, x + 1.0) if face > 0 else (x + 1.0, x - 1.0); W = (64, 0, 128, 64)
    k.wall((a, zb), (b, zb), 0, 2.5, 'lift', W, (3, 3)); k.wall((a, z), (a, zb), 0, 2.5, 'lift', W, (2, 3), col=(.85, .85, .85)); k.wall((b, zb), (b, z), 0, 2.5, 'lift', W, (2, 3), col=(.85, .85, .85))
    k.flat(x - 1, x + 1, min(z, zb), max(z, zb), .0, 'plain', col=tuple(rgb('#5a5450'))); k.box(x, 2.42, (z + zb) / 2, 2.0, .08, .1, col='#7a7c80'); k.box(x - .5, 2.42, (z + zb) / 2, .08, .08, 1.9, col='#7a7c80'); k.flat(x - 1, x + 1, min(z, zb), max(z, zb), 4.6, 'plain', True, tuple(rgb('#0c0c10')), 3)
    for p, q in (((a, zb), (b, zb)), ((a, z), (a, zb)), ((b, zb), (b, z))): k.wall(p, q, 2.5, 4.6, 'plain', (4, 4, 40, 40), col=tuple(rgb('#26241f')))
    for e in (-.7, .7): k.box(x + e, 2.5, (z + zb) / 2 - .3, .04, 2.1, .04, col='#50545a')
    k.light(x, 2.0, (z + zb) / 2, '#fff0c8', .9, 0, 3.4)


def hall(w):
    k = Kit(w, X[HALL]); H = 2.7; w.nights.append((-240, -200, [.30, .32, .30]))
    k.flat(-1.4, 1.4, -8, 8, 0, 'carpet', cell=1.4); k.flat(-1.4, 1.4, -8, 8, H, 'ceil', True, cell=1.4); k.ground(-1.4, 1.4, -8, 8)
    # doors on both sides: a at the left, b at the right for who looks at it
    def door(side, z, which, shut=True):
        u = which * 42; p, q = ((-1.4, z + .5), (-1.4, z - .5)) if side < 0 else ((1.4, z - .5), (1.4, z + .5))
        if shut: k.wall(p, q, 0, 2.1, 'doors', (u, 0, u + 42, 88), (1, 2), off=.02)
        for e in (-.55, .55): k.box(side * 1.39, 0, z + e, .08, 2.16, .1, col='#4a3020')
        k.box(side * 1.39, 2.1, z, .08, .1, 1.2, col='#4a3020')
    k.wall((-1.4, 8), (-1.4, .5), 0, H, 'hallwall', n=(2, 2)); k.wall((-1.4, .5), (-1.4, -.5), 2.1, H, 'hallwall', (0, 0, 40, 24)); k.wall((-1.4, -.5), (-1.4, -8), 0, H, 'hallwall', n=(2, 2)); k.wall((1.4, -8), (1.4, 8), 0, H, 'hallwall', n=(2, 2))
    door(1, 3, 2); door(-1, 0, 1, False); door(1, -3.4, 0); door(-1, 5, 0)                                      # 8C is yours, 8B Mrs. Bell's, and 8A would rather you went away
    # Mrs. Bell's hall behind her door
    for p, q in (((-3.4, .9), (-3.4, -.9)), ((-1.42, .9), (-3.4, .9)), ((-3.4, -.9), (-1.42, -.9))): k.wall(p, q, 0, H, 'vend', (0, 0, 64, 128), (2, 2))
    k.flat(-3.4, -1.4, -.9, .9, 0, 'carpet', cell=1); k.flat(-3.4, -1.4, -.9, .9, H, 'ceil', True, cell=1); k.light(-2.5, 2.1, .3, '#ffb060', .8, 0, 2.6)
    k.flat(.62, 1.36, -3.85, -2.95, .02, 'doors', uv=(126, 126, 88, 90), cell=9); m = k.m
    # GO AWAY, to be read by who stands before 8A
    x0, x1, z0, z1 = k.ox + .55, k.ox + 1.32, -4.0, -2.8; m.quad((x0, .03, z0), (x0, .03, z1), (x1, .03, z1), (x1, .03, z0), (0, 88, 86, 128), 'doors')
    # the far end: a little window. It rains
    k.wall((1.4, 8), (-1.4, 8), 0, H, 'hallwall', n=(2, 2)); k.wall((.55, 8), (-.55, 8), 1.0, 2.15, 'nightglass', (0, 0, 100, 104), off=.03, flags=GLOW); 
    for x in (-.58, 0, .58): k.box(x, .97, 7.95, .07, 1.2, .07, col='#d0c8b0')
    for y in (.95, 2.12): k.box(0, y, 7.93, 1.3, .08, .12, col='#d0c8b0')
    k.box(0, .3, 7.82, 1.2, .5, .16, col='#b0a890'); k.solid(0, 7.85, 1.3, .3)                                        # the radiator
    # the lift at the other end
    k.wall((-1.4, -8), (-.9, -8), 0, H, 'hallwall', (0, 20, 20, 128), (1, 2)); k.wall((.9, -8), (1.4, -8), 0, H, 'hallwall', (0, 20, 20, 128), (1, 2)); k.wall((-.9, -8), (.9, -8), 2.15, H, 'hallwall', (0, 0, 72, 22)); k.box(0, 2.1, -8, 1.94, .08, .14, col='#8a9094'); [k.box(e * .94, 0, -8, .1, 2.18, .14, col='#8a9094') for e in (-1, 1)]
    k.box(1.17, 1.0, -7.99, .16, .34, .02, col='#c0c4c8'); cabin(k, 0, -8.08, 1); k.solid(0, -8.6, 2, .9)
    k.tube(0, H, 4.6, power=.95); k.tube(0, H, -1, power=.8); k.tube(0, H, -6.2, power=1.0); k.light(0, 1.6, 7.2, '#e08040', .35, 0, 3)
    k.box(-1.2, 0, 2.2, .26, .5, .26, col='#8c5a38', solid=True); k.box(-1.2, .5, 2.2, .3, .05, .3, col='#6c4428')                          # somebody's plant, gone; its pot stays
    k.box(-1.15, 0, -5.2, .34, .7, .5, 'stuff', uv=(0, 64, 64, 128), solid=True)


def lobby(w):
    k = Kit(w, X[LOBBY]); H = 3.1; w.nights.append((-150, -110, [.40, .34, .28])); L = 'lobbywall'
    k.flat(-5, 5, -4.5, 4.5, 0, 'browntile', cell=1.25, wet=1); k.flat(-5, 5, -4.5, 4.5, H, 'ceil', True, cell=1.7); k.ground(-5, 5, -4.5, 4.5)
    k.wall((-5, 4.5), (-5, -4.5), 0, H, L, n=(2, 2)); k.wall((5, -4.5), (5, 4.5), 0, H, L, n=(2, 2))
    k.wall((5, 4.5), (-1.6, 4.5), 0, H, L, n=(2, 2)); k.wall((-3.4, 4.5), (-5, 4.5), 0, H, L, n=(1, 2)); k.wall((-1.6, 4.5), (-3.4, 4.5), 2.15, H, L, (0, 0, 72, 38)); k.box(-2.5, 2.1, 4.5, 1.94, .08, .14, col='#8a9094'); [k.box(-2.5 + e * .94, 0, 4.5, .1, 2.18, .14, col='#8a9094') for e in (-1, 1)]
    cabin(k, -2.5, 4.58, -1); k.box(-1.25, 1.0, 4.48, .16, .34, .02, col='#c0c4c8')
    # the front: glass, and the rain behind it
    k.wall((-5, -4.5), (-1.4, -4.5), 0, H, L, n=(2, 2)); k.wall((2.6, -4.5), (5, -4.5), 0, H, L, n=(2, 2)); k.wall((-1.4, -4.5), (2.6, -4.5), 2.5, H, L, (0, 0, 160, 24)); 
    for x0, x1 in ((-1.4, -.3), (1.5, 2.6)): k.wall((x0, -4.5), (x1, -4.5), 0, 2.5, 'nightglass', (0, 0, 44, 100), flags=GLOW)
    k.wall((-.3, -4.62), (1.5, -4.62), 0, 2.5, 'nightglass', (40, 0, 112, 100), flags=GLOW)
    for x in (-1.4, -.3, .6, 1.5, 2.6): k.box(x, 0, -4.48, .07, 2.5, .09, col='#b8a070')
    for y in (0, 1.05, 2.46): k.box(.6, y, -4.48, 4.0, .07, .09, col='#b8a070')
    k.flat(-.2, 1.4, -4.2, -3.2, .012, 'plain', col=tuple(rgb('#3a3230')), cell=1); k.light(.6, 1.2, -3.9, '#6c88c0', .6, 0, 4)
    # the mailboxes, the board, a sofa that has given up, plants that did too
    k.wall((-5, 1.8), (-5, -1.4), .7, 2.3, 'mail', (0, 0, 128, 64), (2, 1), off=.1); k.box(-4.95, .64, .2, .22, .06, 3.3, col='#5a3c20'); k.box(-4.95, 2.3, .2, .22, .06, 3.3, col='#5a3c20'); k.solid(-4.95, .2, .2, 3.3)
    k.wall((2.6, 4.5), (.6, 4.5), 1.0, 2.0, 'board', (0, 0, 128, 64), off=.06, col=(1.1, 1.1, 1.1))
    F = (0, 64, 64, 128); k.box(4.35, .0, .6, 1.0, .4, 2.3, 'board', uv=F); k.box(4.35, .4, .6, .8, .04, .9, 'board', uv=F, col='#c8c0b0'); k.box(4.82, .3, .6, .26, .65, 2.4, 'board', uv=F); [k.box(4.35, .2, .6 + e * 1.2, 1.0, .45, .24, 'board', uv=F) for e in (-1, 1)]; k.solid(4.4, .6, 1.1, 2.7)
    def plant(x, z, s=1.0):
        k.box(x, 0, z, .36 * s, .36 * s, .36 * s, col='#a05c38'); k.post(x, z, .28)
        for a in (0, math.pi / 2): c, n = math.cos(a) * .55 * s, math.sin(a) * .55 * s; q = [(k.ox + x - c, .3 * s, z - n), (k.ox + x + c, .3 * s, z + n), (k.ox + x + c, 1.4 * s, z + n), (k.ox + x - c, 1.4 * s, z - n)]; k.m.quad(*q, (66, 66, 127, 127), 'board'); k.m.quad(q[1], q[0], q[3], q[2], (66, 66, 127, 127), 'board')
    plant(4.4, -1.6, 1.1); plant(4.5, 2.6, .9); plant(-4.4, -4.0, 1.2); plant(3.2, -4.05, .8)
    k.box(4.55, 0, 3.75, .8, 2.0, 1.0, col='#1c2c5c', solid=True); k.wall((4.14, 3.27), (4.14, 4.23), .05, 1.98, 'vend', (64, 0, 128, 128), off=.02, flags=GLOW); k.light(3.6, 1.2, 3.7, '#a0c8ff', .7, 0, 3.4)
    for i in range(4): k.box(-4.35, i * .11, -2.5, .58, .105, .74, 'stuff', yaw=.04 * (i % 3 - 1), uv=(0, 64, 64, 128), col=['#ffffff', '#f0ead8', '#ffffff', '#f4f0e4'][i])
    k.solid(-4.35, -2.5, .6, .8)
    k.tube(-1.5, H, 1.6, 'x', power=1.05, col='#fff0c8', r=7.5); k.tube(2.2, H, -1.6, 'x', power=.95, col='#fff0c8', r=7.5)


def windows(k, a, b, y, n, rows, step, page_of, off=.05, w=1.35, h=1.45):
    """n windows across from a to b in rows floors `step` apart."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L
    for r in range(rows):
        for i in range(n):
            pg, q = page_of(r, i); c = a + d * L * (i + .5) / n; u, v = q % 2 * 64, q // 2 * 64; lit = (pg, q) not in (('win', 2), ('win2', 2)); k.wall(tuple(c - d * w / 2), tuple(c + d * w / 2), y + r * step, y + r * step + h, pg, (u, v, u + 64, v + 64), off=off, flags=GLOW if lit else 0, col=(1.1, 1.1, 1.1) if lit else (1, 1, 1))


def street(w):
    k = Kit(w, 0); r = np.random.default_rng(12); w.nights.append((-60, 60, [.20, .25, .44])); m = k.m; S = .06
    w.floors += [dict(x0=3.5, x1=8.2, z0=-101.5, z1=4, y=S, sx=0, sz=0), dict(x0=-8, x1=-3.5, z0=-101.5, z1=4, y=S, sx=0, sz=0), dict(x0=-8, x1=8.2, z0=-1.5, z1=4, y=S, sx=0, sz=0), dict(x0=-3.5, x1=3.5, z0=-98.2, z1=-1.5, y=0, sx=0, sz=0), dict(x0=-8, x1=8.2, z0=-102, z1=-98.2, y=S, sx=0, sz=0)]
    w.area(-7.4, 7.9, -100.8, 3.5)
    k.flat(-3.5, 3.05, -98.2, -1.5, 0, 'asphalt', wet=1, cell=1.65); k.flat(3.5, 8.2, -98.2, -1.5, S, 'slab', wet=1, cell=1.6); k.flat(-8, -3.5, -98.2, -1.5, S, 'slab', wet=1, cell=1.6); k.flat(-13, 13, -1.5, 4.2, S, 'slab', wet=1, cell=1.7); k.flat(-13, 13, -103, -98.2, S, 'slab', wet=1, cell=1.7)
    # kerbs, and the gutter where it all happens
    k.wall((-3.5, -1.5), (-3.5, -98.2), 0, S, 'plain', (4, 4, 40, 40), (12, 1), col=tuple(rgb('#a8b0c0'))); 
    for z0 in np.arange(-98, -2, 3.2): z1 = min(-1.5, z0 + 3.1); k.flat(3.36, 3.56, z0, z1, S + .012, 'plain', col=tuple(rgb('#98a0b4')), cell=3.2); k.flat(-3.56, -3.36, z0, z1, S + .012, 'plain', col=tuple(rgb('#98a0b4')), cell=3.2)
    k.flat(3.05, 3.4, -97, -5, -.03, 'water', col=(.55, .68, .8), cell=2.4); k.wall((3.4, -97), (3.4, -1.5), -.05, S, 'plain', (4, 4, 40, 40), (12, 1), col=tuple(rgb('#7a8498'))); k.flat(2.9, 3.4, -98.0, -96.9, .004, 'bits', uv=(0, 64, 64, 128), cell=9); k.flat(3.05, 3.4, -5, -1.5, 0, 'asphalt', wet=1)
    for z in (-34.5, -66): k.flat(-1.1, -.1, z - .5, z + .5, .008, 'bits', uv=(64, 64, 128, 128), cell=9)
    for z in np.arange(-90, -8, 6.4): k.flat(-.32, -.2, z, z + 2.6, .006, 'plain', col=tuple(rgb('#a8a898')), cell=3)
    # ---- the tower, twelve floors
    F = 2.85; T = 4.0; W = 12.5; base = 3.5
    k.wall((W, T), (1.5, T), 0, base, 'conc', n=(2, 2), col=(.9, .85, .8)); k.wall((-1.5, T), (-W, T), 0, base, 'conc', n=(2, 2), col=(.9, .85, .8)); k.wall((1.5, T), (-1.5, T), 2.6, base, 'conc', (0, 0, 120, 36))
    for f in range(12): k.wall((W, T), (-W, T), base + f * F, base + (f + 1) * F, 'conc', (0, 0, 512, 114), (6, 1)); k.box(0, base + f * F - .1, T - .04, 2 * W + .3, .2, .3, 'conc', '#d0c8b8', uv=(0, 0, 500, 8), skip='b')
    for e in (-1, 1): k.wall((-W, T) if e < 0 else (W, T + 14), (-W, T + 14) if e < 0 else (W, T), 0, base + 12 * F, 'conc', (0, 0, 256, 512), (2, 6), col=(.7, .7, .75))
    pick = lambda f, i: [('win', 0), ('win', 1), ('win', 2), ('win', 2), ('win', 2), ('win2', 2), ('win2', 2), ('win2', 1), ('win', 3), ('win2', 0), ('win2', 3), ('win', 2)][r.integers(12)] if not (f == 6 and i == 5) else ('win', 1)
    windows(k, (W - .4, T), (-W + .4, T), base + .75, 8, 12, F, pick)
    for f in range(12):
        for x in (7.9, -7.9): y = base + f * F; k.box(x, y - .05, T - .55, 2.7, .14, 1.1, 'conc', uv=(0, 0, 100, 8)); k.box(x, y + .05, T - 1.06, 2.7, .8, .08, 'plain', ['#6c8494', '#94786c', '#7c8c74'][(f + int(x > 0)) % 3], k=.8); [k.box(x + e * 1.33, y + .05, T - .55, .06, .8, 1.0, col='#606870') for e in (-1, 1)]
    k.box(0, base + 12 * F, T + 7, 2 * W + .5, .9, 14.4, 'conc', uv=(0, 0, 500, 36)); k.box(5, base + 12 * F + .9, T + 6, 3, 2.4, 3, 'conc', uv=(0, 0, 120, 90)); k.box(-4, base + 12 * F + .9, T + 4, .08, 5, .08, col='#50545c'); k.light(-4, base + 12 * F + 5.8, T + 4, '#ff3020', .4, 1.0, 3)
    # its door: a warm lobby behind glass, under an awning
    k.wall((1.5, T + .5), (-1.5, T + .5), 0, 2.6, 'lobbywall', (0, 0, 120, 128), (2, 2), col=(1.5, 1.3, 1.1), flags=GLOW); [k.wall(p, q, 0, 2.6, 'plain', (4, 4, 40, 40), col=tuple(rgb('#8a6a40'))) for p, q in (((1.5, T), (1.5, T + .5)), ((-1.5, T + .5), (-1.5, T)))]; k.box(0, 2.5, T + .2, 1.2, .06, .2, col='#fff4d0', k=1.8, flags=GLOW)
    for x in (-1.5, 1.5): k.box(x, 0, T - .02, .09, 2.6, .1, col='#c8a860')
    k.box(0, 2.72, T - 1.1, 4.4, .16, 2.4, 'conc', uv=(0, 0, 170, 8)); [k.box(e * 2.0, 0, T - 2.1, .12, 2.75, .12, col='#808890') or k.post(e * 2.0, T - 2.1, .16) for e in (-1, 1)]; k.light(0, 2.4, T - 1.2, '#ffc070', 1.2, 0, 7.5); k.box(0, 2.66, T - 1.2, .5, .07, .5, col='#fff0c0', k=1.8, flags=GLOW)
    m.quad((1.3, 2.74, T - 2.32), (-1.3, 2.74, T - 2.32), (-1.3, 3.1, T - 2.32), (1.3, 3.1, T - 2.32), (4, 4, 40, 40), 'plain', col=tuple(rgb('#2c4438'))); 
    for i, c in enumerate('SUNNY'): sx = .9 - i * .44; [k.box(sx - (a - 2) * .07, 2.78 + (6 - b) * .04, T - 2.34, .065, .038, .02, col='#ffe0a0', k=1.5, flags=GLOW) for a in range(5) for b in range(7) if __import__('lib').FONT[c][a] >> b & 1]
    # ---- street lamps
    for x, z, e in LAMPS:
        k.box(x, S, z, .26, .5, .26, col='#5c646c'); k.box(x, S, z, .13, 5.4, .13, col='#707880', skip='t'); k.box(x - e * .75, 5.42, z, 1.6, .1, .12, col='#707880'); k.box(x - e * 1.45, 5.34, z, .62, .14, .26, col='#606870'); k.box(x - e * 1.45, 5.28, z, .5, .07, .2, col='#ffc060', k=1.9, flags=GLOW); k.light(x - e * 1.45, 5.1, z, '#ff9838', 1.9, 1.7, 15); k.post(x, z, .2)
    # ---- fronts. east: x = 8.2 looking west (left end has the smaller z ... south is right)
    def block(side, z0, z1, h, page, floors=2, gh=3.3, col=(1, 1, 1), n=None, roof='#3c4454', dark=.45):
        """A building from z0 (north) to z1 (south), its front on the street."""
        x = 8.2 if side > 0 else -8.0; a, b = ((x, z0), (x, z1)) if side > 0 else ((x, z1), (x, z0)); back = x + side * 7; L = z1 - z0
        k.wall(a, b, S, h, page, n=(1, 3), col=col); k.wall((back, z0), (x, z0), S, h, page, n=(1, 3), col=tuple(np.array(col) * .8)) if side < 0 else k.wall((back, z0), (x, z0), S, h, page, col=tuple(np.array(col) * .8)); k.wall((x, z1), (back, z1), S, h, page, n=(1, 3), col=tuple(np.array(col) * .85)) if side > 0 else k.wall((back, z1), (x, z1), S, h, page, n=(1, 3), col=tuple(np.array(col) * .85))
        if side < 0: k.wall((x, z0), (back, z0), S, h, page, col=tuple(np.array(col) * .8))
        k.box(x + side * 3.4, h, (z0 + z1) / 2, 7.6, .35, L + .3, col=roof); n = n or max(1, round(L / 2.8)); opts = [('win', 0), ('win', 1), ('win2', 0), ('win2', 1), ('win2', 3), ('win', 3)]
        windows(k, a, b, gh + .75, n, floors, 2.7, lambda f, i: opts[r.integers(6)] if r.random() > dark else ('win', 2) if r.random() < .5 else ('win2', 2)); return a, b
    def sub(a, b, t0, t1): a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; return tuple(a + d * t0), tuple(a + d * t1)
    def housedoor(a, b, t, col='#7c3c30'): p, q = sub(a, b, t, t + 1.0); k.wall(p, q, S, 2.2, 'doors', (0, 0, 42, 88), off=.05, col=tuple(rgb(col) * 1.7)); p, q = sub(a, b, t - .1, t + 1.1); k.wall(p, q, 2.2, 2.6, 'plain', (4, 4, 40, 40), off=.06, col=tuple(rgb('#ffd890') * 1.2), flags=GLOW)
    def groundwin(a, b, t, pg='win2', q=1): p, u = sub(a, b, t, t + 1.5); k.wall(p, u, .95, 2.5, pg, (q % 2 * 64, q // 2 * 64, q % 2 * 64 + 64, q // 2 * 64 + 64), off=.05, flags=0 if (pg, q) in (('win', 2), ('win2', 2)) else GLOW)
    a, b = block(1, -22, -5, 9.2, 'brick', col=(1, .92, .9)); housedoor(a, b, 3); groundwin(a, b, 5.2, 'win2', 0); groundwin(a, b, 8.6, 'win', 2); housedoor(a, b, 11.5, '#305c4c'); groundwin(a, b, 14, 'win', 3)
    # the laundromat: glass from end to end, one dryer turning
    a, b = block(1, -36, -23.4, 7.0, 'plaster', 1, 3.9, (.75, .85, .95))
    p, q = sub(a, b, .3, 12.3); k.wall(p, q, 2.75, 3.75, 'laundry', (0, 0, 128, 40), (2, 1), off=.12, flags=GLOW, col=(1.15, 1.15, 1.15)); k.wall(p, q, .06, .5, 'laundry', (0, 40, 128, 63), (3, 1), off=.08)
    for i in range(4): p, q = sub(a, b, .5 + i * 2.95, 3.3 + i * 2.95); (k.wall(p, q, .5, 2.7, 'laundry', (0, 64, 64, 128) if i % 2 else (64, 64, 128, 128), off=.07, flags=GLOW, col=(1.0, 1.05, 1.05)) if i != 1 else None); [k.wall(*sub(a, b, .42 + (i + e) * 2.95, .56 + (i + e) * 2.95), .5, 2.72, 'plain', (4, 4, 40, 40), off=.1, col=tuple(rgb('#a8b4bc'))) for e in ((0, 1) if i == 3 else (0,))]
    k.light(7.0, 1.8, -29.5, '#d8f0ff', 1.5, 0, 7.5); k.light(7.0, 1.8, -26, '#d8f0ff', 1.0, 0, 6); k.light(7.0, 1.8, -33.5, '#d8f0ff', 1.0, 0, 6)
    zc = -36 + .5 + 2.95 + 1.4; k.wall((8.13, zc - 1.4), (8.13, zc + 1.4), .5, 2.7, 'plain', (4, 4, 40, 40), col=tuple(rgb('#e4ecec') * 1.05), flags=GLOW)                                                         # the dryer with the sock: a round window, dark inside
    ring = lambda rad, x: [(x, 1.5 + rad * math.cos(t), zc + rad * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]; R0, R1, R2 = ring(.98, 8.1), ring(.8, 8.02), ring(.8, 8.09)
    for i in range(12): j = (i + 1) % 12; m.quad(R0[j], R0[i], R1[i], R1[j], (4, 4, 40, 40), 'plain', col=tuple(rgb('#8c98a4') * (1.2 if i % 2 else 1.0)), flags=GLOW); m.quad(R0[i], R0[j], R1[j], R1[i], (4, 4, 40, 40), 'plain', col=tuple(rgb('#8c98a4')), flags=GLOW); [m.tri(T, [(4, 4), (40, 4), (22, 40)], 'plain', col=tuple(rgb('#2a3444')), flags=GLOW) for T in ([(8.09, 1.5, zc), R2[i], R2[j]], [(8.09, 1.5, zc), R2[j], R2[i]])]
    a, b = block(1, -53.5, -37.4, 10.5, 'conc', 3, 2.9, (.95, .85, .8)); housedoor(a, b, 2, '#38507c'); groundwin(a, b, 4.4, 'win2', 1); housedoor(a, b, 12.8)
    # the bus shelter: a perfectly good one
    zc = -46
    for z in (zc - 1.9, zc + 1.9):
        k.box(7.75, S, z, .07, 2.4, .07, col='#4c8c84'); k.box(6.35, S, z, .07, 2.4, .07, col='#4c8c84'); k.post(6.35, z, .1); k.wall((6.35, z), (7.75, z), .3, 2.1, 'bits', (64, 0, 128, 64), flags=GLOW, col=(1.1, 1.1, 1.1)) if z > zc else k.wall((7.75, z), (6.35, z), .3, 2.1, 'bits', (64, 0, 128, 64), flags=GLOW); (k.wall((7.75, z), (6.35, z), .3, 2.1, 'bits', (64, 0, 128, 64), flags=GLOW) if z > zc else k.wall((6.35, z), (7.75, z), .3, 2.1, 'bits', (64, 0, 128, 64), flags=GLOW, col=(1.1, 1.1, 1.1)))
    k.box(7.0, 2.44, zc, 1.9, .12, 4.3, col='#3c746c'); k.box(7.0, 2.38, zc, .12, .06, 3, col='#f0fff8', k=1.6, flags=GLOW); k.light(6.8, 2.1, zc, '#d0ffe8', 1.25, 0, 6); k.box(7.45, .42, zc, .45, .08, 3.0, 'planks', uv=(0, 0, 60, 12)); [k.box(7.45, S, zc + e, .3, .38, .08, col='#50585c') for e in (-1.2, 1.2)]; k.solid(7.5, zc, .55, 3.1); k.wall((7.78, zc - 1.9), (7.78, zc + 1.9), .5, 2.1, 'plain', (4, 4, 40, 40), col=tuple(rgb('#6c94a0')))
    k.box(5.0, S, zc - 2.6, .07, 2.6, .07, col='#7c848c'); k.post(5.0, zc - 2.6, .1); [k.wall(p, q, 2.0, 2.65, 'bits', (0, 0, 64, 64), flags=GLOW) for p, q in (((4.7, zc - 2.55), (5.3, zc - 2.55)), ((5.3, zc - 2.65), (4.7, zc - 2.65)))]
    # the takeaway, back in five
    a, b = block(1, -68.5, -57, 7.4, 'brick', 1, 3.9, (.9, .85, 1)); p, q = sub(a, b, 1.2, 10.4); k.wall(p, q, .1, 2.7, 'takeaway', (0, 36, 128, 128), (3, 2), off=.06); k.wall(p, q, 2.75, 3.75, 'takeaway', (0, 0, 128, 36), (2, 1), off=.14, col=(.75, .72, .75))
    a, b = block(1, -88, -70, 8.8, 'plaster', 2, 3.2, (.8, .78, .9)); housedoor(a, b, 3, '#486c3c'); groundwin(a, b, 5.6, 'win2', 0); groundwin(a, b, 9, 'win', 1); housedoor(a, b, 13, '#3c4478')
    # west
    a, b = block(-1, -21, -4, 9.4, 'plaster', 2, 3.2, (.85, .75, .72)); housedoor(a, b, 3); groundwin(a, b, 5.4, 'win', 0); groundwin(a, b, 10, 'win', 2); housedoor(a, b, 13, '#30507c')
    a, b = block(-1, -45, -30, 12, 'brick', 3, 3.2, (.85, .85, 1)); housedoor(a, b, 6.8, '#7c6c30'); groundwin(a, b, 2.4, 'win2', 2); groundwin(a, b, 10.4, 'win2', 3)
    a, b = block(-1, -69, -52, 9.0, 'conc', 2, 3.2, (.85, .85, .95)); housedoor(a, b, 2.6, '#743454'); groundwin(a, b, 6, 'win', 3); groundwin(a, b, 11, 'win2', 2); housedoor(a, b, 14)
    a, b = block(-1, -97, -80, 9.8, 'brick', 2, 3.2, (1, .85, .8)); housedoor(a, b, 5, '#3c5c4c'); groundwin(a, b, 8, 'win', 0); groundwin(a, b, 12, 'win', 2)
    # gaps: fences, and trees behind them
    def fence(x, z0, z1, e): p, q = ((x, z0), (x, z1)) if e > 0 else ((x, z1), (x, z0)); k.wall(p, q, S, 1.9, 'planks', n=(1, 1), col=(.7, .7, .85))
    for z0, z1 in ((-30, -21), (-52, -45), (-80, -69)): fence(-8, z0, z1, -1)
    for z0, z1 in ((-57, -53.5), (-23.4, -22), (-37.4, -36), (-70, -68.5), (-98, -88)): fence(8.2, z0, z1, 1)
    for x, z, s in ((-11, -25.5, 1.3), (-10.6, -48.5, 1.2), (-11.5, -74, 1.5), (-10.3, -77.5, 1.0), (11, -92, 1.4), (10.6, -55.2, 1.0), (12, -96.5, 1.1)): w.tree(x, z, s)
    # ---- cars, bins, wires
    def car(x, z, col, yaw=0.0):
        n0 = len(m.t)
        prof = [(-2.0, .32), (-2.02, .72), (-1.9, .88), (-1.05, .94), (-.55, 1.42), (.75, 1.44), (1.35, .98), (2.0, .92), (2.08, .6), (2.02, .32)]; c = tuple(rgb(col)); hw = .84
        for (za, ya), (zb, yb) in zip(prof, prof[1:]):
            glass = (ya, yb) in ((.94, 1.42), (1.44, .98)); m.quad((-hw, ya, za), (hw, ya, za), (hw, yb, zb), (-hw, yb, zb), (4, 4, 60, 60), 'car' if glass else 'plain', col=(1.1, 1.1, 1.1) if glass else c); m.t[-1]['P'], m.t[-2]['P']
        for e in (-1, 1):
            low = [(-2.0, .32), (2.02, .32), (2.05, .78), (2.0, .92), (1.35, .98), (-1.05, .94), (-1.9, .88), (-2.02, .72)]
            for i in range(1, 7): T = [(e * hw, low[0][1], low[0][0]), (e * hw, low[i][1], low[i][0]), (e * hw, low[i + 1][1], low[i + 1][0])]; m.tri(T if e < 0 else T[::-1], [(4, 4), (40, 4), (22, 40)], 'plain', col=c)
            q = [(e * hw * .98, .94, -1.05), (e * hw * .98, .98, 1.35), (e * hw * .9, 1.44, .75), (e * hw * .9, 1.42, -.55)]; m.quad(*(q if e < 0 else [q[1], q[0], q[3], q[2]]), (2, 6, 62, 60), 'car')
            for zz in (-1.25, 1.3): q = [(e * (hw + .02), 0, zz - .34), (e * (hw + .02), 0, zz + .34), (e * (hw + .02), .68, zz + .34), (e * (hw + .02), .68, zz - .34)]; m.quad(*(q if e < 0 else [q[1], q[0], q[3], q[2]]), (0, 64, 64, 128), 'car')
        m.quad((-hw, .32, 2.1), (hw, .32, 2.1), (hw, .92, 2.1), (-hw, .92, 2.1), (64, 8, 128, 64), 'car', col=c + np.array([.3, .3, .3])); m.quad((hw, .32, -2.06), (-hw, .32, -2.06), (-hw, .9, -2.06), (hw, .9, -2.06), (64, 66, 128, 112), 'car', col=c + np.array([.3, .3, .3]))
        for t in m.t[n0:]:                                        # every face outwards
            g = np.cross(t['P'][1] - t['P'][0], t['P'][2] - t['P'][0]); c0 = sum(t['P']) / 3
            if g @ (c0 - np.array([0, .7, 0])) < 0: t['P'], t['UV'], t['C'] = t['P'][::-1], t['UV'][::-1], t['C'][::-1]; t['N'] = [-q for q in t['N']]
        s.box(0, 0, 1.8, 4.2)
    s = w
    for x, z, c, yaw in ((-2.45, -17, '#8c3c34', .02), (-2.5, -38, '#4c6884', math.pi), (-2.4, -63, '#a8a088', -.03), (-2.5, -78, '#3c5c4c', 0)):
        with w.at(x, z, yaw): car(x, z, c)
    for x, z, c in ((7.6, -21.2, '#30584c'), (7.55, -54.6, '#48505c'), (7.55, -55.6, '#30584c'), (-7.3, -30.8, '#48505c'), (7.5, -69.4, '#48505c')): k.box(x, S, z, .55, .95, .55, col=c, solid=True); k.box(x, S + .95, z, .62, .1, .62, col=c, k=.8)
    for z0, z1 in ((-10, -42), (-42, -72)): pass
    pts = [(-7.6, z) for z in (-12, -48, -78)]
    for x, z in pts: k.box(x, 0, z, .2, 8.4, .2, 'planks', uv=(0, 0, 8, 128), col='#a09088', skip='t'); k.box(x, 7.8, z, 1.5, .1, .1, 'planks', uv=(0, 0, 60, 8)); k.post(x, z, .2)
    for (x, z), (x2, z2) in zip(pts, pts[1:]):
        for e in (-.65, .65):
            P = [(x + e, 7.9 - 1.3 * (1 - (2 * i / 6 - 1) ** 2), z + (z2 - z) * i / 6) for i in range(7)]
            for a, b in zip(P, P[1:]): q = [a, b, (b[0], b[1] + .04, b[2]), (a[0], a[1] + .04, a[2])]; m.quad(*q, (4, 4, 40, 40), 'plain', col=(.05, .05, .08)); m.quad(q[1], q[0], q[3], q[2], (4, 4, 40, 40), 'plain', col=(.05, .05, .08))
    # ---- QUICKY MART, at the end of it all
    Z = -101.2; k.wall((-6, Z), (-.95, Z), .1, 3.0, 'martfront', (0, 0, 202, 128), (3, 2), flags=GLOW, col=(1.12, 1.12, 1.12)); k.wall((.95, Z), (6, Z), .1, 3.0, 'martfront', (0, 0, 202, 128), (3, 2), flags=GLOW, col=(1.12, 1.12, 1.12)); k.wall((-.95, Z - .3), (.95, Z - .3), S, 3.0, 'martfront', (30, 0, 106, 128), (1, 2), flags=GLOW, col=(1.25, 1.25, 1.25))
    k.wall((-9, Z), (-6, Z), S, 6, 'plaster', n=(1, 2)); k.wall((6, Z), (9, Z), S, 6, 'plaster', n=(1, 2)); k.wall((-6, Z), (6, Z), 3.0, 6, 'plaster', n=(1, 1)); k.box(0, 5.9, Z - 3, 18.4, .3, 6.2, col='#48505c')
    k.wall((-4.6, Z), (4.6, Z), 3.15, 5.75, 'martsign', (0, 0, 128, 64), (4, 2), off=.3, flags=GLOW, col=(1.2, 1.2, 1.2)); k.box(0, 3.1, Z + .12, 9.4, 2.7, .3, col='#30343c', skip='f')
    k.box(0, 2.95, Z + 1.35, 12.4, .16, 2.7, col='#e8ecec'); k.box(0, 2.9, Z + 2.72, 12.5, .3, .06, col='#e02a24', k=1.2); [k.box(x, 2.9, Z + 1.3, 1.6, .06, .3, col='#f4ffff', k=1.8, flags=GLOW) for x in (-4, 0, 4)]
    k.wall((1.35, Z), (2.45, Z), 1.0, 2.1, 'martsign', (0, 64, 64, 128), off=.05, flags=GLOW, col=(1.15, 1.15, 1.15)); k.wall((-2.6, Z), (-1.3, Z), 1.75, 2.35, 'martsign', (64, 64, 128, 96), off=.05, flags=GLOW, col=(1.4, 1.4, 1.4)); k.wall((-2.3, Z), (-1.4, Z), 1.1, 1.6, 'martsign', (64, 96, 128, 128), off=.05, flags=GLOW)
    for x in (-4, 0, 4): k.light(x, 2.6, Z + 1.6, '#e8fff8', 1.7, 0, 9)
    k.light(-2, 4.4, Z + 1.5, '#30e070', .9, 0, 8); k.light(2.4, 3.6, Z + 1.5, '#ff4030', .9, 0, 8); k.solid(-4.5, Z - .1, 7.1, .5); k.solid(4.5, Z - .1, 7.1, .5); k.box(-3.9, S, Z + .5, 1.6, 1.0, .6, col='#d8e4ec', solid=True); k.wall((-4.6, Z + .81), (-3.2, Z + .81), .5, .95, 'plain', (4, 4, 40, 40), col=tuple(rgb('#3c88d8'))); k.box(5.4, S, Z + .6, .6, 1.0, .6, col='#30584c', solid=True)


def mart(w):
    k = Kit(w, X[MART]); H = 3.0; w.nights.append((110, 150, [1.02, 1.06, 1.06])); m = k.m
    k.flat(-6, 6, -5, 5, 0, 'martfloor', cell=1.6, wet=1); k.flat(-6, 6, -5, 5, H, 'ceil', True, cell=2, col=(1.1, 1.15, 1.15)); k.ground(-6, 6, -5, 5); W = (64, 0, 128, 128)
    for a, b, n in (((-6, -5), (6, -5), 6), ((-6, 5), (-6, -5), 5), ((6, -5), (6, 5), 5), ((6, 5), (.9, 5), 3), ((-.9, 5), (-6, 5), 3)): k.wall(a, b, 0, H, 'fridge', W, (n, 1))
    k.wall((.9, 5), (-.9, 5), 2.3, H, 'fridge', (64, 0, 128, 30)); k.wall((.9, 5.1), (-.9, 5.1), 0, 2.3, 'nightglass', (0, 0, 72, 92), flags=GLOW); [k.box(x, 0, 4.98, .08, 2.3, .1, col='#a8b0b8') for x in (-.9, .9)]; k.box(0, 2.28, 4.98, 1.9, .1, .12, col='#a8b0b8')
    for a, b in (((5.4, 5), (1.4, 5)), ((-1.4, 5), (-2.2, 5))): k.wall(a, b, 1.0, 2.4, 'nightglass', (0, 0, 128, 56), off=.03, flags=GLOW)
    # drinks along the back wall; the sandwich cabinet in the middle of them
    for i, x in enumerate((-4.9, -3.6, -2.3, 2.6, 3.9, 5.2)): k.box(x, 0, -4.65, 1.28, 2.35, .7, col='#c8d4dc', skip='f'); k.wall((x - .64, -4.3), (x + .64, -4.3), 0, 2.35, 'fridge', (0, 0, 64, 128), flags=GLOW, col=(1.05, 1.05, 1.08))
    k.solid(-3.6, -4.65, 4, .75); k.solid(3.9, -4.65, 4, .75); k.solid(.15, -4.65, 3.6, .75)
    x0, x1 = -.75, 1.05; k.box(-1.2, 0, -4.65, .9, 2.35, .7, col='#e8eeee'); k.box(1.5, 0, -4.65, .9, 2.35, .7, col='#e8eeee'); k.box(.15, 0, -4.65, 1.8, .7, .7, col='#d0dce0'); k.box(.15, 1.75, -4.65, 1.8, .6, .7, col='#12a04c'); k.wall((-.6, -4.29), (.9, -4.29), 1.86, 2.22, 'martsign', (0, 64, 64, 80), flags=GLOW, col=(1.2, 1.2, 1.2))
    k.wall((x0, -4.98), (x1, -4.98), .7, 1.75, 'plain', (4, 4, 40, 40), col=(.72, .86, 1.0), flags=GLOW); k.wall((x0, -4.3), (x0, -4.98), .7, 1.75, 'plain', (4, 4, 40, 40), col=(.95, 1.05, 1.15), flags=GLOW); k.wall((x1, -4.98), (x1, -4.3), .7, 1.75, 'plain', (4, 4, 40, 40), col=(.95, 1.05, 1.15), flags=GLOW); k.flat(x0, x1, -4.98, -4.3, .705, 'plain', col=(1.0, 1.1, 1.18), flags=GLOW, cell=3); k.flat(x0, x1, -4.98, -4.3, 1.745, 'plain', True, col=(1.4, 1.45, 1.5), flags=GLOW, cell=3); k.box(.15, 1.2, -4.8, 1.75, .02, .3, col='#c0d0d8', k=1.05, flags=GLOW)
    k.light(.15, 1.3, -3.7, '#e8fbff', .8, 0, 3)
    # two rows of shelves
    for x in (-3.9, -1.35):
        k.box(x, 0, -.9, .9, 1.6, 3.6, col='#a8b4bc', skip='lr'); k.wall((x - .45, -2.7), (x - .45, .9), .02, 1.62, 'goods', (0, 0, 128, 64), (2, 1)); k.wall((x + .45, .9), (x + .45, -2.7), .02, 1.62, 'goods', (0, 64, 128, 128), (2, 1)); k.solid(x, -.9, .92, 3.6)
    k.box(5.65, 0, -1.6, .6, 1.7, 3.4, col='#a8b4bc', skip='l'); k.wall((5.35, -3.3), (5.35, .1), .02, 1.72, 'goods', (0, 0, 128, 64), (2, 1)); k.solid(5.65, -1.6, .7, 3.4)
    # the counter, and what is behind it
    k.box(3.0, 0, 2.6, .7, 1.0, 3.4, col='#e8ecec'); k.wall((2.64, .9), (2.64, 4.3), .5, .66, 'plain', (4, 4, 40, 40), col=tuple(rgb('#12a04c'))); k.wall((2.64, .9), (2.64, 4.3), .4, .5, 'plain', (4, 4, 40, 40), col=tuple(rgb('#e02a24'))); k.box(3.0, 1.0, 2.6, .8, .04, 3.5, col='#8a9aa0'); k.solid(3.0, 2.6, .75, 3.5); k.solid(4.6, .95, 3, .3); k.box(4.6, 0, .95, 2.6, 1.0, .2, col='#e8ecec')
    k.box(3.0, 1.04, 3.5, .4, .3, .4, col='#50585c'); k.box(3.05, 1.3, 3.5, .3, .22, .06, col='#a0e0a8', k=1.2, flags=GLOW); k.wall((5.98, .9), (5.98, 4.6), .9, 2.5, 'martbits', (0, 64, 64, 128), (2, 1), off=.04, col=(1.05, 1.05, 1.05))
    k.box(2.95, 1.04, 1.5, .62, .16, 1.0, col='#c0c4c8'); k.wall((2.63, 1.0), (2.63, 2.0), 1.04, 1.2, 'martbits', (64, 64, 128, 78)); k.flat(2.66, 3.24, 1.05, 1.95, 1.205, 'martbits', uv=(68, 82, 124, 122), cell=9); k.box(3.15, 1.2, 1.5, .04, .3, 1.0, col='#a0d0e0')
    # slush, magazines, and paper by the back door
    k.box(-5.6, 0, 2.6, .7, .9, 1.7, col='#c0ccd4'); k.box(-5.65, .9, 2.6, .5, .9, 1.5, col='#d8e0e8', skip='r'); k.wall((-5.36, 3.35), (-5.36, 1.85), .9, 1.8, 'martbits', (64, 0, 128, 64), flags=GLOW, col=(1.1, 1.1, 1.1)); k.solid(-5.6, 2.6, .8, 1.8)
    k.box(-3.6, 0, 4.75, 1.7, 1.75, .3, col='#606870'); k.wall((-2.75, 4.6), (-4.45, 4.6), .3, 1.75, 'martbits', (0, 0, 64, 64), off=.02, col=(1.1, 1.1, 1.1)); k.solid(-3.6, 4.75, 1.8, .4)
    for i, (x, y, z) in enumerate(((-5.45, 0, -3.0), (-5.45, .32, -3.0), (-5.45, 0, -3.72), (-5.45, .32, -3.72), (-5.45, .64, -3.72))): k.box(x, y, z, .66, .315, .68, 'stuff', uv=(64, 64, 128, 128))
    k.solid(-5.45, -3.4, .7, 1.5); k.box(-2.2, 0, 2.9, .5, .8, .5, col='#ffd838', solid=False) if False else None
    for x in (-3, 1.5): 
        for z in (-2.6, 1.8): k.tube(x, H, z, 'x', 2.0, .75, '#ffffff', 6)


def kitchen(w):
    """8C, the part of it with the fridge. Only the first cutscene goes there."""
    k = Kit(w, X[KITCHEN]); H = 2.6; m = k.m; w.nights.append((200, 240, [.36, .34, .32])); T = (0, 0, 64, 64); CUP = (64, 0, 128, 64); wood = '#8a5c38'; steel = '#a8b0b4'
    k.flat(-2.3, 2.3, -1.8, 2.4, 0, 'browntile', cell=1.2, col=(.9, .95, .85)); k.flat(-2.3, 2.3, -1.8, 2.4, H, 'ceil', True, cell=1.2); k.ground(-2.3, 2.3, -1.8, 2.4)
    for a, b, n in (((-2.3, -1.8), (2.3, -1.8), 4), ((-2.3, 2.4), (-2.3, -1.8), 4), ((2.3, -1.8), (2.3, 2.4), 4), ((2.3, 2.4), (-2.3, 2.4), 4)):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
        for i in range(n): p, q = (a[0] + d[0] * i, a[1] + d[1] * i), (a[0] + d[0] * (i + 1), a[1] + d[1] * (i + 1)); k.wall(p, q, 0, 1.15, 'kitchen', T, (2, 2)); k.wall(p, q, 1.15, H, 'plain', (4, 4, 40, 40), (2, 2), col=tuple(rgb('#a89868')))
    k.box(-.15, 1.13, 2.37, 4.3, .05, .04, col=wood); k.box(-2.27, 1.13, .3, .04, .05, 4.1, col=wood); k.box(2.27, 1.13, .3, .04, .05, 4.1, col=wood)
    # the fridge: a box with nothing in it. Its door is a prop
    x0, x1, z0, z1 = -1.95, -1.15, -1.74, -1.1; ice = lambda q: dict(page='plain', uv=(4, 4, 40, 40), col=(.62 * q, .74 * q, .8 * q), flags=GLOW)
    for x in (x0 - .03, x1 + .03): k.box(x, 0, -1.43, .06, 1.8, .68, col='#d8d4c4')
    k.box(-1.55, 0, -1.43, .8, .12, .66, col='#b8b4a4'); k.box(-1.55, 1.74, -1.43, .8, .06, .68, col='#d8d4c4'); k.solid(-1.55, -1.43, .9, .75)
    k.wall((x0, z0), (x1, z0), .12, 1.74, **ice(1.0)); k.wall((x0, z1), (x0, z0), .12, 1.74, **ice(.85)); k.wall((x1, z0), (x1, z1), .12, 1.74, **ice(.85)); k.flat(x0, x1, z0, z1, .125, 'plain', col=(.6, .7, .76), flags=GLOW); k.flat(x0, x1, z0, z1, 1.735, 'plain', True, col=(.9, 1.0, 1.05), flags=GLOW)
    for y in (.5, .95, 1.36): k.box(-1.55, y, -1.46, .8, .018, .5, col='#a8c0cc', k=1.0, flags=GLOW)
    k.box(-1.55, 1.68, -1.6, .1, .05, .1, col='#fff8d0', k=1.8, flags=GLOW)
    k.box(-1.72, .968, -1.42, .07, .15, .07, col='#e8b820', flags=GLOW); k.box(-1.72, 1.118, -1.42, .025, .05, .025, col='#c83028', flags=GLOW)                      # mustard
    # the units, the sink, and the cupboard over them
    k.box(.45, 0, -1.48, 2.9, .86, .58, col='#5c8078', skip='f'); [k.wall((-1.0 + i * .725, -1.19), (-1.0 + (i + 1) * .725, -1.19), .08, .86, 'kitchen', CUP) for i in range(4)]; k.wall((-1.0, -1.19), (1.9, -1.19), 0, .08, 'plain', (4, 4, 40, 40), col=tuple(rgb('#30281c'))); k.box(.45, .86, -1.47, 2.96, .05, .64, col='#c8a870'); k.solid(.45, -1.48, 2.96, .64)
    k.box(1.35, .905, -1.45, .8, .015, .44, col=steel); k.box(1.35, .92, -1.45, .66, .004, .32, col='#545c60'); k.box(1.35, .91, -1.7, .05, .3, .05, col=steel); k.box(1.35, 1.18, -1.61, .04, .04, .2, col=steel)
    k.box(-.75, .91, -1.5, .3, .2, .2, col='#c8ccd0'); k.box(-.75, 1.11, -1.5, .2, .006, .04, col='#282420'); k.box(-.57, .98, -1.5, .06, .03, .03, col='#282420')                          # a toaster
    k.box(.45, .91, -1.45, .42, .05, .42, 'kitchen', uv=(66, 66, 74, 76), yaw=.2); k.box(.44, .96, -1.45, .42, .05, .42, 'kitchen', uv=(66, 66, 74, 76), yaw=-.1); k.box(-.2, .91, -1.5, .16, .2, .16, col='#c05038'); k.box(-.2, 1.11, -1.5, .1, .03, .1, col='#282420')
    cx0, cx1, y0, y1, zf = -.95, .65, 1.42, 2.12, -1.42; inn = lambda q: dict(page='plain', uv=(4, 4, 40, 40), col=tuple(rgb('#c0a070') * q))
    k.box(-.15, y0 - .03, -1.61, 1.6, .03, .38, col=wood); k.box(-.15, y1, -1.61, 1.6, .03, .38, col=wood)
    for x in (cx0 + .015, -.15, cx1 - .015): k.box(x, y0, -1.61, .03, y1 - y0, .36, col=wood)
    k.wall((cx0, -1.77), (cx1, -1.77), y0, y1, **inn(.8)); k.box(-.55, y0 + .34, -1.62, .76, .02, .3, col='#a07c50'); k.wall((-.15, zf + .01), (cx1, zf + .01), y0, y1, 'kitchen', CUP); k.box(-.33, y0, -1.6, .13, .16, .13, col='#b8bcc0'); k.box(-.33, y0 + .03, -1.6, .134, .09, .134, col='#e8e4d8')                                    # a tin that lost its label
    k.wall((1.05, -1.8), (2.05, -1.8), 1.3, 2.15, 'nightglass', (0, 0, 72, 66), off=.03, flags=GLOW); [k.box(x, 1.26, -1.77, .06, .93, .08, col='#e8e0c8') for x in (1.02, 1.55, 2.08)]; [k.box(1.55, y, -1.76, 1.14, .06, .1, col='#e8e0c8') for y in (1.24, 2.15)]
    # a table for one, the calendar, the front door
    k.box(1.55, .7, 1.1, 1.0, .05, .8, col='#b08850'); [k.box(1.55 + a * .43, 0, 1.1 + b * .33, .05, .7, .05, col=wood) for a in (-1, 1) for b in (-1, 1)]; k.box(.8, .42, 1.1, .4, .05, .4, col=wood); k.box(.62, .47, 1.1, .05, .5, .4, col=wood); [k.box(.8 + a * .17, 0, 1.1 + b * .17, .04, .42, .04, col=wood) for a in (-1, 1) for b in (-1, 1)]; k.box(1.45, .75, 1.05, .26, .015, .26, col='#ece8dc'); k.box(1.72, .75, 1.05, .02, .012, .2, col=steel)
    k.wall((-2.3, .9), (-2.3, .3), 1.3, 2.0, 'kitchen', (64, 64, 128, 128), off=.02); k.wall((.1, 2.4), (-.9, 2.4), 0, 2.1, 'doors', (84, 0, 126, 88), (1, 2), off=.03); [k.box(x, 0, 2.36, .1, 2.16, .08, col='#4a3020') for x in (-.95, .15)]; k.box(-.4, 2.1, 2.36, 1.2, .1, .08, col='#4a3020')
    k.box(-1.98, 0, .1, .36, .5, .36, col='#506070'); k.tube(-.1, H, .2, 'x', 1.3, 1.0, '#fff0c8', 5.5); k.light(-1.5, 1.2, -.5, '#c0e4ff', .35, 0, 2.2); k.light(1.5, 1.6, -1.2, '#e08040', .3, 0, 2)


def build(w):
    w.sky.update(top=[.05, .06, .16], mid=[.10, .12, .28], low=[.24, .22, .36], fogColor=[.115, .115, .19], fog=[9, 1 / 72, .93], ambient=[.42, .46, .62]); w.night = [.2, .24, .4]
    hall(w); lobby(w); street(w); mart(w); kitchen(w); w.more = dict(X=[X[i] for i in range(5)], lamps_at=LAMPS)

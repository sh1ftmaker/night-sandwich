"""The starter texture pages, all painted by code. Walls and ground are 40 texels a metre. A game adds its own in game/level.py."""
import math, os
import numpy as np
from lib import Paint, Pages, SS, rgb

PINK, HOT, DEEP, INK, SKIN = '#ff5fae', '#ff8cc8', '#b81f6e', '#1a1220', '#f7c9b2'


def tint(k, add=(0, 0, 0)): return lambda p: p * np.array(k) + np.array(add)


def ground(P):
    p = Paint(base='#2f2a44', seed=3)
    for row in range(8):
        x = -8 + (row % 2) * 8
        while x < 128:
            for xx in (x, x + 128):
                g = p.r.uniform(.8, 1.12) if xx == x else g
                p.oval(xx + 8, row * 16 + 8, 7.3, 7.2, rgb('#7a6f96') * g); p.oval(xx + 7, row * 16 + 6, 5, 4.2, rgb('#9388ab') * g)
                p.oval(xx + 6, row * 16 + 4.6, 2, 1.2, rgb('#b3a8c4') * g)
            x += 16
    P.add('cobble', p.noise(.07, 2))
    p = Paint(base='#4a4358', seed=5)
    for j in range(4):
        x = [0, -20, -8, -30][j]
        for w in (44, 36, 48, 44, 36):
            g = p.r.uniform(.88, 1.1); p.rect(x + 1, j * 32 + 1, w - 2, 30, rgb('#9a8fa6') * g); p.rect(x + 1, j * 32 + 1, w - 2, 2, rgb('#b9aebf') * g); p.rect(x + 1, j * 32 + 29, w - 2, 2, rgb('#766b86') * g); x += w
    P.add('flag', p.noise(.08, 2))
    p = Paint(base='#3f6a44', seed=6).noise(.16, 4).noise(.12, 2)
    for _ in range(260): x, y = p.r.uniform(2, 126), p.r.uniform(4, 126); p.line([(x, y), (x + p.r.uniform(-1.5, 1.5), y - 3)], .9, ['#5c8f56', '#2f5538', '#79a865'][p.r.integers(3)])
    P.add('grass', p)


def walls(P):
    p = Paint(base='#e8d6b4', seed=7).noise(.05, 4).noise(.05, 2)
    d, l = '#4a2c28', '#6e4438'
    def beam(a, b, w): p.line([a, b], w, d); p.line([(a[0] - 1, a[1] - 1), (b[0] - 1, b[1] - 1)], w * .35, l)
    for x in (0, 64, 128): beam((x, 0), (x, 128), 9)
    for y in (0, 128): beam((0, y), (128, y), 11)
    beam((0, 88), (128, 88), 6); beam((4, 124), (28, 90), 6); beam((60, 124), (36, 90), 6); beam((68, 90), (124, 124), 6); beam((124, 90), (68, 124), 6)
    P.add('timber', p, {'timber_rose': lambda q: np.where(q[..., :1] > .6, q * [1.0, .72, .76], q), 'timber_mint': lambda q: np.where(q[..., :1] > .6, q * [.72, .95, .86], q)})
    p = Paint(base='#d8c3a2', seed=9).noise(.07, 8).noise(.05, 2)
    for _ in range(7):
        x, y = p.r.uniform(8, 112), p.r.uniform(8, 116)
        for i in range(3): p.rect(x + (i % 2) * 5, y + i * 4, 9, 3, '#b08468')
    P.add('plaster', p, {'plaster_blue': tint((.62, .74, 1.0)), 'plaster_rose': tint((1.05, .74, .78))})
    p = Paint(base='#5d5470', seed=11)
    for j in range(8):
        x = -(j % 2) * 16
        while x < 128:
            g = p.r.uniform(.82, 1.12); p.rect(x + 1, j * 16 + 1, 30, 14, rgb('#a297ae') * g); p.rect(x + 1, j * 16 + 1, 30, 2, rgb('#c5bbc9') * g); p.rect(x + 1, j * 16 + 13, 30, 2, rgb('#7c7190') * g); x += 32
    P.add('stone', p.noise(.07, 2))
    p = Paint(base='#6a4a52', seed=13)
    for j in range(16):
        x = -(j % 2) * 8
        while x < 128:
            p.rect(x + .7, j * 8 + .7, 14.6, 6.6, rgb('#b0635a') * p.r.uniform(.78, 1.15)); x += 16
    P.add('brick', p.noise(.06, 2))
    p = Paint(base='#2b1c3c', seed=15)
    for j in range(8, -2, -1):
        for i in range(-1, 9):
            g = p.r.uniform(.8, 1.12); x, y = i * 16 + (j % 2) * 8, j * 16
            p.rect(x + .6, y, 14.8, 11, rgb('#7d4f8e') * g); p.oval(x + 8, y + 11, 7.4, 5.5, rgb('#7d4f8e') * g); p.oval(x + 8, y + 12.5, 6, 3, rgb('#9c6cab') * g); p.rect(x + .6, y, 14.8, 3, rgb('#4b2c60') * g)
    P.add('roof', p, {'roof_blue': tint((.62, 1.05, 1.15)), 'roof_red': tint((1.35, .85, .55))})
    p = Paint(base='#7a4c34', seed=17)
    for i in range(8):
        p.rect(i * 16, 0, 16, 128, rgb('#8a5a3e') * p.r.uniform(.8, 1.15)); p.rect(i * 16, 0, 1.4, 128, '#3a2020')
        for _ in range(3): p.line([(i * 16 + p.r.uniform(3, 13), 0), (i * 16 + p.r.uniform(3, 13), 128)], .8, '#5e382a', .7)
    P.add('planks', p.noise(.05, 2))


def openings(P):
    p = Paint(seed=21)
    def frame(x, y, lit, arch=False):
        g = '#ffd36a' if lit else '#3b3a68'; h = '#fff0b0' if lit else '#565a92'
        p.rect(x, y, 64, 64, '#5a3730'); p.rect(x + 3, y + 3, 58, 56, '#7c5144')
        p.rect(x + 7, y + 7, 50, 48, g); p.rect(x + 7, y + 7, 50, 15, h, .7)
        if lit: p.poly([(x + 7, y + 7), (x + 20, y + 7), (x + 12, y + 55), (x + 7, y + 55)], '#e0705a'); p.poly([(x + 57, y + 7), (x + 44, y + 7), (x + 52, y + 55), (x + 57, y + 55)], '#e0705a')
        for k in (1, 2): p.rect(x + 7 + 50 * k / 3 - 1, y + 7, 2, 48, '#4a2c28')
        for k in (1, 2): p.rect(x + 7, y + 7 + 16 * k - 1, 50, 2, '#4a2c28')
        p.rect(x, y + 58, 64, 6, '#9a6a54'); p.rect(x, y + 58, 64, 2, '#c08d6c')
    frame(0, 0, True); frame(64, 0, False)
    # an arched one with coloured panes, and a round one
    p.rect(0, 64, 64, 64, '#8b7f9a'); p.oval(32, 92, 26, 25, '#5c5270'); p.rect(6, 92, 52, 34, '#5c5270')
    p.oval(32, 92, 22, 21, '#ffcf66'); p.rect(10, 92, 44, 31, '#ffcf66'); p.rect(10, 100, 44, 8, '#ff8a6a'); p.rect(10, 116, 44, 7, '#c86ad8')
    for x in (20, 32, 44): p.rect(x - 1, 71, 2, 53, '#3e3048')
    for y in (84, 100, 112): p.rect(10, y, 44, 1.6, '#3e3048')
    p.rect(64, 64, 64, 64, '#5a3730')                                    # a door
    p.rect(68, 66, 56, 62, '#7d2f52'); p.rect(72, 86, 22, 38, '#93406a'); p.rect(98, 86, 22, 38, '#93406a'); p.rect(72, 69, 48, 13, '#ffd36a'); p.rect(95, 69, 2, 13, '#5a3730'); p.oval(94, 104, 2.4, 2.4, '#ffe08a')
    P.add('open', p, quarters=True)
    p = Paint(seed=23)                                                   # two shop fronts, 128 x 64 each
    for y, back, shelf in ((0, '#ffc86a', '#a0522d'), (64, '#ff9ad0', '#6a2c6a')):
        p.rect(0, y, 128, 64, '#4a2430'); p.rect(3, y + 3, 122, 52, '#6d3444'); p.rect(6, y + 6, 116, 46, back); p.rect(6, y + 6, 116, 9, '#fff2c0', .6)
        for k in range(4):
            x = 9 + k * 29
            p.rect(x, y + 28, 26, 2.4, shelf); p.rect(x, y + 48, 26, 3, shelf)
            for i in range(3):
                c = ['#d8425e', '#5a63d8', '#3fae92', '#f4f0ff', '#8a4bd0'][(k * 3 + i + y) % 5]
                if (k + i) % 2: p.oval(x + 5 + i * 8, y + 24, 3.4, 4, c)
                else: p.rect(x + 2 + i * 8, y + 20, 6, 8, c)
                p.oval(x + 5 + i * 8, y + 44, 3.6, 4.4, ['#ffffff', '#d8425e', '#3fae92'][(k + i) % 3])
            if k: p.rect(x - 3, y + 4, 2.6, 50, '#4a2430')
        p.rect(0, y + 55, 128, 9, '#54283a'); p.rect(0, y + 55, 128, 2, '#8c4a5c')
    P.add('shop', p, quarters=True)


def signs(P):
    p = Paint(seed=31)
    def board(y, t, base, ink, edge):
        p.rect(0, y, 128, 32, edge); p.rect(2, y + 2, 124, 28, base); p.rect(4, y + 4, 120, 1, edge); p.rect(4, y + 27, 120, 1, edge)
        w = len(t) * 6 - 1; z = 2 if w * 2 <= 116 else 1
        x = 64 - w * z / 2; yy = y + 16 - 3.5 * z
        p.text(x + 1, yy + 1, t, INK, z, z == 1); p.text(x, yy, t, ink, z, z == 1)
    board(0, 'GLANCE', '#6a1f4c', '#ffe08a', '#d9a441'); board(32, 'CREPES', '#7c4a2a', '#fff0c8', '#4a2820'); board(64, 'CURIOS', '#27406e', '#ffe08a', '#d9a441'); board(96, 'GATE CUP', '#7c4a2a', '#fff0c8', '#4a2820')
    P.add('signs', p)
    p = Paint(seed=33)
    p.rect(0, 0, 128, 64, '#d9a441'); p.rect(3, 3, 122, 58, '#2a1450'); p.text(17, 13, 'NOCTURNE', '#7a2a6a', 2); p.text(16, 12, 'NOCTURNE', '#ffe9a0', 2); p.text(31, 38, 'LANTERN ROW', '#ff9ad0')
    for x in (10, 118): p.oval(x, 41, 4, 4, '#ffe9a0'); p.oval(x + 2, 40, 3.4, 3.4, '#2a1450')
    board(64, 'REVUE', '#8a1a3a', '#ffe9a0', '#d9a441'); board(96, 'LAGOON', '#14506a', '#c8fff0', '#d9a441')
    P.add('gates', p)


def things(P):
    p = Paint(seed=41)
    d = np.hypot(p.X - 32, p.Y - 32) / 31; g = np.clip(1 - d, 0, 1) ** 1.8
    m = (p.X < 64) & (p.Y < 64); p.c[m] = g[m, None]; p.a[m] = 1                   # a halo, to be added
    d = np.hypot(p.X - 96, p.Y - 32) / 31; g = np.clip(1.25 - d * 1.25, 0, 1); m = (p.X >= 64) & (p.Y < 64); p.c[m] = g[m, None]; p.a[m] = 1   # a shadow, to be taken away
    p.rect(0, 64, 64, 64, '#000000'); p.poly([(32, 66), (36, 90), (62, 96), (36, 102), (32, 126), (28, 102), (2, 96), (28, 90)], '#ffffff'); p.oval(32, 96, 7, 7, '#ffffff')   # a spark
    p.rect(64, 64, 64, 64, '#000000')                                           # a heart
    p.oval(85, 86, 13, 13, '#ff7ab8'); p.oval(107, 86, 13, 13, '#ff7ab8'); p.poly([(74, 93), (118, 93), (96, 120)], '#ff7ab8'); p.oval(82, 82, 4, 4, '#ffd8ec')
    P.add('fx', p, quarters=True)
    p = Paint(seed=43)
    for i in range(4): p.rect(i * 16, 0, 8, 32, '#c62f56'); p.rect(i * 16 + 8, 0, 8, 32, '#fff0dc')         # awning
    p.rect(0, 28, 64, 4, '#8a1c40')
    p.rect(0, 32, 32, 32, '#f2e6d8')                                                                          # paper lantern (tinted by its corners)
    for y in range(33, 64, 5): p.rect(0, y, 32, 1.3, '#b9a89a')
    p.rect(32, 32, 16, 32, '#2c2438'); p.rect(34, 32, 3, 32, '#5c5074')                                         # iron
    p.rect(48, 32, 16, 32, '#c98f34'); p.rect(50, 32, 4, 32, '#ffe08a')                                         # gilt
    p.rect(64, 0, 64, 64, '#2e5a3a')                                                                          # leaves and roses
    for _ in range(150): p.oval(p.r.uniform(64, 127), p.r.uniform(0, 63), 4, 2.6, ['#3f7a48', '#57985a', '#254a34'][p.r.integers(3)], rot=p.r.uniform(0, 3))
    for _ in range(16): x, y = p.r.uniform(68, 124), p.r.uniform(4, 60); p.oval(x, y, 3.4, 3.4, '#e85a9a'); p.oval(x - .8, y - .8, 1.4, 1.4, '#ffc0dc')
    p.rect(0, 64, 64, 64, '#7a4a30')                                                                          # barrel and crate
    for i in range(8): p.rect(i * 8, 64, 7, 32, rgb('#9a6540') * p.r.uniform(.8, 1.15))
    p.rect(0, 68, 64, 4, '#453a50'); p.rect(0, 88, 64, 4, '#453a50')
    p.rect(0, 96, 32, 32, '#b98a56'); p.line([(2, 98), (30, 126)], 5, '#8a5e3a'); p.line([(0, 98), (32, 98)], 5, '#d0a068'); p.line([(0, 126), (32, 126)], 5, '#8a5e3a'); p.line([(2, 96), (2, 128)], 5, '#d0a068'); p.line([(30, 96), (30, 128)], 5, '#8a5e3a')
    p.rect(32, 96, 32, 32, '#6a1f4c'); p.poly([(36, 100), (60, 100), (48, 124)], '#d9a441'); p.poly([(39, 102), (57, 102), (48, 119)], '#8a2a62')
    p.rect(64, 64, 64, 64, '#7d1f52'); p.rect(68, 64, 56, 60, '#a32a66'); p.oval(96, 90, 15, 15, '#ffe08a'); p.oval(102, 86, 13, 13, '#a32a66')   # a banner with the moon
    p.rect(64, 120, 64, 4, '#ffe08a')
    P.add('things', p, quarters=True)
    p = Paint(base='#2a5aa8', seed=45)
    for k in range(16):
        y = k * 8; a = [(x, y + 3 * math.sin(x / 128 * 2 * math.pi * (1 + k % 2) + k)) for x in range(-4, 133, 4)]; p.line(a, 2 + k % 3, ['#4a86d8', '#7ab8f0', '#c0e8ff'][k % 3])
    P.add('water', p)


def sky(P):
    """The castle over the street: one picture on two pages, painted, with see-through sky."""
    p = Paint(256, 128, seed=51)
    far, mid, near, gold = '#4a3a86', '#5d489a', '#3b2c70', '#ffd67a'
    def tower(x, w, top, c, roof, h=None):
        p.rect(x - w / 2, top, w, 128 - top, c); p.rect(x - w / 2, top, w * .28, 128 - top, '#8a74c4', .55); p.rect(x - w / 2 - 1.5, top, w + 3, 4, '#8a74c4')
        r = h or w * 1.7; p.poly([(x - w / 2 - 3, top), (x + w / 2 + 3, top), (x, top - r)], roof); p.poly([(x - w / 2 - 3, top), (x - w * .1, top), (x, top - r)], '#c46ab4', .5); p.line([(x, top - r - 5), (x, top - r + 2)], 1, gold)
    for x, w, t in ((20, 16, 78), (52, 14, 66), (206, 14, 64), (238, 16, 80)): tower(x, w, t, far, '#7a3a8a')
    p.rect(30, 92, 196, 36, mid); p.rect(30, 92, 196, 3, '#8a74c4')
    for x in range(30, 226, 8): p.rect(x, 88, 4, 5, mid)
    for x, w, t in ((84, 20, 58), (172, 20, 58), (104, 16, 44), (152, 16, 44)): tower(x, w, t, mid, '#93408e')
    p.rect(98, 62, 60, 66, near); tower(128, 26, 34, '#6a54ac', '#b04a98', 30)
    for x, y in ((128, 44), (128, 56), (84, 68), (84, 80), (172, 68), (172, 80), (104, 54), (152, 54), (20, 90), (52, 78), (206, 76), (238, 92)): p.oval(x, y, 1.9, 2.6, gold); p.rect(x - 1.9, y, 3.8, 4, gold)
    for x in range(42, 220, 14): p.rect(x, 102, 3, 6, gold); p.rect(x, 114, 3, 5, '#ff9a6a')
    p.oval(128, 82, 9, 9, '#ffe9a0'); p.oval(128, 82, 6, 6, '#ff9ad0'); p.oval(128, 112, 10, 12, gold); p.rect(118, 112, 20, 16, gold)
    c, a = p.small()
    P.add('castle_l', (c[:, :128], a[:, :128])); P.add('castle_r', (c[:, 128:], a[:, 128:]))
    p = Paint(base='#ffffff', seed=53); p.c[:] = .5
    for _ in range(70):
        x, y, s = p.r.integers(2, 125), p.r.integers(2, 125), p.r.choice([.5, .5, .5, 1]); p.rect(x, y, s * 2, s * 2, ['#ffffff', '#ffe9c0', '#d0c8ff'][p.r.integers(3)])
    P.add('stars', p)


def posters(P):
    """Two of Nocturne's posters, already brought down to 64 x 128 each."""
    P.add('posters', (np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'posters.npy')) / 255, np.ones((128, 128), bool)), quarters=True)


def build():
    """All the starter pages; kept in data/.pages-base until this file or the painter changes."""
    import hashlib, lib, pickle
    here = os.path.dirname(os.path.abspath(__file__)); store = os.path.join(here, '../data/.pages-base'); key = hashlib.sha1(b''.join(open(f, 'rb').read() for f in (__file__, lib.__file__))).hexdigest()
    try: k, P = pickle.load(open(store, 'rb'))
    except Exception: k = None
    if k != key: P = _build(); os.makedirs(os.path.dirname(store), exist_ok=True); pickle.dump((key, P), open(store, 'wb'))
    return P


def _build():
    P = Pages(); ground(P); walls(P); openings(P); signs(P); things(P); sky(P); posters(P); P.add('plain', Paint(base='#ffffff'))          # plain: for what has its colour in the corners, as the people do
    p = Paint(seed=77, base='#2a1a4a')                                                                    # the lands' signs
    for i, (t, c) in enumerate((('HEXWOOD', '#8affa0'), ('LAGOON', '#7ae8ff'), ('ROSE COURT', '#ff9ad0'), ('CIRCUIT', '#ff7ae8'), ('REVUE', '#ffe08a'))): p.rect(0, i * 25, 128, 24, '#120a24'); p.rect(2, i * 25 + 2, 124, 20, '#3a2266'); p.text(8, i * 25 + 5, t, c, 2)
    P.add('lands', p)
    return P


if __name__ == '__main__':                                                                                 # a picture of all pages: sh tools/py.sh tools/textures.py out.png
    import sys, os
    from lib import png
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game')); import level
    P = build(); level.textures(P); n = len(P.list); cols = 8; rows = -(-n // cols); sheet = np.zeros((rows * 130, cols * 130, 3))
    for i in range(n): y, x = divmod(i, cols); sheet[y * 130:y * 130 + 128, x * 130:x * 130 + 128] = P.image(i)
    png(sys.argv[1], sheet); print(n, 'pages', P.name)

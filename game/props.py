"""Things: boats, doors, sandwiches. Each a model of its own round 0, 0, 0, facing +z, moved by game/main.js (stage.props)."""
import math
import numpy as np
from lib import Mesh, rgb, GLOW
from people import flop, tri

C = lambda h, k=1.0: tuple(rgb(h) * k)
P1 = (4, 4, 40, 40)


def pipe(m, a, b, r, col, n=4):
    a, b = np.array(a, float), np.array(b, float); d = b - a; u = np.cross(d, [.31, .9, .27]); u /= np.linalg.norm(u); v = np.cross(d, u); v /= np.linalg.norm(v); m.loft([(a, u * r, v * r, 0, 0, None), (b, u * r, v * r, 0, 1, None)], n, 'plain', P1, col=col, cap=(True, True))


def both(m, q, uv, page, col=(1, 1, 1), flags=0): m.quad(*q, uv, page, col=col, flags=flags); m.quad(q[1], q[0], q[3], q[2], (uv[2], uv[1], uv[0], uv[3]), page, col=col, flags=flags)


def things(pages):
    out = {}
    def thing(f): m = Mesh(pages); f(m); m.info = {}; out[f.__name__] = m; return f
    up = lambda m, R, n, page, uv, col=(1, 1, 1), cap=(True, True), x=0, z=0: m.loft([((x, y, z), (a, 0, 0), (0, 0, b), 0, (R[-1][0] - y) / (R[-1][0] - R[0][0]), None) for y, a, b in R], n, page, uv, col=col, cap=cap)

    @thing
    def flipflop(m): flop(m, 0, -.055)
    @thing
    def flipflop_bust(m): flop(m, 0, -.055, strap=False)
    @thing
    def strap(m): pipe(m, (-.05, 0, 0), (.01, .03, .01), .011, C('#3cc8d8')); pipe(m, (.01, .03, .01), (.05, 0, .02), .011, C('#3cc8d8'))
    @thing
    def butter(m):                                                    # Rick's: a tub, a mast with a flag
        x, z, X, Z, h = .085, .12, .105, .145, .1; q = lambda a, b: ((a[0], 0, a[1]), (b[0], 0, b[1]), (b[0] * X / x, h, b[1] * Z / z), (a[0] * X / x, h, a[1] * Z / z)); c = [(-x, z), (x, z), (x, -z), (-x, -z)]
        for i in range(4): a, b = c[i], c[(i + 1) % 4]; u = q(a, b); both(m, u, (0, 0, 64, 64), 'close')
        m.quad((-x, .02, z), (x, .02, z), (x, .02, -z), (-x, .02, -z), P1, 'plain', col=C('#fff4c0')); m.quad((-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z), P1, 'plain', col=C('#e8cc40'))
        for i in range(4): a, b = c[i], c[(i + 1) % 4]; pipe(m, (a[0] * X / x, h, a[1] * Z / z), (b[0] * X / x, h, b[1] * Z / z), .008, C('#fff4c0'), 3)
        pipe(m, (0, .02, 0), (0, .3, 0), .007, C('#c89860')); both(m, [(0, .22, 0), (0, .22, -.13), (0, .25, -.13), (0, .3, 0)], P1, 'plain', C('#e03c30'))
    @thing
    def bottle(m):                                                    # Terry's: half a shampoo bottle and a sail
        for i in range(5):
            a, b = math.pi * i / 5, math.pi * (i + 1) / 5; p = lambda t, s, z: (-.075 * s * math.cos(t), .085 - .085 * s * math.sin(t), z); both(m, [p(a, 1, .13), p(b, 1, .13), p(b, 1, -.12), p(a, 1, -.12)], (64 + i * 12, 0, 76 + i * 12, 64), 'close'); m.tri([p(a, 1, .13), (0, .06, .2), p(b, 1, .13)], [(66, 4), (90, 60), (120, 4)], 'close'); m.tri([p(b, 1, .13), (0, .06, .2), p(a, 1, .13)], [(66, 4), (90, 60), (120, 4)], 'close', col=(.8, .8, .8)); m.tri([p(b, 1, -.12), (0, .085, -.12), p(a, 1, -.12)], [(66, 4), (90, 60), (120, 4)], 'close')
        up(m, [(.055, .022, .022), (.105, .022, .022)], 6, 'plain', P1, C('#f8f8f8'), z=.215); pipe(m, (0, .03, .02), (0, .36, .02), .007, C('#c89860'))
        for T in ([(0, .1, .012), (0, .1, -.13), (0, .35, .012)],): m.tri(T, [(8, 60), (60, 60), (8, 4)], 'plain', col=C('#f8f4e8')); m.tri(T[::-1], [(8, 60), (60, 60), (8, 4)], 'plain', col=C('#f8f4e8'))
    @thing
    def cowboy(m):                                                    # the gentleman
        for e in (-1, 1): m.box((e * .013, 0, 0), (.014, .045, .016), 'plain', P1, col=C('#3c5ca8')); pipe(m, (e * .022, .08, 0), (e * .036, .055, .014), .006, C('#e8b088'), 3)
        m.box((0, .045, 0), (.036, .04, .02), 'plain', P1, col=C('#d04030')); m.box((0, .085, 0), (.022, .024, .022), 'plain', P1, col=C('#e8b088')); up(m, [(.105, .032, .038), (.11, .03, .036)], 6, 'plain', P1, C('#7c4c28')); up(m, [(.11, .016, .018), (.13, .012, .013)], 5, 'plain', P1, C('#8c5830')); m.box((0, -.002, 0), (.07, .006, .05), 'plain', P1, col=C('#48803c'))
    @thing
    def smokes(m): m.box((0, 0, 0), (.09, .035, .14), 'close2', (64, 64, 96, 128), col=(1, 1, 1))
    @thing
    def chair(m):                                                     # the blue folding chair
        blue = C('#2c6ce0'); steel = C('#b8c0cc')
        for e in (-1, 1): pipe(m, (e * .23, 0, .22), (e * .23, .84, -.22), .016, steel); pipe(m, (e * .2, 0, -.24), (e * .2, .46, .2), .016, steel)
        pipe(m, (-.23, .84, -.22), (.23, .84, -.22), .016, steel); pipe(m, (-.2, .03, -.22), (.2, .03, -.22), .014, steel); m.box((0, .44, 0), (.46, .03, .42), 'plain', P1, col=blue); both(m, [(-.22, .56, -.075), (.22, .56, -.075), (.22, .8, -.2), (-.22, .8, -.2)], P1, 'plain', blue)
    @thing
    def chalk(m): m.box((0, 0, 0), (.035, .035, .16), 'plain', P1, col=(1.2, 1.2, 1.2))
    @thing
    def envelope(m): m.box((0, -.09, 0), (.3, .18, .014), 'close2', (64, 0, 128, 64))
    @thing
    def coin(m): m.loft([((0, 0, -.004), (.022, 0, 0), (0, .022, 0), 0, 0, None), ((0, 0, .004), (.022, 0, 0), (0, .022, 0), 0, 1, None)], 8, 'plain', P1, col=C('#e8c460'), cap=(True, True), smooth=False)
    @thing
    def coins(m):
        r = np.random.default_rng(8)
        for i in range(26): a, d = r.uniform(0, 6.3), r.uniform(0, .13); x, z, y = d * math.cos(a), d * math.sin(a), max(0, .05 - d * .4) * r.uniform(.4, 1); m.loft([((x, y, z), (.021, r.uniform(-.008, .008), 0), (0, r.uniform(-.008, .008), .021), 0, 0, None), ((x, y + .006, z), (.021, 0, 0), (0, 0, .021), 0, 1, None)], 6, 'plain', P1, col=C(['#e8c460', '#d8a848', '#c8c8c0'][i % 3]), cap=(False, True), smooth=False)
    @thing
    def note(m): both(m, [(-.09, 0, .04), (.09, .012, .04), (.09, 0, -.04), (-.09, .012, -.04)], P1, 'plain', C('#88b088'))
    def pack(m, c=(0, 0, 0)):                                         # sold in a triangle of plastic
        tri(m, c, .11, 'close', (64, 64, 128, 128), '#c89050', .075); x, y, z = c; r = .122; A, B, D = (x - r * 1.05, y - r * .85), (x + r, y - r * .85), (x + r, y + r * 1.1)
        m.quad((x - .015, y - r * .7, z + .04), (x + .105, y - r * .7, z + .04), (x + .105, y + .035, z + .04), (x - .015, y + .035, z + .04), (0, 0, 64, 64), 'close2')
        for a, b in ((A, B), (B, D), (D, A)):
            for e in (-1, 1): pipe(m, (*a, z + e * .042), (*b, z + e * .042), .004, C('#e8f4ff'), 3)
    @thing
    def sandwich(m): pack(m)
    @thing
    def fridge_home(m):                                               # .86 x 1.68, hinged at its left, notes and all
        m.box((.43, 0, -.03), (.86, 1.68, .06), 'plain', P1, col=C('#d8d4c4')); m.quad((0, 0, .003), (.86, 0, .003), (.86, 1.68, .003), (0, 1.68, .003), (0, 64, 64, 128), 'kitchen', (2, 3)); m.box((.79, .7, .035), (.035, .45, .05), 'plain', P1, col=C('#8c9094')); [m.box((.43, y, -.1), (.74, .1, .08), 'plain', P1, col=C('#a8c0cc')) for y in (.3, .75, 1.2)]
    @thing
    def cupboard(m): m.box((.4, 0, -.012), (.8, .7, .022), 'plain', P1, col=C('#8a5c38')); m.quad((0, 0, .001), (.8, 0, .001), (.8, .7, .001), (0, .7, .001), (64, 0, 128, 64), 'kitchen')
    @thing
    def moth(m): [both(m, [(0, 0, -.03), (s * .06, .02, -.045), (s * .07, .025, .03), (0, 0, .03)], P1, 'plain', C('#e0d4b0')) for s in (-1, 1)]; pipe(m, (0, 0, -.04), (0, 0, .045), .009, C('#806840'))
    @thing
    def finger(m):                                                    # a hand that presses: it points at -z, its back up
        s = C('#e6b088'); d = C('#cc9670')
        m.loft([((0, 0, z), (w, 0, 0), (0, h, 0), 0, i / 3, None) for i, (z, w, h) in enumerate(((.62, .05, .045), (.26, .045, .04), (.17, .07, .055), (.05, .075, .06), (.0, .06, .05)))], 8, 'plain', (4, 4, 60, 60), col=s, cap=(True, True))
        m.loft([((-.03, .012, z), (w, 0, 0), (0, h, 0), 0, i / 4, None) for i, (z, w, h) in enumerate(((.02, .026, .027), (-.06, .025, .025), (-.12, .024, .024), (-.155, .018, .018)))], 6, 'plain', (4, 4, 60, 60), col=s, cap=(False, True)); m.quad((-.045, .031, -.115), (-.015, .031, -.115), (-.018, .022, -.152), (-.042, .022, -.152), P1, 'plain', col=C('#f8d8c0')); m.quad((-.042, .032, -.15), (-.018, .032, -.15), (-.015, .036, -.115), (-.045, .036, -.115), P1, 'plain', col=C('#f8d8c0'))
        for i in range(3): x = .008 + i * .028; m.loft([((x, .02 - i * .005, .02), (.016, 0, 0), (0, .024, 0), 0, 0, None), ((x, .012 - i * .005, -.025), (.0155, 0, 0), (0, .024, 0), 0, .5, None), ((x, -.03, -.022), (.014, 0, 0), (0, .02, 0), 0, 1, None)], 5, 'plain', P1, col=s if i % 2 else d, cap=(False, True))
        m.loft([((-.07, -.02, .1), (.02, 0, 0), (0, .022, 0), 0, 0, None), ((-.07, -.03, .03), (.02, 0, 0), (0, .02, 0), 0, .5, None), ((-.035, -.036, -.03), (.016, 0, 0), (0, .016, 0), 0, 1, None)], 5, 'plain', P1, col=d, cap=(True, True)); m.loft([((0, 0, z), (r, 0, 0), (0, r * .9, 0), 0, 0 if z > .5 else 1, None) for z, r in ((.72, .11), (.5, .1))], 8, 'wear_you', (0, 64, 64, 128), cap=(True, True))
    @thing
    def grab(m):                                                      # a hand that takes: open, reaching for -z
        s = C('#e6b088'); d = C('#cc9670')
        m.loft([((0, 0, z), (w, 0, 0), (0, h, 0), 0, i / 3, None) for i, (z, w, h) in enumerate(((.62, .05, .045), (.26, .045, .038), (.17, .064, .042), (.05, .082, .04), (.0, .08, .034)))], 8, 'plain', (4, 4, 60, 60), col=s, cap=(True, True))
        for i in range(4): x = -.058 + i * .038; l = [.105, .13, .125, .095][i]; m.loft([((x, .004, .02), (.019, 0, 0), (0, .023, 0), 0, 0, None), ((x * 1.12, .008, -l * .55), (.018, 0, 0), (0, .021, 0), 0, .5, None), ((x * 1.12, -.03, -l), (.015, 0, 0), (0, .017, 0), 0, 1, None)], 5, 'plain', P1, col=s if i % 2 else C('#dca47c'), cap=(False, True))
        m.loft([((-.07, -.01, .12), (.024, 0, 0), (0, .025, 0), 0, 0, None), ((-.105, -.03, .05), (.022, 0, 0), (0, .023, 0), 0, .5, None), ((-.1, -.055, -.01), (.016, 0, 0), (0, .017, 0), 0, 1, None)], 5, 'plain', P1, col=d, cap=(True, True)); m.loft([((0, 0, z), (r, 0, 0), (0, r * .9, 0), 0, 0 if z > .5 else 1, None) for z, r in ((.72, .11), (.5, .1))], 8, 'wear_you', (0, 64, 64, 128), cap=(True, True))
    @thing
    def button(m): m.loft([((0, 0, z), (r, 0, 0), (0, r, 0), 0, i, None) for i, (z, r) in enumerate(((.0, .05), (.04, .046)))], 10, 'lift', (78, 78, 114, 114), col=(1.3, 1.1, .8), cap=(False, False), flags=GLOW); m.quad((-.036, -.036, .0405), (.036, -.036, .0405), (.036, .036, .0405), (-.036, .036, .0405), (80, 80, 112, 112), 'lift', col=(1.4, 1.25, 1), flags=GLOW)
    # ---- doors: they turn or slide, so they are things
    @thing
    def door_b(m): m.box((.5, 0, -.03), (1.0, 2.1, .05), 'plain', P1, col=C('#6c4026')); m.quad((0, 0, 0), (1, 0, 0), (1, 2.1, 0), (0, 2.1, 0), (42, 0, 84, 88), 'doors')
    @thing
    def lift_l(m): m.quad((-1, 0, 0), (0, 0, 0), (0, 2.2, 0), (-1, 2.2, 0), (0, 0, 64, 128), 'lift', (1, 2)); m.quad((0, 0, -.05), (-1, 0, -.05), (-1, 2.2, -.05), (0, 2.2, -.05), (0, 0, 64, 128), 'lift', (1, 2), col=(.8, .8, .8)); m.quad((0, 0, 0), (0, 0, -.05), (0, 2.2, -.05), (0, 2.2, 0), P1, 'plain', col=C('#404448'))
    @thing
    def lift_r(m): m.quad((0, 0, 0), (1, 0, 0), (1, 2.2, 0), (0, 2.2, 0), (64, 0, 0, 128), 'lift', (1, 2)); m.quad((1, 0, -.05), (0, 0, -.05), (0, 2.2, -.05), (1, 2.2, -.05), (0, 0, 64, 128), 'lift', (1, 2), col=(.8, .8, .8)); m.quad((0, 0, -.05), (0, 0, 0), (0, 2.2, 0), (0, 2.2, -.05), P1, 'plain', col=C('#404448'))
    @thing
    def glassdoor(m):                                                 # one leaf, .9 x 2.2: a frame and two streaks of light
        for a, b in (((0, 0), (.9, 0)), ((0, 2.2), (.9, 2.2)), ((0, 0), (0, 2.2)), ((.9, 0), (.9, 2.2)), ((0, 1), (.9, 1))): pipe(m, (*a, 0), (*b, 0), .025, C('#a8b0b8'))
        both(m, [(.2, .3, 0), (.26, .3, 0), (.5, 1.9, 0), (.44, 1.9, 0)], P1, 'plain', C('#90a8b8')); both(m, [(.34, .3, 0), (.36, .3, 0), (.6, 1.9, 0), (.58, 1.9, 0)], P1, 'plain', C('#90a8b8'))
    @thing
    def fridgedoor(m):                                                # 1.8 x 1.05, hinged at its left
        for a, b in (((0, 0), (1.8, 0)), ((0, 1.05), (1.8, 1.05)), ((0, 0), (0, 1.05)), ((1.8, 0), (1.8, 1.05))): pipe(m, (*a, 0), (*b, 0), .025, C('#c0ccd4'))
        pipe(m, (1.7, .3, .04), (1.7, .75, .04), .018, C('#606870')); both(m, [(.4, .06, 0), (.5, .06, 0), (.9, 1.0, 0), (.8, 1.0, 0)], P1, 'plain', C('#b8d4e0')); both(m, [(.6, .06, 0), (.63, .06, 0), (1.03, 1.0, 0), (1.0, 1.0, 0)], P1, 'plain', C('#b8d4e0'))
    @thing
    def bucket(m): up(m, [(0, .15, .15), (.3, .2, .2)], 9, 'plain', P1, C('#c8503c'), (True, False)); up(m, [(.02, .14, .14), (.3, .19, .19)], 9, 'plain', P1, C('#8c3424'), (False, False)); m.loft([((0, .255, 0), (.18, 0, 0), (0, 0, .18), 0, 0, None), ((0, .256, 0), (.01, 0, 0), (0, 0, .01), 0, 1, None)], 9, 'plain', P1, col=C('#6c98c0'), cap=(False, True)); m.loft([((0, .25, 0), (.18, 0, 0), (0, 0, .18), 0, 0, None), ((0, .257, 0), (.18, 0, 0), (0, 0, .18), 0, 1, None)], 9, 'plain', P1, col=C('#6c98c0'), cap=(False, True)); pipe(m, (-.2, .3, 0), (-.15, .16, .16), .008, C('#b8c0c8')); pipe(m, (-.15, .16, .16), (.15, .16, .16), .008, C('#b8c0c8')); pipe(m, (.15, .16, .16), (.2, .3, 0), .008, C('#b8c0c8'))
    @thing
    def ladder(m):                                                    # a stepladder .75 m high, its steps towards +z
        c = C('#c8a040'); s = C('#a8aeb4')
        for e in (-1, 1): pipe(m, (e * .24, 0, .26), (e * .19, .74, .06), .02, c); pipe(m, (e * .24, 0, -.28), (e * .19, .74, -.06), .016, s)
        for y, z in ((.24, .2), (.49, .13)): m.box((0, y, z), (.42, .025, .1), 'plain', P1, col=s)
        m.box((0, .73, 0), (.44, .035, .24), 'plain', P1, col=C('#c84030'))
    @thing
    def sock(m):                                                      # it goes round
        pipe(m, (0, .1, 0), (0, -.05, 0), .035, C('#e03028'), 5); pipe(m, (0, -.05, 0), (.09, -.08, .01), .034, C('#e03028'), 5); pipe(m, (0, .1, 0), (0, .12, 0), .039, C('#f8f0f0'), 5)
    @thing
    def hotdog(m): pipe(m, (-.13, 0, 0), (.13, 0, 0), .026, C('#7a3c18'), 6); [m.quad((x - .012, .0275, -.012), (x + .02, .0275, -.012), (x + .012, .0275, .012), (x - .02, .0275, .012)[:3], P1, 'plain', col=C('#3c1a0a')) for x in (-.07, 0, .07)]; [m.quad((x - .02, .0275, .012), (x + .012, .0275, .012), (x + .02, .0275, -.012), (x - .012, .0275, -.012), P1, 'plain', col=C('#3c1a0a')) for x in (-.07, 0, .07)]
    # ---- Biscuit
    @thing
    def cat(m):                                                       # asleep, a loaf of a cat, head towards +z
        m.loft([((0, y, z), (w, 0, 0), (0, h, 0), 0, i / 5, None) for i, (z, w, h, y) in enumerate(((-.3, .06, .06, .09), (-.24, .17, .13, .13), (-.08, .21, .165, .165), (.08, .19, .15, .15), (.18, .13, .11, .13), (.22, .07, .07, .12)))], 8, 'biscuit', (64, 64, 128, 128), cap=(True, True))
        T = [(-.1, .05, -.3), (-.25, .04, -.2), (-.27, .04, 0), (-.2, .04, .14)]; [pipe(m, a, b, .035, C('#e8882c' if i % 2 else '#c0651c'), 5) for i, (a, b) in enumerate(zip(T, T[1:]))]; [m.box((e * .08, 0, .22), (.075, .05, .11), 'plain', P1, col=C('#fff0d8')) for e in (-1, 1)]
    @thing
    def cat_head(m):
        n = len(m.t); m.loft([((0, y, z), (w, 0, 0), (0, h, 0), 0, i / 4, None) for i, (z, w, h, y) in enumerate(((-.1, .06, .05, 0), (-.05, .125, .105, 0), (.03, .135, .11, 0), (.085, .1, .08, -.006), (.105, .05, .04, -.012)))], 8, 'plain', P1, col=C('#e8882c'), cap=(True, True))
        for t in m.t[n:]:
            if t['N'][0][2] + t['N'][1][2] + t['N'][2][2] > .75: t['page'] = pages.name['biscuit']; t['C'] = [np.ones(3)] * 3; t['UV'] = [(32 + p[0] / .135 * 31, 32 - p[1] / .11 * 31) for p in t['P']]
        for e in (-1, 1): p = [(e * .115, .055, .01), (e * .035, .1, .01), (e * .095, .165, 0)]; m.tri(p if e < 0 else p[::-1], [(8, 60), (60, 60), (32, 4)], 'plain', col=C('#f0a8a0')); q = [(e * .115, .055, .008), (e * .035, .1, .008), (e * .095, .165, -.002)]; m.tri(q[::-1] if e < 0 else q, [(8, 60), (60, 60), (32, 4)], 'plain', col=C('#d07420')); m.tri([(e * .12, .05, -.04), (e * .115, .055, .01), (e * .095, .165, 0)], [(8, 60), (60, 60), (32, 4)], 'plain', col=C('#d07420')); m.tri([(e * .095, .165, 0), (e * .115, .055, .01), (e * .12, .05, -.04)], [(8, 60), (60, 60), (32, 4)], 'plain', col=C('#d07420'))
    return out

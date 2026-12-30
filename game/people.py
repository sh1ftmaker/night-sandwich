"""The cast of NIGHT SANDWICH on the 15 simulated bodies: big heads with painted faces, chunky hands, shoes a size too large.
Modelled standing with the arms straight out, in metres, facing +z, left hand towards +x. Every corner follows one body and, near a joint,
partly the body it hangs from (Mesh corner 'W'), so arms and legs stay joined to the trunk. What they hold or wear loose is a figure of its own on the same bones."""
import math
import numpy as np
from lib import Mesh, rgb, GLOW
from paint import SKIN

V = np.array
PARENT = [-1, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 10, 0, 12, 13]
TURN = V([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)          # a model facing +z into a body facing +x
Q = dict(top=(0, 0, 64, 64), legs=(64, 0, 128, 64), sleeve=(0, 64, 64, 128), other=(64, 64, 128, 128))
WHITE = (1, 1, 1)


def ease(lo, hi, x): t = min(1, max(0, (x - lo) / (hi - lo))); return t * t * (3 - 2 * t)


class Fig:
    def __init__(s, pages, name, size=1.0, leg=1.0, trunk=1.0, sh=.185, arm=1.0, headw=.135, headh=.335):
        s.pages, s.name, s.size, s.skin = pages, name, size, tuple(rgb(SKIN[name])); s.m = Mesh(pages); s.hw, s.hh, s.sh = headw, headh, sh
        hip = .88 * leg; s.hip = hip; s.waist = hip + .22 * trunk; s.neck = hip + .53 * trunk; s.sy = hip + .455 * trunk; s.knee = hip * .53; s.ankle = .09
        s.el, s.wr = sh + .25 * arm, sh + .485 * arm; s.lx = .092
        J = np.zeros((15, 3)); J[0] = 0, hip + .02, 0; J[1] = 0, s.waist, 0; J[2] = 0, s.neck, 0
        for e, a, l in ((-1, 3, 9), (1, 6, 12)): J[a:a + 3] = [[e * sh, s.sy, 0], [e * s.el, s.sy, 0], [e * s.wr, s.sy, 0]]; J[l:l + 3] = [[e * s.lx, hip, 0], [e * s.lx, s.knee, 0], [e * s.lx, s.ankle, 0]]
        s.J = J; s.parts = []

    # ---- which body a corner follows, and how much of it the parent has
    def weigh(s, part, p):
        x, y = p[0], p[1]; L = x >= 0; J = s.J
        if part == 'head': return 2, 1 - ease(s.neck - .03, s.neck + .05, y)
        if part == 'body': return (1, 1 - ease(s.waist - .06, s.waist + .14, y)) if y > s.waist - .06 else (0, 0)
        if part == 'skirt':                                      # gowns and coats: over the hips like the body, below it half with the thigh on their side
            return s.weigh('body', p) if y > s.hip else ((12 if L else 9), 1 - ease(s.hip, s.hip - .3, y) * (.35 + .5 * min(1, abs(x) / .12)))
        if part == 'leg':
            t = 12 if L else 9
            if y > s.knee: return t, ease(s.hip - .1, s.hip + .03, y)
            if y > s.ankle + .03: return t + 1, ease(s.knee - .09, s.knee, y)
            return t + 2, ease(s.ankle - .03, s.ankle + .03, y)
        if part == 'arm':
            t, d = (6 if L else 3), abs(x)
            if d < s.el: return t, 1 - ease(s.sh - .05, s.sh + .08, d)
            if d < s.wr: return t + 1, 1 - ease(s.el, s.el + .07, d)
            return t + 2, 1 - ease(s.wr, s.wr + .03, d)
        return part, 0                                           # a number: that body alone

    def put(s, part, make):
        """make(mesh) builds in the model's own place; the corners are then handed to their bodies."""
        n = len(s.m.t); make(s.m)
        for t in s.m.t[n:]:
            B, W, P, N = [], [], [], []
            for p, q in zip(t['P'], t['N']): b, w = s.weigh(part, p); B.append(b); W.append(w); P.append(TURN @ (p - s.J[b]) * s.size); N.append(TURN @ q)
            t.update(P=P, N=N, B=B, W=W)
        return s

    # ---- pieces
    def up(s, m, rings, page, uv, col=WHITE, n=8, x=0.0, cap=(False, False), smooth=True):
        """A tube standing up. rings: (height, half width, half depth, forward) from the top down."""
        ys = [r[0] for r in rings]; hi, lo = max(ys), min(ys)
        m.loft([((x, r[0], r[3] if len(r) > 3 else 0), (r[1], 0, 0), (0, 0, r[2]), 0, (hi - r[0]) / (hi - lo), None) for r in rings], n, page, uv, col=col, cap=cap, smooth=smooth)

    def body(s, rings, page=None, uv=Q['top'], part='body', n=8, col=WHITE, cap=(True, False)): return s.put(part, lambda m: s.up(m, rings, page or 'wear_' + s.name, uv, col, n, cap=cap))

    def legs(s, rings, page=None, uv=Q['legs'], col=WHITE, n=6, cap=(False, False)):
        for e in (-1, 1): s.put('leg', lambda m: s.up(m, rings, page or 'wear_' + s.name, uv, col, n, x=e * s.lx, cap=cap))
        return s

    def skinlegs(s, top, r=1.0): return s.legs([(top, .066 * r, .07 * r), (s.knee + .02, .055 * r, .058 * r, .006), (s.knee - .12, .054 * r, .06 * r, -.012), (s.ankle + .03, .036 * r, .04 * r), (.05, .04 * r, .046 * r, -.005)], 'plain', (4, 4, 60, 60), s.skin)

    def arms(s, rings, page=None, uv=Q['sleeve'], col=WHITE, n=6):
        """rings: (how far along the arm 0 shoulder .. 1 wrist, half height, half depth)."""
        L = s.wr - s.sh; v0, v1 = rings[0][0], rings[-1][0]
        for e in (-1, 1): s.put('arm', lambda m: m.loft([((e * (s.sh + r[0] * L), s.sy, 0), (0, 0, -e * r[2]), (0, r[1], 0), 0, (r[0] - v0) / (v1 - v0), None) for r in rings], n, page or 'wear_' + s.name, uv, col=col, cap=(True, True)))
        return s

    def skinarms(s, a=0.0, r=1.0): return s.arms([(a, .044 * r, .046 * r), (.52, .036 * r, .038 * r), (.62, .039 * r, .042 * r), (1.02, .028 * r, .032 * r)], 'plain', (4, 4, 60, 60), s.skin)

    def hands(s, k=1.0, col=None):
        for e in (-1, 1):
            def make(m):
                c = col or s.skin; w = s.wr
                R = [(-.02, .027, .032), (.03, .034, .052), (.09, .032, .056), (.135, .026, .05), (.165, .014, .036)]
                m.loft([((e * (w + a * k), s.sy - .004, .004), (0, 0, -e * d * k), (0, h * k, 0), 0, i / 4, None) for i, (a, h, d) in enumerate(R)], 6, 'plain', (4, 4, 60, 60), col=c, cap=(False, True))
                T = [(.02, .02, .036, .018), (.055, .021, .072, .02), (.1, .013, .092, .015)]                                                          # the thumb
                m.loft([((e * (w + a * k), s.sy - .006, z * k), (0, 0, -e * d * k), (0, h * k, 0), 0, i / 2, None) for i, (a, h, z, d) in enumerate(T)], 4, 'plain', (4, 4, 60, 60), col=tuple(V(c) * .95), cap=(False, True))
            s.put('arm', make)
        return s

    def feet(s):
        """Bare: a heel, an instep and ten toes, 3 cm over the ground (there is a flip-flop under them)."""
        for e in (-1, 1):
            def make(m):
                x = e * s.lx; R = [(-.075, .03, .03, .055), (-.05, .04, .045, .07), (.02, .042, .042, .072), (.09, .054, .028, .056), (.145, .06, .02, .048)]
                m.loft([((x + e * max(0, z) * .06, y, z), (w, 0, 0), (0, h, 0), 0, i / 4, None) for i, (z, w, h, y) in enumerate(R)], 6, 'plain', (4, 4, 60, 60), col=s.skin, cap=(True, True))
                for i in range(5):
                    big = i == 0; w = .027 if big else .019; tx = x - e * (.042 - (0 if big else .028 + (i - 1) * .0215)); l = (.056 if big else .044 - i * .005); h = .03 if big else .022
                    m.box((tx + e * .008, .03, .138 + l / 2 - i * .004), (w, h, l), 'plain', (4, 4, 40, 40), col=tuple(V(s.skin) * (1.0 if i % 2 else 1.06)), skip='b'); m.quad((tx + e * .008 - w * .34, .03 + h + .001, .14 + l * .45), (tx + e * .008 + w * .34, .03 + h + .001, .14 + l * .45), (tx + e * .008 + w * .34, .03 + h + .001, .14 + l * .1), (tx + e * .008 - w * .34, .03 + h + .001, .14 + l * .1), (4, 4, 40, 40), 'plain', col=tuple(V(s.skin) * 1.22))
            s.put(14 if e > 0 else 11, make)
        return s

    def shoes(s, col, k=1.0, top=.1, sole='#1a1614'):
        for e in (-1, 1):
            def make(m):
                x = e * s.lx; R = [(-.09, .04, .035, .05), (-.05, .056, .055, .065), (.03, .056, .05, .06), (.1, .066, .04, .048), (.17, .058, .034, .04), (.205, .03, .02, .032)]
                m.loft([((x, y * k, z * k), (w * k, 0, 0), (0, h * k, 0), 0, i / 5, None) for i, (z, w, h, y) in enumerate(R)], 6, 'plain', (4, 4, 60, 60), col=tuple(rgb(col)), cap=(True, True)); m.box((x, 0, .055 * k), (.118 * k, .018, .27 * k), 'plain', (4, 4, 40, 40), col=tuple(rgb(sole)))
                if top > .1: s.up(m, [(top, .062, .064, -.01), (.05, .056, .06, -.02)], 'plain', (4, 4, 60, 60), tuple(rgb(col)), 6, x=x)
            s.put(14 if e > 0 else 11, make)
        return s

    def head(s, d=1.04, jaw=1.0):
        """The face is on every triangle that looks forward; the rest is plain skin."""
        w, h, y0 = s.hw, s.hh, s.neck + .035; s.chin = y0; P = [(0, .40, .50, .034), (.09, .74 * jaw, .78, .022), (.28, .93 * jaw, .95, .008), (.52, 1, 1, 0), (.76, .95, .97, -.004), (.92, .68, .74, -.008), (1, .2, .26, -.01)]
        s.skull = lambda k=1.0, dy=0.0: [((0, y0 + a * h + dy, z), (b * w * k, 0, 0), (0, 0, c * w * d * k), 0, 1 - a, None) for a, b, c, z in P]
        def make(m):
            n = len(m.t); m.loft(s.skull(), 10, 'plain', (4, 4, 60, 60), col=s.skin, cap=(True, True)); f = m.pages.name['face_' + s.name]
            for t in m.t[n:]:
                g = np.cross(t['P'][1] - t['P'][0], t['P'][2] - t['P'][0]); g = g / np.linalg.norm(g); c = sum(t['P']) / 3
                if g[2] > .28 and c[1] < y0 + h * .93: t['page'] = f; t['C'] = [np.ones(3)] * 3; t['UV'] = [(32 + p[0] / w * 30.5, 63 - (p[1] - y0) / h * 62) for p in t['P']]
            s.up(m, [(y0 + .03, .056, .058), (s.neck - .05, .064, .062, -.008)], 'plain', (4, 4, 60, 60), tuple(V(s.skin) * .9), 6)
            for e in (-1, 1): m.box((e * w * 1.02, y0 + h * .38, -.012), (.03, .075, .05), 'plain', (4, 4, 40, 40), col=tuple(V(s.skin) * .94))
        return s.put('head', make)

    def nose(s, l=.045, w=.02, y=.36, h=.09, col=None):
        def make(m):
            z = s.hw * 1.0; a = s.chin + s.hh * y; c = tuple(V(s.skin) * 1.05 if col is None else rgb(col)); A, B, C, D = (-w, a, z - .008), (w, a, z - .008), (0, a + h, z - .006), (0, a + .012, z + l)
            for t, k in (((A, D, C), .92), ((D, B, C), 1.06), ((A, B, D), .74)): m.tri(t, [(8, 40), (40, 40), (24, 8)], 'plain', tuple(V(c) * k))
        return s.put('head', make)

    def shell(s, k, keep, col, dy=0.0, page='stuff', uv=(0, 0, 64, 64), sides=10):
        """Hair or a hat: the skull again, a little larger, only where keep(height 0..1, x, z) says so."""
        def make(m):
            n = len(m.t); m.loft(s.skull(k, dy), sides, page, uv, col=tuple(rgb(col)) if isinstance(col, str) else col, cap=(True, True)); new = m.t[n:]; del m.t[n:]
            for t in new:
                c = sum(t['P']) / 3
                if keep((c[1] - s.chin) / s.hh, c[0], c[2]): m.t.append(t)
        return s.put('head', make)

    def tuft(s, p, d, r, col, n=4):
        """A lock of hair from p (across, height 0..1, forward; in head sizes) towards d."""
        def make(m):
            a = V([p[0] * s.hw, s.chin + p[1] * s.hh, p[2] * s.hw]); D = V(d, float); u = np.cross(D, [.3, .1, 1.]); u /= np.linalg.norm(u); v = np.cross(D, u); v /= np.linalg.norm(v)
            m.loft([(a, u * r, v * r, 0, 1, None), (a + D * .6, u * r * .7, v * r * .7, 0, .4, None), (a + D, u * .004, v * .004, 0, 0, None)], n, 'stuff', (0, 0, 64, 64), col=tuple(rgb(col)), cap=(False, False))
        return s.put('head', make)

    def done(s):
        bind = []
        for b, p in enumerate(PARENT):
            M = np.eye(4)
            if p >= 0: M[:3, 3] = TURN @ (s.J[b] - s.J[p]) * s.size
            bind.append([round(float(x), 5) for x in M.T.ravel()])
        s.m.info = dict(rest=(s.J * s.size).round(5).tolist(), bind=bind, own=True, sole=[.17 * s.size, -.07 * s.size]); return s.m

    def held(s, body, make):
        """Something on one body of this figure. make(mesh, place of the joint) builds it round the outstretched hand: +z is where the thumb points, -y the palm."""
        o = s.m; s.m = Mesh(s.pages); s.put(body, lambda m: make(m, s.J[body])); r, s.m = s.m, o; r.info = {}; return r


def flop(m, x=0.0, z=0.0, strap=True, side=1):
    """A cheap rubber flip-flop, right way up, its sole 3 cm thick."""
    f = lambda a: 1 + .1 * math.sin(a * 2) - .1 * abs(math.sin(a)) * (math.cos(a) > 0)
    for y0, y1, c in ((0, .014, '#f8f0e0'), (.014, .032, '#f0523c')): m.loft([((x, y1, z + .055), (.068, 0, 0), (0, 0, .15), 0, 0, f), ((x, y0, z + .055), (.07, 0, 0), (0, 0, .153), 0, 1, f)], 10, 'plain', (4, 4, 60, 60), col=tuple(rgb(c)), cap=(True, True), smooth=False)
    if not strap: return
    for e in (-1, 1):
        P = [(x - side * .012, .034, z + .142), (x + e * .022, .076, z + .1), (x + e * .058, .078, z + .045), (x + e * .067, .03, z - .002)]
        for a, b in zip(P, P[1:]): c, d = (b[0], b[1] + .002, b[2] - .024), (a[0], a[1] + .002, a[2] - .024); q = [a, b, c, d]; m.quad(*q, (4, 4, 40, 40), 'plain', col=tuple(rgb('#3cc8d8'))); m.quad(*q[::-1], (4, 4, 40, 40), 'plain', col=tuple(rgb('#2894a4')))


def cast(pages):
    out = {}
    # ---- you
    f = Fig(pages, 'you', headw=.142, headh=.345); h, w, n = f.hip, f.waist, f.neck
    f.skinlegs(h - .12).legs([(h + .04, .088, .1), (h - .14, .098, .104), (h - .33, .1, .1)]).feet()
    f.body([(n - .0, .07, .062), (n - .045, .155, .085), (n - .1, .19, .105), (w + .08, .178, .115), (w - .1, .178, .125, .008), (h - .13, .192, .14, .008)]).skinarms(.1).arms([(-.12, .062, .07), (.12, .082, .084), (.5, .088, .088)]).hands(1.08).head().nose()
    hair = '#6c4630'; f.shell(1.1, lambda y, x, z: y > .8 or (z < -.01 and y > .22) or (y > .62 and abs(x) > .1), hair, .012)
    for p, d, r in (((.1, .97, -.2), (.03, .1, -.05), .05), ((-.5, .9, 0), (-.09, .06, .01), .045), ((.6, .84, -.4), (.1, .03, -.05), .045), ((-.2, .93, .7), (-.05, .02, .06), .045), ((.4, .93, .6), (.06, -.02, .055), .04), ((-.3, .8, -.95), (-.02, .07, -.08), .05)): f.tuft(p, d, r, hair)
    out['you'] = f.done()
    out['flop_l'] = f.held(14, lambda m, j: flop(m, j[0], side=-1 if False else 1)); out['flop_r'] = f.held(11, lambda m, j: flop(m, j[0], side=-1)); out['flop_l_bust'] = f.held(14, lambda m, j: flop(m, j[0], strap=False))
    def sandwich_h(m, j): x = j[0] - .1; tri(m, (x, j[1] - .045, .05), .1, 'close', (64, 64, 128, 128), '#d8a868')
    out['held_sandwich'] = f.held(5, sandwich_h)
    # ---- Mrs. Bell
    f = Fig(pages, 'bell', size=.9, leg=.96, headw=.15, headh=.33); h, w, n = f.hip, f.waist, f.neck
    f.skinlegs(h - .3, .9).shoes('#e87a98', .95, sole='#fff0f0').body([(n, .06, .06), (n - .05, .14, .09), (w + .12, .17, .14, .02), (w - .05, .165, .14, .02), (h - .05, .2, .165, .01), (h - .3, .225, .185), (.24, .26, .22)], part='skirt').arms([(-.1, .06, .07), (.3, .07, .075), (.92, .08, .085)]).skinarms(.6, .85).hands(.9).head(jaw=.92).nose(.04, .018)
    f.shell(1.1, lambda y, x, z: y > .8 or (z < .02 and y > .15) or (y > .66 and abs(x) > .11), '#c8bcd4', .012)
    for a in range(5):                                                                                                                                                                               # curlers
        t = -1.0 + a * .5; f.put('head', lambda m: m.loft([((math.sin(t) * .1 + e * .035, f.chin + f.hh * (.98 + .05 * math.cos(t)), .03), (0, .032, 0), (0, 0, .032), 0, (e + 1) / 2, None) for e in (-1, 1)], 6, 'plain', (4, 4, 60, 60), col=tuple(rgb('#f090b8')), cap=(True, True)))
    def glasses(m, j):
        for e in (-1, 1):
            c = (e * .074, f.chin + f.hh * .52, .158); m.loft([(c, (.078, 0, 0), (0, .07, 0), 0, 0, None), ((c[0], c[1], c[2] + .012), (.066, 0, 0), (0, .058, 0), 0, 1, None)], 8, 'plain', (4, 4, 60, 60), col=tuple(rgb('#d83c6c')), cap=(False, False))
            for q in ([(e * .15, c[1], .155), (e * .165, c[1], -.02), (e * .165, c[1] + .014, -.02), (e * .15, c[1] + .014, .155)],): m.quad(*q, (4, 4, 40, 40), 'plain', col=tuple(rgb('#d83c6c'))); m.quad(*q[::-1], (4, 4, 40, 40), 'plain', col=tuple(rgb('#d83c6c')))
    out['bell'] = f.done(); out['glasses'] = f.held(2, glasses)
    # ---- Dennis
    f = Fig(pages, 'dennis', size=1.02, sh=.205, headw=.148); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h + .04, .1, .115), (h - .2, .1, .11), (f.knee, .082, .088), (.08, .086, .096)]).shoes('#3c2c20', 1.12).body([(n, .075, .07), (n - .045, .17, .095), (n - .1, .215, .125), (w + .06, .215, .16, .02), (w - .1, .21, .17, .03), (h - .02, .19, .14, .005), (h - .08, .17, .12)]).arms([(-.12, .07, .08), (.15, .078, .08), (.55, .066, .07), (.9, .062, .066)]).skinarms(.8, 1.1).hands(1.25).head(jaw=1.05).nose(.055, .026, col='#dc8a68')
    f.shell(1.07, lambda y, x, z: z < 0 and .3 < y < .8, '#5c5048').shell(1.12, lambda y, x, z: y > .74, '#2c4470', .01, 'plain', (4, 4, 60, 60))
    f.put('head', lambda m: m.box((0, f.chin + f.hh * .76, .175), (.2, .016, .13), 'plain', (4, 4, 40, 40), col=tuple(rgb('#22365a'))))
    out['dennis'] = f.done()
    def tube(m, j): x = j[0] - .085; m.box((x, j[1] - .05, -.5), (.045, .045, 1.25), 'plain', (4, 4, 40, 40), col=(1.5, 1.55, 1.6), flags=GLOW); [m.box((x, j[1] - .053, z), (.052, .052, .05), 'plain', (4, 4, 40, 40), col=tuple(rgb('#a0a4a8'))) for z in (-.65 - .5 + .0 + .5, .6)]
    out['held_tube'] = f.held(5, lambda m, j: (m.box((j[0] - .085, j[1] - .055, .12), (.045, .045, 1.2), 'plain', (4, 4, 40, 40), col=(1.7, 1.75, 1.8), flags=GLOW), [m.box((j[0] - .085, j[1] - .058, z), (.054, .054, .05), 'plain', (4, 4, 40, 40), col=tuple(rgb('#a0a4a8'))) for z in (-.49, .73)]))
    # ---- Rick
    f = Fig(pages, 'rick', size=1.0, sh=.2, headw=.15, headh=.33); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h, .095, .1), (f.knee, .08, .084), (.16, .07, .076)]).shoes('#2c5844', 1.15, .24).body([(n + .01, .075, .075), (n - .04, .18, .11), (n - .12, .23, .16), (w + .05, .25, .215, .035), (w - .12, .26, .225, .035), (h - .1, .27, .22, .01), (h - .24, .285, .23)], part='skirt').arms([(-.12, .075, .085), (.2, .1, .095), (.62, .11, .1)]).skinarms(.45, 1.1).hands(1.2).head(jaw=1.08).nose(.06, .03, col='#d86850')
    f.shell(1.09, lambda y, x, z: z < .02 and .2 < y < .72, '#e8e4dc')
    out['rick'] = f.done()
    # ---- Terry: a polo shirt, and over it a poncho one can see through
    f = Fig(pages, 'terry', size=1.06, leg=1.03, sh=.18, headw=.132, headh=.36); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h + .05, .088, .1), (h - .2, .084, .092), (f.knee, .07, .076), (.09, .07, .08)]).shoes('#6c4a30', 1.12).body([(n, .07, .065), (n - .04, .15, .085), (n - .1, .185, .105), (w + .08, .175, .12, .012), (w - .02, .165, .125, .015), (h - .06, .165, .115)]).arms([(-.12, .06, .07), (.15, .07, .072), (.42, .07, .07)]).skinarms(.3).hands(1.15).head(jaw=.96).nose(.055, .022)
    f.shell(1.07, lambda y, x, z: y > .84 or (z < -.01 and y > .22) or (y > .6 and abs(x) > .1), '#2c2020', .008)
    out['terry'] = f.done(); o = f.m; f.m = Mesh(pages)
    f.body([(n + .02, .085, .085), (n - .035, .19, .12), (n - .12, .25, .16), (w, .27, .19), (h - .1, .29, .21), (h - .26, .3, .22)], 'clear', (0, 0, 128, 128), 'skirt', cap=(False, False)).arms([(-.05, .09, .1), (.2, .115, .11), (.6, .125, .12)], 'clear', (0, 0, 96, 64)); out['poncho'] = f.m; f.m.info = {}; f.m = o
    def phone(m, j): x = j[0] - .1; m.box((x, j[1] - .04, .05), (.055, .03, .14), 'plain', (4, 4, 40, 40), col=tuple(rgb('#30343c'))); m.quad((x - .02, j[1] - .009, .06), (x + .02, j[1] - .009, .06), (x + .02, j[1] - .009, .015), (x - .02, j[1] - .009, .015), (4, 4, 40, 40), 'plain', col=(.7, 1.6, .7), flags=GLOW)
    out['held_phone'] = f.held(5, phone)
    # ---- Little Paul
    f = Fig(pages, 'paul', size=.64, leg=.88, trunk=.98, sh=.17, headw=.185, headh=.41); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h, .085, .09), (f.knee, .075, .08), (.2, .07, .076)]).shoes('#d83424', 1.3, .3, '#f0e8e0').body([(n + .02, .09, .09), (n - .04, .17, .12), (n - .12, .21, .15), (w, .235, .18), (h - .1, .27, .21), (h - .24, .285, .225)], part='skirt').arms([(-.12, .075, .085), (.2, .088, .09), (.9, .088, .09)]).skinarms(.8, 1.1).hands(1.35).head().nose(.045, .024, .34, .07)
    yellow = '#f8c424'; f.shell(1.17, lambda y, x, z: y > .93 or z < .035 or (y > .3 and abs(x) > .155) or (y > .86), yellow, .02, 'stuff', (64, 0, 128, 64)).shell(1.05, lambda y, x, z: y > .8 and z > .03, '#c06c30')
    f.tuft((0, 1.03, -.7), (0, .09, -.11), .09, yellow, 5)
    out['paul'] = f.done()
    def clip(m, j):
        x, y = j[0] + .1, j[1] - .02; m.box((x, y - .15, .0), (.34, .26, .022), 'planks', (0, 0, 40, 30), col=(1.1, 1, .9)); q = [(x + .14, y - .13, .013), (x + .14, y + .09, .013), (x - .14, y + .09, .013), (x - .14, y - .13, .013)]; m.quad(*q, (0, 64, 64, 128), 'close', col=(1.1, 1.1, 1.1)); m.box((x + .15, y - .07, .012), (.04, .1, .02), 'plain', (4, 4, 40, 40), col=tuple(rgb('#a0a8b0')))
    out['held_clip'] = f.held(8, clip); out['whistle'] = f.held(2, lambda m, j: (m.box((0, f.chin + .055, .235), (.045, .05, .085), 'plain', (4, 4, 40, 40), col=tuple(rgb('#e8ecf0'))), m.box((0, f.chin + .075, .19), (.03, .02, .05), 'plain', (4, 4, 40, 40), col=tuple(rgb('#a8b0b8')))))
    out['held_env'] = f.held(5, lambda m, j: m.box((j[0] - .15, j[1] - .05, .02), (.2, .014, .28), 'close2', (64, 0, 128, 64)))
    # ---- Graham
    f = Fig(pages, 'graham', size=1.05, leg=1.02, sh=.195, headw=.13, headh=.37); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h + .04, .092, .102), (h - .2, .088, .094), (f.knee, .074, .08), (.08, .074, .086)]).shoes('#1c1818', 1.14).body([(n, .066, .066), (n - .035, .165, .09), (n - .1, .205, .11), (w + .06, .18, .12, .01), (w - .06, .185, .13, .01), (h - .1, .205, .145)]).arms([(-.12, .066, .078), (.15, .07, .074), (.92, .058, .062)]).skinarms(.8).hands(1.1).head(jaw=.94).nose(.06, .02)
    f.shell(1.06, lambda y, x, z: y > .87 or (z < -.01 and y > .2) or (y > .55 and abs(x) > .1), '#382c28', .004)
    out['graham'] = f.done()
    def brolly(m, j): x, y = j[0] - .085, j[1] - .045; m.loft([((x, y, .12 - a), (r, 0, 0), (0, r, 0), 0, a, None) for a, r in ((0, .02), (.05, .028), (.2, .05), (.7, .02), (.76, .008))], 6, 'stuff', (64, 0, 128, 64), col=tuple(rgb('#30343c')), cap=(True, True)); m.box((x, y - .012, .19), (.024, .024, .12), 'planks', (0, 0, 20, 20))
    out['held_brolly'] = f.held(5, brolly)
    # ---- Mel
    f = Fig(pages, 'mel', size=1.0, sh=.185, headw=.142); h, w, n = f.hip, f.waist, f.neck
    f.legs([(h + .04, .096, .108), (h - .2, .09, .096), (f.knee, .074, .08), (.08, .074, .084)]).shoes('#d8d8d8', 1.08, sole='#f8f8f8').body([(n, .07, .064), (n - .045, .155, .088), (n - .1, .192, .115), (w + .06, .182, .125, .01), (w - .1, .19, .135, .01), (h - .06, .195, .135)]).arms([(-.12, .062, .072), (.12, .074, .078), (.46, .076, .076)]).skinarms(.3, 1.05).hands(1.12).head().nose(.042, .026)
    dark = '#33241c'; f.shell(1.12, lambda y, x, z: y > .82 or (z < -.01 and y > .25) or (y > .62 and abs(x) > .11), dark, .012)
    f.put('head', lambda m: m.loft([((0, f.chin + f.hh * 1.0 + a, -.05), (r, 0, 0), (0, 0, r), 0, a / .15, None) for a, r in ((0, .05), (.04, .085), (.1, .08), (.15, .03))], 7, 'stuff', (0, 0, 64, 64), col=tuple(rgb(dark)), cap=(False, True)))
    out['mel'] = f.done()
    def mag(m, j):
        x, y = j[0] + .1, j[1] - .1
        for e in (-1, 1): a = [(x - .12, y + (0 if e < 0 else .001), .03), (x + .15, y, .03), (x + .15, y + e * .19, .0), (x - .12, y + e * .19, .0)]; uv = (0, 64, 64, 128); a = [(p[0], p[1], p[2]) for p in a]; m.quad(a[3], a[0], a[1], a[2], uv, 'close2'); m.quad(a[2], a[1], a[0], a[3], (4, 64, 60, 66), 'close', col=(1, 1, .95))
    out['held_mag'] = f.held(8, mag)
    return out


def tri(m, c, r, page, uv, crust, thick=.055):
    """A triangle of sandwich: its cut face looks +z, its crusts down and to the left."""
    x, y, z = c; A, B, C = (x - r, y - r * .8), (x + r, y - r * .8), (x + r, y + r * 1.0); u0, v0, u1, v1 = uv; t = thick / 2
    for e in (1, -1):                                             # bread, both sides
        P = [(*A, z + e * t), (*B, z + e * t), (*C, z + e * t)]; m.tri(P if e > 0 else P[::-1], [(4, 60), (60, 60), (60, 4)], 'plain', col=tuple(rgb('#f4e4bc')))
    for (p, q), (pg, w, col) in zip(((B, C), (C, A), (A, B)), (('plain', (4, 4, 40, 40), tuple(rgb(crust))), (page, uv, WHITE), ('plain', (4, 4, 40, 40), tuple(rgb(crust))))):
        m.quad((*p, z + t), (*p, z - t), (*q, z - t), (*q, z + t), (w[0], w[1], w[2], w[3]) if pg == 'plain' else (u0, v0, u1, v1), pg, col=col) if pg == 'plain' else m.tri([(*p, z + t), (*p, z - t), (*q, z - t)], [(u0, v0), (u0, v1), (u1, v1)], pg) or m.tri([(*p, z + t), (*q, z - t), (*q, z + t)], [(u0, v0), (u1, v1), (u1, v0)], pg)

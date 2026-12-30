"""Nocturne's buildings and street things as pieces: every one can stand anywhere, turned any way, at any size.
All take x, z and yaw (which way the front looks: 0 south, 1.57 east, 3.14 north, -1.57 west); scale=1.0 where it makes sense.
Each is built round 0, 0 on level ground and then put in its place by World.at(). The builders with a _ are the ones of Lantern Row."""
import math
import numpy as np
from lib import GLOW, rgb

V = np.array
QUARTER = math.pi / 2
WALLS = ('timber', 'timber_rose', 'timber_mint', 'plaster', 'plaster_blue', 'plaster_rose', 'stone', 'brick')
ROOFS = ('roof', 'roof_blue', 'roof_red')
SIGNS = dict(glance=0, crepes=1, curios=2, cup=3)                       # rows of the page 'signs' (textures.py)
GATES = dict(nocturne=('gates', 0, 64), revue=('gates', 64, 96), lagoon_gate=('gates', 96, 128), hexwood=('lands', 0, 24), lagoon=('lands', 25, 49), court=('lands', 50, 74), circuit=('lands', 75, 99), revue_land=('lands', 100, 124))
LEAF, IRON, GILT = (64, 0, 128, 64), (32, 32, 40, 64), (48, 32, 64, 64)
NEON = ('#ff5fae', '#5ad8ff', '#a98aff', '#ffe08a')


class Pieces:
    # ================================================================ buildings
    def house(s, x, z, yaw=0, width=7.5, floors=2, wall='timber', roof='roof', ground='shop', shop=0, sign=None, awning=False, jetty=0.0, gable=True, lit=.6, door=.18):
        """x, z: the middle of its front; it is 6 m deep. floors: above the ground floor. ground: 'shop', or a wall page. shop: 0 amber, 1 pink. sign: a name of SIGNS.
        jetty: how far each floor stands out over the one below. gable: False turns the roof's edge to the street. lit: share of the windows with light. door: where in a shop front."""
        with s.at(x, z, yaw - QUARTER): s._house(-1, width / 2, -width / 2, floors, wall, roof, ground, shop, SIGNS.get(sign), awning, jetty, gable, lit, door)

    def row(s, x, z, yaw, houses):
        """Houses side by side, seen from the front left to right, the first one starting at x, z: a list of dict(width=..., ...)."""
        for h in houses: w = h.get('width', 7.5); s.house(x + w / 2 * math.cos(yaw), z - w / 2 * math.sin(yaw), yaw, **h); x += w * math.cos(yaw); z -= w * math.sin(yaw)

    def gate(s, x, z, yaw=0, width=5.6, height=4.6, sign='nocturne', shut=True):
        """Two towers with lanterns and a lintel with a sign (a name of GATES, or (page, top, bottom))."""
        page, a, b = GATES.get(sign, sign)
        with s.at(x, z, yaw): s._arch((0, 0, 0), 0, width, height, (0, a, 128, b), page, shut)

    def stall(s, x, z, yaw=0, sign='crepes'):
        with s.at(x, z, yaw - QUARTER): s._stall(0, 0, SIGNS[sign], -1)

    def tower(s, x, z, height=9.0, width=3.0, roof='roof_blue', scale=1.0):
        """A round-roofed castle tower on a square foot."""
        with s.at(x, z, 0, scale): s.m.box((0, -.3, 0), (width, height + .3, width), 'stone', (0, 0, 120, 128), tile=40); s.cone(0, 0, [(height, width * .8, 1), (height + 5, .05, 0)], roof, (0, 0, 128, 100)); s.box(0, 0, width, width)

    def neon(s, x, z, yaw=0, width=6.4, height=9.0, depth=4.0, color=0):
        """A dark city block with a neon band."""
        c = NEON[color % 4]
        with s.at(x, z, yaw): s.m.box((0, -.1, -depth / 2), (width, height, depth), 'brick', (0, 0, 160, 128), col=(.35, .3, .6), tile=30); s.m.box((0, min(3.0, height * .6), .1), (width * .7, .5, .3), 'plaster', (4, 4, 20, 20), col=rgb(c) * 1.7, flags=GLOW); s.light((0, 3, 1.5), c, 1.4, 2.4, 10); s.box(0, -depth / 2, width, depth)

    def stage(s, x, z, yaw=0, scale=1.0):
        """A theatre stage, 13 x 6 m, with curtain, frame and a row of lights. x, z: its middle."""
        m = s.m
        with s.at(x, z, yaw, scale):
            m.box((0, 0, 0), (13, 1, 6), 'planks', (0, 0, 400, 40), top=('planks', (0, 0, 400, 180))); s.box(0, 0, 13, 6)
            for i in range(12): m.box((-6.05 + i * 1.1, 1, -2.6 + i % 2 * .15), (1.1, 6, .3), 'plaster_rose', (0, 0, 30, 120), col=(1.5, .25, .4) if i % 2 else (1.1, .15, .3))
            for e in (-1, 1): m.box((e * 6.9, 0, 0), (.9, 7.6, 1), 'stone', (0, 0, 40, 128), col=(1.2, 1, .7)); s.post(e * 6.9, 0, .6)
            m.box((0, 7, 0), (14.6, 1.2, 1), 'plaster', (4, 4, 60, 20), col=(1.2, .8, .4))
            for i in range(9): s._lantern((-6 + i * 1.5, 6.9, .7), '#ffb860', .7)
            s.light((-4, 5, 3), '#ff5fae', 1.7, 2, 12); s.light((4, 5, 3), '#ffb860', 1.7, 2, 12)

    def ship(s, x, z, yaw=0, scale=1.0):
        """A small sailing ship, 8.5 m, bow towards yaw."""
        m = s.m
        with s.at(x, z, yaw, scale):
            m.box((0, 0, 0), (3.4, 1.7, 8.5), 'planks', (0, 0, 256, 60), col=(.9, .6, .6)); m.box((0, 1.7, -3), (3.4, 1.4, 2.4), 'planks', (0, 0, 120, 50), col=(1, .7, .6)); m.box((0, 1.7, .4), (.25, 7, .25), 'things', GILT)
            for f in (.12, -.12): q = [(-2.6, 4, .4 + f), (2.6, 4, .4 + f), (2, 8, .4 + f), (-2, 8, .4 + f)]; m.quad(*(q if f > 0 else [q[1], q[0], q[3], q[2]]), (0, 0, 120, 120), 'plaster_rose', (2, 2), col=(1.2, 1, 1.1))
            s.box(0, 0, 3.6, 8.8); s.light((0, 4, 3), '#6ad8ff', 1.4, 2, 13)

    # ================================================================ street things
    def lamp(s, x, z):
        with s.at(x, z): s._lamp(0, 0)

    def lantern(s, x, z, up=3.0, color='#ffc24a', size=1.0, light=True):
        """A paper lantern whose top hangs `up` metres over the ground."""
        with s.at(x, z):
            s._lantern((0, up, 0), color, size)
            if light: s.light((0, up - .35, 0), color, .8, 1.25 * size, 8)

    def string(s, x, z, yaw=0, width=14.4, up=5.9, sag=1.1, n=6, first=0):
        """Lanterns on a line, `width` metres across, x, z in its middle."""
        with s.at(x, z, yaw): s._string(width, sag, up, n, first)

    def bench(s, x, z, yaw=0):
        with s.at(x, z, yaw - QUARTER): s._bench(0, 0, -1)

    def barrel(s, x, z):
        with s.at(x, z): s._barrel(0, 0)

    def crate(s, x, z, yaw=0, scale=1.0):
        with s.at(x, z, yaw, scale): s._barrel(0, 0, True)

    def fountain(s, x, z, scale=1.0):
        """The fountain with the heart: 4.9 m from the middle to the rim at scale 1."""
        with s.at(x, z, 0, scale): s._fountain()

    def poster(s, x, z, yaw=0, which=0):
        """A board with half a poster, which: 0 to 3."""
        u, v = which % 2 * 64, which // 2 * 64
        with s.at(x, z, yaw): s.m.box((0, 0, -.05), (1.3, 2.1, .08), 'planks', (0, 0, 60, 60), col=(.8, .7, .8)); s.m.quad((-.56, .45, .01), (.56, .45, .01), (.56, 2, .01), (-.56, 2, .01), (u, v, u + 63.5, v + 63.5), 'posters', col=(1.25, 1.2, 1.25)); s.box(0, 0, 1.4, .3)

    def balustrade(s, x, z, r, a0=0.0, a1=360.0, n=None):
        """A stone rail round x, z, seen from inside, from a0 to a1 degrees (0 south, 90 east). It is only a picture: end the area there."""
        n = n or max(3, round((a1 - a0) / 14)); p = lambda t, y, q=r: (q * math.sin(t), y, q * math.cos(t))
        with s.at(x, z):
            for i in range(n):
                t0, t1 = [math.radians(a0 + (a1 - a0) * k / n) for k in (i, i + 1)]; s.m.quad(p(t1, 0), p(t0, 0), p(t0, 1.1), p(t1, 1.1), (0, 0, 150, 44), 'stone', (2, 1)); s.m.quad(p(t1, 1.1), p(t0, 1.1), p(t0, 1.1, r + .4), p(t1, 1.1, r + .4), (0, 0, 150, 16), 'flag')

    def table(s, x, z):
        with s.at(x, z): s.cone(0, 0, [(0, .1, 1), (.75, .1, .5), (.8, .6, .1), (.85, .02, 0)], 'planks', (0, 0, 60, 60), (1.1, .9, .9), 7); s.post(0, 0, .6)

    def kart(s, x, z, yaw=0, color=0):
        with s.at(x, z, yaw): s.m.box((0, .2, 0), (1.1, .5, 2), 'plaster', (4, 4, 20, 20), col=rgb(NEON[color % 4]) * 1.1); s.m.box((0, .7, 0), (.7, .4, .7), 'things', GILT); s.box(0, 0, 1.2, 2.1)

    def curb(s, x, z, r=5.5, n=24):
        """A ring of glowing red and white track stones."""
        with s.at(x, z):
            for i in range(n): t = 2 * math.pi * i / n; s.m.box((r * math.sin(t), 0, r * math.cos(t)), (1.2, .35, .3), 'plaster', (4, 4, 20, 20), yaw=t, col=(1.5, 1.4, 1.5) if i % 2 else (1.6, .3, .8), flags=GLOW)

    # ================================================================ plants
    def bush(s, x, z, h=3.4):
        """A round garden tree without a trunk, for behind walls."""
        with s.at(x, z): s.cone(0, 0, [(-.2, 1.2, 1), (h * .55, 1.9, .5), (h, 1.1, .2), (h + .7, .1, 0)], 'things', LEAF, (.62, .62, .85), 5); s.post(0, 0, 1.3)

    def tree(s, x, z, scale=1.0):
        with s.at(x, z, 0, scale): s.cone(0, 0, [(-.2, .28, 1), (2.6, .16, 0)], 'planks', (0, 0, 60, 128), (.7, .6, .6), 5); s.cone(0, 0, [(1.7, .4, 1), (2.3, 1.7, .8), (3.8, 1.4, .4), (5.0, .05, 0)], 'things', LEAF, (.75, 1, .8), 7); s.post(0, 0, .4)

    def pine(s, x, z, scale=1.0):
        with s.at(x, z, 0, scale): s.cone(0, 0, [(-.2, .55, 1), (4.5, .3, 0)], 'planks', (0, 0, 60, 128), (.6, .5, .7), 5); s.cone(0, 0, [(2.4, 2.7, 1), (8, .05, 0)], 'things', LEAF, (.45, .7, .6), 6); s.post(0, 0, .6)

    def mushroom(s, x, z, h=.9):
        with s.at(x, z): s.cone(0, 0, [(0, .14, 1), (h, .1, 0)], 'plaster', (0, 0, 30, 30), n=5); s.cone(0, 0, [(h - .05, .5 + h * .3, 1), (h + .45, .05, 0)], 'roof_red', (0, 0, 60, 30), (1.3, .7, 1.2), 7, flags=GLOW); s.post(0, 0, .3)

    def cauldron(s, x, z, color='#7affa0'):
        with s.at(x, z): s.cone(0, 0, [(0, 1.0, 1), (.5, 1.6, .5), (1.2, 1.3, .1), (1.3, 1.5, 0)], 'stone', (0, 0, 384, 60), (.5, .45, .6), 10); s.disc(1.35, 1.15, 'water', (.7, 1.9, .8), GLOW); s.light((0, 2, 0), color, 1.6, 3, 12); s.post(0, 0, 1.8)

    def hedge(s, x, z, w, d, h=1.0, yaw=0):
        with s.at(x, z, yaw): s.m.box((0, -.4, 0), (w, h + .4, d), 'things', LEAF, top=('things', LEAF)); s.box(0, 0, w, d)

    # ================================================================ shapes round 0, 0, for use inside `with w.at(x, z):`
    def cone(s, x, z, rings, page, uv, col=(1, 1, 1), n=6, flags=0):
        """rings: (height, radius, v) from the bottom up."""
        s.m.loft([((x, h, z), (r, 0, 0), (0, 0, r), 0, v, None) for h, r, v in rings], n, page, uv, col=col, cap=(False, False), flags=flags)

    def disc(s, r, y, page, col=(1, 1, 1), flags=0, k=26, n=20):
        for i in range(n): t, u = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = [(0, y, 0), (r * math.sin(t), y, r * math.cos(t)), (r * math.sin(u), y, r * math.cos(u))]; s.m.tri(P, [(64 + p[0] * k, 64 + p[2] * k) for p in P], page, col, [(0, 1, 0)] * 3, flags=flags)

    # ================================================================ as they were built for Lantern Row (fronts towards east)
    def _house(s, side, z0, z1, floors, wall, roof, ground='shop', shop=0, sign=None, awning=False, jetty=0.0, gable=True, lit=.6, door=.18):
        m = s.m; zc, w = (z0 + z1) / 2, z0 - z1; base = min(0, 0) - .3; y0 = max(0, 0) + .1
        X = lambda out: side * (-out)                      # `out` metres into the street from the front
        L = lambda a: zc + (a if side < 0 else -a) * -1          # along the front, left to right for who looks at it
        def front(a0, a1, ya, yb, out, uv, page, n=(1, 1), flags=0, col=(1, 1, 1)):
            m.quad((X(out), ya, L(a0)), (X(out), ya, L(a1)), (X(out), yb, L(a1)), (X(out), yb, L(a0)), uv, page, n, col, flags=flags)
        h1 = 3.3; f = 2.9; top = y0 + h1 + floors * f; nx = max(1, round(w / 2.7)); depth = 6.0
        if ground == 'shop':
            front(-w / 2, w / 2, base, y0 + .5, 0, (0, 0, w * 40, 30), 'stone', (nx, 1))
            dw = 1.5; d0 = -w / 2 + door * w
            front(-w / 2, d0, y0 + .5, y0 + h1, 0, (0, 0, (d0 + w / 2) * 40, 112), wall)
            front(d0, d0 + dw, y0 - .02, y0 + 2.6, .03, (64, 64, 128, 128), 'open'); front(d0, d0 + dw, y0 + 2.6, y0 + h1, 0, (0, 0, 60, 28), wall)
            front(d0 + dw, w / 2, y0 + .5, y0 + h1, 0, (0, 0, (w / 2 - d0 - dw) * 40, 112), wall, (max(1, nx - 1), 1))
            g0, g1 = d0 + dw + .35, w / 2 - .35; front(g0, g1, y0 + .55, y0 + 2.75, .08, (0, 64 * shop, 128, 64 * shop + 63), 'shop', (max(1, round((g1 - g0) / 2.4)), 1), GLOW)
            s.light((X(1.2), y0 + 1.7, L((g0 + g1) / 2)), '#ffb060' if shop == 0 else '#ff86c4', 1.0, 0, 7)
            if awning:
                for i in range(2):
                    a, b = g0 + (g1 - g0) * i / 2, g0 + (g1 - g0) * (i + 1) / 2
                    m.quad((X(1.25), y0 + 2.45, L(a)), (X(1.25), y0 + 2.45, L(b)), (X(.02), y0 + 3.15, L(b)), (X(.02), y0 + 3.15, L(a)), (0, 0, 64, 32), 'things')
                    m.quad((X(1.25), y0 + 2.45, L(b)), (X(1.25), y0 + 2.45, L(a)), (X(.02), y0 + 3.15, L(a)), (X(.02), y0 + 3.15, L(b)), (0, 0, 64, 32), 'things', col=(.45, .4, .5))
        else:
            front(-w / 2, w / 2, base, y0 + h1, 0, (0, 0, w * 40, (y0 + h1 - base) * 40), wall if ground is None else ground, (nx, 2))
            front(-.75, .75, y0 - .02, y0 + 2.6, .04, (64, 64, 128, 128), 'open')
            for a in (-w * .33, w * .33): front(a - .65, a + .65, y0 + 1.0, y0 + 2.5, .05, (0, 64, 64, 128), 'open', flags=GLOW)
        if sign is not None:
            c = (door * w + 1.5) / 2 if ground == 'shop' else 0; front(c - 1.7, c + 1.7, y0 + 2.72 + (.5 if awning else 0), y0 + 3.5 + (.4 if awning else 0), .16, (0, sign * 32, 128, sign * 32 + 32), 'signs', col=(1.25, 1.2, 1.2), flags=GLOW)
        # the floors above, each a little further out in a timbered house
        for k in range(floors):
            o = jetty * (k + 1); ya = y0 + h1 + k * f; yb = ya + f
            front(-w / 2, w / 2, ya, yb, o, (0, 12, w * 40, 128), wall, (nx, 1))
            if jetty: m.quad((X(o), ya, L(-w / 2)), (X(o - jetty), ya, L(-w / 2)), (X(o - jetty), ya, L(w / 2)), (X(o), ya, L(w / 2)), (0, 0, 12, w * 40), 'planks', col=(.5, .45, .55))
            cnt = max(2, round(w / 2.6))
            for i in range(cnt):
                a = -w / 2 + w * (i + .5) / cnt; on = s.r.random() < lit; arch = k == floors - 1 and not gable
                front(a - .62, a + .62, ya + .85, ya + 2.15, o + .06, (0, 64, 64, 128) if arch and on else (0, 0, 64, 64) if on else (64, 0, 128, 64), 'open', flags=GLOW if on else 0)
                if on and k == 0: s.light((X(o + 1.3), ya + 1.4, L(a)), '#ffb866', .42, 0, 5)
                if k == 0 and (i + int(z0)) % 2: s._flowers((X(o + .2), ya + .62, L(a)), 1.3)
        o = jetty * floors; ov = .35; rise = min(4.6, w * .62) if gable else 2.8
        # the sides: where a neighbour is lower they show
        for e, a in ((-1, -w / 2), (1, w / 2)):
            q = [(X(o), y0 + h1 - 1, L(a)), (X(-depth), y0 + h1 - 1, L(a)), (X(-depth), top, L(a)), (X(o), top, L(a))]
            m.quad(*(q if e > 0 else [q[1], q[0], q[3], q[2]]), (0, 0, 250, (top - y0 - h1 + 1) * 40), wall, (1, 2), col=(.8, .8, .85))
        if gable:
            P = [V((X(o), top, L(-w / 2))), V((X(o), top, L(w / 2))), V((X(o), top + rise, L(0)))]
            m.tri([P[0], P[1], (P[0] + P[2]) / 2 * [1, 1, 1] if False else P[2]], [(0, 124), (w * 40, 124), (w * 20, 124 - rise * 26)], wall)
            front(-.5, .5, top + .5, top + 1.6, o + .06, (0, 64, 64, 128), 'open', flags=GLOW)
            for e in (-1, 1):
                a = (X(o + ov), top - .35, L(e * (w / 2 + .3))); b = (X(-depth), top - .35, L(e * (w / 2 + .3))); c = (X(-depth), top + rise + .12, L(0)); d = (X(o + ov), top + rise + .12, L(0))
                m.quad(*((a, b, c, d) if e > 0 else (b, a, d, c)), (0, 0, 250, 160), roof, (3, 2))
                g = lambda y, u, x: (X(o + ov + x), y, L(e * u)); w2 = w / 2 + .3                  # the board along the edge
                q = [g(top - .6, w2, .02), g(top - .3, w2, .02), g(top + rise + .2, 0, .02), g(top + rise - .1, 0, .02)]
                m.quad(*(q if e > 0 else [q[3], q[2], q[1], q[0]]), (48, 32, 64, 64), 'things')
        else:
            a, b = (X(o + ov), top - .1, L(-w / 2 - .2)), (X(o + ov), top - .1, L(w / 2 + .2)); c, d = (X(-depth * .5), top + rise, L(w / 2 + .2)), (X(-depth * .5), top + rise, L(-w / 2 - .2))
            m.quad(a, b, c, d, (0, 0, w * 40, 180), roof, (nx, 2))
            for e in (-1, 1): P = [(X(o), top, L(e * w / 2)), (X(-depth), top, L(e * w / 2)), (X(-depth * .5), top + rise, L(e * w / 2))]; m.tri(P if e > 0 else P[::-1], [(0, 120), (120, 120), (60, 10)], wall, col=(.8, .8, .85))
            for i in range(max(1, round(w / 4))):                                                 # dormers
                a = -w / 2 + w * (i + .5) / max(1, round(w / 4)); out = -.55; ya = top + .55
                front(a - .75, a + .75, ya, ya + 1.5, out + .55, (0, 0, 64, 64), 'open', flags=GLOW)
                for e in (-1, 1):
                    q = [(X(out + .75), ya + 1.35, L(a + e * .95)), (X(out - 1.6), ya + 1.35, L(a + e * .95)), (X(out - 1.6), ya + 2.1, L(a)), (X(out + .75), ya + 2.1, L(a))]
                    m.quad(*(q if e > 0 else [q[1], q[0], q[3], q[2]]), (0, 0, 64, 40), roof)
                    P = [(X(out + .55), ya, L(a + e * .75)), (X(out - 1.3), ya + 1.4, L(a + e * .75)), (X(out + .55), ya + 1.4, L(a + e * .75))]; m.tri(P if e > 0 else P[::-1], [(0, 60), (60, 0), (0, 0)], wall)
                front(a - .75, a + .75, ya + 1.45, ya + 1.95, out + .54, (0, 0, 60, 20), wall)
        m.box((X(-3), top + rise * .35, L(w * .28)), (.8, rise * .65 + 1.3, .8), 'brick', tile=40)
        xb = X(-depth); m.quad((xb, base, L(w / 2)), (xb, base, L(-w / 2)), (xb, top, L(-w / 2)), (xb, top, L(w / 2)), (0, 0, w * 40, (top - base) * 40), wall, (nx, 2), col=(.8, .8, .85))      # the back: here a house may stand free
        if gable: m.tri([(xb, top, L(w / 2)), (xb, top, L(-w / 2)), (xb, top + rise, L(0))], [(0, 124), (w * 40, 124), (w * 20, 124 - rise * 26)], wall, col=(.8, .8, .85))
        else: m.quad((xb - side * .3, top - .1, L(w / 2 + .2)), (xb - side * .3, top - .1, L(-w / 2 - .2)), (X(-depth * .5), top + rise, L(-w / 2 - .2)), (X(-depth * .5), top + rise, L(w / 2 + .2)), (0, 0, w * 40, 180), roof, (nx, 2))
        s.box(side * 3, zc, 6, w)

    def _flowers(s, p, w):
        s.m.box((p[0], p[1] - .3, p[2]), (.34, .3, w), 'things', (0, 64, 64, 96), skip='b'); s.m.box((p[0], p[1], p[2]), (.4, .26, w), 'things', (64, 0, 128, 24), skip='b')

    def _lamp(s, x, z):
        y = 0 + .1; m = s.m
        m.box((x, y, z), (.36, .4, .36), 'things', (32, 32, 48, 64)); m.box((x, y + .4, z), (.13, 2.7, .13), 'things', (32, 32, 40, 64), skip='t')
        for i in range(4):
            a, b = [(x + .3 * math.sin(t), z + .3 * math.cos(t)) for t in (math.pi / 2 * i + .785, math.pi / 2 * (i + 1) + .785)]; k = .62
            m.quad((x + (a[0] - x) * k, y + 3.1, z + (a[1] - z) * k), (x + (b[0] - x) * k, y + 3.1, z + (b[1] - z) * k), (b[0], y + 3.62, b[1]), (a[0], y + 3.62, a[1]), (8, 8, 56, 40), 'open', col=(1.7, 1.5, 1.2), flags=GLOW)
            m.tri([(a[0] * 1.0, y + 3.62, a[1]), (b[0], y + 3.62, b[1]), (x, y + 3.98, z)], [(48, 60), (62, 60), (56, 34)], 'things')
        s.light((x, y + 3.35, z), '#ffc878', 1.25, 1.5, 9); s.post(x, z, .22)

    def _lantern(s, p, col, k=1.0):
        """A paper lantern: six sides, two bands."""
        m = s.m; c = rgb(col) * 1.45; y = [(.0, .16), (.2, .34), (.46, .34), (.66, .16)]
        for (h0, r0), (h1, r1) in zip(y, y[1:]):
            for i in range(5):
                t0, t1 = 2 * math.pi * i / 5, 2 * math.pi * (i + 1) / 5; q = lambda r, t, h: (p[0] + r * k * math.sin(t), p[1] - .66 * k + h * k, p[2] + r * k * math.cos(t))
                m.quad(q(r0, t0, h0), q(r0, t1, h0), q(r1, t1, h1), q(r1, t0, h1), (i * 6, 32 + (1 - h1 / .66) * 30, i * 6 + 6, 32 + (1 - h0 / .66) * 30), 'things', col=c * (.8 if h0 == 0 else 1.0), flags=GLOW)

    def _string(s, W, sag, up, n, k0):
        cols = ['#ff7a4a', '#ff5fae', '#ffc24a', '#a98aff', '#ff6a6a', '#6ad8e0']; y = 0 + up; z = dz = 0.0
        P = [(-W / 2 + W * i / n, y - sag * (1 - (2 * i / n - 1) ** 2), z + dz * (i / n - .5)) for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            for q in ([a, b, (b[0], b[1] + .05, b[2]), (a[0], a[1] + .05, a[2])], [b, a, (a[0], a[1] + .05, a[2]), (b[0], b[1] + .05, b[2])]): s.m.quad(*q, (34, 34, 46, 40), 'things', col=(.6, .5, .6))
        for i in range(1, n):
            c = cols[(i + k0) % 6]; p = P[i]; s._lantern(p, c, 1.0 if i % 2 else .8); s.light((p[0], p[1] - .35, p[2]), c, .62, 1.25 if i % 2 else .95, 8)

    def _bench(s, x, z, side):
        y = 0 + .1; m = s.m; yaw = -side * math.pi / 2
        m.box((x, y, z), (.5, .42, 1.7), 'planks', tile=40); m.box((x + side * .24, y + .42, z), (.08, .55, 1.7), 'planks', tile=40); s.box(x, z, .6, 1.8)

    def _barrel(s, x, z, crate=False):
        y = 0 + .1
        if crate: s.m.box((x, y, z), (.8, .8, .8), 'things', (0, 96, 32, 128), yaw=.3, top=('things', (0, 96, 32, 128)))
        else:
            R = [((x, y + h, z), (r, 0, 0), (0, 0, r), 0, 1 - h / 1.0, None) for h, r in ((0, .32), (.5, .42), (1.0, .32))]; s.m.loft(R, 6, 'things', (0, 64, 64, 96), cap=(False, True))
        s.post(x, z, .45)

    def _stall(s, x, z, sign, side):
        y = 0 + .02; m = s.m; f = -side
        m.box((x, y, z), (1.2, 1.05, 3.2), 'things', (32, 96, 64, 128), top=('planks', (0, 0, 40, 120)))
        for a in (-1.5, 1.5): m.box((x + side * .4, y + 1.05, z + a), (.12, 1.7, .12), 'things', (48, 32, 64, 64)); m.box((x - side * .5, y + 1.05, z + a), (.1, 1.45, .1), 'things', (48, 32, 64, 64))
        for i in range(2):
            a, b = z - 1.8 + i * 1.8, z + i * 1.8; o, k = x + f * 1.1, x - f * .9; q = [(o, y + 2.4, a), (o, y + 2.4, b), (k, y + 3.1, b), (k, y + 3.1, a)]
            if f > 0: q = [q[1], q[0], q[3], q[2]]
            m.quad(*q, (0, 0, 64, 32), 'things'); m.quad(q[1], q[0], q[3], q[2], (0, 0, 64, 32), 'things', col=(.6, .5, .5))
        q = [(x + f * .95, y + 2.75, z + f * 1.3), (x + f * .95, y + 2.75, z - f * 1.3), (x + f * .95, y + 3.4, z - f * 1.3), (x + f * .95, y + 3.4, z + f * 1.3)]; m.quad(*q, (0, sign * 32, 128, sign * 32 + 32), 'signs', col=(1.2, 1.2, 1.2), flags=GLOW)
        for i in range(4): p = (x + f * .15, y + 1.05, z - 1.1 + i * .72); m.box(p, (.3, .34, .3), 'shop', (8 + i * 29, 16, 34 + i * 29, 28), skip='', flags=GLOW)
        s.light((x + f * .5, y + 2.2, z), '#ffc06a', 1.1, .8, 7); s.box(x, z, 1.3, 3.4)

    def _arch(s, p, yaw, w, h, uv, page='gates', shut=True):
        """A gate in a wall: two towers, a lintel with the sign, and doors that are shut tonight. Seen from +z of its own."""
        m = s.m; ca, sa = math.cos(yaw), math.sin(yaw); W = lambda x, y, z: (p[0] + x * ca + z * sa, p[1] + y, p[2] - x * sa + z * ca)
        for e in (-1, 1):
            c = W(e * (w / 2 + .8), -.4, 0); m.box(c, (1.7, h + 1.9, 1.7), 'stone', yaw=yaw, tile=40, skip='t')
            R = [(W(e * (w / 2 + .8), h + 1.4 + a, 0), (r, 0, 0), (0, 0, r), 0, t, None) for a, r, t in ((0, 1.35, 1), (2.6, .03, 0))]; m.loft(R, 6, 'roof', (0, 0, 128, 100), cap=(False, False))
            s._lantern(W(e * (w / 2 + .8), h - .3, 1.15), '#ffc24a', 1.1); s.light(W(e * (w / 2 + .8), h - .7, 1.4), '#ffb860', 1.1, 1.5, 8); s.box(c[0], c[2], 1.8, 1.8, yaw)
        q = lambda x0, x1, y0, y1, z, t, pg, n=(1, 1), **k: m.quad(W(x0, y0, z), W(x1, y0, z), W(x1, y1, z), W(x0, y1, z), t, pg, n, **k)
        q(-w / 2, w / 2, h, h + 1.7, .3, (0, 0, w * 40 % 512, 68), 'stone', (3, 1)); q(-w / 2, w / 2, h - .02, h + .2, .4, (48, 32, 64, 64), 'things')
        hh = min(1.5, w * .22, w * .96 * (uv[3] - uv[1]) / (uv[2] - uv[0])); sw = hh * (uv[2] - uv[0]) / (uv[3] - uv[1]); q(-sw / 2, sw / 2, h + .1, h + .1 + hh, .62, uv, page, (2, 1), flags=GLOW, col=(1.3, 1.25, 1.25))
        if shut:
            q(-w / 2, w / 2, -.4, h, -.1, (0, 0, 256, 128), 'planks', (3, 2), col=(.8, .7, .95))
            for x in (-w / 4, w / 4): q(x - w * .16, x + w * .16, h * .28, h * .86, -.04, (64, 64, 128, 128), 'things')
            c = W(0, 0, -.4); s.box(c[0], c[2], w, 1.2, yaw)

    def _fountain(s):
        m = s.m; Y = 0.0; O = lambda y: (0, Y + y, 0); r = lambda y, k, v, f=None: (O(y), (k, 0, 0), (0, 0, k), 0, v, f)
        m.loft([r(-.1, 4.9, 1), r(.75, 4.7, .3), r(.8, 4.2, .1), r(.35, 4.1, 0)], 16, 'stone', (0, 0, 640, 60), cap=(False, False))
        m.loft([r(.55, 4.12, 0)], 16, 'water', (0, 0, 1, 1)) if False else None
        n = 16
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda k, t: (k * math.sin(t), Y + .55, k * math.cos(t)); U = lambda p: (64 + p[0] * 24, 64 + p[2] * 24)
            P = [q(4.12, a), q(4.12, b), q(1.2, b), q(1.2, a)]
            for k in ((0, 1, 2), (0, 2, 3)): m.tri([P[j] for j in k], [U(P[j]) for j in k], 'water', (1.25, 1.35, 1.6), [(0, 1, 0)] * 3, flags=GLOW)
        m.loft([r(.3, 1.2, 1), r(1.5, .5, .6), r(2.2, .55, .5), r(2.5, 2.1, .1), r(2.75, 2.15, 0), r(2.6, 1.9, 0)], 10, 'stone', (0, 0, 384, 100), cap=(False, False))
        m.loft([r(2.55, .4, 1), r(3.7, .3, .4), r(3.95, 1.0, .1), r(4.1, .95, 0)], 8, 'stone', (0, 0, 192, 70), cap=(False, True))
        m.loft([(O(4.1 + a), (k, 0, 0), (0, 0, k * .35), 0, v, None) for a, k, v in ((0, .12, 1), (.5, .6, .7), (1.05, .72, .4), (1.4, .05, 0))], 8, 'fx', (92, 84, 100, 92), col=(1.7, 1.2, 1.5), flags=GLOW)   # the heart
        s.light((0, Y + 5, 0), '#ff86c4', 1.6, 3.4, 11); s.light((0, Y + 1.0, 5.2), '#7ac8ff', .6, 0, 6); s.post(0, 0, 5.0)


"""Builds a place: triangles with the light painted into their corners, and what the game has to know about it (engine/ground.js, scene.js).
x east, y up, z south, in metres; 40 texels a metre. The place itself is written in game/level.py with these calls
and the pieces in pieces.py (houses, gates, stalls, lamps, trees ...)."""
import contextlib, math
import numpy as np
from lib import Mesh, GLOW, rgb
from pieces import Pieces


class World(Pieces):
    def __init__(s, pages, seed=4):
        s.m = Mesh(pages); s.solid, s.lamps, s.halos, s.areas, s.floors = [], [], [], [], []; s.r = np.random.default_rng(seed); s.more = {}
        s.sky = dict(top=[.10, .07, .30], mid=[.34, .16, .62], low=[1.05, .42, .86], fogColor=[.17, .10, .33], fog=[24, 1 / 58, .9], ambient=[.60, .52, .74])  # engine/scene.js
        s.night = [.34, .28, .54]                                # the light where no lamp is, painted into the corners
        s.nights = []                                            # other light in a part of the map: (x0, x1, [r, g, b])

    # ---- where one can walk and what is in the way
    def area(s, x0, x1, z0, z1): s.areas.append(dict(x0=x0, x1=x1, z0=z0, z1=z1))
    def round_area(s, x, z, r): s.areas.append(dict(x=x, z=z, r=r))
    def box(s, x, z, w, d, yaw=0): s.solid.append(['b', x, z, w / 2, d / 2, yaw])
    def post(s, x, z, r): s.solid.append(['c', x, z, r])

    def height(s, x, z):
        y = [f['y'] + f['sx'] * (x - f['x0']) + f['sz'] * (z - f['z0']) for f in s.floors if f['x0'] <= x <= f['x1'] and f['z0'] <= z <= f['z1']]
        return max(y) if y else 0.0

    def floor(s, x0, x1, z0, z1, page, y=0.0, sx=0.0, sz=0.0, walk=True, cell=2.5, col=(1, 1, 1)):
        """Ground: y at x0, z0, rising sx and sz a metre. People manage a slope of 0.1. walk=False: only to look at."""
        if walk: assert abs(sx) <= .101 and abs(sz) <= .101, 'too steep to walk'; s.floors.append(dict(x0=x0, x1=x1, z0=z0, z1=z1, y=y, sx=sx, sz=sz))
        nx, nz = max(1, round((x1 - x0) / cell)), max(1, round((z1 - z0) / cell)); w, d = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                a, b, c, e = x0 + i * w, x0 + (i + 1) * w, z0 + j * d, z0 + (j + 1) * d; h = lambda x, z: y + sx * (x - x0) + sz * (z - z0); u, v = (i * w * 40) % 128, (j * d * 40) % 128
                s.m.quad((a, h(a, e), e), (b, h(b, e), e), (b, h(b, c), c), (a, h(a, c), c), (u, v, u + w * 40, v + d * 40), page, col=col, N=(0, 1, 0))

    # ---- light
    def light(s, p, col, power=1.0, halo=1.2, r=9.0):
        s.lamps.append([*p, *(rgb(col) * power), r])
        if halo: s.halos.append([*p, halo, *rgb(col)])

    @contextlib.contextmanager
    def at(s, x, z, yaw=0.0, scale=1.0):
        """What is built inside stands round 0, 0 on level ground, then goes to x, z on the real ground, turned and sized, with its lamps and colliders."""
        y = s.height(x, z); n = [len(l) for l in (s.m.t, s.lamps, s.halos, s.solid)]; c, a = math.cos(yaw), math.sin(yaw); T = lambda p, k=1.0: (p[0] * c * k + p[2] * a * k, p[1] * k, -p[0] * a * k + p[2] * c * k)
        def put(p): q = T(p, scale); return [q[0] + x, q[1] + y, q[2] + z]
        yield s
        for t in s.m.t[n[0]:]: t['P'] = [np.array(put(p)) for p in t['P']]; t['N'] = [np.array(T(q)) for q in t['N']]
        for l in s.lamps[n[1]:]: l[:3] = put(l[:3]); l[6] *= scale
        for h in s.halos[n[2]:]: h[:3] = put(h[:3]); h[3] *= scale
        for o in s.solid[n[3]:]:
            q = put((o[1], 0, o[2])); o[1], o[2] = q[0], q[2]; o[3] *= scale
            if o[0] == 'b': o[4] *= scale; o[5] += yaw

    def backdrop(s, z=-140, width=92, height=50, y=-2.0, pages=('castle_l', 'castle_r')):
        """The painted castle, far away: one picture on two pages, always behind everything."""
        s.sky['backdrop'] = dict(z=z, w=width, h=height, y=y, pages=list(pages))

    # ---- the end
    def paint_light(s):
        """The sky's own light, then every lamp by distance and angle; a little dark where walls meet the ground."""
        L = np.array(s.lamps or [[0, -999, 0, 0, 0, 0, 1]]); P, C, R = L[:, :3], L[:, 3:6], L[:, 6]; seen = {}; dark = lambda x: np.array(next((c for a, b, c in s.nights if a <= x <= b), s.night))
        for t in s.m.t:
            if t['flags'] & GLOW: continue
            for i in range(3):
                p, n = t['P'][i], t['N'][i]; k = (*np.round(p, 2), *np.round(n, 1))
                if k not in seen:
                    N = dark(p[0]); d = P - p; D = np.sqrt((d ** 2).sum(1)) + .05; a = np.clip(1 - D / R, 0, 1) ** 1.4 * np.clip((d @ n) / D * .75 + .25, 0, 1)
                    c = N * (.75 + .25 * n[1]) + N * .3 * max(0, n[2] * .5 + n[1] * .5) + (a[:, None] * C).sum(0) * 1.15
                    if abs(n[1]) < .5: c = c * (.72 + .28 * min(1, max(0, (p[1] - s.height(p[0], p[2])) / 1.6)))
                    seen[k] = np.minimum(c, 1.75)
                t['C'][i] = t['C'][i] * seen[k]

    def facts(s):
        r = lambda L: [[round(v, 3) if isinstance(v, float) else v for v in map(lambda q: float(q) if isinstance(q, np.floating) else q, l)] for l in L]
        assert s.areas, 'nowhere to walk: call area()'
        return dict(areas=s.areas, floors=s.floors, solid=r(s.solid), lamps=r(s.lamps), halos=r(s.halos), sky=s.sky, **s.more)

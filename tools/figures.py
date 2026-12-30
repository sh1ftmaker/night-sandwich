"""The people: the three guests of regular Nocturne (guests.glb, faceless, colour in the corners) on the 15 simulated bodies.
Every corner follows one body and, near a joint, partly the body it hangs from, so arms and legs stay joined to the trunk.
Metres, facing +z, left hand towards +x, feet on y = 0. The model stands with its arms down; the bodies start with them out sideways."""
import json, os, struct
import numpy as np
from lib import Mesh, rgb

BODIES = ['pelvis', 'torso', 'head', 'right_upper_arm', 'right_lower_arm', 'right_hand', 'left_upper_arm', 'left_lower_arm', 'left_hand', 'right_thigh', 'right_shin', 'right_foot', 'left_thigh', 'left_shin', 'left_foot']
PARENT = [-1, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 10, 0, 12, 13]
V = np.array
TURN = V([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)                     # a model facing +z into a body facing +x
GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guests.glb')
MAN, WOMAN, COAT = 0, 1, 2


def read(path):
    """Mesh name -> place, normal, colour (as painted, not linear), triangles; and where each node stands."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bin = b[28 + n:]; out = {}
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        assert 'byteStride' not in v; return np.frombuffer(bin, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
    for o in g['nodes']:
        p = g['meshes'][o['mesh']]['primitives'][0]; at = V(o.get('translation', [0, 0, 0]), float); c = np.clip(acc(p['attributes']['COLOR_0']).astype(float), 0, 1)
        out[o['name']] = (acc(p['attributes']['POSITION']) + at, acc(p['attributes']['NORMAL']).astype(float), np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), acc(p['indices']).reshape(-1, 3), at)
    return out


def smooth(lo, hi, x): t = min(1, max(0, (x - lo) / (hi - lo))); return t * t * (3 - 2 * t)


def weigh(part, x, h):
    """The body a corner belongs to, and the share its parent has in it (people/figures.js weigh, on 15 bodies)."""
    if part == 'body':
        if h > 1.44: return 2, 1 - smooth(1.47, 1.57, h)
        if h > .97: return 1, 1 - smooth(1.01, 1.26, h)
        return (12 if x >= 0 else 9), 1 - smooth(.97, .62, h) * (.55 + .4 * min(1, abs(x) / .12)) if h < .97 else 1      # skirts and coat tails go with the thigh on their side
    L = part.endswith('L')
    if part.startswith('leg'):
        up = 12 if L else 9
        return (up, smooth(.84, .98, h)) if h > .72 else (up + 1, smooth(.44, .57, h)) if h > .3 else (up + 2, smooth(.08, .14, h))
    up = 6 if L else 3
    return (up, smooth(1.39, 1.48, h)) if h > 1.27 else (up + 1, smooth(1.06, 1.18, h)) if h > .98 else (up + 2, smooth(.85, .9, h))


def onto(d, e):
    """The shortest turn from direction d to e."""
    d, e = d / np.linalg.norm(d), e / np.linalg.norm(e); v = np.cross(d, e); c = d @ e; K = V([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def guest(pages, which, paint=None, size=1.0):
    """which: MAN, WOMAN or COAT. paint(part, height, colour) -> colour, for other clothes. size: 1 is 1.78 m, for the guest body; the mascot body carries bigger ones."""
    G = SHEET; parts = {k: G[f'{k}_{which}'] for k in ('body', 'legL', 'legR', 'armL', 'armR')}; sx, hx = abs(parts['armL'][4][0]), abs(parts['legL'][4][0]); m = Mesh(pages)
    J = np.zeros((15, 3)); J[0] = 0, .93, 0; J[1] = 0, 1.18, 0; J[2] = 0, 1.50, 0
    for s, a, l in ((-1, 3, 9), (1, 6, 12)): J[a:a + 3] = [[s * sx, 1.41, 0], [s * (sx + .045), 1.12, 0], [s * (sx + .072), .87, 0]]; J[l:l + 3] = [[s * hx, .93, 0], [s * hx, .5, 0], [s * hx, .09, 0]]
    R = [np.eye(3)] * 15; rest = J.copy()                              # arms swung out: each piece onto the line from the shoulder
    for s, a in ((-1, 3), (1, 6)):
        X = V([s, 0., 0]); R[a] = onto(J[a + 1] - J[a], X); R[a + 1] = R[a + 2] = onto(J[a + 2] - J[a + 1], X)
        for i in (a + 1, a + 2): rest[i] = rest[i - 1] + X * np.linalg.norm(J[i] - J[i - 1])
    bind = []                                                          # from a body's own frame, as modelled, into its parent's
    for b, p in enumerate(PARENT):
        M = np.eye(4)
        if p >= 0: M[:3, :3] = TURN @ R[p] @ R[b].T @ TURN.T; M[:3, 3] = TURN @ R[p] @ (J[b] - J[p]) * size
        bind.append([round(float(x), 5) for x in M.T.ravel()])
    page = pages.name['plain']
    for part, (P, N, C, T, _) in parts.items():
        corner = []
        for p, n, c in zip(P, N, C):
            b, w = weigh(part, p[0], p[1]); c = c if paint is None else np.asarray(paint(part, p[1], c)); corner.append((TURN @ R[b] @ (p - J[b]) * size, TURN @ R[b] @ n, c, b, w))
        for t in T: q = [corner[i] for i in t]; m.t.append(dict(P=[x[0] for x in q], UV=[(32, 32)] * 3, N=[x[1] for x in q], C=[x[2] for x in q], B=[x[3] for x in q], W=[x[4] for x in q], page=page, flags=0))
    m.info = dict(rest=(rest * size).round(5).tolist(), bind=bind, own=True, sole=[.15 * size, -.062 * size]); return m


SHEET = read(GLB)
skin = lambda c: c[0] > .5 and c[0] > c[2] * 1.12


def dress(top, legs=None, waist=0.0):
    """Other clothes: the cloth in these colours, its lights and darks kept; skin, hair and shoes as they are.
    waist: up to there the body is in the colour of the legs (.9 for the man, whose trousers go under his jacket)."""
    top = rgb(top); legs = rgb(legs) if legs else top * .55
    def paint(part, h, c):
        if skin(c) or (part == 'body' and h > 1.5) or (part.startswith('leg') and h < .12): return c
        return np.clip((legs if part.startswith('leg') or h < waist else top) * (.8 + .5 * float(np.mean(c))), 0, 1.6)
    return paint


def build(pages):
    """The people of the game by name. Add your own here; stage.add('name', 'guest', ...) puts one in the world."""
    return dict(hero=guest(pages, MAN, dress('#e9dcc0', '#4a5f8a', .9)), man=guest(pages, MAN), woman=guest(pages, WOMAN), coat=guest(pages, COAT), wine=guest(pages, MAN, dress('#a83a4c', '#4a3448', .9)), teal=guest(pages, COAT, dress('#3f9a96', '#3a3f58')),
                gold=guest(pages, WOMAN, dress('#d0a040', '#5a3a30')), big=guest(pages, MAN, dress('#8a4bb0', '#3c2c58', .9), size=1.2))

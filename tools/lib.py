"""Shared by the PS1 builders: a small painter for texture pages, the 5x7 font, a mesh builder and the file writers.
A page is 128 x 128 texels, 16 colours of 15 bits, as on the console. No Pillow: only numpy (Blender's Python has it)."""
import math, struct, zlib
import numpy as np

PAGE, SS = 128, 4

# 5 x 7 letters, five columns each, lowest bit on top
_F = """0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00 14083E0814
08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 1814127F10 2745454539 3C4A494930
0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906 324979413E 7E1111117E 7F49494936
3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F
3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543
007F414100 0204081020 0041417F00 0402010204 4040404040 0001020400 2054545478 7F48444438 3844444420 384444487F 3854545418 087E090102
0C5252523E 7F08040478 00447D4000 2040443D00 7F10284400 00417F4000 7C04180478 7C08040478 3844444438 7C14141408 081414187C 7C08040408
4854545420 043F444020 3C4040207C 1C2040201C 3C4030403C 4428102844 0C5050503C 4464544C44 0008364100 00007F0000 0041360800 1008081008""".split()
FONT = {chr(32 + i): [int(h[j:j + 2], 16) for j in range(0, 10, 2)] for i, h in enumerate(_F)}


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


class Paint:
    """Drawing in texels on a canvas four times finer; page() makes the hard little picture."""

    def __init__(s, w=PAGE, h=PAGE, base=None, seed=1):
        s.w, s.h = w, h
        s.c = np.zeros((h * SS, w * SS, 3)); s.a = np.zeros((h * SS, w * SS))
        s.Y, s.X = np.mgrid[0:h * SS, 0:w * SS]; s.X = (s.X + .5) / SS; s.Y = (s.Y + .5) / SS
        s.r = np.random.default_rng(seed)
        if base: s.c[:] = rgb(base); s.a[:] = 1

    def fill(s, m, col, k=1.0):
        m = (np.asarray(m, float) * k)[..., None]
        s.c = s.c * (1 - m) + (rgb(col) if isinstance(col, str) else col) * m
        s.a = np.maximum(s.a, (m[..., 0] > .5) * 1.0)
        return s

    def rect(s, x, y, w, h, col, k=1.0): return s.fill((s.X >= x) & (s.X < x + w) & (s.Y >= y) & (s.Y < y + h), col, k)
    def oval(s, x, y, rx, ry, col, k=1.0, rot=0):
        c, n = math.cos(rot), math.sin(rot); dx, dy = s.X - x, s.Y - y
        return s.fill(((dx * c + dy * n) / rx) ** 2 + ((-dx * n + dy * c) / ry) ** 2 <= 1, col, k)

    def poly(s, pts, col, k=1.0):
        m = np.zeros(s.X.shape, bool); j = len(pts) - 1
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[j]
            if y0 != y1: m ^= ((y0 > s.Y) != (y1 > s.Y)) & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
            j = i
        return s.fill(m, col, k)

    def line(s, pts, w, col, k=1.0):
        m = np.zeros(s.X.shape, bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy + 1e-9
            t = np.clip(((s.X - x0) * dx + (s.Y - y0) * dy) / L, 0, 1)
            m |= (s.X - x0 - t * dx) ** 2 + (s.Y - y0 - t * dy) ** 2 <= (w / 2) ** 2
        return s.fill(m, col, k)

    def text(s, x, y, t, col, z=1, bold=False):
        for ch in t:
            for i, b in enumerate(FONT.get(ch, FONT['?'])):
                for j in range(7):
                    if b >> j & 1: s.rect(x + i * z, y + j * z, z * (1.5 if bold else 1), z, col)
            x += 6 * z
        return s

    def noise(s, amount, cell=1, x=0, y=0, w=None, h=None):
        """Wrapping value noise in cells of so many texels, over a rectangle."""
        w, h = w or s.w, h or s.h
        n = s.r.random((max(1, h // cell), max(1, w // cell))) - .5
        n = np.repeat(np.repeat(n, cell * SS, 0), cell * SS, 1)
        a = s.c[y * SS:(y + n.shape[0] // SS) * SS, x * SS:x * SS + n.shape[1]]
        a *= (1 + n[:a.shape[0], :a.shape[1], None] * 2 * amount)
        return s

    def shade(s, f): s.c *= np.asarray(f)[..., None]; return s

    def small(s):
        k = lambda a: a.reshape(s.h, SS, s.w, SS, -1).mean((1, 3))
        a = k(s.a)[..., 0]
        c = k(s.c * s.a[..., None]) / np.maximum(a, 1e-6)[..., None]
        return np.clip(c, 0, 1), a > .5


class Pages:
    def __init__(s): s.list, s.name = [], {}

    def add(s, name, paint, pals=None, quarters=False):
        """paint: a Paint of 128 x 128. quarters: each 64 x 64 of it has 16 colours of its own (four palettes a page).
        pals: other names -> function of the colours (a palette swap: 128 bytes, not a new picture)."""
        c, a = paint.small() if isinstance(paint, Paint) else paint
        if quarters:
            idx = np.zeros(a.shape, int); pal = np.zeros((4, 16, 3))
            for q in range(4):
                sl = np.s_[q // 2 * 64:q // 2 * 64 + 64, q % 2 * 64:q % 2 * 64 + 64]; idx[sl], pal[q] = quantize(c[sl], a[sl])
        else:
            idx, one = quantize(c, a); pal = np.stack([one] * 4)
        s.name[name] = len(s.list); s.list.append((idx, pal, False))
        for n, f in (pals or {}).items():
            s.name[n] = len(s.list); s.list.append((idx, np.clip(f(pal.copy()), 0, 1), True))
        return s.name[name]

    def image(s, i):
        idx, pal, _ = s.list[i]; out = np.zeros((128, 128, 3))
        for q in range(4):
            sl = np.s_[q // 2 * 64:q // 2 * 64 + 64, q % 2 * 64:q % 2 * 64 + 64]; out[sl] = np.where((idx[sl] == 0)[..., None], [1, 0, 1], np.round(pal[q] * 31)[idx[sl]] / 31)
        return out

    def write(s, path):
        out = bytearray(struct.pack('<I', len(s.list)))
        for idx, pal, _ in s.list:
            for q in range(4):
                for i, (r, g, b) in enumerate(np.round(pal[q] * 31).astype(int)): out += struct.pack('<H', int(r | g << 5 | b << 10))
            out += ((idx[:, 0::2]) | (idx[:, 1::2] << 4)).astype(np.uint8).tobytes()
        open(path, 'wb').write(out)
        return sum(128 if swap else 8192 + 128 for *_, swap in s.list)


def quantize(c, a, k=15):
    """15 colours by k-means in a rough eye space; index 0 is see-through."""
    e = np.array([1.0, 1.25, .8]); px = c[a] * e
    if len(px) == 0: return np.zeros(a.shape, int), np.zeros((16, 3))
    uniq = np.unique(np.round(px * 40) / 40, axis=0)
    cen = [px.mean(0)]
    d = ((uniq - cen[0]) ** 2).sum(1)
    while len(cen) < min(k, len(uniq)):
        cen.append(uniq[d.argmax()]); d = np.minimum(d, ((uniq - cen[-1]) ** 2).sum(1))
    cen = np.array(cen)
    for _ in range(14):
        near = ((px[:, None] - cen[None]) ** 2).sum(2).argmin(1)
        for i in range(len(cen)):
            if (near == i).any(): cen[i] = px[near == i].mean(0)
    near = ((px[:, None] - cen[None]) ** 2).sum(2).argmin(1)
    idx = np.zeros(a.shape, int); idx[a] = near + 1
    pal = np.zeros((16, 3)); pal[1:1 + len(cen)] = cen / e
    return idx, np.clip(pal, 0, 1)


# flags of a triangle
GLOW, FACE, BLEND = 1, 2, 4


class Mesh:
    """Triangles, three corners each: place, texel, normal, bone, colour (1 = as painted, up to 2), page, flags."""

    def __init__(s, pages): s.t, s.pages = [], pages

    def tri(s, P, UV, page, col=(1, 1, 1), N=None, bone=0, flags=0):
        P = [np.asarray(p, float) for p in P]
        n = np.cross(P[1] - P[0], P[2] - P[0]); L = np.linalg.norm(n)
        if L < 1e-9: return
        n /= L
        cs = col if isinstance(col[0], (tuple, list, np.ndarray)) else [col] * 3
        bs = bone if isinstance(bone, (tuple, list)) else [bone] * 3
        s.t.append(dict(P=P, UV=[tuple(u) for u in UV], N=[n if N is None else np.asarray(N[i], float) for i in range(3)], C=[np.array(c, float) for c in cs],
                        B=bs, page=s.pages.name[page] if isinstance(page, str) else page, flags=flags))

    def quad(s, a, b, c, d, uv, page, n=(1, 1), col=(1, 1, 1), bone=0, flags=0, N=None):
        """a b c d round the outside, counter-clockwise seen from the front; uv = (u0, v0, u1, v1): a gets u0 v1 (left foot), c gets u1 v0."""
        a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d)); u0, v0, u1, v1 = uv; nu, nv = n
        P = lambda i, j: (a * (1 - i / nu) + b * (i / nu)) * (1 - j / nv) + (d * (1 - i / nu) + c * (i / nu)) * (j / nv)
        T = lambda i, j: (u0 + (u1 - u0) * i / nu, v1 + (v0 - v1) * j / nv)
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                for k in ((0, 1, 2), (0, 2, 3)): s.tri([P(*q[x]) for x in k], [T(*q[x]) for x in k], page, col, None if N is None else [N] * 3, bone, flags)

    def box(s, c, size, page, uv=(0, 0, 32, 32), yaw=0, col=(1, 1, 1), top=None, skip='', flags=0, tile=None):
        """c: middle of the floor. top: (page, uv) for the lid. tile: texels a metre, instead of uv."""
        x, y, z = size[0] / 2, size[1], size[2] / 2; ca, sa = math.cos(yaw), math.sin(yaw)
        W = lambda p: (c[0] + p[0] * ca + p[2] * sa, c[1] + p[1], c[2] - p[0] * sa + p[2] * ca)
        U = lambda w, h: uv if tile is None else (0, 0, w * tile, h * tile)
        for k, q, w, h in (('f', [(-x, 0, z), (x, 0, z), (x, y, z), (-x, y, z)], 2 * x, y), ('b', [(x, 0, -z), (-x, 0, -z), (-x, y, -z), (x, y, -z)], 2 * x, y),
                           ('r', [(x, 0, z), (x, 0, -z), (x, y, -z), (x, y, z)], 2 * z, y), ('l', [(-x, 0, -z), (-x, 0, z), (-x, y, z), (-x, y, -z)], 2 * z, y)):
            if k not in skip: s.quad(*map(W, q), U(w, h), page, col=col, flags=flags)
        if 't' not in skip:
            p, t = top or (page, U(2 * x, 2 * z)); s.quad(*map(W, [(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)]), t, p, col=col, flags=flags)

    def loft(s, rings, sides, page, uv, col=(1, 1, 1), bone=0, cap=(True, True), flags=0, start=0.0, smooth=True):
        """rings: [(centre, axis u, axis v, bone or None, v 0..1, f(angle) or None)], from the first to the last. u runs once round, 0.5 in front (+axis v)."""
        u0, v0, u1, v1 = uv; R = []; u0 += .6 * (u1 - u0 > 1); u1 -= .8 * (u1 - u0 > 1); v1 -= .6 * (v1 - v0 > 1); v0 += .4 * (v1 - v0 > 1)
        for (c, au, av, b, tv, f) in rings:
            c, au, av = (np.asarray(q, float) for q in (c, au, av)); row = []
            for i in range(sides + 1):
                a = 2 * math.pi * (i / sides + start)            # 0 at the back, half way round in front
                k = f(a) if f else 1
                row.append(c - (au * math.sin(a) + av * math.cos(a)) * k)
            R.append((row, bone if b is None else b, v0 + (v1 - v0) * tv, c))
        def nor(k, i):
            p = R[k][0]; e = p[(i + 1) % sides] - p[(i - 1) % sides]
            g = R[min(k + 1, len(R) - 1)][0][i] - R[max(k - 1, 0)][0][i]
            n = np.cross(e, g); L = np.linalg.norm(n)
            if L < 1e-7: n = p[i] - R[k][3]; L = np.linalg.norm(n) + 1e-9
            n = n / L
            return n if np.dot(n, p[i] - R[k][3]) >= -1e-6 else -n
        for k in range(len(R) - 1):
            (p, bp, vp, _), (q, bq, vq, _) = R[k], R[k + 1]
            for i in range(sides):
                U = [u0 + (u1 - u0) * (i + e) / sides for e in (0, 1)]
                for P, T, B, NN in (([p[i], p[i + 1], q[i + 1]], [(U[0], vp), (U[1], vp), (U[1], vq)], [bp, bp, bq], [(k, i), (k, i + 1), (k + 1, i + 1)]),
                                    ([p[i], q[i + 1], q[i]], [(U[0], vp), (U[1], vq), (U[0], vq)], [bp, bq, bq], [(k, i), (k + 1, i + 1), (k + 1, i)])):
                    n = np.cross(P[1] - P[0], P[2] - P[0]); m = sum(nor(*e) for e in NN)
                    if np.dot(n, m) < 0: P, T, B, NN = P[::-1], T[::-1], B[::-1], NN[::-1]
                    s.tri(P, T, page, col, [nor(*e) for e in NN] if smooth else None, B, flags)
        for e, r in ((0, R[0]), (1, R[-1])):
            if not cap[e]: continue
            p, b, v, c = r; other = R[1][3] if e == 0 else R[-2][3]
            for i in range(1, sides - 1):
                P = [p[0], p[i], p[i + 1]]; T = [(u0 + (u1 - u0) * j / sides, v) for j in (0, i, i + 1)]
                n = np.cross(P[1] - P[0], P[2] - P[0])
                if np.dot(n, c - other) < 0: P, T = P[::-1], T[::-1]
                s.tri(P, T, page, col, None, b, flags)


def pack(tris, scale):
    """20 bytes a corner: place 3 x s16, page u8, flags u8, texel 2 x s16, normal 3 x s8, bone u8, colour 3 x u8 (128 = 1), the parent bone's share (255 = all)."""
    out = bytearray()
    for t in tris:
        for i in range(3):
            p = [int(round(v * scale)) for v in t['P'][i]]; u = [int(round(v * 32)) for v in t['UV'][i]]
            assert all(-32768 <= v < 32768 for v in p + u), (t['P'][i], t['UV'][i])
            c = [max(0, min(255, int(round(v * 128)))) for v in t['C'][i]]
            out += struct.pack('<3h2B2h3bB4B', *p, t['page'], t['flags'], *u, *[int(round(v * 127)) for v in t['N'][i]], t['B'][i], *c, int(round(t['W'][i] * 255)) if 'W' in t else 0)
    return bytes(out)


def png(path, img):
    img = (np.clip(img, 0, 1) * 255).astype(np.uint8); h, w = img.shape[:2]
    raw = b''.join(b'\0' + img[y].tobytes() for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))


def read_bmp(path):
    """24 or 32 bit BMP (sips writes them), as rows from the top."""
    b = open(path, 'rb').read(); off = struct.unpack('<I', b[10:14])[0]; w, h = struct.unpack('<2i', b[18:26]); n = struct.unpack('<H', b[28:30])[0] // 8
    st = (w * n + 3) // 4 * 4; a = np.frombuffer(b, np.uint8, st * abs(h), off).reshape(abs(h), st)[:, :w * n].reshape(abs(h), w, n)[:, :, 2::-1]
    return (a[::-1] if h > 0 else a) / 255.0

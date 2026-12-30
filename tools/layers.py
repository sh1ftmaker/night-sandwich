"""Which faces lie flush on which. Corners snap to whole pixels, so two parallel faces a few centimetres apart fight for the same
pixels, more so far away and at a flat angle. Every triangle gets t['layer']: 0 for the wall, 1 for the door on it, 2 for the number on
the door. The renderer pulls the higher ones forward by the slope of the surface (gl.js, api.layer)."""
import numpy as np


def _clip(A, B):
    """Area two triangles share, both counter-clockwise in the plane."""
    P = list(A)
    for i in range(3):
        a, b = B[i], B[(i + 1) % 3]; e = b - a; Q = []
        if not P: return 0.0
        side = [e[0] * (p[1] - a[1]) - e[1] * (p[0] - a[0]) for p in P]
        for j in range(len(P)):
            p, q, s, t = P[j - 1], P[j], side[j - 1], side[j]
            if (s >= 0) != (t >= 0): Q.append(p + (q - p) * (s / (s - t)))
            if t >= 0: Q.append(q)
        P = Q
    return 0.0 if len(P) < 3 else .5 * abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))))


def layers(tris, gap, least, most=4):
    """gap: how far apart faces still count as flush (m). least: shared area that matters (m2). Returns the pairs (under, over, distance)."""
    if not tris: return []
    P = np.array([t['P'] for t in tris]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; lo, hi = P.min(1), P.max(1); C = P.mean(1); pairs = []
    B = np.array([t['B'][0] for t in tris]); same = np.array([(t['page'],) + tuple(np.round(t['C'][0], 3)) for t in tris]); plain = np.array([np.ptp(np.array(t['UV']), axis=0).max() for t in tris])
    for i in range(len(tris)):
        j = np.nonzero((n[i + 1:] @ n[i] > .9995) & (B[i + 1:] == B[i]) & (lo[i + 1:] < hi[i] + gap).all(1) & (hi[i + 1:] > lo[i] - gap).all(1))[0] + i + 1
        if not len(j): continue
        d = (C[j] - C[i]) @ n[i]; keep = abs(d) <= gap; j, d = j[keep], d[keep]
        if not len(j): continue
        u = P[i][1] - P[i][0]; u /= np.linalg.norm(u); v = np.cross(n[i], u); flat = lambda q: np.stack([(q - P[i][0]) @ u, (q - P[i][0]) @ v], -1); A = flat(P[i])
        for k, h in zip(j, d):
            if _clip(A, flat(P[k])) < least: continue
            if abs(h) < 4e-4 and (same[i] == same[k]).all(): continue                      # one colour on itself: nobody can tell
            pairs.append((i, int(k), h) if h > -4e-4 else (int(k), i, -h))                  # exactly level: what was built later is on top
    L = np.zeros(len(tris), int)
    for _ in range(most):
        was = L.copy()
        for a, b, _h in pairs: L[b] = max(L[b], min(most, L[a] + 1))
        if (L == was).all(): break
    for t, l in zip(tris, L): t['layer'] = int(l)
    return pairs

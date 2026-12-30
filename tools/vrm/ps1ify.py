"""Any mascot (VRM) into a PS1 figure on the 15 simulated bodies: data/cast/<id>.bin. Several at once: sh tools/vrm/cast.sh
  blender -b --python tools/vrm/ps1ify.py -- <file.vrm> <id> <out folder> [triangles] [pages]
The head with its hair, and the rest, are each wrapped in one closed skin a little outside the model; what cannot be seen goes, the rest is
reduced and painted anew from the model's textures. The front of the head wears a picture of the model's own face, in eight moods.
Page 0: smile, talk / blink, glad. Page 1: shy, sly / surprised, half. Then the skin. Nothing here knows any mascot by name."""
import bpy, sys, os, json, math, struct, shutil, tempfile, collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import Pages, pack, png, FACE
av = sys.argv[sys.argv.index('--') + 1:]; src, ID, dst = av[:3]; TRIS = int(av[3]) if len(av) > 3 else 2300; NP = int(av[4]) if len(av) > 4 else 4
BODIES = ['pelvis', 'torso', 'head', 'right_upper_arm', 'right_lower_arm', 'right_hand', 'left_upper_arm', 'left_lower_arm', 'left_hand', 'right_thigh', 'right_shin', 'right_foot', 'left_thigh', 'left_shin', 'left_foot']
HUM = dict(hips=0, spine=1, chest=1, upperChest=1, neck=1, head=2, leftEye=2, rightEye=2, jaw=2, leftShoulder=1, rightShoulder=1, rightUpperArm=3, rightLowerArm=4, rightHand=5, leftUpperArm=6, leftLowerArm=7, leftHand=8,
           rightUpperLeg=9, rightLowerLeg=10, rightFoot=11, rightToes=11, leftUpperLeg=12, leftLowerLeg=13, leftFoot=14, leftToes=14)
raw = open(src, 'rb').read(); g = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]]); E = g['extensions']; v1 = 'VRMC_vrm' in E
human = {n: b['node'] for n, b in E['VRMC_vrm']['humanoid']['humanBones'].items()} if v1 else {b['bone']: b['node'] for b in E['VRM']['humanoid']['humanBones']}
nodes = g['nodes']; up = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}; klass = {}
hum_of = {i: n for n, i in human.items()}
for i, n in enumerate(nodes):
    j, own = i, True
    while j is not None and j not in hum_of: j = up.get(j); own = False
    if j is not None: k = HUM.get(hum_of[j]); k = k if k is not None else 8 if 'left' in hum_of[j] else 5; klass[n.get('name', f'Node{i}')] = (k, own or k != 2)
def binds(names):
    out = []
    if v1:
        P = E['VRMC_vrm'].get('expressions', {}).get('preset', {})
        for n, w in names: out += [(nodes[b['node']]['mesh'], b['index'], b.get('weight', 1) * w) for b in P.get(n, {}).get('morphTargetBinds', [])]
    else:
        old = dict(happy='joy', relaxed='fun', sad='sorrow', aa='a', oh='o', surprised='surprised')
        for gr in E['VRM']['blendShapeMaster']['blendShapeGroups']:
            for n, w in names:
                if (gr.get('presetName') or '').lower() == old.get(n, n) or gr['name'].lower() == n: out += [(b['mesh'], b['index'], b['weight'] / 100 * w) for b in gr['binds']]
    return out

# ---------------------------------------------------------------- the model, whole: corners, triangles, colours, who moves them
bpy.ops.wm.read_factory_settings(use_empty=True); tmp = tempfile.mkdtemp(); shutil.copy(src, f'{tmp}/m.glb'); bpy.ops.import_scene.gltf(filepath=f'{tmp}/m.glb'); shutil.rmtree(tmp)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); flip = -1 if not v1 else 1
G = lambda c: np.stack([c[..., 0] * flip, c[..., 2], -c[..., 1] * flip], -1)
J = {b.name: G(np.array(arm.matrix_world @ b.head_local)) for b in arm.data.bones}; joint = {n: J[nodes[i].get('name', f'Node{i}')] for n, i in human.items() if nodes[i].get('name', f'Node{i}') in J}
class Mat: pass
def material(m):
    r = Mat(); r.name = m.name if m else ''; r.im = None; r.f = np.ones(4); j = next((x for x in g['materials'] if x.get('name') == r.name), None) or next((x for x in g['materials'] if r.name.startswith(x.get('name', '?'))), {}); p = j.get('pbrMetallicRoughness', {})
    r.f = np.array(p.get('baseColorFactor', [1, 1, 1, 1]), float); r.f[:3] = r.f[:3] ** (1 / 2.2); r.cut = j.get('alphaMode', 'OPAQUE') != 'OPAQUE'
    if m and m.node_tree:
        T = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); im = None
        if 'baseColorTexture' in p:
            q = b.inputs['Base Color'] if b else None; seen = set(); todo = [q] if q else []
            while todo and im is None:
                s = todo.pop()
                for l in s.links:
                    if l.from_node.type == 'TEX_IMAGE': im = l.from_node.image; break
                    if l.from_node.name not in seen: seen.add(l.from_node.name); todo += list(l.from_node.inputs)
            if im is None and T: im = T[0].image
        if im: a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); r.im = a.reshape(im.size[1], im.size[0], -1); r.soft = r.im
        while r.soft is not None and min(r.soft.shape[:2]) > 512 and r.soft.shape[0] % 2 == r.soft.shape[1] % 2 == 0:       # smaller, for the skin: one texel there covers many of the model's
            q = r.soft; h, w = q.shape[0] // 2, q.shape[1] // 2; f = q[..., 3:] + 1e-4; r.soft = np.concatenate([(q[..., :3] * f).reshape(h, 2, w, 2, 3).sum((1, 3)) / f.reshape(h, 2, w, 2, 1).sum((1, 3)), q[..., 3:].reshape(h, 2, w, 2, 1).mean((1, 3))], -1)
    return r
V, T, U, M, K, KE, moved, morph, mats = [], [], [], [], [], [], [], {}, []; nv = 0
mesh_index = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.data.polygons or not o.vertex_groups: continue
    d = o.data; d.calc_loop_triangles(); n = len(d.vertices); W = np.array(o.matrix_world); co = np.empty(n * 3); d.vertices.foreach_get('co', co); co = co.reshape(-1, 3); to = lambda c: G(c @ W[:3, :3].T + W[:3, 3])
    names = [klass.get(x.name, (0, True)) for x in o.vertex_groups]; k = np.zeros(n, int); hair = np.zeros(n, bool)
    for i, v in enumerate(d.vertices):
        s = collections.Counter()
        for q in v.groups: s[names[q.group]] += q.weight
        if s: b = max(s, key=s.get); k[i] = b[0]; hair[i] = b[0] == 2 and not b[1]
    t = np.array([x.vertices for x in d.loop_triangles]); L = np.array([x.loops for x in d.loop_triangles]); uv = np.zeros(len(d.loops) * 2)
    if d.uv_layers: d.uv_layers[0].data.foreach_get('uv', uv)
    V.append(to(co)); T.append(t + nv); U.append(uv.reshape(-1, 2)[L]); M.append(np.array([x.material_index for x in d.loop_triangles]) + len(mats)); mats += [material(s.material) for s in o.material_slots] or [material(None)]; K.append(k); KE.append(hair); mv = np.zeros(n, bool)
    if d.shape_keys:
        mi = next((i for i, m in enumerate(g['meshes']) if m.get('name') == d.name or m.get('name') == o.name), None); base = co; ks = d.shape_keys.key_blocks
        for i, b in enumerate(ks[1:]): c = np.empty(n * 3); b.data.foreach_get('co', c); df = to(c.reshape(-1, 3)) - to(base); mv |= np.linalg.norm(df, axis=1) > 5e-4; morph.setdefault(i, []).append((mi, nv, df))
    moved.append(mv); nv += n
V, T, U, M, K, KE, moved = np.concatenate(V), np.concatenate(T), np.concatenate(U), np.concatenate(M), np.concatenate(K), np.concatenate(KE), np.concatenate(moved)
def posed(names):
    v = V.copy(); B = binds(names); some = {m for m, *_ in B}
    for mi, i, w in B:
        for m, at, df in morph.get(i, []):
            if m == mi or m is None or m not in some: v[at:at + len(df)] += df * w
    return v
def colour(i, p, v=V, soft=False):
    a, b, c = v[T[i]]; e, f, q = b - a, c - a, p - a; ee, ef, ff, qe, qf = e @ e, e @ f, f @ f, q @ e, q @ f; D = ee * ff - ef * ef + 1e-18; y = min(1, max(0, (ff * qe - ef * qf) / D)); z = min(1 - y, max(0, (ee * qf - ef * qe) / D))
    m = mats[M[i]]; 
    if m.im is None: return m.f
    u = (U[i][0] * (1 - y - z) + U[i][1] * y + U[i][2] * z) % 1; s = m.soft if soft else m.im; x = s[int(u[1] * (s.shape[0] - 1)), int(u[0] * (s.shape[1] - 1))]; x = np.append(x, 1)[:4] if len(x) < 4 else x; x = x * m.f; return x if m.cut else np.append(x[:3], 1)
def tree(t, v=V): return BVHTree.FromPolygons(v.tolist(), t.tolist(), epsilon=0)
def through(bvh, ids, o, d, far, v=V, soft=False):                                     # the first thing met that is not see-through
    o = np.array(o, float); left = far
    for _ in range(5):
        h = bvh.ray_cast(o, d, left)
        if h[0] is None: return None
        c = colour(ids[h[2]], np.array(h[0]), v, soft)
        if c[3] > .45: return h, c
        o = np.array(h[0]) + np.array(d) * 4e-4; left -= h[3] + 4e-4
    return None

# ---------------------------------------------------------------- the face: where the eyes are, and pictures of it straight on in eight moods
tri_k = K[T]; headish = (tri_k == 2).sum(1) >= 2; hd = joint['head']; tall = V[:, 1].max(); eyes = [joint[n] for n in ('leftEye', 'rightEye') if n in joint]
bv = np.linalg.norm(posed([('blink', 1)]) - V, axis=1); q = V[(bv > bv.max() * .3) & (K == 2)] if bv.max() > 1e-3 else np.zeros((0, 3))
if len(q): mx = (q[:, 0].min() + q[:, 0].max()) / 2; two = [q[q[:, 0] < mx], q[q[:, 0] >= mx]]; two = [(a.min(0) + a.max(0)) / 2 for a in two]
if not len(q) or abs(two[0][0] - two[1][0]) < tall * .02: two = eyes
eye = (two[0] + two[1]) / 2; EE = abs(two[0][0] - two[1][0]); BW = 1.1 * EE; X0 = eye[0] - BW; Y1 = eye[1] + 1.06 * EE; Y0 = Y1 - 2 * BW
print(f'{ID}: v{"1" if v1 else "0"} tris {len(T)} tall {tall:.2f} eyes {two[0].round(3)} {two[1].round(3)} joints {[e.round(3).tolist() for e in eyes]}')
def spread(c, have):                                                       # colours run on into the empty texels, so that no edge shows a hole
    c, have = c.copy(), have.copy(); h, w = have.shape
    while have.any() and not have.all():
        C = np.pad(c, ((1, 1), (1, 1), (0, 0))); H = np.pad(have, 1) * 1.; s, k = np.zeros_like(c), np.zeros((h, w))
        for y, x in ((0, 1), (2, 1), (1, 0), (1, 2)): e = H[y:y + h, x:x + w]; s += C[y:y + h, x:x + w] * e[..., None]; k += e
        new = ~have & (k > 0); c[new] = s[new] / k[new][:, None]; have |= new
    return c
N = 192; moods = [[('happy', .12)], [('aa', .75)], [('blink', 1), ('relaxed', .2)], [('happy', 1)], [('sad', .45), ('relaxed', .3)], [('relaxed', 1)], [('surprised', 1)], [('blink', .5)]]
c3 = V[T].mean(1); fid = np.nonzero(headish & (c3[:, 1] > Y0 - EE) & (c3[:, 1] < Y1 + EE) | (c3[:, 1] > Y0 - EE) & (abs(c3[:, 0] - eye[0]) < BW * 1.5))[0]; tiles = []; Z1 = V[T[fid]][..., 2].max() + .1
for m in moods:
    v = posed(m); b = tree(T[fid], v); im = np.zeros((N, N, 4))
    for j in range(N):
        for i in range(N):
            h = through(b, fid, (X0 + (i + .5) / N * 2 * BW, Y1 + (Y0 - Y1) * (j + .5) / N, Z1), (0, 0, -1), 3.0, v)
            if h: im[j, i] = np.append(h[1][:3], 1)
    n = N // 64; w = im[..., 3:].reshape(64, n, 64, n, 1).mean((1, 3)); tiles.append(np.clip(spread((im[..., :3] * im[..., 3:]).reshape(64, n, 64, n, 3).mean((1, 3)) / np.maximum(w, 1e-6), w[..., 0] > 0), 0, 1))   # beside the head: its nearest colour, never background

# ---------------------------------------------------------------- the skin: each part wrapped in one closed surface, so that strands, layers and studs become one form
import openvdb, bmesh
allb = tree(T)
opaque = np.ones(len(T), bool)
for i in np.nonzero([mats[m].cut for m in M])[0]: opaque[i] = max(colour(i, V[T[i]].T @ w)[3] for w in np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / [[3], [6], [6], [6]]) > .45
VOX = tall * .0044; RAD = VOX * 1.35; dirs = np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for i in range(34) for y, a in [(1 - 1.35 * (i + .5) / 34, i * 2.39996)]])
def comps(n, t):                                                           # which piece every triangle belongs to
    a = np.arange(n)
    while True:
        m = a[t].min(1); b = a.copy(); np.minimum.at(b, t.ravel(), np.repeat(m, 3)); b = b[b]
        if (a == b).all(): return a[t[:, 0]]
        a = b
def wrap(ids, cover, keep, RAD):
    P = V[T[ids]]; bvh = tree(T[ids]); lo = P.reshape(-1, 3).min(0) - 6 * VOX; dim = np.ceil((P.reshape(-1, 3).max(0) + 6 * VOX - lo) / VOX).astype(int); near = np.zeros(dim, bool)
    n = np.ceil(np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.maximum(np.linalg.norm(P[:, 2] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1))) / VOX).astype(int) + 1
    for k in np.unique(n):
        Q = P[n == k]
        for i in range(k + 1):
            for j in range(k + 1 - i): c = ((Q[:, 0] + (Q[:, 1] - Q[:, 0]) * i / k + (Q[:, 2] - Q[:, 0]) * j / k - lo) / VOX).astype(int); near[c[:, 0], c[:, 1], c[:, 2]] = True
    for _ in range(4):
        g_ = near.copy()
        for ax in range(3): near |= np.roll(g_, 1, ax) | np.roll(g_, -1, ax)
    field = np.full(dim, 4 * VOX, np.float32); at = np.argwhere(near); field[near] = [min(4 * VOX, bvh.find_nearest(Vector(p))[3]) for p in (at * VOX + lo)]
    gr = openvdb.FloatGrid(4 * VOX); gr.copyFromArray(field); a, b, c = gr.convertToPolygons(isovalue=RAD); a = a * VOX + lo; t = np.concatenate([b.reshape(-1, 3), c[:, [0, 1, 2]], c[:, [0, 2, 3]]]).astype(int)
    hit = np.array([list(bvh.find_nearest(Vector(p))[0]) for p in a]); out = a - hit; out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12
    fn = np.cross(a[t[:, 1]] - a[t[:, 0]], a[t[:, 2]] - a[t[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    if (fn * out[t[:, 0]]).sum(1).mean() < 0: t = t[:, ::-1]; fn = -fn
    cb = tree(T[cover]); see = np.zeros(len(a), bool)                       # what can be seen from beside or above
    for i, p in enumerate(a):
        k = 0
        for d in dirs:
            if d @ out[i] > .1 and cb.ray_cast(p, d, 4)[0] is None:
                k += 1
                if k == 2: see[i] = True; break
    for _ in range(2): s = see[t].any(1); see[t[s].ravel()] = True
    t = t[see[t].all(1)]; ar = np.linalg.norm(np.cross(a[t[:, 1]] - a[t[:, 0]], a[t[:, 2]] - a[t[:, 0]]), axis=1) / 2; k = comps(len(a), t); size = np.bincount(k, ar, len(a)); t = t[size[k] > (tall * .03) ** 2]
    if len(t) > 230000 and RAD < VOX * 2: return wrap(ids, cover, keep, RAD * 1.8)      # ruffle on ruffle: a coarser wrap closes over them
    return hit + out * keep * RAD, t, bvh, RAD
def lighter(v, t, want):
    me = bpy.data.meshes.new('low'); me.from_pydata(v.tolist(), [], t.tolist()); ob = bpy.data.objects.new('low', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    for _ in range(6):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0008); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        n = len(me.polygons)
        if n <= want: break
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = want / n * .995; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    r = np.array([x.co for x in me.vertices]), np.array([x.vertices for x in me.polygons]); bpy.data.objects.remove(ob); return r
hang = KE[T].any(1); parts = [np.nonzero(headish & opaque)[0], np.nonzero(~headish & opaque)[0]]; made = [wrap(parts[0], np.nonzero(opaque)[0], .45, RAD), wrap(parts[1], np.nonzero(opaque & ~hang)[0], .25, RAD)]
ar = [np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1).sum() for v, t, *_ in made]; share = min(.48, max(.34, ar[0] / sum(ar)))
low = [lighter(v, t, w) for (v, t, *_), w in zip(made, (TRIS * share, TRIS * (1 - share)))]; print('   shell', [(len(m[1]), round(m[3] / VOX, 1)) for m in made], 'low', [len(t) for _, t in low])
LV = np.concatenate([low[0][0], low[1][0]]); LT = np.concatenate([low[0][1], low[1][1] + len(low[0][0])]); part = np.r_[np.zeros(len(low[0][1]), int), np.ones(len(low[1][1]), int)]; vpart = np.r_[np.zeros(len(low[0][0]), int), np.ones(len(low[1][0]), int)]
fN = np.cross(LV[LT[:, 1]] - LV[LT[:, 0]], LV[LT[:, 2]] - LV[LT[:, 0]]); fN /= np.linalg.norm(fN, axis=1, keepdims=True) + 1e-12; lt = tree(LT, LV); cl = LV[LT].mean(1)
inwin = (abs(LV[:, 0] - eye[0]) < BW) & (LV[:, 1] > Y0) & (LV[:, 1] < Y1); isface = (part == 0) & inwin[LT].all(1) & (fN[:, 2] > .4) & (cl[:, 2] > hd[2])
for i in np.nonzero(isface)[0]: isface[i] = lt.ray_cast(cl[i] + [0, 0, .003], (0, 0, 1), 3)[0] is None
me = bpy.data.meshes.new('all'); me.from_pydata(LV.tolist(), [], LT.tolist()); ob = bpy.data.objects.new('all', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', ~isface); me.uv_layers.new()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0); bpy.ops.object.mode_set(mode='OBJECT')
LU = np.array([[me.uv_layers[0].data[l].uv for l in t.loop_indices] for t in me.polygons]); LN = np.array([v.normal for v in me.vertices])
# charts of the unwrapping, each at one scale over the whole figure, laid on shelves in the pages
key = {}; par = list(range(len(LT)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for i, t in enumerate(LT):
    if isface[i]: continue
    for a in range(3):
        k = tuple(sorted(((t[a], *LU[i][a].round(5)), (t[(a + 1) % 3], *LU[i][(a + 1) % 3].round(5)))))
        if k in key: par[find(i)] = find(key[k])
        else: key[k] = i
charts = collections.defaultdict(list)
for i in np.nonzero(~isface)[0]: charts[find(i)].append(i)
ch = []
for c in charts.values():
    A3 = np.linalg.norm(np.cross(LV[LT[c, 1]] - LV[LT[c, 0]], LV[LT[c, 2]] - LV[LT[c, 0]]), axis=1).sum(); e, f = LU[c, 1] - LU[c, 0], LU[c, 2] - LU[c, 0]; A2 = abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]).sum(); s = math.sqrt(A3 / max(A2, 1e-12)) * (.8 if part[c[0]] == 0 else 1); u = LU[c] * s; u = u - u.reshape(-1, 2).min(0); w, h = u.reshape(-1, 2).max(0)
    if w > h: u = u[..., ::-1].copy(); w, h = h, w
    ch.append((c, u, w, h))
def lay(den):
    at = {}; page, x, y, shelf = 0, 0, 0, 0
    for i in sorted(range(len(ch)), key=lambda i: -min(ch[i][3] * den, 124)):
        c, u, w, h = ch[i]; k = min(den, 124 / max(h, 1e-6)); W, HH = math.ceil(w * k) + 2, math.ceil(h * k) + 2
        if x + W > 128: x, y, shelf = 0, y + shelf, 0
        if y + HH > 128: page += 1; x = y = 0; shelf = 0
        if page >= NP: return None
        at[i] = (page, x + 1, y + 1, k); x += W; shelf = max(shelf, HH)
    return at
lo, hi = 5., 400.
for _ in range(24): mid = (lo + hi) / 2; lo, hi = (mid, hi) if lay(mid) else (lo, mid)
at = lay(lo); SSB = 2; big = 128 * SSB; img = np.zeros((NP, big, big, 4)); done = np.zeros((NP, big, big), bool); tri_uv = np.zeros((len(LT), 3, 2)); tri_pg = np.zeros(len(LT), int); 
def take(p, n, k):                                                         # the model's colour under this point of the skin, of its own part only
    b, use, r = made[k][2], parts[k], made[k][3]; h = through(b, use, p + n * r * 1.3, -n, r * 3.2, soft=True)
    if h: return np.append(h[1][:3], 1)
    h = b.find_nearest(Vector(p)); return np.append(colour(use[h[2]], np.array(h[0]), soft=True)[:3], 1)
for i, (pg, x, y, k) in at.items():
    for c, u in zip(ch[i][0], ch[i][1]):
        q = u * k + [x, y]; tri_uv[c] = q; tri_pg[c] = pg; Q = q * SSB; a = Q[0]; e, f = Q[1] - a, Q[2] - a; D = e[0] * f[1] - e[1] * f[0]
        if abs(D) < 1e-9: continue
        lo2, hi2 = np.floor(Q.min(0) - 1.5).astype(int), np.ceil(Q.max(0) + 1.5).astype(int); pad = 1.5 / max(1, math.sqrt(abs(D)))
        for yy in range(max(0, lo2[1]), min(big, hi2[1])):
            for xx in range(max(0, lo2[0]), min(big, hi2[0])):
                d = np.array([xx + .5, yy + .5]) - a; s, t = (d[0] * f[1] - d[1] * f[0]) / D, (e[0] * d[1] - e[1] * d[0]) / D; core = s >= 0 and t >= 0 and s + t <= 1
                if not core and (done[pg, yy, xx] or s < -pad or t < -pad or s + t > 1 + pad) or core and done[pg, yy, xx]: continue
                s, t = max(0, s), max(0, t); r = max(1, s + t); s, t = s / r, t / r; A, B_, C_ = LV[LT[c]]; col = take(A + (B_ - A) * s + (C_ - A) * t, fN[c], part[c]); img[pg, yy, xx] = col; done[pg, yy, xx] |= core
S = 1.186 / ((joint['leftUpperLeg'][1] + joint['rightUpperLeg'][1]) / 2)
pages = Pages(); full = np.ones((128, 128), bool)
for k in (0, 4): pages.add(f'face{k}', (np.concatenate([np.concatenate(tiles[k:k + 2], 1), np.concatenate(tiles[k + 2:k + 4], 1)]), full), quarters=True)
for p in range(NP): a = img[p][..., 3:]; m = lambda z: z.reshape(128, SSB, 128, SSB, -1).mean((1, 3)); al = m((a > .45) * 1.); pages.add(f'skin{p}', (np.clip(spread(m(img[p][..., :3] * (a > .45)) / np.maximum(al, .01), al[..., 0] > 0), 0, 1), full), quarters=True)
# ---------------------------------------------------------------- whose corner is whose, light that gets in, and out
rest = np.array([[0, joint['hips'][1], joint['hips'][2]], joint['spine'], joint['head']] + [joint[a] for a in ('rightUpperArm', 'rightLowerArm', 'rightHand', 'leftUpperArm', 'leftLowerArm', 'leftHand', 'rightUpperLeg', 'rightLowerLeg', 'rightFoot', 'leftUpperLeg', 'leftLowerLeg', 'leftFoot')])
bone = np.zeros(len(LV), int); light = np.zeros(len(LV)); chest = (joint['leftUpperArm'][1] + hd[1]) / 2; mid = joint['hips'][1]; used = set()
for i, p in enumerate(LV):
    h = made[vpart[i]][2].find_nearest(Vector(p)); t = T[parts[vpart[i]][h[2]]]; j = t[np.linalg.norm(V[t] - p, axis=1).argmin()]; b = K[j]
    if b == 2 and KE[j] and p[1] < chest: z = p[2] - hd[2]; s = 15 if z < -abs(p[0]) * .9 else 17 if p[0] > 0 else 19; b = s + (p[1] < (chest + mid) / 2); used.add(s)
    bone[i] = b; n = LN[i]; o = 0; c = 0
    for d in dirs:
        w = float(d @ n)
        if w > .1: c += w; o += w * (allb.ray_cast(p + n * .012 + d * .004, d, .5)[0] is None)
    light[i] = o / max(c, 1e-6)
fc = np.array([eye[0], eye[1] - .1 * EE, eye[2] - 1.2 * EE]); isfv = np.zeros(len(LV), bool); isfv[LT[isface].ravel()] = True   # the face is lit as one round form
for i in np.nonzero(isfv)[0]: n = LV[i] - fc; LN[i] = n / np.linalg.norm(n); light[i] = max(light[i], .8)
cc = lambda i: (lambda l: (l, l * .97, l))(.62 + .5 * light[i]); tris = []
for i, t in enumerate(LT):
    uv = [(min(63.4, max(.6, (p[0] - X0) / (2 * BW) * 64)), min(63.4, max(.6, (Y1 - p[1]) / (Y1 - Y0) * 64))) for p in LV[t]] if isface[i] else [tuple(x) for x in tri_uv[i]]
    tris.append(dict(P=[LV[a] * S for a in t], UV=uv, N=[LN[a] for a in t], C=[cc(a) for a in t], B=[int(bone[a]) for a in t], page=0 if isface[i] else 2 + tri_pg[i], flags=FACE if isface[i] else 0))
hair = {}
for s in used:
    for k in (s, s + 1): q = LV[bone == k]; q = q if len(q) else LV[bone == s]; m = q.mean(0); hair[k] = [float(m[0] * S), float((chest if k == s else (chest + mid) / 2) * S), float(m[2] * S)]
for t in tris:
    for i in range(3):
        b = t['B'][i]; n = t['N'][i]; p = t['P'][i] - (rest[b] * S if b < 15 else np.array(hair[b])); t['P'][i] = np.array([p[2], p[1], -p[0]]) if b < 15 else p; t['N'][i] = np.array([n[2], n[1], -n[0]]) if b < 15 else n
os.makedirs(dst, exist_ok=True); pf = f'{dst}/{ID}.tmp'; vram = pages.write(pf); pg = open(pf, 'rb').read(); os.remove(pf); mesh = pack(tris, 1024)
head = json.dumps(dict(id=ID, count=len(tris) * 3, pages=len(pages.list), rest=(rest * S).round(5).tolist(), hair=hair or None, tall=round(float(V[:, 1].max() * S), 3)), separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
open(f'{dst}/{ID}.bin', 'wb').write(struct.pack('<3I', len(head), len(pg), len(mesh)) + head + pg + mesh); print(f'   DONE {ID}: {len(tris)} triangles, {vram / 1024:.0f} KB textures, file {(12 + len(head) + len(pg) + len(mesh)) / 1024:.0f} KB, tall {V[:, 1].max() * S:.2f}, texel {1000 / lo / S * S:.1f} mm')

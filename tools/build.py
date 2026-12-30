"""game/level.py into data/: pages.bin, mesh.bin, world.json. Stops when a budget is broken. Run it with: sh build.sh"""
import json, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(ROOT); sys.path[:0] = ['tools', 'game']
from lib import pack, FONT
from world import World
import textures, figures, level
from layers import layers
OUT, CELL = 'data', 14
VRAM, PLACE, FIGURE = 720, getattr(level, 'PLACE', 24000), getattr(level, 'FIGURE', 900)       # KB of texture, triangles in the whole place, triangles a person
os.makedirs(OUT, exist_ok=True); pages = textures.build(); level.textures(pages); vram = pages.write(f'{OUT}/pages.bin')
w = World(pages); level.build(w); w.paint_light()
groups, flush = {}, {}
for t in w.m.t: groups.setdefault(getattr(level, 'place', lambda x: 0)(sum(t['P'])[0] / 3), []).append(t)
for g, ts in groups.items(): flush[g] = len(layers(ts, .1, .0004))
cells = {}
for t in w.m.t: c = sum(t['P']) / 3; cells.setdefault((int(c[0] // CELL), int(c[2] // CELL), int(t.get('wet', 0)), getattr(level, 'place', lambda x: 0)(c[0]), t['layer']), []).append(t)
blob, chunks, bodies = b'', [], {}
for k, ts in sorted(cells.items()):
    P = np.array([p for t in ts for p in t['P']]); chunks.append(dict(first=len(blob) // 20, count=len(ts) * 3, lo=P.min(0).round(2).tolist(), hi=P.max(0).round(2).tolist(), **(dict(wet=1) if k[2] else {}), **(dict(layer=k[4]) if k[4] else {}), **(dict(place=k[3]) if hasattr(level, 'place') else {}))); blob += pack(ts, 128)
for name, m in (level if hasattr(level, 'people') else figures).__dict__['people' if hasattr(level, 'people') else 'build'](pages).items():
    layers(m.t, .012, 2e-6); m.t.sort(key=lambda t: t['layer']); L = [t['layer'] for t in m.t]; more = dict(layers=[[i * 3, L.count(l) * 3, l] for l in sorted(set(L)) for i in [L.index(l)]]) if any(L) else {}
    if more: flush[name] = sum(1 for l in L if l)
    bodies[name] = dict(first=len(blob) // 20, count=len(m.t) * 3, **more, **m.info); blob += pack(m.t, 1024)
open(f'{OUT}/mesh.bin', 'wb').write(blob)
json.dump(dict(pages=pages.name, chunks=chunks, bodies=bodies, font=[FONT[chr(i)] for i in range(32, 127)], **w.facts()), open(f'{OUT}/world.json', 'w'), separators=(',', ':'))
n = len(w.m.t); print(f'pages {len(pages.list)}, {vram / 1024:.0f} KB of {VRAM} | place {n} triangles of {PLACE} in {len(chunks)} blocks | people', {k: v['count'] // 3 for k, v in bodies.items()})
print('flush faces kept in order', flush)
assert vram <= VRAM * 1024, 'too much texture memory'; assert n <= PLACE, 'place too heavy'
for k, v in bodies.items(): assert v['count'] // 3 <= FIGURE, f'{k} too heavy'

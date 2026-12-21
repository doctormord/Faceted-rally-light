import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)
import json, numpy as np, trimesh, manifold3d as m3, cadquery as cq
OUT = _o.path.join(ROOT, 'cad/v15b/step'); M = json.load(open(f'{OUT}/meta.json')); LX0, LX1, LZ0, LZ1 = M['LX']
def mbox(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def mf_from(t):
    mm = m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)); mm.merge(); return m3.Manifold(mm)
mask = mbox(LX0 - 3, LX1 + 3, -200, -24.3, LZ0 - 3, LZ1 + 3)
for n, old in (('reflektor_koerper', 'reflektor_koerper_design.stl'), ('facettenblock', 'facettenblock_design.stl'), ('led_2833_200W', 'led_2833_200W_design.stl')):
    cq.exporters.export(cq.importers.importStep(f'{OUT}/{n}.step').val(), '/tmp/_c.stl', tolerance=0.01, angularTolerance=0.05)
    t = trimesh.load('/tmp/_c.stl'); t.merge_vertices(digits_vertex=4)
    try: a = mf_from(t)
    except Exception as e: print(n, 'nicht dicht:', e); continue
    b = mf_from(trimesh.load(_o.path.join(ROOT, 'cad/archive_v15b_tiefe_tasche/stl', old)))
    if n == 'reflektor_koerper': a, b = a - mask, b - mask
    plus, minus = (a - b), (b - a)
    print(f"{n:20s} neu {a.volume()/1000:8.2f}  alt {b.volume()/1000:8.2f} cm³  nur neu {plus.volume()/1000:6.2f}  nur alt {minus.volume()/1000:6.2f} cm³")
    for nm, part in (('nur neu', plus), ('nur alt', minus)):
        comps = sorted(part.decompose(), key=lambda c: -c.volume())[:5]
        for c in comps:
            if c.volume() > 20:
                bb = c.bounding_box(); print(f"   {nm}: {c.volume()/1000:.2f} cm³  x {bb[0]:.0f}..{bb[3]:.0f}  y {bb[1]:.0f}..{bb[4]:.0f}  z {bb[2]:.0f}..{bb[5]:.0f}")

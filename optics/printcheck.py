"""Druckbarkeits-Prüfung für Druck-STLs (bereits orientiert, Bett bei z=0).
Überhang: nach unten zeigende Flächen (Neigung > 45°). Gilt als gestützt, wenn in der Schicht darunter
Material im Umkreis BRIDGE mm liegt (kurze Brücken/Auskragungen sind druckbar). Rest = braucht Stützen."""
import sys, numpy as np, trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
BRIDGE = float(__import__('os').environ.get('BRIDGE', 4.0)); BED = (250, 250, 250)
def tri_poly(t): 
    p = Polygon(t[:, :2]); return p if p.is_valid and p.area > 1e-4 else None
def check(fn):
    m = trimesh.load(fn); nz = m.face_normals[:, 2]; c = m.triangles_center
    over = np.where((nz < -np.cos(np.radians(45))) & (c[:, 2] > 0.25))[0]
    res = {}; bad_tot = 0.0; spots = []
    zs = np.round(c[over, 2] / 0.5) * 0.5
    for z in np.unique(zs):
        idx = over[zs == z]
        top = unary_union([p for p in (tri_poly(m.triangles[i]) for i in idx) if p])
        if top.is_empty: continue
        sec = m.section(plane_origin=[0, 0, max(0.05, z - 0.6)], plane_normal=[0, 0, 1])
        below = unary_union([p for p in sec.to_planar(to_2D=np.eye(4))[0].polygons_full]) if sec is not None else Polygon()
        unsup = top.difference(below.buffer(BRIDGE)) if not below.is_empty else top
        if unsup.area > 1.0:
            bad_tot += unsup.area; cc = unsup.centroid; spots.append((z, round(unsup.area / 100, 2), round(cc.x), round(cc.y)))
    thin = None
    print(f"{fn.split('/')[-1]:32s} Maße {np.round(m.extents, 1)} {'passt aufs Bett' if all(m.extents <= BED) else 'ZU GROSS'} | "
          f"geschlossen {m.is_watertight} | ungestützter Überhang {bad_tot/100:.2f} cm²")
    for s in sorted(spots, key=lambda s: -s[1])[:8]: print(f"     z {s[0]:6.1f} mm: {s[1]:5.2f} cm² bei x {s[2]}, y {s[3]}")
    return bad_tot
for f in sys.argv[1:]: check(f)

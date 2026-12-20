"""Montageprüfung M1: Mechanik-Modul (Deckel, Stäbe, Magnet, Stellringe, Gleitlager, Block) von hinten
in 1-mm-Schritten bis in die Einbaulage schieben und Überschneidung mit Reflektor, Kühlkörper und LED messen.
Aufruf nach build_m1.py export:  OUT=m1 python3 check_insert_m1.py"""
import os, numpy as np, trimesh, manifold3d as m3
D = os.environ.get("OUT", "m1")
def mf(n):
    t = trimesh.load(f"{D}/{n}_design.stl", force="mesh")
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
fixed = [mf(n) for n in ("reflektor_koerper", "kuehlkoerper_alu", "led_2833_200W")]
mod = m3.Manifold.batch_boolean([mf(n) for n in ("facettenblock", "gleitlager", "fuehrungsstaebe", "hubmagnet_huelle", "stellringe", "taschendeckel")], m3.OpType.Add)
worst = 0.0
for dy in np.arange(-1.0, -111.0, -1.0):
    m = mod.translate([0, float(dy), 0]); v = sum((m ^ f).volume() for f in fixed); worst = max(worst, v)
    if v > 0.5: print(f"Kollision bei {dy:.0f} mm: {v:.1f} mm³")
print("Einschieben Modul: max. Überschneidung [mm³]:", round(worst, 2), "→", "ok" if worst <= 0.5 else "KOLLISION")

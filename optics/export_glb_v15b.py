"""3D-Modell (GLB) für die Reflektor-Simulation aus einem exportierten CAD-Satz (OUT-Ordner) + Facettengeometrie."""
import os, sys, json, numpy as np, trimesh
import build_parts as bp
D = sys.argv[1]; out = sys.argv[2]
_, _, _, _, _, meta, _ = bp.build()
yF, Yf, R, RZ = meta['yF'], meta['Yf'], meta['R'], meta['RZ']
ld = lambda n: trimesh.load(f"{D}/{n}_design.stl", force="mesh")
def split_chrome(M, front_only=False):
    c = M.triangles_center; x, y, z = c.T; n = M.face_normals
    ins = (x/(R + 0.5))**2 + (np.minimum(z, 0)/(RZ + 0.5))**2 <= 1.0
    Y = Yf(x, z)
    ch = ins & (z < 0.05) & (np.abs(y - Y) < 0.4) & (y < yF - 3.2)
    if not front_only: ch |= ins & (z < 0.05) & (np.abs(n[:, 1]) < 0.3) & (y < yF - 3.2) & (y > Y - 0.5) & ~ch
    return M.submesh([np.where(ch)[0]], append=True), M.submesh([np.where(~ch)[0]], append=True)
bc, bb_ = split_chrome(ld("reflektor_koerper")); kc, kb = split_chrome(ld("facettenblock"), front_only=True)
T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
parts = {"chrome": bc, "body_black": bb_, "heatsink": ld("kuehlkoerper_alu"), "led": ld("led_2833_200W"), "glass": ld("frontscheibe_pc"),
         "clamp": ld("klemmrahmen_alu"), "block_chrome": kc, "block_alu": kb, "rods": ld("fuehrungsstaebe"), "solenoid": ld("hubmagnet_huelle"),
         "cover": ld("taschendeckel")}
sc = trimesh.Scene()
for k, m in parts.items():
    m = m.copy(); m.apply_transform(T); sc.add_geometry(m, node_name=k, geom_name=k)
sc.export(f"{out}/lampe_block.glb"); json.dump(dict(yF=yF), open(f"{out}/meta.json", "w"))
print({k: len(m.faces) for k, m in parts.items()}, "yF", round(yF, 2), "Chromanteil Block", len(kc.faces))

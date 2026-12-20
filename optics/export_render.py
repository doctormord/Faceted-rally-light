import numpy as np, trimesh, json, os
import build_parts as bp
body, hs, L, cav, checks, meta, _ = bp.build()
def tm(mf):
    m = mf.to_mesh(); return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
B = tm(body); yF = meta['yF']; Yf = meta['Yf']; R = meta['R']; RZ = meta['RZ']
cen = B.triangles_center; x, y, z = cen.T
ins = (x/(R + 0.5))**2 + (np.minimum(z, 0)/(RZ + 0.5))**2 <= 1.0
Yfx = Yf(x, z)
chrome = ins & (z < 0.05) & (np.abs(y - Yfx) < 0.4) & (y < yF - 3.2)
nrm = B.face_normals
walls = ins & (z < 0.05) & (np.abs(nrm[:, 1]) < 0.3) & (y < yF - 3.2) & (y > Yfx - 0.5) & ~chrome
chrome |= walls
print("chrome faces", chrome.sum(), "of", len(cen))
T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
ex = meta['parts']
parts = {"chrome": B.submesh([np.where(chrome)[0]], append=True), "body_black": B.submesh([np.where(~chrome)[0]], append=True),
         "heatsink": tm(hs), "led": tm(L), "glass": tm(ex["scheibe"]), "clamp": tm(ex["klemmrahmen"])}
sc = trimesh.Scene()
for k, m in parts.items():
    m = m.copy(); m.apply_transform(T); sc.add_geometry(m, node_name=k, geom_name=k)
os.makedirs("render", exist_ok=True); sc.export("render/lampe.glb")
cd = np.load("cd.npy").astype(np.float32); hb = np.load("cd_hb.npy").astype(np.float32)
from geom import H, V
json.dump(dict(h0=float(H[0]), dh=float(H[1]-H[0]), v0=float(V[0]), dv=float(V[1]-V[0]), nh=int(len(H)), nv=int(len(V)), yF=yF,
               lo=[round(float(v), 1) for v in cd.ravel()], hi=[round(float(v), 1) for v in hb.ravel()]), open("render/beam.json", "w"))
print("ok", cd.shape, yF)

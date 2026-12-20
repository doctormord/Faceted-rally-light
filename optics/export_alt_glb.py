import numpy as np, trimesh, json
import build_block as bb
body2, hs2, L, blk, rods, sol, ck, meta = bb.build_variant()
def tm(mf):
    m = mf.to_mesh(); return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
yF, Yf, R, RZ = meta['yF'], meta['Yf'], meta['R'], meta['RZ']
def split_chrome(M, front_only=False):
    c = M.triangles_center; x, y, z = c.T; n = M.face_normals
    ins = (x/(R + 0.5))**2 + (np.minimum(z, 0)/(RZ + 0.5))**2 <= 1.0
    Y = Yf(x, z)
    ch = ins & (z < 0.05) & (np.abs(y - Y) < 0.4) & (y < yF - 3.2)
    if not front_only: ch |= ins & (z < 0.05) & (np.abs(n[:, 1]) < 0.3) & (y < yF - 3.2) & (y > Y - 0.5) & ~ch
    return M.submesh([np.where(ch)[0]], append=True), M.submesh([np.where(~ch)[0]], append=True)
B = tm(body2); bc, bb_ = split_chrome(B)
K = tm(blk); kc, kb = split_chrome(K, front_only=True)
T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
ex = meta['parts']
parts = {"chrome": bc, "body_black": bb_, "heatsink": tm(hs2), "led": tm(L), "glass": tm(ex["scheibe"]), "clamp": tm(ex["klemmrahmen"]),
         "block_chrome": kc, "block_alu": kb, "rods": tm(rods), "solenoid": tm(sol)}
sc = trimesh.Scene()
for k, m in parts.items():
    m = m.copy(); m.apply_transform(T); sc.add_geometry(m, node_name=k, geom_name=k)
sc.export("../tools/reflector-sim/lampe_block.glb")
print({k: len(m.faces) for k, m in parts.items()}, "yF", yF)
json.dump(dict(yF=yF), open("../tools/reflector-sim/meta.json", "w"))

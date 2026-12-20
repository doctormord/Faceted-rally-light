import numpy as np, trimesh, subprocess
from PIL import Image, ImageDraw, ImageFont
import manifold3d as m3
def load(fn):
    z = np.load(fn.replace("_design.stl", ".npz")); return trimesh.Trimesh(z["v"], z["f"], process=False)
body = load("reflektor_koerper_design.stl"); hs = load("kuehlkoerper_alu_design.stl"); led = load("led_2833_200W_design.stl")
def rotm(el, az):
    az, el = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(el), -np.sin(el)], [0, np.sin(el), np.cos(el)]])
    B = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])     # Blick in +y (von hinten); az=180 -> von vorn
    return Rx @ B @ Rz
def render(meshes, el, az, W=760, scale=None, center=None):
    M = rotm(el, az)
    allv = np.vstack([m.vertices for m, _ in meshes]); c = allv.mean(0) if center is None else center
    P0 = (allv - c) @ M.T; s = scale or W*0.43/np.abs(P0[:, :2]).max()
    tris = []; tint = []
    for m, g in meshes:
        P = (m.vertices - c) @ M.T; P[:, :2] = P[:, :2]*s + W/2
        t = P[m.faces].astype(np.float32).reshape(-1, 9); tris.append(t)
    tri = np.vstack(tris)
    with open("_r.bin", "wb") as f: np.array([len(tri)], np.int32).tofile(f); tri.tofile(f)
    subprocess.run(["./raster", "_r.bin", str(W), str(W), "_r.pgm"], check=True)
    # Einfärben: separat rendern je Teil mit Tiefe wäre aufwendig -> Teil-ID über eigene Läufe
    return Image.open("_r.pgm").convert("RGB")
def render_col(meshes, el, az, W=760):
    """Farbig: jedes Teil grau gerendert, Farbe per Tiefenvergleich aus Einzelbildern."""
    M = rotm(el, az); allv = np.vstack([m.vertices for m, _ in meshes]); c = allv.mean(0)
    s = W*0.43/np.abs(((allv - c) @ M.T)[:, :2]).max()
    # Tiefenpuffer je Teil
    import struct
    depth = []; shade = []
    for m, col in meshes:
        P = (m.vertices - c) @ M.T; P[:, :2] = P[:, :2]*s + W/2
        tri = P[m.faces].astype(np.float32).reshape(-1, 9)
        with open("_r.bin", "wb") as f: np.array([len(tri)], np.int32).tofile(f); tri.tofile(f)
        subprocess.run(["./raster", "_r.bin", str(W), str(W), "_r.pgm", "_z.bin"], check=True)
        shade.append(np.asarray(Image.open("_r.pgm"), float)/255); depth.append(np.fromfile("_z.bin", np.float32).reshape(W, W))
    D = np.stack(depth); k = D.argmax(0); img = np.ones((W, W, 3))
    for i, (m, col) in enumerate(meshes):
        sel = (k == i) & (D[i] > -1e29)
        img[sel] = shade[i][sel][:, None]*np.array(col)[None, :]
    return Image.fromarray((img.clip(0, 1)*255).astype(np.uint8))

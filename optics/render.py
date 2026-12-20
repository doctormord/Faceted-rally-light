import numpy as np, trimesh, subprocess, sys
from PIL import Image
fn = sys.argv[1] if len(sys.argv) > 1 else "reflektor_designkoordinaten.stl"
tm = trimesh.load(fn)
def rot(el, az):
    az, el = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(el), -np.sin(el)], [0, np.sin(el), np.cos(el)]])
    # Kamera: Bild-x = Welt-x, Bild-y = Welt-z, Tiefe = -Welt-y (Blick von vorn) vor Rotation
    B = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    return B @ Rx @ Rz
views = [(-12, 25, "vorn, leicht von unten/seitlich"), (0, 0, "frontal (in den Reflektor)"), (25, 200, "hinten: Kühlrippen"), (-60, 0, "von oben: LED-Tasche + Kabelkanal")]
W = 700; tiles = []
for el, az, t in views:
    M = rot(-el, az)
    P = (tm.vertices - tm.bounds.mean(0)) @ M.T
    s = W*0.42/np.abs(P[:, :2]).max(); P[:, :2] = P[:, :2]*s + W/2
    tri = P[tm.faces].astype(np.float32).reshape(-1, 9)
    with open("_r.bin", "wb") as f:
        np.array([len(tri)], np.int32).tofile(f); tri.tofile(f)
    subprocess.run(["./raster", "_r.bin", str(W), str(W), "_r.pgm"], check=True)
    tiles.append(Image.open("_r.pgm").convert("L"))
img = Image.new("L", (2*W, 2*W), 255)
for i, t in enumerate(tiles): img.paste(t, ((i % 2)*W, (i//2)*W))
img.save("views.png")

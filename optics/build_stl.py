"""Erzeugt das druckbare Reflektorgehäuse (STL) aus design.json.
Koordinaten wie im Raytracer: x rechts, y nach vorn, z oben, Brennpunkt im Ursprung.
Die LED-Emitterfläche muss bei z = 0 liegen (Platine von oben gegen den Kühlkörper).
"""
import numpy as np, json
import manifold3d as m3
import trimesh
from evaluate import load

# ---- Parameter -------------------------------------------------------------
ZP      = 2.0    # Oberkante Reflektor = Unterseite Kühlkörperplatte (Platine 1.5 + Emitterhöhe 0.5) -> nachmessen!
WALL    = 8.0    # Seitenwand außen um die Öffnung
T_SHELL = 4.5    # Wandstärke Reflektorschale (axial gemessen) zu den Kühlrippen
FIN_T   = 2.5    # Rippendicke
SLOT_W  = 3.5    # Rippenabstand (Luftspalt)
FLANGE_TOP   = 9.0   # massiver Deckel-Flansch unter z = ZP
FLANGE_FRONT = 10.0  # massiver Front-Flansch
BACK_EXTRA   = 12.0  # Rippentiefe hinter dem Scheitel
INSERT_D, INSERT_DEPTH = 4.0, 8.0   # M3 Einschmelzmuttern
# LED-Platine (aus Foto geschätzt: 34.5 x 27.5 mm, Emitter 6.6 mm von Vorderkante)
BOARD_X = 34.5 + 0.8
BOARD_FRONT, BOARD_BACK = 6.6 + 0.4, 20.8 + 0.4   # ab Emittermitte
RELIEF_Z = -6.0  # Aussparung für Stecker/Lötpads (hinterer Platinenstreifen)
RELIEF_FROM = 14.0  # ab Emittermitte nach hinten
EPS = 0.01

def to_manifold(V, F):
    mesh = m3.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32))
    mf = m3.Manifold(mesh)
    if mf.status() != m3.Error.NoError:
        raise RuntimeError(mf.status())
    return mf

def heightfield_solid(d, ycap, dy=0.0, step=0.4):
    """Geschlossener Körper zwischen Facettenfläche y=Y(x,z)-dy und y=ycap über dem Zellraster."""
    def nodes(lo, cell, n):
        out = []
        for k in range(n):
            a, b = lo + k*cell, lo + (k+1)*cell
            m = max(2, int(round((b-a)/step)))
            out.append(np.linspace(a + EPS, b - EPS, m+1))
        return np.concatenate(out)
    xs = nodes(-d.R, d.dx, d.nx); zs = nodes(-d.R, d.dz, d.nz)
    zs[-1] = ZP + 2.0   # über z=0 hinaus verlängern (Band bis Kühlkörper)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    Yb = d.Y(X, np.minimum(Z, -EPS)) - dy
    nx, nz = X.shape
    Vb = np.stack([X, Yb, Z], -1).reshape(-1, 3)
    Vt = np.stack([X, np.full_like(X, ycap), Z], -1).reshape(-1, 3)
    V = np.vstack([Vb, Vt]); off = nx*nz
    idx = np.arange(nx*nz).reshape(nx, nz)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[1:, 1:].ravel(); e = idx[:-1, 1:].ravel()
    F = [np.stack([a, e, c], 1), np.stack([a, c, b], 1),                     # Unterseite (Reflektor)
         np.stack([a+off, c+off, e+off], 1), np.stack([a+off, b+off, c+off], 1)]  # Deckel
    def wall(line, flip):
        l0, l1 = line[:-1], line[1:]
        q = np.stack([l0, l1, l1+off], 1), np.stack([l0, l1+off, l0+off], 1)
        return [t[:, ::-1] if flip else t for t in q]
    F += wall(idx[:, 0], False); F += wall(idx[:, -1], True)
    F += wall(idx[0, :], True); F += wall(idx[-1, :], False)
    F = np.vstack(F)
    tm = trimesh.Trimesh(V, F, process=False)
    if tm.volume < 0: F = F[:, ::-1]
    return to_manifold(V, F)

def ycyl(r, y0, y1, seg=720):
    c = m3.Manifold.cylinder(y1-y0, r, r, seg)
    return c.rotate([-90, 0, 0]).translate([0, y0, 0])

def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])

def build(fn_out="reflektor.stl"):
    d = load()
    R, f = d.R, d.f
    yfront = d.yfront()
    yF = yfront + 1.5                   # Frontfläche
    yb = -f - T_SHELL - BACK_EXTRA      # Rückfläche
    zb = -R - WALL
    XO = R + WALL
    big = 1000
    lower = box(-big, big, -big, big, -big, 0)
    # Kavität: Facetten-Heightfield ∩ Halbzylinder, plus Band 0..ZP (Extrusion des Schnitts bei z=0)
    hf = heightfield_solid(d, yF + 5)
    cav = (hf ^ ycyl(R, -big, big) ^ lower)
    band = hf ^ box(-R, R, -big, big, -0.05, ZP + 1)
    cav = cav + band
    # Umhüllende (Kavität + Schale) für die Rippen
    env = heightfield_solid(d, yF + 5, dy=T_SHELL) ^ ycyl(R + T_SHELL*0.7, -big, big)
    env = env ^ box(-big, big, -big, big, -big, ZP + 1)
    body = box(-XO, XO, yb, yF, zb, ZP)
    # Rippen: Schlitze parallel zur y-z-Ebene, unten und hinten offen
    pitch = FIN_T + SLOT_W
    n = int((2*XO - FIN_T) // pitch)
    slots = []
    for k in range(n):
        x0 = -XO + FIN_T + k*pitch
        if x0 + SLOT_W > XO - FIN_T: break
        slots.append(box(x0, x0 + SLOT_W, yb - 1, yF - FLANGE_FRONT, zb - 1, ZP - FLANGE_TOP))
    slots = m3.Manifold.batch_boolean(slots, m3.OpType.Add) - env
    part = body - cav - slots
    # LED-Platinen-Tasche (Emittermitte bei y = -src_off - Array/2)
    arr = (d.dies-1)*d.pitch + d.die
    ec = -d.src_off - arr/2
    part = part - box(-BOARD_X/2, BOARD_X/2, ec - BOARD_BACK, ec + BOARD_FRONT, 0.3, ZP + 1)
    part = part - box(-BOARD_X/2, BOARD_X/2, ec - BOARD_BACK, ec - RELIEF_FROM, RELIEF_Z, ZP + 1)
    # Kabelkanal nach hinten
    part = part - box(-6, 6, yb - 1, ec - BOARD_BACK + 0.5, -3.0, ZP + 1)
    # Einschmelzmuttern: oben (Kühlkörper) und vorn (Frontscheibe/Rahmen)
    holes = []
    def vhole(x, y):  # von oben
        return m3.Manifold.cylinder(INSERT_DEPTH + 1, INSERT_D/2, INSERT_D/2, 48).translate([x, y, ZP - INSERT_DEPTH])
    def fhole(x, z):  # von vorn
        return m3.Manifold.cylinder(INSERT_DEPTH + 1, INSERT_D/2, INSERT_D/2, 48).rotate([-90, 0, 0]).translate([x, yF - INSERT_DEPTH, z])
    xin = R + WALL/2
    for sx in (-1, 1):
        holes += [vhole(sx*xin, yF - 5), vhole(sx*xin, yb + 6)]
        holes += [fhole(sx*xin, ZP - 4.5), fhole(sx*(R*0.72 + 4), zb + 6)]
    part = part - m3.Manifold.batch_boolean(holes, m3.OpType.Add)
    mesh = part.to_mesh()
    V, F = np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts)
    tm = trimesh.Trimesh(V, F, process=True)
    # Druckorientierung: Rückseite aufs Bett -> +y wird +Z (Reflektorfläche zeigt nach oben)
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    tm_print = tm.copy(); tm_print.apply_transform(T)
    tm_print.apply_translation(-tm_print.bounds[0] * np.array([0, 0, 1]))
    tm_print.export(fn_out)
    tm.export("reflektor_designkoordinaten.stl")
    info = dict(watertight=bool(tm.is_watertight), volume_cm3=round(tm.volume/1000, 1),
                size_mm=[round(v, 1) for v in tm.extents], tris=len(tm.faces),
                yfront=round(yfront, 2), yF=round(yF, 2), yb=round(yb, 2), zb=round(zb, 2), emitter_center_y=round(ec, 2))
    print(info)
    return info

if __name__ == "__main__":
    build()

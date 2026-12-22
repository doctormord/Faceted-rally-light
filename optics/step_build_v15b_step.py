"""v15b als echte B-Rep (STEP) in CadQuery – gleiche Maße und Formeln wie build_parts.py / build_m1.py,
aber mit flacher Tasche: hinter dem Block nur Hub + Luft, Anschlussfläche (Taschenrand) hinter dem Kühlkörper.
Der Block gleitet als Schlitten auf zwei Stangen Ø5, die links und rechts in der Taschenwand eingeklebt sind und zu 45 % herausragen.
Er wird von vorn eingesetzt; seine Schubrillen enden blind, das Rillenende schlägt in Fernlichtstellung an der Stange an.
Dahinter wahlweise Spacer-Rahmen (H = 0/10/20/35 mm), dann der Deckel (Zugstange M3 oder Hubmagnet).
Koordinaten: x rechts, y vorn (Strahl), z oben, Brennpunkt = Ursprung.
"""
import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)

import os, sys, json, time
import numpy as np

os.environ.setdefault('HS_FIN_H', '25'); os.environ.setdefault('REFL_H', '100'); os.environ.setdefault('TAB_X', '62.5')
from config import *
from evaluate import load
from step_occ import *
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union

T0 = time.time()
def log(*a): print(f"[{time.time() - T0:6.1f} s]", *a, flush=True)

DES = _o.path.join(HERE, 'design_v15b.json')
d = load(DES); R, RZ, f = d.R, d.Rz, d.f
EPS = 0.01
OUT = os.environ.get('OUT', _o.path.join(ROOT, 'cad/v15b/step'))
os.makedirs(OUT, exist_ok=True)

# ---------------- Grundmaße wie build_parts.build() ----------------
Yf = lambda X, Z: d.Y(X, np.minimum(Z, -EPS))
yfront = d.yfront()
Yb = lambda X, Z: (X**2 + np.minimum(Z, 0)**2)/(4*f) - f
gx = np.linspace(-R*1.02, R*1.02, 600); gz = np.linspace(-RZ*1.02, -EPS, 300); GX, GZ = np.meshgrid(gx, gz)
inside = d.inell(GX, GZ) | ((GX/R)**2 + (GZ/RZ)**2 <= 1.0404)
m = max(0.0, float(np.max((Yb(GX, GZ) - Yf(GX, GZ))[inside]))) + 0.3
ymin = -f - SHELL_T - m - FIN_H
depth = max(REFL_DEPTH, 5.0*np.ceil((yfront + 1.5 - ymin)/5.0)); yF = ymin + depth
yR = yF - HS_DEPTH
log(f"m {m:.3f}  yF {yF:.3f}  yR {yR:.3f}  ymin {ymin:.3f}")

# Positionen aus dem geprüften v15b-Stand (Kühlkörper- und Frontschrauben), Deckelschrauben neu berechnet
P6 = json.load(open(_o.path.join(ROOT, 'cad/archive_v15b_tiefe_tasche/pruefung.json')))
assert abs(P6['yF'] - yF) < 1e-6, (P6['yF'], yF)
tpos = [tuple(p) for p in P6['tpos']]; fpos = [tuple(p) for p in P6['fpos']]; cpos = [tuple(p) for p in P6['block']['cpos']]

# ---------------- Block / Tasche (build_m1) ----------------
STROKE_B, CL, FLANGE, FL_T, BACK = 6.0, 0.25, 3.0, 4.0, 6.0     # FLANGE/FL_T nur noch für die Außenmaße (Taschenrand, Spacer, Deckel unverändert)
WALL, RW, LIP_W, LIP_T = 3.5, 9.0, 15.5, 9.0
# Führung: Stange Ø5 zu 45 % im Raum, 55 % im ASA; Bett mit Klebespalt, Rille im Block mit Gleitspiel (radial)
RAIL_D, RAIL_L, RAIL_Z, RAIL_OUT, RAIL_GLUE, RAIL_CL = 5.0, 40.0, -35.0, 0.45, 0.05, 0.10
SOL = dict(w=26.0, h=26.0, l=35.0)
r = json.load(open(DES)); cells = r['block']['cells']
iz0, iz1 = min(c[0] for c in cells), max(c[0] for c in cells); ix0, ix1 = min(c[1] for c in cells), max(c[1] for c in cells)
dx, dz = 2*R/d.nx, RZ/d.nz
x0, x1 = -R + ix0*dx, -R + (ix1 + 1)*dx; z0, z1 = -RZ + iz0*dz, 0.0
xs = np.linspace(x0, x1, 181); zs = np.linspace(z0, z1, 101); XX, ZZ = np.meshgrid(xs, zs, indexing='ij'); Yg = Yf(XX, ZZ)
y_min, y_max = float(Yg.min()), float(Yg.max()); y_bk = y_min - BACK; zc = (z0 + z1)/2
assert abs(y_bk - P6['block']['y_bk']) < 1e-6
# NEU: Taschenrand (Anschlussfläche) direkt hinter der Kühlkörper-Rückseite statt hinter dem Magneten
y_end = yR - LIP_T - 0.5
xi0, xi1, zi0, zi1 = x0 - FLANGE - 0.4, x1 + FLANGE + 0.4, z0 - FLANGE - 0.4, z1 + 0.2
xo0, xo1, zo0 = xi0 - WALL, xi1 + WALL, zi0 - WALL
Z_BLK, Z_CEIL = -1.0, -0.8      # Blockoberkante / Taschendecke: 1 mm tiefer, damit unter der Dichtnut im ASA 1,5 mm stehen bleiben (0,1 % des Lichtstroms trifft diesen Streifen)
CAB_X, CAB_W, CAB_Z = 4.6, 8.0, -5.0      # Kabelweg der LED nach hinten: Mitte, Breite, Unterkante
RAIL_X = x1 + CL + RAIL_D*(0.5 - RAIL_OUT); RAIL_Y0, RAIL_Y1 = y_end, y_end + RAIL_L      # Stangenachse ±x; Stange von der Anschlussfläche bis zum Bettgrund
LX0, LX1, LZ0, LZ1 = xi0 - LIP_W, xi1 + LIP_W, zi0 - LIP_W, zi1 + LIP_W          # Außenkontur Rand/Spacer/Deckel
log(f"Block x {x0:.2f}..{x1:.2f} z {z0:.2f}..0  y_bk {y_bk:.3f}  Taschenrand y_end {y_end:.3f} (vorher {P6['block']['y_end']:.3f})")

# ---------------- 2D-Konturen ----------------
def D_pts(a, b, n=181):                      # Halbellipse (z <= 0) in x-z, oben durch z = 0 geschlossen
    th = np.linspace(np.pi, 2*np.pi, n); return np.c_[a*np.cos(th), b*np.sin(th)]
def xz_wire(pts2, y): return wire_pts([(x, y, z) for x, z in pts2])
def xy_wire(pts2, z): return wire_pts([(x, y, z) for x, y in pts2])
def off_wire(w, dd):
    # Versatzkurven (Geom_OffsetCurve) überstehen den STEP-Export nicht sauber -> als B-Spline nachbilden
    from OCP.BRepBuilderAPI import BRepBuilderAPI_NurbsConvert
    o = w.offset2D(dd, 'arc')[0]; es = []
    for e in o.Edges():
        if e.geomType() == 'OFFSET':
            nc = BRepBuilderAPI_NurbsConvert(e.wrapped, True); es.append(cq.Edge(nc.Shape()))
        else: es.append(e)
    return cq.Wire.assembleEdges(es)
def xz_prism(w, y0, y1): return prism(w, (0, y1 - y0, 0))          # Draht liegt bei y0
def ell_cyl(a, b, y0, y1):
    if b >= a: w = cq.Wire.makeEllipse(b, a, V(0, y0, 0), V(0, 1, 0), V(0, 0, 1))
    else: w = cq.Wire.makeEllipse(a, b, V(0, y0, 0), V(0, 1, 0), V(1, 0, 0))
    return xz_prism(w, y0, y1)
def D_slab(a, b, y0, y1, zmax=ZP): return ell_cyl(a, b, y0, y1).intersect(box(-a - 1, a + 1, y0 - 1, y1 + 1, -b - 1, zmax))

# Deckelrahmen-Kontur (x-y), wie build_parts: glatte Kontur 'edge' + Rückseite yF, rund versetzt um FRAME_W
xr = np.linspace(-R, R, 241); edge = Yb(xr, np.zeros_like(xr)) - m
frame_poly = [(x, y) for x, y in zip(xr, edge)] + [(R, yF), (-R, yF)]

# ---------------- Facettenfläche: Zellkörper ----------------
def cav_cells(y_cap, need):     # Raum vor der Facettenfläche, je Zelle; need(iz, ix) -> Zelle bauen?
    parts, errs = [], []
    for iz in range(d.nz):
        for ix in range(d.nx):
            if not need(iz, ix): continue
            xa, xb = -R + ix*dx, -R + (ix + 1)*dx; za, zb = -RZ + iz*dz, -RZ + (iz + 1)*dz
            fun = lambda X, Z, iz=iz, ix=ix: d.Yc(iz, ix, X, Z)
            fc, e = hf_face(fun, xa - 0.5, xb + 0.5, za - 0.5, zb + 0.5); errs.append(e)
            ylo = float(np.min(fun(*np.meshgrid(np.linspace(xa, xb, 9), np.linspace(za, zb, 9))))) - 2
            if ylo + 2 >= y_cap: continue                                  # Facette liegt ganz vor der Deckfläche (Ecke außerhalb der Öffnung)
            pc = split_keep(box(xa, xb, ylo, y_cap, za, zb), fc, lambda c, fun=fun: c.y > float(fun(np.array(c.x), np.array(c.z))), allow_empty=True)
            if pc is not None: parts.append(pc)
    return parts, max(errs)
def strip_cells(y_cap, zbot, ztop):   # Streifen über z = 0: Facetten der obersten Reihe bei z -> 0, in z extrudiert
    parts = []
    for ix in range(d.nx):
        xa, xb = -R + ix*dx, -R + (ix + 1)*dx; xx = np.linspace(xa, xb, 41)
        if ix == 0: xa -= 0.1; xx[0] = xa
        if ix == d.nx - 1: xb += 0.1; xx[-1] = xb
        yy = d.Yc(d.nz - 1, ix, xx, np.full_like(xx, -EPS)) - 0.1       # 0,1 mm Rücksprung: klare Kante statt hauchdünner Splitterflächen
        pts = [(x, y) for x, y in zip(xx, yy)] + [(xb, y_cap), (xa, y_cap)]
        w = cq.Wire.assembleEdges([cq.Edge.makeSpline([V(x, y, 0) for x, y in zip(xx, yy)]), cq.Edge.makeLine(V(xb, yy[-1], 0), V(xb, y_cap, 0)),
                                   cq.Edge.makeLine(V(xb, y_cap, 0), V(xa, y_cap, 0)), cq.Edge.makeLine(V(xa, y_cap, 0), V(xa, yy[0], 0))])
        parts.append(prism(w, (0, 0, ztop - zbot)).translate(V(0, 0, zbot)))
    return parts

def seal_ring(za, zb):
    """Dichtnut Kühlkörper/Reflektor (Schnur Ø2,5) als Körper von za bis zb: Ring um die konvexe Hülle des Innenbereichs."""
    sy0, sy1 = SL_Y0 - SL_CL - 2.0, SL_Y1 + STROKE + SL_CL + 8.0
    rb = relief_boxes(); px0 = min(b[0] for b in rb[1:]) - 1; px1 = max(b[1] for b in rb[1:]) + 1; ych = yR + 14.0
    poly = Polygon(frame_poly).difference(sbox(-1e4, yF - FRONT_CLOSE, 1e4, 1e4))
    inner_p = unary_union([poly, sbox(-STRIP_X[1] - 0.5, sy0, STRIP_X[1] + 0.5, sy1), sbox(px0, ych, px1, sy0 + 1)]).convex_hull
    iw = xy_wire(np.asarray(inner_p.exterior.coords)[:-1], za)
    g_out = prism(off_wire(iw, GROOVE_C + GROOVE_W/2), (0, 0, zb - za)); g_in = prism(off_wire(iw, GROOVE_C - GROOVE_W/2), (0, 0, zb - za))
    return g_out.cut(g_in), inner_p

def env(c, a, b):
    """Glatte Außenhülle: y >= Yb - c bis yF, in der Ellipse (a, b), z <= ZP."""
    lo = -f - c - 3
    fz = lambda X, Z: (X**2 + Z**2)/(4*f) - f - c
    fc = paraboloid_face(1/(4*f), f + c, -a - 3, a + 3, -b - 3, 0.5); e = 0.0          # exakt
    lower = split_keep(box(-a - 2, a + 2, lo, yF, -b - 2, 0.0), fc, lambda cc: cc.y > float(fz(np.array(cc.x), np.array(min(cc.z, 0.0)))))
    xx = np.linspace(-a - 2, a + 2, 61); yy = xx**2/(4*f) - f - c
    w = cq.Wire.assembleEdges([cq.Edge.makeSpline([V(x, y, 0) for x, y in zip(xx, yy)]), cq.Edge.makeLine(V(xx[-1], yy[-1], 0), V(xx[-1], yF + 5, 0)),
                               cq.Edge.makeLine(V(xx[-1], yF + 5, 0), V(xx[0], yF + 5, 0)), cq.Edge.makeLine(V(xx[0], yF + 5, 0), V(xx[0], yy[0], 0))])
    upper = prism(w, (0, 0, ZP)).intersect(box(-a - 3, a + 3, lo - 5, yF, -1, ZP))
    return fuse([lower, upper]).intersect(ell_cyl(a, b, lo - 5, yF + 1)).intersect(box(-a - 3, a + 3, lo - 5, yF, -b - 3, ZP)), e

def build_reflector():
    log("Hülle und Rippen")
    env_s, e1 = env(SHELL_T + m, R + SHELL_T, RZ + SHELL_T)
    env_f, e2 = env(SHELL_T + m + FIN_H, R + SHELL_T + FIN_H, RZ + SHELL_T + FIN_H)
    log(f"  Hüllen-Fitfehler {max(e1, e2):.2e} mm")
    pitch = FIN_T + FIN_GAP; n = int((2*(R - 4)) // pitch); x0s = (np.arange(n) - (n - 1)/2)*pitch
    slabs = fuse([box(x - FIN_T/2, x + FIN_T/2, -500, yF, -500, FIN_TOP_Z) for x in x0s])
    fins = slabs.intersect(env_f.cut(env_s)).intersect(box(-500, 500, -500, yF - 0.3, -500, 500))
    fins = fins.intersect(ell_cyl(R + FRONT_W - 1.0, RZ + FRONT_W - 1.0, -500, 500))
    fx0, fx1, fy, fzz = -53.2, 53.2, -24.4, -64.0; cc = fy + fzz     # FIN_CUT wie v15b: Rippen vor der Tasche unter 45° enden lassen
    wedge = prism(wire_pts([(fx0, -5000, -3000), (fx0, cc + 3000, -3000), (fx0, cc - 3000, 3000), (fx0, -5000, 3000)]), (fx1 - fx0, 0, 0))
    fins = fins.cut(wedge)
    log("Rahmen, Lasche, Frontring, Fase")
    cs_w = off_wire(xy_wire(frame_poly, FRAME_Z0), FRAME_W)
    frame = prism(cs_w, (0, 0, ZP - FRAME_Z0))
    tab = box(-TAB_X, TAB_X, yR, 0, FRAME_Z0, ZP)
    frame = fuse([frame, tab]).intersect(box(-500, 500, -500, yF, -500, 500))
    rb = relief_boxes()
    rcov = fuse([box(b[0] - 2, b[1] + 2, b[2] - 2, b[3] + 2, b[4] - 2, ZP) for b in rb])
    ring = fuse([D_slab(R + FRONT_W, RZ + FRONT_W, yF - FRONT_T, yF), box(-R - FRONT_W, R + FRONT_W, yF - FRONT_T, yF, FRAME_Z0, ZP)])
    lipbox = box(-R - FRONT_W, R + FRONT_W, yF - FRONT_T, yF, ZP - 0.5, ZP + LIP_H)
    ring = fuse([ring, lipbox])
    # 45°-Fase unter dem Frontflansch: Übergang zwischen zwei konvexen D-Profilen (Regelfläche)
    GD = FRONT_W + 25.0
    def hull_wire(a, b, y):
        P = Polygon(D_pts(a, b, 241).tolist()).union(sbox(-a, FRAME_Z0, a, ZP)).convex_hull
        q = np.asarray(P.exterior.coords)[:-1]
        return wire_pts([(x, y, z) for x, z in q])
    gus = cq.Solid.makeLoft([hull_wire(R + FRONT_W, RZ + FRONT_W, yF - FRONT_T), hull_wire(R + FRONT_W - GD, RZ + FRONT_W - GD, yF - FRONT_T - GD)], True)
    gus = gus.intersect(box(-500, 500, -500, 500, -500, ZP))
    body = fuse([env_s, fins, frame, rcov, ring, gus])
    body = fuse([body.intersect(box(-500, 500, -500, yF, ZP - REFL_H, ZP)), ring.intersect(box(-500, 500, -500, yF, ZP, ZP + LIP_H))])
    log("Facetten (Kavität)")
    ycap = yfront + 10
    cparts, ef = cav_cells(ycap, lambda iz, ix: True)
    hf = fuse(cparts)
    # Zwei überlappende Körper nacheinander abziehen (verschmolzen blieb bei z = 0 eine Fläche ohne Dicke in der Öffnung stehen)
    cav_lo = hf.intersect(ell_cyl(R, RZ, -500, 500)).intersect(box(-500, 500, -500, 500, -500, 0))
    cav_hi = fuse(strip_cells(ycap, -0.05, ZP + 1))
    log(f"  Facetten-Fitfehler max {ef:.2e} mm")
    body = body.cut(cav_lo).cut(cav_hi)
    body = fuse([body, box(-R - 1, R + 1, yF - FRONT_CLOSE, yF, 0.0, ZP), box(-R - 1, R + 1, yF - FRONT_T, yF, 0.0, ZP + 2)])   # Deckelsteg vorn; Frontlippe über der Deckelebene wieder schließen
    body = fuse([body, box(-R, R, yF - FRONT_CLOSE, yF - FRONT_T, Z_CEIL, 0.1).intersect(ell_cyl(R + 1, RZ + 1, -500, 500))])     # Steg unter der Dichtnut auf 1,5 mm verstärkt (0,03 % Lichtverlust)
    body = body.cut(box(POCKET[0], POCKET[1], POCKET[2], POCKET[3], POCKET[4], ZP + 1))
    body = body.cut(fuse([box(b[0], b[1], b[2], b[3], b[4], ZP + 1) for b in rb]))
    px0 = min(b[0] for b in rb[1:]) - 1; px1 = max(b[1] for b in rb[1:]) + 1; ych = yR + 14.0
    body = body.cut(box(px0, px1, ych, rb[1][3], -2.0, ZP + 1))                 # Kabelkanal LED -> Tasche
    body = body.cut(fuse([zcyl(x, y, ZP - INSERT_L, ZP + 1, INSERT_D) for x, y in tpos]))   # M3-Einschmelzmuttern Kühlkörper
    log("Front: Scheibenstufe, Dichtnut, Muttern")
    Dw = xz_wire(D_pts(R, RZ), 0.0)
    def offD(dd, y): return off_wire(xz_wire(D_pts(R, RZ), y), dd)
    body = body.cut(xz_prism(offD(REC_OFF, yF - GL_T), yF - GL_T, yF + 1))
    grv = xz_prism(offD(FG_C + FG_W/2, yF - GL_T - FG_D), yF - GL_T - FG_D, yF - GL_T + 0.01).cut(xz_prism(offD(FG_C - FG_W/2, yF - GL_T - FG_D - 1), yF - GL_T - FG_D - 1, yF))
    body = body.cut(grv)
    body = body.cut(fuse([ycyl(x, z, yF - INSERT_L, yF + 1, INSERT_D) for x, z in fpos]))
    seal = seal_ring(ZP - GROOVE_D, ZP + 0.5)[0]
    # Variante fest: Facetten durchgehend, kein Block, keine Tasche; Rückseite plan mit dem Kühlkörper, Kabelverschraubung M8 x 1 hinten
    fest = body.cut(seal).cut(box(-500, 500, -500, yR, -500, 500)).cut(ycyl(CAB_X, -5.0, yR - 1, ych - 1, 6.8))
    fest = fest.cut(box(CAB_X - CAB_W/2, CAB_X + CAB_W/2, ych - 4.5, ych + 0.1, -8.4, Z_CEIL)).cut(box(CAB_X - CAB_W/2, CAB_X + CAB_W/2, ych, -19.0, CAB_Z, ZP - 0.5))   # Kabelweg LED -> Verschraubung, unter der Dichtnut durch
    assert len(fest.Solids()) == 1, "Einteiler zerfällt"
    log("Tasche (flach) und Taschenrand")
    hole = box(x0 - CL, x1 + CL, y_end - 1, y_max + 2, z0 - CL, Z_CEIL)       # durchgehender Schacht, Block kommt von vorn
    outer = fuse([box(xo0, xo1, y_end, y_bk + FL_T + WALL, zo0, ZP), box(xo0, xo1, y_bk + FL_T + WALL - 0.01, y_max + 2.0, zo0, 0.0)])
    lip = box(LX0, LX1, y_end, y_end + LIP_T, LZ0, LZ1)
    web = fuse([box(min(sx*(xo1 - 0.01), sx*LX1), max(sx*(xo1 - 0.01), sx*LX1), y_end + LIP_T - 0.01, -41.3, FRAME_Z0, ZP) for sx in (-1, 1)])
    body = fuse([body, fuse([outer, lip, web]).cut(cav_lo).cut(cav_hi)]).cut(hole)
    body = body.cut(fuse([ycyl(sx*RAIL_X, RAIL_Z, y_end - 1, RAIL_Y1, RAIL_D + 2*RAIL_GLUE) for sx in (-1, 1)]))      # Stangenbetten, vorn blind (Anschlag)
    body = body.cut(seal)                                           # Dichtnut zum Kühlkörper in der Deckelebene
    body = body.cut(rect_groove(y_end - 0.01, y_end + GROOVE_D))
    body = body.cut(fuse([ycyl(x, z, y_end - 0.1, y_end + INSERT_L, INSERT_D) for x, z in cpos]))
    return body, cs_w, fest

def rect_wire(y, dd):
    w = wire_pts([(xi0, y, zi0), (xi1, y, zi0), (xi1, y, zi1), (xi0, y, zi1)])
    return off_wire(w, dd) if dd else w
def rect_groove(ya, yb):     # Dichtnut Ø2,5-Schnur um die Taschenöffnung (wie build_m1)
    return xz_prism(rect_wire(ya, GROOVE_C + GROOVE_W/2), ya, yb).cut(xz_prism(rect_wire(ya - 1, GROOVE_C - GROOVE_W/2), ya - 1, yb + 1))

def build_block():
    log("Facettenblock")
    parts = []
    for iz, ix in cells:
        xa, xb = -R + ix*dx, -R + (ix + 1)*dx; za, zb = -RZ + iz*dz, -RZ + (iz + 1)*dz
        fun = lambda X, Z, iz=iz, ix=ix: d.Yc(iz, ix, X, Z)
        fc, e = hf_face(fun, xa - 0.5, xb + 0.5, za - 0.5, zb + 0.5)
        parts.append(split_keep(box(xa, xb, y_bk, y_max + 3, za, zb), fc, lambda c, fun=fun: c.y < float(fun(np.array(c.x), np.array(c.z)))))
    blk = fuse(parts)
    cut = [ycyl(sx*RAIL_X, RAIL_Z, y_bk - 1, RAIL_Y1 + STROKE_B, RAIL_D + 2*RAIL_CL) for sx in (-1, 1)]      # Schubrillen: hinten offen, vorn blind = Anschlag Fernlicht
    cut += [box(b[0], b[1], b[2], b[3], b[4], ZP + 1) for b in relief_boxes()]
    cut += [box(x0 - 5, x1 + 5, y_bk - 1, y_max + 5, Z_BLK, 1.0)]   # Oberkante unter der Taschendecke
    cut += [box(CAB_X - CAB_W/2, CAB_X + CAB_W/2, y_bk - 1, -19.0, CAB_Z, 1.0)]                      # Kabelnut: LED-Kabel über den Block in die Tasche
    cut += [ycyl(0, zc, y_bk - 1, y_bk + INSERT_L, INSERT_D)]                                          # M3-Einpressmutter für die Zugstange
    return blk.cut(fuse(cut))

FIN_RF, FIN_RB = float(os.environ.get('FIN_RF', 24)), float(os.environ.get('FIN_RB', 5))      # Kühlrippen „Hahnenkamm“: Radius oben vorn / oben hinten
def comb_fin(s, rf=None, rb=None):
    """Rippe in der Seitenansicht abrunden: vorn großer, hinten kleiner Radius (jede Rippe an ihren eigenen Enden)."""
    FIN_RF_, FIN_RB_ = rf or FIN_RF, rb or FIN_RB
    b = s.BoundingBox(); ya, yb, zt = b.ymin, b.ymax, b.zmax; x = b.xmin - 1; k = np.sqrt(0.5)
    P = lambda y, z: V(x, y, z)
    w = cq.Wire.assembleEdges([cq.Edge.makeLine(P(ya, b.zmin - 1), P(ya, zt - FIN_RB_)),
        cq.Edge.makeThreePointArc(P(ya, zt - FIN_RB_), P(ya + FIN_RB_*(1 - k), zt - FIN_RB_*(1 - k)), P(ya + FIN_RB_, zt)), cq.Edge.makeLine(P(ya + FIN_RB_, zt), P(yb - FIN_RF_, zt)),
        cq.Edge.makeThreePointArc(P(yb - FIN_RF_, zt), P(yb - FIN_RF_*(1 - k), zt - FIN_RF_*(1 - k)), P(yb, zt - FIN_RF_)), cq.Edge.makeLine(P(yb, zt - FIN_RF_), P(yb, b.zmin - 1)),
        cq.Edge.makeLine(P(yb, b.zmin - 1), P(ya, b.zmin - 1))])
    return s.intersect(prism(w, (b.xmax - b.xmin + 2, 0, 0)))

def build_heatsink(cs_w):
    log("Kühlkörper")
    tabw = wire_pts([(-TAB_X, yR, ZP), (TAB_X, yR, ZP), (TAB_X, 0, ZP), (-TAB_X, 0, ZP)])
    prof = fuse([prism(cs_w, (0, 0, 1)).translate(V(0, 0, ZP - FRAME_Z0)), prism(tabw, (0, 0, 1))])   # Grundriss als dünner Körper
    clip = box(-500, 500, yR, yF - FRONT_T, -500, 500)
    def ext(z0_, h): return fuse([prism(cs_w, (0, 0, h)).translate(V(0, 0, z0_ - FRAME_Z0)), prism(tabw, (0, 0, h)).translate(V(0, 0, z0_ - ZP))]).intersect(clip)
    base = ext(ZP, HS_BASE)
    hp = HS_FIN_T + HS_FIN_GAP; nh = int((2*(R + FRAME_W)) // hp); hx = (np.arange(nh) - (nh - 1)/2)*hp
    hcl = ext(ZP + HS_BASE - 0.5, HS_FIN_H + 1)
    fl = [box(x - HS_FIN_T/2, x + HS_FIN_T/2, -500, 500, ZP + HS_BASE - 0.5, ZP + HS_BASE + HS_FIN_H).intersect(hcl) for x in hx]
    vmax = max(s.Volume() for s in fl)
    comb = []
    for s in (s for s in fl if s.Volume() >= 0.6*vmax):
        b = s.BoundingBox(); hit = [(x, y) for x, y in tpos if b.xmin - 4.5 < x < b.xmax + 4.5]
        if not hit: comb.append(comb_fin(s)); continue
        # Rippe am Schraubenkopf ganz unterbrechen (sonst bleiben dünne Stege stehen), Teilstücke an der Lücke klein abrunden
        rest = s.cut(fuse([box(b.xmin - 1, b.xmax + 1, y - 5.0, y + 5.0, b.zmin - 1, b.zmax + 1) for _, y in hit]))
        for p in rest.Solids():
            q = p.BoundingBox()
            if q.ymax - q.ymin > 12: comb.append(comb_fin(p, FIN_RF if abs(q.ymax - b.ymax) < 0.1 and q.ymax - q.ymin > FIN_RF + FIN_RB + 1 else FIN_RB))
    hs = fuse([base] + comb)
    hs = hs.cut(fuse([zcyl(x, y, ZP - 1, ZP + HS_BASE + 1, 3.4) for x, y in tpos]))
    hs = hs.cut(fuse([zcyl(x, y, ZP + HS_BASE - 0.6, ZP + HS_BASE + HS_FIN_H + 1, 9.0) for x, y in tpos]))
    hs = hs.cut(fuse([zcyl(sx*HOLE_DX, EC_Y, ZP, ZP + 7, 2.5) for sx in (-1, 1)]))
    return hs                                                       # Unterseite plan: die Dichtnut sitzt im Reflektor

def build_front():
    glass = xz_prism(off_wire(xz_wire(D_pts(R, RZ), yF - GL_T), GL_OFF), yF - GL_T, yF)
    o = xz_prism(off_wire(xz_wire(D_pts(R, RZ), yF), FR_OUT), yF, yF + FR_T); i = xz_prism(off_wire(xz_wire(D_pts(R, RZ), yF - 1), FR_IN), yF - 1, yF + FR_T + 1)
    clamp = o.cut(i).intersect(box(-R - FRONT_W, R + FRONT_W, -500, 500, -RZ - FRONT_W, ZP + LIP_H))
    clamp = clamp.cut(fuse([ycyl(x, z, yF - 1, yF + FR_T + 1, 3.4) for x, z in fpos]))
    return glass, clamp

def build_led():
    e = EMIT_H
    board = box(BOARD_X[0], BOARD_X[1], EC_Y - BOARD_YB, EC_Y + BOARD_YF, e, e + BOARD_T).cut(fuse([zcyl(sx*HOLE_DX, EC_Y, e - 1, e + BOARD_T + 1, HOLE_D) for sx in (-1, 1)]))
    dam = box(-DAM_OUT[0]/2, DAM_OUT[0]/2, EC_Y - DAM_OUT[1]/2, EC_Y + DAM_OUT[1]/2, 0.0, e + 0.05).cut(box(-DAM_IN/2, DAM_IN/2, EC_Y - DAM_IN/2, EC_Y + DAM_IN/2, -1, e + 1))
    base = box(-DAM_IN/2 - 0.05, DAM_IN/2 + 0.05, EC_Y - DAM_IN/2 - 0.05, EC_Y + DAM_IN/2 + 0.05, 0.15, e + 0.05)
    dies = [box(-ARRAY/2 + i*1.4, -ARRAY/2 + i*1.4 + 1.2, EC_Y - ARRAY/2 + j*1.4, EC_Y - ARRAY/2 + j*1.4 + 1.2, 0.0, e) for i in range(6) for j in range(6)]
    conn = box(CONN_X[0], CONN_X[1], EC_Y + CONN_Y[0], EC_Y + CONN_Y[1], e - CONN_H, e + 0.05)
    pads = [box(a, b, EC_Y + c, EC_Y + dd, e - PAD_H, e + 0.05) for (a, b), (c, dd) in PADS]
    D_, hh = SCREW_HEAD; scr = [zcyl(sx*HOLE_DX, EC_Y, e - hh, e + 0.05, D_) for sx in (-1, 1)]
    return cq.Compound.makeCompound([board, dam, base, fuse(dies), conn] + pads + scr)    # Bezugsmodell: Einzelkörper, nicht verschmolzen

# ---------------- Deckel, Spacer, Normteile ----------------
GLAND = (0.0, -50.0); VENT = (0.0, -7.0); MSX = 11.0
def build_lid(H):
    yl = y_end - H                                    # Deckel-Innenfläche
    lid = box(LX0, LX1, yl - RW, yl, LZ0, LZ1)
    cut = [ycyl(sx*MSX, zc, yl - INSERT_L, yl + 0.1, INSERT_D) for sx in (-1, 1)]                       # Magnet: 2 × M3-Einschmelzmutter
    cut += [ycyl(x, z, yl - RW - 1, yl + 0.1, 3.4) for x, z in cpos]                                     # Deckelschrauben
    cut += [ycyl(0, zc, yl - RW - 1, yl + 1, 6.8), ycyl(GLAND[0], GLAND[1], yl - RW - 1, yl + 1, 6.8), ycyl(VENT[0], VENT[1], yl - RW - 1, yl + 1, 5.2)]   # M8 Mitte, M8 Kabel, M6 Druckausgleich
    return lid.cut(fuse(cut))
def build_spacer(H):
    ya = y_end - H
    sp = box(LX0, LX1, ya, y_end, LZ0, LZ1).cut(box(xi0, xi1, ya - 1, y_end + 1, zi0, zi1))
    sp = sp.cut(fuse([ycyl(x, z, ya - 1, y_end + 1, 3.4) for x, z in cpos]))
    return sp.cut(rect_groove(ya - 0.01, ya + GROOVE_D))           # Nut zur Deckelseite
def build_rails(): return fuse([ycyl(sx*RAIL_X, RAIL_Z, RAIL_Y0, RAIL_Y1, RAIL_D) for sx in (-1, 1)])
def build_magnet(H):
    yl = y_end - H
    return fuse([box(-SOL['w']/2, SOL['w']/2, yl, yl + SOL['l'], zc - SOL['h']/2, zc + SOL['h']/2), ycyl(0, zc, yl + SOL['l'], y_bk - 0.5, 3.0)])
def build_pullrod():
    return ycyl(0, zc, y_end - RW - 40, y_bk + INSERT_L - 0.5, 3.0)          # M3-Gewindestange, 40 mm hinten raus

if __name__ == '__main__':
    import pickle
    body, cs_w, fest = build_reflector(); log('Reflektor gültig', body.isValid(), 'Vol cm³', round(body.Volume()/1000, 2), 'Flächen', len(body.Faces()))
    blk = build_block(); log('Block gültig', blk.isValid(), 'Vol cm³', round(blk.Volume()/1000, 2), 'Flächen', len(blk.Faces()))
    hs = build_heatsink(cs_w); log('Kühlkörper gültig', hs.isValid(), 'Vol cm³', round(hs.Volume()/1000, 2), 'Flächen', len(hs.Faces()))
    glass, clamp = build_front(); led = build_led()
    parts = dict(reflektor_fest_ohne_block=fest, reflektor_koerper=body, facettenblock=blk, kuehlkoerper_alu=hs, frontscheibe_pc=glass, klemmrahmen_alu=clamp, led_2833_200W=led)
    for H in (0, 10, 20, 35):
        parts[f'deckel_H{H}'] = build_lid(H)
        if H: parts[f'spacer_{H}mm'] = build_spacer(H)
    parts['schlittenstangen'] = build_rails(); parts['hubmagnet_huelle_H35'] = build_magnet(35); parts['zugstange_M3'] = build_pullrod()
    meta = dict(yF=yF, yR=yR, y_end=y_end, y_bk=y_bk, x1=x1, rail=dict(D=RAIL_D, L=RAIL_L, x=RAIL_X, z=RAIL_Z, y1=RAIL_Y1, nut_ende=RAIL_Y1 + STROKE_B), zc=zc, x0=x0, z0=z0, y_min=y_min, y_max=y_max, cpos=cpos, tpos=tpos, fpos=fpos,
                LX=(LX0, LX1, LZ0, LZ1), inner=(xi0, xi1, zi0, zi1), GLAND=GLAND, VENT=VENT, MSX=MSX)
    for k, s in parts.items():
        if s.ShapeType() == 'Compound' and len(s.Solids()) == 1: s = s.Solids()[0]
        cq.exporters.export(cq.Workplane().add(s), f'{OUT}/{k}.step')
    json.dump(meta, open(f'{OUT}/meta.json', 'w'), indent=1, default=float)
    log('fertig:', ', '.join(parts))

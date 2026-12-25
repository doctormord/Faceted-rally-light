"""Zwei Presswerkzeuge für den Blecheinleger (Alu weich 0,1 mm) samt Schlitten und Reflektor mit Blechsitz – Variante neben v15b.
Werkzeug A (Schlitten): Rahmen mit Messern, Kern, Niederhalter, Stempel. Formen mit Kern auf 3-mm-Unterlagen, dann Unterlagen weg und Kern + Stempel durch den Rahmen drücken: Messer trennen.
Werkzeug B (Außenteil): Matrize mit Schacht, Niederhalter, Stempel mit Schacht, Schneidstempel mit Messern: formen, dann Slot ausstanzen.
Pressrichtung y. Aufruf: python3 step_build_pressblech.py [A] [B] [T]   (T = Lampenteile)
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
os.environ.setdefault('HS_FIN_H', '25'); os.environ.setdefault('REFL_H', '100'); os.environ.setdefault('TAB_X', '62.5')
import numpy as np
from scipy.interpolate import RectBivariateSpline
import step_build_v15b_step as S
from step_occ import *
from config import *
import blech_feld as BF

OUT = os.environ.get('OUT', os.path.join(ROOT, 'cad/variante_blecheinleger/step')); DXF = os.path.join(os.path.dirname(OUT), 'dxf')
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:5.1f} s]', *a, flush=True)

RAND, KRAGEN = 12.0, 14.0                   # Ziehrand, Schraubkragen
HUB = 3.0                                   # Trennhub
MESSER = 0.5                                # Messerdicke (Federstahl oder Edelstahl, lasergeschnitten)
SCHNITT_A, SCHNITT_B = -0.05, 0.25          # Schnittlinie gegen die Schlittenkontur: Schlittenblech knapp innen, Slot im Außenteil wie der Schacht
LUFT = 0.15                                 # Kern/Stempel gegen Messer, Schneidstempel im Schacht
SP_ST = 0.25                                # Stempel im Niederhalter
NH, UEBER = 12.0, 20.0                      # Niederhalter über der Rahmenschulter, Stempelüberstand
KAPPE_A, KAPPE_B = 34.0, 54.0
FEDER = dict(x=20.0, z=-50.0, d=8.5, t=12.0); T_LACK, SCHR = 0.10, 5.5

d = BF.design(); X0, X1, Z0, _ = BF.grenzen(d); Z1 = S.Z_BLK; y_bk = S.y_bk; g = 0.1; R, RZ = d.R, d.Rz

class Feld:
    def __init__(s, x, z, Y): s.x, s.z, s.Y = x, z, Y; s.sp = {}
    def spline(s, r):
        if r not in s.sp: s.sp[r] = RectBivariateSpline(s.x, s.z, BF.versatz(s.Y, g, r) if r else s.Y)
        return s.sp[r]
    def flaeche(s, r, xa, xb, za, zb, h):
        """C2-Fläche durch das um r versetzte Feld"""
        from OCP.TColgp import TColgp_Array2OfPnt; from OCP.gp import gp_Pnt; from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
        xs = np.linspace(xa, xb, int(round((xb - xa)/h)) + 1); zs = np.linspace(za, zb, int(round((zb - za)/h)) + 1); P = s.spline(r)(xs, zs); arr = TColgp_Array2OfPnt(1, len(xs), 1, len(zs))
        for i, a in enumerate(xs):
            for j, b in enumerate(zs): arr.SetValue(i + 1, j + 1, gp_Pnt(float(a), float(P[i, j]), float(b)))
        q = GeomAPI_PointsToBSplineSurface(); q.Interpolate(arr); return cq.Face(BRepBuilderAPI_MakeFace(q.Surface(), 1e-6).Face())
def teil(koerper, fc, oben):
    sp = BRepAlgoAPI_Splitter(); a = TopTools_ListOfShape(); a.Append(koerper.wrapped); t = TopTools_ListOfShape(); t.Append(fc.wrapped); sp.SetArguments(a); sp.SetTools(t); sp.Build()
    s = cq.Shape.cast(sp.Shape()).Solids(); assert len(s) == 2, len(s)
    s.sort(key=lambda q: q.BoundingBox().ymin + q.BoundingBox().ymax); return s[1] if oben else s[0]
SITZ, STEMP = -(BF.T_BLECH + BF.T_KLEB), BF.T_FOLIE
def blk(o, ya, yb, unten=0.0): return box(X0 - o, X1 + o, ya, yb, Z0 - o, Z1 + o)            # Prisma mit Schlittenkontur + o
def D_prisma(o, ya, yb): return S.ell_cyl(R + o, RZ + o, ya, yb).intersect(box(-R - o - 1, R + o + 1, ya - 1, yb + 1, -RZ - o - 1, 0.0 + max(o, 0)))
def loecher(pos, ya, yb): return fuse([ycyl(a, b, ya, yb, SCHR) for a, b in pos])
def ausgabe(parts):
    os.makedirs(OUT, exist_ok=True)
    for n, s in parts.items():
        s = s.Solids()[0] if len(s.Solids()) == 1 else s; cq.exporters.export(cq.Workplane().add(s), f'{OUT}/{n}.step'); b = s.BoundingBox()
        log(f'{n:20s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:6.1f} cm³  {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm')

def messer_dxf(name, F, o, r, tief, zacken):
    """Vier flache Messer an der Schlittenkontur + o; Oberkante folgt der Fläche (A) bzw. Unterkante mit Sägezähnen (B)."""
    import ezdxf
    os.makedirs(DXF, exist_ok=True); doc = ezdxf.new(units=4); m = doc.modelspace(); oy = 0.0; sp = F.spline(r)
    for nm, a0, a1, f in (('links/rechts (2x)', Z0 - o, Z1 + o, lambda u: sp(X1 + o, u)[0]), ('unten', X0 - o, X1 + o, lambda u: sp(u, Z0 - o)[:, 0]), ('oben', X0 - o, X1 + o, lambda u: sp(u, Z1 + o)[:, 0])):
        for k in range(2 if '2x' in nm else 1):
            u = np.linspace(a0, a1, int((a1 - a0)/0.1) + 1); y = f(u)
            if zacken: y = y + 0.75*(1 - np.abs(((u - a0)/3.0) % 1 - 0.5)*4); grund = y.max() + tief
            else: grund = y.min() - tief
            P = [(a - a0, b - min(grund, y.min()) + oy) for a, b in zip(u, y)]; gy = grund - min(grund, y.min()) + oy
            m.add_lwpolyline(P + [(a1 - a0, gy), (0, gy)], close=True); oy += np.ptp(np.r_[y, grund]) + 5
    doc.saveas(f'{DXF}/{name}.dxf')

def bau_A():
    x, z, Y = BF.feld(d, g=g, ext=RAND + KRAGEN + 3, bereich='block'); F = Feld(x, z, Y); log('A: Feld')
    ax0, ax1, az0, az1 = X0 - RAND - KRAGEN, X1 + RAND + KRAGEN, Z0 - RAND - KRAGEN, Z1 + RAND + KRAGEN; yb = y_bk - HUB     # Rahmen steht unten HUB tiefer als der Kern
    pos = [(s*(ax1 - 7), q) for s in (-1, 1) for q in (az0 + 7, (az0 + az1)/2, az1 - 7)] + [(0, az0 + 7), (0, az1 - 7)]
    ganz = box(ax0, ax1, yb, 140, az0, az1); schl = lambda k: box(ax0, ax1, yb - 1, k, az0, az1); lo = loecher(pos, yb - 1, 150)
    rahmen = teil(ganz, F.flaeche(SITZ, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, .6), False).intersect(schl(KAPPE_A)).cut(blk(SCHNITT_A + MESSER, yb - 1, 90)).cut(lo); log('A: Rahmen')
    auf = teil(ganz, F.flaeche(STEMP, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, .6), False).intersect(schl(KAPPE_A + STEMP - SITZ)); yt = KAPPE_A + NH
    nh = box(ax0, ax1, yb, yt, az0, az1).cut(auf).cut(blk(SCHNITT_A - LUFT + SP_ST, yb - 1, 90)).cut(lo); log('A: Niederhalter')
    k = SCHNITT_A - LUFT; fl = lambda r: F.flaeche(r, X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, .35)
    kern = teil(blk(k, y_bk, 60), fl(SITZ), False); st = teil(blk(k, y_bk, yt + UEBER), fl(STEMP), True)
    st = st.cut(fuse([ycyl(s*25, S.zc, yt + UEBER - INSERT_L, yt + UEBER + 1, INSERT_D) for s in (-1, 1)])); log('A: Kern, Stempel')
    # Messer als Körper (für Ansicht und Prüfung)
    ring = blk(SCHNITT_A + MESSER, y_bk, 60).cut(blk(SCHNITT_A, y_bk - 1, 61)); mes = teil(ring, F.flaeche(SITZ, X0 - 2, X1 + 2, Z0 - 2, Z1 + 2, .35), False)
    messer_dxf('messer_A_0.5mm', F, SCHNITT_A, SITZ, 12.0, False)
    ausgabe(dict(a_rahmen=rahmen, a_niederhalter=nh, a_kern=kern, a_stempel=st, a_messer=mes))

def bau_B():
    x, z, Y = BF.feld(d, g=g, ext=RAND + KRAGEN + 3); F = Feld(x, z, Y); log('B: Feld')
    ax0, ax1, az0, az1 = -R - RAND - KRAGEN, R + RAND + KRAGEN, -RZ - RAND - KRAGEN, RAND + KRAGEN; yb = -36.0; h = .5
    pos = [(s*(ax1 - 7), q) for s in (-1, 1) for q in (-45, az1 - 7)] + [(s*62, az0 + 10) for s in (-1, 1)] + [(0, az0 + 7), (0, az1 - 7)]
    ganz = box(ax0, ax1, yb, 190, az0, az1); schl = lambda k: box(ax0, ax1, yb - 1, k, az0, az1); lo = loecher(pos, yb - 1, 200)
    mat = teil(ganz, F.flaeche(SITZ, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, h), False).intersect(schl(KAPPE_B)).cut(blk(SCHNITT_B + LUFT, yb - 1, 90)).cut(lo); log('B: Matrize')
    auf = teil(ganz, F.flaeche(STEMP, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, h), False); yt = KAPPE_B + NH
    nh = box(ax0, ax1, yb, yt, az0, az1).cut(auf.intersect(schl(KAPPE_B + STEMP - SITZ))).cut(D_prisma(SP_ST, yb - 1, 90)).cut(lo); log('B: Niederhalter')
    st = D_prisma(-0.1, yb, yt + UEBER).cut(auf).cut(blk(SCHNITT_B + LUFT, yb - 1, 150)).cut(box(X0 - SCHNITT_B - LUFT, X1 + SCHNITT_B + LUFT, yb - 1, 150, -10, 2))      # oben offen, sonst bliebe ein 0,6-mm-Steg
    st = max(st.Solids(), key=lambda s: s.Volume()); st = st.cut(fuse([ycyl(s*54, -12, yt + UEBER - INSERT_L, yt + UEBER + 1, INSERT_D) for s in (-1, 1)])); log('B: Stempel')
    # Schneidstempel: glatter Klotz, Messer rundum außen bündig; endet geformt 1 mm über dem Blech, fährt dann HUB + 2 mm durch
    P = F.spline(0.0); top = yt + UEBER + 15.0; klotz = blk(SCHNITT_B - MESSER, yb, top); sf = teil(klotz, F.flaeche(5.0, X0 - 2, X1 + 2, Z0 - 2, Z1 + 2, .6), True)
    ring = blk(SCHNITT_B, yb, top).cut(blk(SCHNITT_B - MESSER, yb - 1, top + 1)); mes = teil(ring, F.flaeche(1.0, X0 - 2, X1 + 2, Z0 - 2, Z1 + 2, .35), True).intersect(box(-99, 99, yb, float(P(np.linspace(X0, X1, 50), np.linspace(Z0, Z1, 50)).max()) + 14, -99, 9))
    kopf = blk(SCHNITT_B, float(P(np.linspace(X0, X1, 50), np.linspace(Z0, Z1, 50)).max()) + 14, top)
    messer_dxf('messer_B_0.5mm', F, SCHNITT_B, 1.0, 12.0, True)
    ausgabe(dict(b_matrize=mat, b_niederhalter=nh, b_stempel=st, b_schneidstempel=fuse([sf, kopf]), b_messer=mes))

def bau_T():
    x, z, Y = BF.feld(d, g=g, ext=6.0); F = Feld(x, z, Y); log('Lampenteile: Feld')
    ymax = float(Y.max()); parts = {}
    cut = [ycyl(sx*S.RAIL_X, S.RAIL_Z, y_bk - 1, S.RAIL_Y1 + S.STROKE_B, S.RAIL_D + 2*S.RAIL_CL) for sx in (-1, 1)]
    cut += [box(b[0], b[1], b[2], b[3], b[4], ZP + 1) for b in relief_boxes()]
    cut += [box(S.CAB_X - S.CAB_W/2, S.CAB_X + S.CAB_W/2, y_bk - 1, -19.0, S.CAB_Z, 1.0), ycyl(0, S.zc, y_bk - 1, y_bk + INSERT_L, INSERT_D)]
    cut += [ycyl(sx*FEDER['x'], FEDER['z'], y_bk - 1, y_bk + FEDER['t'], FEDER['d']) for sx in (-1, 1)]; cut = fuse(cut)
    for n, r in (('schlitten_blech', SITZ), ('schlitten_lack', -T_LACK)): parts[n] = teil(blk(0, y_bk, ymax + 5), F.flaeche(r, X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, .35), False).cut(cut)
    log('Schlitten'); sp = F.spline(SITZ)
    # Reflektor aus dem v15b-Bau, nur Facettenfläche und Streifen über z = 0 ersetzt; Ausgang der Kavität wie dort
    def cav(y_cap, need): return [teil(box(-R - 1, R + 1, -60, y_cap, -RZ - 1, 0.0), F.flaeche(SITZ, -R - 2, R + 2, -RZ - 2, 1.0, .4), True)], 0.0
    def strip(y_cap, zbot, ztop):
        xx = np.linspace(-R - .1, R + .1, 400); yy = sp(xx, 0.0)[:, 0] - 0.1; P = [V(a, b, 0) for a, b in zip(xx, yy)]
        w = cq.Wire.assembleEdges([cq.Edge.makeSpline(P), cq.Edge.makeLine(P[-1], V(P[-1].x, y_cap, 0)), cq.Edge.makeLine(V(P[-1].x, y_cap, 0), V(P[0].x, y_cap, 0)), cq.Edge.makeLine(V(P[0].x, y_cap, 0), P[0])])
        return [prism(w, (0, 0, ztop - zbot)).translate(V(0, 0, zbot))]
    S.cav_cells, S.strip_cells = cav, strip; xs, zs = np.linspace(X0, X1, 300), np.linspace(Z0, 0, 200); S.y_max = max(S.y_max, float(sp(xs, zs).max()))
    body, _, fest = S.build_reflector(); parts['reflektor_blech'], parts['reflektor_fest_blech'] = body, fest
    ausgabe(parts)

if __name__ == '__main__':
    for k in (sys.argv[1:] or ['A', 'B', 'T']): {'A': bau_A, 'B': bau_B, 'T': bau_T}[k]()

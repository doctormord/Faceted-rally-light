"""Presswerkzeug und Schlitten für einen durchgehenden Blecheinleger (Alu weich 0,1 mm) – Variante neben v15b, ändert v15b nicht.
Teile: Schlitten (= Matrizenkern), Matrizenrahmen, Niederhalter, Stempel; dazu der gleiche Schlitten zum Beschichten (Lack oder PVD).
Zuschnitt des Blechs: blech_zuschnitt.py.
Alle Flächen kommen aus blech_feld.feld(). Pressrichtung = y. Rahmen und Schlitten stehen beide auf der Pressplatte (y = y_bk).
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
os.environ.setdefault('HS_FIN_H', '25'); os.environ.setdefault('REFL_H', '100'); os.environ.setdefault('TAB_X', '62.5')
import numpy as np
from scipy.interpolate import RectBivariateSpline
import step_build_v15b_step as S          # Grundmaße des Schlittens (Rillen, Kabelnut, Mutter) unverändert übernehmen
from step_occ import *
from config import *
import blech_feld as BF

OUT = os.environ.get('OUT', os.path.join(ROOT, 'cad/variante_blecheinleger/step')); os.makedirs(OUT, exist_ok=True)
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:5.1f} s]', *a, flush=True)

EXT, KRAGEN = 14.0, 12.0                    # Ziehrand um den Block, Schraubkragen außen
SP_RAHMEN, SP_STEMPEL = 0.15, 0.25          # Spiel Schlitten/Rahmentasche, Stempel/Niederhalter je Seite
Y_KAPPE, NH_DICKE, UEBER = 34.0, 12.0, 20.0 # Schulter des Rahmens, Niederhalter darüber, Überstand des Stempels im geschlossenen Zustand
FEDER = dict(x=20.0, z=-50.0, d=8.5, t=12.0) # zwei Druckfedern am Deckel drücken den Schlitten spielfrei
T_LACK = 0.10                               # Schichtdicke Füller + Schwarz + Chrom, um die der Lack-Schlitten zurückgesetzt ist
SCHR = 5.5                                  # Durchgang M5

d = BF.design(); X0, X1, Z0, Z1 = BF.grenzen(d); y_bk = S.y_bk
g = 0.1; x, z, Yf = BF.feld(d, g=g, ext=EXT + KRAGEN + 2, y_kappe=None)
def flaeche(Y, xa, xb, za, zb, h):
    """C2-Fläche durch das Feld, Stützweite h"""
    from OCP.TColgp import TColgp_Array2OfPnt; from OCP.gp import gp_Pnt; from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    sp = RectBivariateSpline(x, z, Y, kx=3, ky=3); xs = np.linspace(xa, xb, int(round((xb - xa)/h)) + 1); zs = np.linspace(za, zb, int(round((zb - za)/h)) + 1); P = sp(xs, zs)
    arr = TColgp_Array2OfPnt(1, len(xs), 1, len(zs))
    for i, a in enumerate(xs):
        for j, b in enumerate(zs): arr.SetValue(i + 1, j + 1, gp_Pnt(float(a), float(P[i, j]), float(b)))
    q = GeomAPI_PointsToBSplineSurface(); q.Interpolate(arr); srf = q.Surface()
    return cq.Face(BRepBuilderAPI_MakeFace(srf, 1e-6).Face())
def teil(koerper, fc, oben):
    """Körper mit der Fläche teilen; oben = True: Seite mit großem y behalten"""
    sp = BRepAlgoAPI_Splitter(); a = TopTools_ListOfShape(); a.Append(koerper.wrapped); t = TopTools_ListOfShape(); t.Append(fc.wrapped); sp.SetArguments(a); sp.SetTools(t); sp.Build()
    s = cq.Shape.cast(sp.Shape()).Solids(); assert len(s) == 2, len(s)
    s.sort(key=lambda q: q.BoundingBox().ymax if not oben else q.BoundingBox().ymin); return s[1] if oben else s[0]

if __name__ == '__main__':
    SITZ = BF.versatz(Yf, g, -(BF.T_BLECH + BF.T_KLEB)); STEMP = BF.versatz(Yf, g, BF.T_FOLIE); log('Felder')
    parts = {}
    # --- Schlitten: Facettenfläche um Blech + Klebefuge zurückgesetzt, Mechanik wie v15b ---
    ymax = float(Yf[(x >= X0) & (x <= X1)][:, (z >= Z0) & (z <= Z1)].max())
    roh = [(n, teil(box(X0, X1, y_bk, ymax + 5, Z0, Z1), flaeche(F, X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, 0.35), False)) for n, F in (('schlitten_blech', SITZ), ('schlitten_lack', BF.versatz(Yf, g, -T_LACK)))]; log('Schlittenflächen')
    cut = [ycyl(sx*S.RAIL_X, S.RAIL_Z, y_bk - 1, S.RAIL_Y1 + S.STROKE_B, S.RAIL_D + 2*S.RAIL_CL) for sx in (-1, 1)]
    cut += [box(b[0], b[1], b[2], b[3], b[4], ZP + 1) for b in relief_boxes()] + [box(X0 - 5, X1 + 5, y_bk - 1, ymax + 6, S.Z_BLK, 1.0)]
    cut += [box(S.CAB_X - S.CAB_W/2, S.CAB_X + S.CAB_W/2, y_bk - 1, -19.0, S.CAB_Z, 1.0), ycyl(0, S.zc, y_bk - 1, y_bk + INSERT_L, INSERT_D)]
    cut += [ycyl(sx*FEDER['x'], FEDER['z'], y_bk - 1, y_bk + FEDER['t'], FEDER['d']) for sx in (-1, 1)]
    for n, blk in roh: parts[n] = blk.cut(fuse(cut))
    log('Schlitten')
    # --- Rahmen: Ziehrand um den Schlitten, Tasche durchgehend, Oberkante Tasche bis Z_BLK ---
    ax0, ax1, az0, az1 = X0 - EXT - KRAGEN, X1 + EXT + KRAGEN, Z0 - EXT - KRAGEN, S.Z_BLK + EXT + KRAGEN
    nf = flaeche(SITZ, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, 0.6)
    rahmen = teil(box(ax0, ax1, y_bk, 120, az0, az1), nf, False).intersect(box(ax0, ax1, y_bk - 1, Y_KAPPE, az0, az1))
    rahmen = rahmen.cut(box(X0 - SP_RAHMEN, X1 + SP_RAHMEN, y_bk - 1, 60, Z0 - SP_RAHMEN, S.Z_BLK + SP_RAHMEN)); log('Rahmen')
    y_top = Y_KAPPE + NH_DICKE
    nfs = flaeche(STEMP, ax0 - 1, ax1 + 1, az0 - 1, az1 + 1, 0.6)
    voll = box(ax0, ax1, y_bk, y_top, az0, az1)
    # Niederhalter = alles über Rahmenfläche bzw. Schulter bis y_top
    unten = teil(box(ax0, ax1, y_bk, 120, az0, az1), nfs, False).intersect(box(ax0, ax1, y_bk - 1, Y_KAPPE + BF.T_BLECH + BF.T_KLEB + BF.T_FOLIE, az0, az1))
    nh = voll.cut(unten).cut(box(X0 - SP_STEMPEL, X1 + SP_STEMPEL, y_bk - 1, 80, Z0 - SP_STEMPEL, S.Z_BLK + SP_STEMPEL))
    sx, zm = X1 + EXT + KRAGEN/2, (az0 + az1)/2
    pos = [(s*sx, q) for s in (-1, 1) for q in (az0 + 7, zm, az1 - 7)] + [(0, az0 + 6), (0, az1 - 6)]
    lo = fuse([ycyl(a, b, y_bk - 1, 80, SCHR) for a, b in pos]); rahmen, nh = rahmen.cut(lo), nh.cut(lo); log('Niederhalter')
    st = teil(box(X0, X1, y_bk, y_top + UEBER, Z0, S.Z_BLK), flaeche(STEMP, X0 - 1, X1 + 1, Z0 - 1, Z1 + 1, 0.35), True)
    st = st.cut(fuse([ycyl(s*25, S.zc, y_top + UEBER - INSERT_L, y_top + UEBER + 1, INSERT_D) for s in (-1, 1)])); log('Stempel')     # 2 × M3-Einschmelzmutter als Abziehgriff
    parts.update(matrizenrahmen=rahmen, niederhalter=nh, stempel=st)
    for n, s in parts.items():
        s = s.Solids()[0] if len(s.Solids()) == 1 else s
        cq.exporters.export(cq.Workplane().add(s), f'{OUT}/{n}.step'); b = s.BoundingBox()
        log(f'{n:18s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:.1f} cm³  {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm')
    json.dump(dict(y_bk=y_bk, y_top=y_top, X=(X0, X1), Z=(Z0, S.Z_BLK), ext=EXT, schrauben=pos, ymax=ymax), open(f'{OUT}/meta.json', 'w'), indent=1, default=float)

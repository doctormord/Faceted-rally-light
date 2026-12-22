"""Dicht- und Formprüfung der Reflektoren (Fehler vom 2026-12-22): Dichtnut in der Deckelebene, Frontlippe ohne Spalt,
offene Lichtöffnung, plane Rückseite des Einteilers, plane Kühlkörper-Unterseite, Kabelweg. Aufruf: OUT=… FEST=… python3 step_check_dicht.py"""
import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)
from step_build_v15b_step import *
from OCP.BRepCheck import BRepCheck_Analyzer
STEP = _o.environ.get('OUT', _o.path.join(ROOT, 'cad/v15b/step')); FEST = _o.environ.get('FEST', _o.path.join(ROOT, 'cad/v15b_fest/reflektor_fest_ohne_block.step'))
L = lambda p: cq.importers.importStep(p).val()
frac = lambda probe, part: round(probe.intersect(part).Volume()/probe.Volume(), 4)        # Anteil des Prüfkörpers, der im Teil liegt
bad = 0
def ck(name, val, soll, tol=0.002):
    global bad; ok = abs(val - soll) <= tol; bad += not ok; print(f"  {'ok    ' if ok else 'FEHLER'} {name}: {val} (Soll {soll})")
hs = L(f'{STEP}/kuehlkoerper_alu.step'); blk = L(f'{STEP}/facettenblock.step')
_, inner = seal_ring(0, 1)
def band(a, b, z0_, z1_):
    w = xy_wire(np.asarray(inner.exterior.coords)[:-1], z0_)
    return prism(off_wire(w, b), (0, 0, z1_ - z0_)).cut(prism(off_wire(w, a), (0, 0, z1_ - z0_)))
gi, ga = GROOVE_C - GROOVE_W/2, GROOVE_C + GROOVE_W/2; zg = ZP - GROOVE_D
front = box(-R + 1, R - 1, yF - FRONT_T + 0.1, yF - GL_T - FG_D - 0.1, 0.1, ZP + 1.9)
light = split_keep(box(-R + 6, R - 6, -30, yF - FRONT_CLOSE - 0.5, -0.9, ZP - 0.1), paraboloid_face(1/(4*f), f - 3.0, -R, R, -5, 5), lambda c: c.y > 0)   # freier Raum 3 mm vor den Facetten
for n, p in (('Reflektor mit Tasche', f'{STEP}/reflektor_koerper.step'), ('Einteiler', FEST)):
    b = L(p); print(n); ck('gültig, ein Körper, eine Hülle', int(BRepCheck_Analyzer(b.wrapped).IsValid() and len(b.Solids()) == 1 and len(b.Shells()) == 1), 1)
    ck('Dichtnut frei', frac(band(gi + 0.02, ga - 0.02, zg + 0.02, ZP - 0.02), b), 0)
    ck('Nutwand innen 1,2 mm', frac(band(gi - 1.2, gi - 0.02, zg, ZP - 0.02), b), 1); ck('Nutwand außen 1,2 mm', frac(band(ga + 0.02, ga + 1.2, zg, ZP - 0.02), b), 1)
    ck('Nutgrund 1,45 mm', frac(band(gi, ga, zg - 1.45, zg - 0.02), b), 1)
    ck('Frontlippe geschlossen (kein Spalt zur Scheibennut)', frac(front, b), 1); ck('Lichtöffnung frei', frac(light, b), 0)
    # ebene Flächen ohne Dicke (Membran): Fläche in der Öffnung bei z = 0
    ck('Membranflächen in der Öffnung', sum(1 for q in b.Faces() if q.geomType() == 'PLANE' and abs(q.normalAt().z) > 0.99 and abs(q.Center().z) < 0.3 and q.Area() > 30 and q.BoundingBox().ymin > yR + 5 and q.BoundingBox().ymin < 10 and q.BoundingBox().ymax > 10), 0)
    if n == 'Einteiler':
        ck('Rückseite: tiefster Punkt minus Ebene Kühlkörper-Rückseite [mm]', round(b.BoundingBox().ymin - yR, 3), 0, 0.01)
        ck('Rückwand plan geschlossen bis auf M8-Bohrung', frac(box(-TAB_X + 0.1, TAB_X - 0.1, yR + 0.02, yR + 1, FRAME_Z0 + 0.1, ZP - 0.1).cut(ycyl(CAB_X, -5.0, yR - 1, yR + 2, 6.9)), b), 1)
        ck('Kabelweg Ø4 von hinten bis vor die Facetten frei', frac(fuse([ycyl(CAB_X, -3.7, yR, yR + 14.5, 2.4), ycyl(CAB_X, -3.7, yR + 13, -20.0, 2.4)]), b), 0)
    else:
        for dy, nm in ((0, 'Abblend'), (-STROKE_B, 'Fern')):
            m_ = blk.translate(V(0, dy, 0)); ck(f'Block {nm} ohne Überschneidung [mm³]', round(m_.intersect(b).Volume(), 3), 0)
            cab = ycyl(CAB_X, -3.0, y_bk - 8, -20.0, 3.8); ck(f'Kabelweg Ø3,8 {nm} frei [mm³]', round(cab.intersect(m_).Volume() + cab.intersect(b).Volume(), 3), 0)
print('Kühlkörper'); ck('Unterseite über der Schnur plan', frac(band(gi - 1.2, ga + 1.2, ZP + 0.02, ZP + 2), hs), 1)
ck('ebene Unterseiten (Anzahl Flächen)', sum(1 for q in hs.Faces() if q.geomType() == 'PLANE' and q.normalAt().z < -0.99 and q.Area() > 20), 1)
print('Ergebnis:', 'alles in Ordnung' if not bad else f'{bad} Fehler'); _s.exit(bool(bad))

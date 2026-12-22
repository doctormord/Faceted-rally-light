"""Prüfung der STEP-Teile: Gültigkeit, Abgleich mit dem bisherigen v15b-Netz, Zusammenbau je Spacerhöhe,
Hub, Dichtnuten, Schraubenlängen, Druckbarkeit."""
import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)

import os, sys, json, glob
import numpy as np, cadquery as cq, trimesh, manifold3d as m3

from config import *
OUT = os.environ.get('OUT', _o.path.join(ROOT, 'cad/v15b/step'))
M = json.load(open(f'{OUT}/meta.json'))
from OCP.BRepCheck import BRepCheck_Analyzer
def load(n): return cq.importers.importStep(f'{OUT}/{n}.step').val()
def vol(a, b):
    try: return round(a.intersect(b).Volume(), 3)
    except Exception: return float('nan')
def tomesh(s, tol=0.02):
    cq.exporters.export(s, '/tmp/_t.stl', tolerance=tol, angularTolerance=0.1); return trimesh.load('/tmp/_t.stl')
res = {}
print("=== 1. Gültigkeit (wieder eingelesen) ===")
P = {}
for fn in sorted(glob.glob(f'{OUT}/*.step')):
    n = os.path.basename(fn)[:-5]; s = cq.importers.importStep(fn); P[n] = s.val()
    sol = s.solids().vals()
    ok = BRepCheck_Analyzer(P[n].wrapped).IsValid()
    print(f"{n:28s} Körper {len(sol)}  gültig {ok}  Flächen {len(P[n].Faces()):5d}  Vol {P[n].Volume()/1000:8.2f} cm³  Datei {os.path.getsize(fn)/1e6:5.1f} MB")
    res[n] = dict(valid=ok, solids=len(sol), faces=len(P[n].Faces()), vol_cm3=round(P[n].Volume()/1000, 3))

print("\n=== 2. Abgleich mit dem bisherigen v15b-Netz (außerhalb der geänderten Tasche) ===")
def mf(tm): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
def mbox(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
LX0, LX1, LZ0, LZ1 = M['LX']
mask = mbox(LX0 - 3, LX1 + 3, -200, -24.3, LZ0 - 3, LZ1 + 3)            # Taschenbereich (bewusst geändert)
for n, old in (('reflektor_koerper', 'reflektor_koerper_design.stl'), ('facettenblock', 'facettenblock_design.stl'), ('kuehlkoerper_alu', 'kuehlkoerper_alu_design.stl'),
               ('klemmrahmen_alu', 'klemmrahmen_alu_design.stl'), ('frontscheibe_pc', 'frontscheibe_pc_design.stl'), ('led_2833_200W', 'led_2833_200W_design.stl')):
    ta = tomesh(P[n]) if n != 'led_2833_200W' else None
    if ta is None or not ta.is_watertight: print(f"{n:22s} (übersprungen: Netz nicht dicht)"); continue
    a = mf(ta); b = mf(trimesh.load(_o.path.join(ROOT, 'cad/archive_v15b_tiefe_tasche/stl', old)))
    if n == 'reflektor_koerper': a, b = a - mask, b - mask
    plus, minus = (a - b).volume()/1000, (b - a).volume()/1000
    print(f"{n:22s} neu {a.volume()/1000:8.2f} cm³  alt {b.volume()/1000:8.2f} cm³  nur neu {plus:6.2f}  nur alt {minus:6.2f} cm³")
    res[f'abgleich_{n}'] = (round(plus, 2), round(minus, 2))

print("\n=== 3. Zusammenbau je Spacerhöhe ===")
body, blk, hs, led = P['reflektor_koerper'], P['facettenblock'], P['kuehlkoerper_alu'], P['led_2833_200W']
glass, clamp, rails = P['frontscheibe_pc'], P['klemmrahmen_alu'], P['schlittenstangen']
blkF = blk.translate(cq.Vector(0, -6, 0))
ck = {}
ck['Block∩Reflektor Abblend/Fern'] = (vol(blk, body), vol(blkF, body))
ck['Block∩LED / ∩Kühlkörper / ∩Scheibe'] = (vol(blk, led), vol(blk, hs), vol(blk, glass))
ck['Reflektor∩Kühlkörper / ∩LED / ∩Scheibe / ∩Klemmrahmen'] = (vol(body, hs), vol(body, led), vol(body, glass), vol(body, clamp))
ck['Kühlkörper∩LED'] = vol(hs, led)
ck['Stangen∩Reflektor, ∩Block Abblend/Fern'] = (vol(rails, body), vol(rails, blk), vol(rails, blkF))
def mind(a, b):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    dd = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); dd.Perform(); return round(dd.Value(), 2)
ck['Spalt Block↔Reflektor Abblend / Fern'] = (mind(blk, body), mind(blkF, body))
ck['Anschlag Fern: Überschneidung Stange∩Block bei 6,0 / 6,2 mm Hub (0 / > 0 = schlägt an)'] = (vol(rails, blkF), vol(rails, blk.translate(cq.Vector(0, -6.2, 0))))
ck['Einbau von vorn: größte Überschneidung Block∩(Reflektor+Stangen) auf 100 mm Weg'] = max(vol(blk.translate(cq.Vector(0, s_, 0)), body) + vol(blk.translate(cq.Vector(0, s_, 0)), rails) for s_ in (0, 2, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100))
for H in (0, 10, 20, 35):
    lid = P[f'deckel_H{H}']; sp = P.get(f'spacer_{H}mm')
    row = {}
    row['Deckel∩Reflektor'] = vol(lid, body)
    if sp is not None: row['Spacer∩Reflektor / ∩Deckel'] = (vol(sp, body), vol(sp, lid))
    row['Stangen∩Deckel / ∩Spacer'] = (vol(rails, lid), vol(rails, sp) if sp is not None else 0.0)
    row['Spalt Block-Rücken↔Deckel Fern'] = mind(blkF, lid)
    if H == 35:
        mg = P['hubmagnet_huelle_H35']
        row['Magnet∩Block Abblend/Fern / ∩Reflektor / ∩Spacer'] = (vol(mg.Solids()[0] if mg.Solids() else mg, blk), vol(mg, blkF), vol(mg, body), vol(mg, P['spacer_35mm']))
        row['Luft Magnet↔Block Fern'] = mind(mg.Solids()[0], blkF) if len(mg.Solids()) else None
    ck[f'H{H}'] = row
pr = P['zugstange_M3']
ck['Zugstange∩Reflektor / ∩Deckel H0 (Bohrung M8-Verschraubung)'] = (vol(pr, body), vol(pr, P['deckel_H0']))
for k, v in ck.items(): print(f"{k}: {v}")
res['zusammenbau'] = ck

print("\n=== 4. Schlittenführung ===")
r_ = M['rail']; yb = M['y_bk']
print(f"Stange Ø{r_['D']} × {r_['L']} mm bei x ±{r_['x']:.2f}, z {r_['z']}, y {r_['y1'] - r_['L']:.2f} … {r_['y1']:.2f}")
tm = rails.intersect(cq.Solid.makeBox(2*(M['x1'] + 0.25), 200, 200, cq.Vector(-(M['x1'] + 0.25), -100, -100)))
seg = tm.Volume()/2/r_['L']; print(f"frei im Schacht: {seg/(np.pi*r_['D']**2/4)*100:.0f} % des Querschnitts, {M['x1'] + 0.25 - r_['x'] + r_['D']/2:.2f} mm = {(M['x1'] + 0.25 - r_['x'] + r_['D']/2)/r_['D']*100:.0f} % des Durchmessers")
print(f"Führungslänge Abblend {r_['y1'] - yb:.1f} mm  Fern {r_['y1'] - yb + 6:.1f} mm")
g = cq.Solid.makeCylinder(r_['D']/2 + 0.1, 200, cq.Vector(r_['x'], r_['nut_ende'], r_['z']), cq.Vector(0, 1, 0)).intersect(blk)
print(f"Material im Block zwischen Rillenende und Facette (Rillenquerschnitt): kürzeste Stelle ~{min(cq.Solid.makeCylinder(0.05, 200, cq.Vector(xx, r_['nut_ende'], r_['z'] + zz), cq.Vector(0, 1, 0)).intersect(blk).Volume()/(np.pi*0.05**2) for xx, zz in ((M['x1'] - 0.1, -1.5), (M['x1'] - 0.1, 0), (M['x1'] - 0.1, 1.5), (M['x1'] - 1.8, 0), (M['x1'] - 1, -1.8))):.1f} mm")
bed = cq.Solid.makeCylinder(r_['D']/2 + 2.0, r_['L'] + 2, cq.Vector(r_['x'], r_['y1'] - r_['L'], r_['z']), cq.Vector(0, 1, 0)).cut(cq.Solid.makeCylinder(r_['D']/2 + 0.06, r_['L'], cq.Vector(r_['x'], r_['y1'] - r_['L'], r_['z']), cq.Vector(0, 1, 0))).intersect(cq.Solid.makeBox(50, 200, 200, cq.Vector(M['x1'] + 0.26, -100, -100)))
print(f"Wand um das Stangenbett 2 mm rundum im ASA: {bed.intersect(body).Volume()/bed.Volume()*100:.1f} % gefüllt")

print("\n=== 5. Dichtnuten (geschlossene Ringe?) ===")
def ring_count(s, y):
    sec = s.intersect(cq.Solid.makeBox(1000, 0.02, 1000, cq.Vector(-500, y - 0.01, -500)))
    return len(sec.Faces())
yE = M['y_end']
def groove_closed(part, y_face, sign):
    # Schnitt in halber Nuttiefe: Material bildet 2 getrennte Bereiche (innen/außen), wenn die Nut geschlossen umläuft
    yy = y_face + sign*0.9
    sl = part.intersect(cq.Solid.makeBox(1000, 0.05, 1000, cq.Vector(-500, yy - 0.025, -500)))
    return len(sl.Solids())
print("Taschenrand (Reflektor): Materialbereiche in Nuttiefe", groove_closed(body.intersect(cq.Solid.makeBox(LX1 - LX0 + 2, 5, LZ1 - LZ0 + 2, cq.Vector(LX0 - 1, yE - 1, LZ0 - 1))), yE, +1))
for H in (10, 20, 35):
    print(f"Spacer {H} mm: Materialbereiche in Nuttiefe", groove_closed(P[f'spacer_{H}mm'], yE - H, +1))

print("\n=== 6. Deckelschrauben DIN 912 M3 (Einschmelzmutter 6,5 mm, Einschraubtiefe 4–6 mm) ===")
std = [10, 12, 14, 16, 18, 20, 22, 25, 30, 35, 40, 45, 50, 55, 60]
for H in (0, 10, 20, 35):
    clamp_len = 9 + H; ok = [l for l in std if 4 <= l - clamp_len <= 6]
    print(f"H {H:>2}: Klemmlänge {clamp_len} mm → M3 × {ok[0] if ok else '—'} (Einschraubtiefe {ok[0] - clamp_len if ok else '-'} mm)")
json.dump(res, open(f'{OUT}/pruefung_step.json', 'w'), indent=1, default=str)

"""Prüfung Presswerkzeug und Schlitten für den Blecheinleger: Wiedereinlesen, Kollisionen, Spalte, Hub, Pressrichtung."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
D = os.environ.get('OUT', os.path.join(ROOT, 'cad/variante_blecheinleger/step')); M = json.load(open(f'{D}/meta.json')); VS = os.path.join(ROOT, 'cad/v15b/step')
def load(p): return cq.importers.importStep(p).val()
P = {os.path.basename(f)[:-5]: load(f) for f in sorted(glob.glob(f'{D}/*.step'))}
for n, s in P.items(): print(f'{n:18s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:.1f} cm³')
vol = lambda a, b: round(a.intersect(b).Volume(), 2)
sl, ra, nh, st = (P[k] for k in ('schlitten_blech', 'matrizenrahmen', 'niederhalter', 'stempel'))
up = lambda s, y: s.translate(cq.Vector(0, y, 0))
print('Werkzeug zu (mm³ Überschneidung): Schlitten/Rahmen', vol(sl, ra), ' Stempel/Niederhalter', vol(st, nh), ' Stempel/Schlitten', vol(st, sl), ' Niederhalter/Rahmen', vol(nh, ra), ' Stempel/Rahmen', vol(st, ra))
print('Stempel im Niederhalter geführt, 5/20/40 mm offen:', [vol(up(st, h), nh) for h in (5, 20, 40)])
def treffer(s, xs, zs):
    it = IntCurvesFace_ShapeIntersector(); it.Load(s.wrapped, 1e-4); out = np.full((len(xs), 2), np.nan)
    for i, (a, b) in enumerate(zip(xs, zs)):
        it.Perform(gp_Lin(gp_Pnt(float(a), -200, float(b)), gp_Dir(0, 1, 0)), 0, 500); y = [it.Pnt(k + 1).Y() for k in range(it.NbPnt())]
        if y: out[i] = min(y), max(y)
    return out
rng = np.random.default_rng(1); n = 4000; xs = rng.uniform(M['X'][0] + .3, M['X'][1] - .3, n); zs = rng.uniform(M['Z'][0] + .3, M['Z'][1] - 6, n)
a, b = treffer(sl, xs, zs)[:, 1], treffer(st, xs, zs)[:, 0]
import blech_feld as BF
from scipy.interpolate import RectBivariateSpline
d = BF.design(); x, z, Y = BF.feld(d, ext=3.0, y_kappe=None); sp = RectBivariateSpline(x, z, Y); c = np.cos(np.arctan(np.hypot(sp(xs, zs, dx=1, grid=False), sp(xs, zs, dy=1, grid=False)))); y = sp(xs, zs, grid=False)
q = lambda v: ' / '.join(f'{t:.3f}' for t in np.nanpercentile(v, (1, 50, 99)))
print('Sollfläche → Sitz senkrecht gemessen (soll 0,15) 1/50/99 %:', q((y - a)*c), '| Stempel → Sollfläche (soll 0,05):', q((b - y)*c)); print('Spalt Stempel/Schlitten:', q((b - a)*c), ' kleinster', round(float(np.nanmin((b - a)*c)), 3))
body, rails, led, lid = (load(f'{VS}/{k}.step') for k in ('reflektor_koerper', 'schlittenstangen', 'led_2833_200W', 'deckel_H0'))
for h in (0, -6): s = up(sl, h); print(f'Schlitten im v15b-Reflektor bei {h} mm: Reflektor {vol(s, body)}, Stangen {vol(s, rails)}, LED {vol(s, led)}, Deckel {vol(s, lid)} mm³')
print('Einbau von vorn, größte Überschneidung:', max(vol(up(sl, h), body) + vol(up(sl, h), rails) for h in (2, 5, 10, 20, 40, 60, 80)))

"""Prüfung der zwei Presswerkzeuge und der Lampenteile mit Blechsitz: Körper, Überschneidungen in jeder Stellung, Hub, Spalte, Sitz in der Lampe.
Aufruf: python3 step_check_pressblech.py [A] [B] [T]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, cadquery as cq
D = os.path.join(ROOT, 'cad/variante_blecheinleger/step'); VS = os.path.join(ROOT, 'cad/v15b/step')
def load(n, p=D): return cq.importers.importStep(f'{p}/{n}.step').val()
def info(n, s): b = s.BoundingBox(); print(f'{n:20s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:7.1f} cm³  y {b.ymin:.1f}..{b.ymax:.1f}', flush=True)
vol = lambda a, b: round(a.intersect(b).Volume(), 2); up = lambda s, y: s.translate(cq.Vector(0, y, 0))
def strahl(s, xs, zs, letzte):
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector; from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
    it = IntCurvesFace_ShapeIntersector(); it.Load(s.wrapped, 1e-4); o = []
    for a, b in zip(xs, zs):
        it.Perform(gp_Lin(gp_Pnt(float(a), -200, float(b)), gp_Dir(0, 1, 0)), 0, 600); y = [it.Pnt(k + 1).Y() for k in range(it.NbPnt())]; o.append((max(y) if letzte else min(y)) if y else np.nan)
    return np.array(o)
def spalt(unten, oben, F, xs, zs):
    n = np.sqrt(1 + F(xs, zs, dx=1, grid=False)**2 + F(xs, zs, dy=1, grid=False)**2); q = (strahl(oben, xs, zs, False) - strahl(unten, xs, zs, True))/n
    return 'Spalt für Blech 0,10 + Folie 0,05: 1/50/99 % ' + ' / '.join(f'{t:.3f}' for t in np.nanpercentile(q, (1, 50, 99))) + f', kleinster {np.nanmin(q):.3f} mm'
def feld(bereich):
    import blech_feld as BF; from scipy.interpolate import RectBivariateSpline
    d = BF.design(); x, z, Y = BF.feld(d, ext=4.0, bereich=bereich); return d, RectBivariateSpline(x, z, Y)
def A():
    P = {k: load('a_' + k) for k in ('rahmen', 'niederhalter', 'kern', 'stempel')}; [info('a_' + k, s) for k, s in P.items()]; r, n, k, s = P.values()
    # Kern und Stempel sind Prismen in Pressrichtung (Kontur 0,20 mm innerhalb der Schlittenkontur). Ein Klotz mit dieser Kontur, der frei durch Rahmen
    # und Niederhalter läuft, deckt jede Hubstellung ab.
    b = [q.BoundingBox() for q in (k, s)]; print('A Kontur Kern, Stempel:', [(round(q.xmin, 2), round(q.xmax, 2), round(q.zmin, 2), round(q.zmax, 2)) for q in b]); q = b[1]
    klotz = cq.Solid.makeBox(q.xmax - q.xmin + .1, 200, q.zmax - q.zmin + .1, cq.Vector(q.xmin - .05, -60, q.zmin - .05)); print('A freier Durchlauf Kern + Stempel (mm³ im Weg): Rahmen', vol(klotz, r), ' Niederhalter', vol(klotz, n))
    import blech_feld as BF; from scipy.interpolate import RectBivariateSpline; dd = BF.design(); gx, gz, gy = BF.feld(dd, ext=14.0, bereich='block'); G = RectBivariateSpline(gx, gz, gy)
    d, F = feld('block'); rng = np.random.default_rng(1); print('A', spalt(k, s, F, rng.uniform(-42.5, 42.5, 2500), rng.uniform(-56.5, -1.8, 2500)))
    u = rng.uniform(0, 1, 1500); x, z = np.where(u < .5, -1, 1)*rng.uniform(45, 54, 1500), rng.uniform(-55, 8, 1500); print('A Niederhalter/Rahmen am Ziehrand:', spalt(r, n, lambda *a, **k: G(*a, **k), x, z))
def B():
    P = {k: load('b_' + k) for k in ('matrize', 'kern', 'niederhalter', 'stempel', 'innenstempel')}; [info('b_' + k, s) for k, s in P.items()]; a, k, n, s, c = P.values()
    print('B geschlossen (mm³): Stempel/Matrize', vol(s, a), ' Stempel/Niederhalter', vol(s, n), ' Niederhalter/Matrize', vol(n, a), '| Stempel 40 mm offen', vol(up(s, 40), n)); q = c.BoundingBox(); w = k.BoundingBox()
    print('B Kontur Kern, Innenstempel:', [(round(v.xmin, 2), round(v.xmax, 2), round(v.zmin, 2), round(v.zmax, 2)) for v in (w, q)])
    klotz = cq.Solid.makeBox(q.xmax - q.xmin + .1, 260, q.zmax - q.zmin + .1, cq.Vector(q.xmin - .05, -60, q.zmin - .05)); print('B freier Durchlauf Kern + Innenstempel (mm³ im Weg): Matrize', vol(klotz, a), ' Stempel', vol(klotz, s), ' Niederhalter', vol(klotz, n))
    d, F = feld('schale'); rng = np.random.default_rng(1); x, z = rng.uniform(-64, 64, 6000), rng.uniform(-79, -1, 6000); q = ((x/64)**2 + (z/79)**2 < 1) & ~((abs(x) < 44.2) & (z > -58)); print('B außen', spalt(a, s, F, x[q], z[q]))
    print('B innen', spalt(k, c, F, rng.uniform(-42.5, 42.5, 2000), rng.uniform(-56.5, -1.8, 2000)))
def T():
    N = ('schlitten_blech', 'schlitten_lack', 'reflektor_blech', 'reflektor_fest_blech'); P = {k: load(k) for k in N}; [info(k, s) for k, s in P.items()]
    alt = load('reflektor_koerper', VS); info('v15b Reflektor', alt); body, st = P['reflektor_blech'], load('schlittenstangen', VS); b = P['reflektor_fest_blech']; info('v15b fest', cq.importers.importStep(os.path.join(ROOT, 'cad/v15b_fest/reflektor_fest_ohne_block.step')).val())
    U = {k: load(k, VS) for k in ('led_2833_200W', 'kuehlkoerper_alu', 'deckel_H0', 'frontscheibe_pc', 'klemmrahmen_alu')}
    print('Reflektor gegen Anbauteile (mm³):', {k: vol(body, u) for k, u in U.items()}, ' Einteiler:', {k: vol(b, u) for k, u in U.items() if k != 'deckel_H0'})
    # Schacht: ein Klotz mit Schlittenkontur + 0,1 mm muss von der Fernlichtstellung bis vor die Scheibe frei durchlaufen (Hub und Einbau von vorn)
    prof = cq.Solid.makeBox(86.667 + .2, 140, 56.143 + .1, cq.Vector(-43.333 - .1, -37.9, -57.143 - .1)); print('Schacht im Reflektor frei (mm³ Material im Weg):', vol(prof, body))
    for k in N[:2]: s = P[k]; bb = s.BoundingBox(); print(f'{k}: Kontur x {bb.xmin:.2f}..{bb.xmax:.2f} z {bb.zmin:.2f}..{bb.zmax:.2f}; bei 0 / -6 mm gegen Stangen, LED, Deckel', [tuple(vol(up(s, h), q) for q in (st, U['led_2833_200W'], U['deckel_H0'])) for h in (0, -6)])
    print('Einteiler: Material vor der Frontebene y > 41,6 (soll 0):', vol(b, cq.Solid.makeBox(400, 100, 400, cq.Vector(-200, 41.6, -200))))
    d, F = feld('schale'); rng = np.random.default_rng(2); x, z = rng.uniform(-63, 63, 5000), rng.uniform(-78, -1.5, 5000); q = (x/63)**2 + (z/78)**2 < 1; x, z = x[q], z[q]; nn = np.sqrt(1 + F(x, z, dx=1, grid=False)**2 + F(x, z, dy=1, grid=False)**2); y = F(x, z, grid=False)
    print('Sitz des Einteilers unter Sollfläche (soll 0,15):', np.round(np.nanpercentile((y - strahl(b, x, z, True))/nn, (1, 50, 99)), 3), ' Restwand in y, 1 % / kleinste:', np.round([np.nanpercentile(y - strahl(b, x, z, False), 1), np.nanmin(y - strahl(b, x, z, False))], 2))
if __name__ == '__main__':
    for k in (sys.argv[1:] or ['A', 'B', 'T']): {'A': A, 'B': B, 'T': T}[k]()

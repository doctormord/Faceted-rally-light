"""Prüfung des Presswerkzeugs und der Lampenteile mit Blechsitz: Körper, Überschneidungen in jeder Stellung, Hub, Spalte, Sitz in der Lampe.
Aufruf: python3 step_check_pressblech.py [W] [E] [B] [T]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, cadquery as cq
D = os.path.join(ROOT, 'cad/variante_blecheinleger/step'); VS = os.path.join(ROOT, 'cad/v15b/step')
def load(n, p=D): return cq.importers.importStep(f'{p}/{n}.step').val()
def info(n, s): b = s.BoundingBox(); print(f'{n:20s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:7.1f} cm³  y {b.ymin:.1f}..{b.ymax:.1f}', flush=True)
AUS = (-18.0, 9.0, -8.0)      # Aussparung im Blech für LED-Anschluss und Kabel (x0, x1, Unterkante z), wie in step_build_pressblech.py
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
def W():
    P = {k: load(k) for k in ('matrize', 'niederhalter', 'stempel')}; [info(k, s) for k, s in P.items()]; a, n, s = P.values()
    print('Werkzeug zu (mm³): Stempel/Matrize', vol(s, a), ' Stempel/Niederhalter', vol(s, n), ' Niederhalter/Matrize', vol(n, a), '| Stempel 40 mm offen gegen Niederhalter', vol(up(s, 40), n))
    d, F = feld('schale'); rng = np.random.default_rng(1); x, z = rng.uniform(-64, 64, 6000), rng.uniform(-79, -1.5, 6000); q = (x/64)**2 + (z/79)**2 < 1; x, z = x[q], z[q]; print('Formen,', spalt(a, s, F, x, z))
    # Einkleben: Stempel von vorn in den Reflektor (ohne Scheibe) mit Schlitten in Abblendstellung
    r, b = load('reflektor_blech'), load('schlitten_blech'); print('Einkleben, Stempel/Reflektor bei 0 / 20 / 60 mm Abstand (mm³):', [vol(up(s, h), r) for h in (0, 20, 60)])
    i = (abs(x) < 43) & (z > -56.8); o = (abs(x) > 43.8) | (z < -57.6); print('Einkleben, Schlitten:', spalt(b, s, F, x[i], z[i])); print('Einkleben, Reflektor:', spalt(r, s, F, x[o], z[o]))
    # Sitzflächen beidseits der Fuge auf gleicher Höhe? (Höhe gegen Sollfläche, senkrecht zur Fläche)
    def tief(t, x, z): return (F(x, z, grid=False) - strahl(t, x, z, True))/np.sqrt(1 + F(x, z, dx=1, grid=False)**2 + F(x, z, dy=1, grid=False)**2)
    zz = np.linspace(-56, -3, 60); xx = np.linspace(-42, 42, 60); u = lambda v: np.full(60, v)
    print('Fuge: Sitztiefe Schlitten / Reflektor 0,1 mm neben der Kante, Mittel ± max. Abweichung', [(round(np.nanmean(t), 3), round(np.nanmax(abs(t - np.nanmean(t))), 3)) for t in (np.r_[tief(b, u(43.23), zz), tief(b, xx, u(-57.04))], np.r_[tief(r, u(43.68), zz), tief(r, xx, u(-57.49))])])
def E():
    """Einteiler ohne Umschaltung: Stempel als Andrückform, Blech gegen LED und Kabelweg"""
    r, st = load('reflektor_fest_blech'), load('stempel')
    print('Einteiler, Stempel/Reflektor bei 0 / 5 / 20 / 60 mm Abstand (mm³):', [vol(up(st, h), r) for h in (0, 5, 20, 60)])
def B():
    """Blech im Einteiler: Auflage, LED, Kühlkörper, Scheibe"""
    r, st = load('reflektor_fest_blech'), load('stempel'); d, F = feld('schale')
    x, z = (q.ravel() for q in np.meshgrid(np.arange(-63.9, 65, 3.), np.arange(-78.6, -1, 3.)))
    xo, zo = (q.ravel() for q in np.meshgrid(np.arange(-22.6, 23, 1.), np.arange(-11.6, -1, 1.)))   # oben an LED und Kabelweg feiner
    x, z = np.r_[x, xo], np.r_[z, zo]; q = (x/64.9)**2 + (z/79.9)**2 < 1; q &= ~((x > AUS[0]) & (x < AUS[1]) & (z > AUS[2])); x, z = x[q], z[q]
    n = np.sqrt(1 + F(x, z, dx=1, grid=False)**2 + F(x, z, dy=1, grid=False)**2); sp = (strahl(st, x, z, False) - strahl(r, x, z, True))/n; frei = ~(sp < .5)
    print('Einteiler, Spalt für Blech 0,10 + Folie 0,05: 1/50/99 %', [round(float(t), 3) for t in np.percentile(sp[~frei], (1, 50, 99))], 'kleinster', round(float(sp[~frei].min()), 3), 'mm')
    print('Einteiler, Blech ohne Auflage:', f'{frei.mean()*100:.2f} % der Fläche', *([f'x {x[frei].min():.1f}..{x[frei].max():.1f} z {z[frei].min():.1f}..{z[frei].max():.1f}'] if frei.any() else []))
    for n_ in ('led_2833_200W', 'kuehlkoerper_alu', 'frontscheibe_pc'):
        t = load(n_, VS); i = z > -14 if n_ != 'frontscheibe_pc' else z < 0; i &= (np.abs(x) < 30) if n_ == 'led_2833_200W' else True; b = t.BoundingBox()
        k = [(cq.Vertex.makeVertex(float(a), float(F(a, c)[0, 0]), float(c)).distance(t), round(float(a), 1), round(float(c), 1)) for a, c in zip(x[i][::2], z[i][::2])]; m = min(k); print(f'Einteiler, Blech/{n_}: kleinster Abstand {m[0]:.2f} mm bei x, z {m[1:]}')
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
    for k in (sys.argv[1:] or ['W', 'E', 'B', 'T']): {'W': W, 'E': E, 'B': B, 'T': T}[k]()

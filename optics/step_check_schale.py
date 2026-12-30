"""Prüfung der geteilten Lampe: Körper, Überschneidungen (Strahlen längs y im 3-mm-Raster), Spalte, Schraubengrund, Wand unter der Scheibennut.
Aufruf: python3 step_check_schale.py"""
import os, sys, itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
G, B, V = (os.path.join(ROOT, 'cad', p, 'step') for p in ('variante_geteilt', 'variante_blecheinleger', 'v15b'))
P = dict(schale=G, frontrahmen=G, scheibe=G, klemmrahmen=G, auflage=G, niederhalter=G, stempel=G, schneidschablone=G, kuehlkoerper_alu=V, led_2833_200W=V)
X, Z = (q.ravel() for q in np.meshgrid(np.arange(-82.1, 83, 2.9), np.arange(-97.2, 18, 2.9)))
FP = [(21.2135, -88.1912), (55.7274, -63.1694), (73.9983, -24.3958)]      # Schrauben Rahmen/Schale (rechte Hälfte)
w = np.radians(np.arange(182, 360, 4)); K = lambda s: (np.r_[(65 + s)*np.cos(w)], np.r_[(80 + s)*np.sin(w)])      # Kurven neben der Spiegelkante
def nut():      # wie nutlinie() in step_build_schale.py, ohne das senkrechte Ende
    t = np.radians(np.arange(180.5, 360, 3)); x, z = 65*np.cos(t), 80*np.sin(t); nx, nz = x/65**2, z/80**2; h = np.hypot(nx, nz); u = np.clip((-2 - z)/14, 0, 1); a = 3.1 + 3.7*u*u*(3 - 2*u); return np.c_[x + a*nx/h, z + a*nz/h]
NL = nut()
def schnitt(o):      # neben der Schnittlinie (schnittlinie() in step_build_schale.py)
    t = np.radians(np.arange(184, 357, 3)); x, z = 65*np.cos(t), 80*np.sin(t); nx, nz = x/65**2, z/80**2; h = np.hypot(nx, nz); u = np.clip((-2 - z)/14, 0, 1); m = np.minimum(3.98, 1.1 + 3.7*u*u*(3 - 2*u)) + o; return np.c_[x + m*nx/h, z + m*nz/h]
SL = [schnitt(o) for o in (-.6, -.3, .2, .8)]
def strahlen(n):
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector; from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
    s = cq.importers.importStep(f'{P[n]}/{n}.step').val(); it = IntCurvesFace_ShapeIntersector(); it.Load(s.wrapped, 1e-4); L = []
    xs, zs = [X], [Z]
    for t in (-2, 2, 3.5, 7, 9): a, b = K(t); xs.append(a); zs.append(b)
    xs.append(np.array([p[0] for p in FP]) + .03); zs.append(np.array([p[1] for p in FP]) + .02); a, b = K(2.6); xs.append(a); zs.append(b); xs.append(NL[:, 0]); zs.append(NL[:, 1]); [(xs.append(q[:, 0]), zs.append(q[:, 1])) for q in SL]; xs, zs = np.concatenate(xs), np.concatenate(zs)
    for a, b in zip(xs, zs):
        it.Perform(gp_Lin(gp_Pnt(float(a), -200, float(b)), gp_Dir(0, 1, 0)), 0, 500); y = sorted(it.Pnt(k + 1).Y() for k in range(it.NbPnt())); y = [q for i, q in enumerate(y) if i == 0 or q - y[i - 1] > 1e-3]
        L.append([(y[i], y[i + 1]) for i in range(0, len(y) - 1, 2)] if len(y) % 2 == 0 else None)
    b = s.BoundingBox(); return n, L, f'{n:18s} Körper {len(s.Solids())} gültig {s.isValid()} Vol {s.Volume()/1000:6.1f} cm³  {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm', (xs, zs)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: E = list(ex.map(strahlen, P))
    I = {n: L for n, L, _, _ in E}; xs, zs = E[0][3]; [print(t) for _, _, t, _ in E]
    print('unklare Strahlen je Teil:', {n: sum(q is None for q in L) for n, L in I.items()}, 'von', len(xs))
    def tief(a, b, dy=0):
        m = (0.0, None)
        for i, (p, q) in enumerate(zip(I[a], I[b])):
            for (u, v), (s, t) in itertools.product(p or [], q or []): m = max(m, (min(v, t + dy) - max(u, s + dy), (round(float(xs[i]), 1), round(float(zs[i]), 1))), key=lambda e: e[0])
        return round(m[0], 3), m[1]
    lampe = ('schale', 'frontrahmen', 'scheibe', 'klemmrahmen', 'kuehlkoerper_alu', 'led_2833_200W'); form = ('schale', 'auflage', 'niederhalter', 'stempel')
    for t, l in (('Lampe', lampe), ('Formen', form), ('Schneiden', ('schale', 'auflage', 'schneidschablone'))): print(t + ', größte Überschneidung längs y (mm):', {f'{a}/{b}': tief(a, b) for a, b in itertools.combinations(l, 2) if tief(a, b)[0] > 1e-3} or 'keine')
    print('Einkleben, Stempel 5 / 20 / 60 mm offen gegen Schale:', [tief('schale', 'stempel', h)[0] for h in (5, 20, 60)])
    n0 = len(X); nk = len(w); o = lambda n, i: I[n][i][-1][1] if I[n][i] else np.nan; u = lambda n, i: I[n][i][0][0] if I[n][i] else np.nan
    for k, s in enumerate((-2, 2, 3.5, 7, 9)):
        r = range(n0 + k*nk, n0 + (k + 1)*nk)
        for n in ('stempel', 'niederhalter', 'frontrahmen'):
            q = np.array([u(n, i) - o('schale', i) for i in r]); q = q[np.isfinite(q)]
            if len(q): print(f'{s:4} mm neben der Spiegelkante, Spalt längs y {n}/schale: {q.min():.2f} .. {np.median(q):.2f} .. {q.max():.2f} mm')
    for k, p in enumerate(FP): i = n0 + 5*nk + k; print('Schraube', p, 'Schale', [tuple(round(t, 1) for t in q) for q in I['schale'][i] or []], 'Rahmen', [tuple(round(t, 1) for t in q) for q in I['frontrahmen'][i] or []])
    # Dichtnut Rahmen/Schale: Tiefe bis zur Schale (Schnur 2,5 mm) und Wand zur Scheibenseite, längs der Nutlinie
    N = range(n0 + 5*nk + len(FP) + nk, n0 + 5*nk + len(FP) + nk + len(NL)); t = np.array([u('frontrahmen', i) - o('schale', i) for i in N]); m = np.array([I['frontrahmen'][i][0][1] - I['frontrahmen'][i][0][0] if I['frontrahmen'][i] else np.nan for i in N]); zz = zs[list(N)]; g = np.isfinite(t)
    print(f'Dichtnut Rahmen/Schale: Raum für die Schnur {np.nanmin(t):.2f} .. {np.nanmedian(t):.2f} .. {np.nanmax(t):.2f} mm, Pressung {100*(1 - np.nanmax(t)/2.5):.0f} .. {100*(1 - np.nanmin(t)/2.5):.0f} %, Rahmen darüber mindestens {np.nanmin(m):.2f} mm, ohne Wert: {(~g).sum()}')
    N = range(n0 + 5*nk + len(FP), n0 + 5*nk + len(FP) + nk)
    q = np.array([I['frontrahmen'][i][0][1] - I['frontrahmen'][i][0][0] if I['frontrahmen'][i] else np.nan for i in N]); print(f'Rahmen unter der Scheibennut: dünnste Stelle {np.nanmin(q):.2f} mm längs y')
    e = n0 + 5*nk + len(FP) + nk + len(NL); ns = len(SL[0]); y = [np.array([o('schale', e + k*ns + i) for i in range(ns)]) for k in range(4)]; r = (y[1]*.6 + y[3]*.5)/1.1 - y[2]; print(f'Schneidrille in der Schale: Tiefe etwa {np.nanmin(r):.2f} .. {np.nanmedian(r):.2f} .. {np.nanmax(r):.2f} mm')
    a = np.array([u('schneidschablone', e + i) - y[0][i] for i in range(ns)]); w = np.array([I['schneidschablone'][e + i][-1][1] - I['schneidschablone'][e + i][0][0] if I['schneidschablone'][e + i] else np.nan for i in range(ns)]); print(f'Schneidschablone: Spalt zur Schale an der Schnittkante {np.nanmin(a):.2f} .. {np.nanmax(a):.2f} mm (Blech mit Folie 0,15), Höhe der Führungswand {np.nanmin(w):.1f} .. {np.nanmax(w):.1f} mm, ohne Wert {np.isnan(a).sum()}; neben der Schnittlinie Schablone vorhanden: {sum(bool(I["schneidschablone"][e + 2*ns + i]) for i in range(ns))} von {ns}')

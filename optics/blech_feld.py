"""Spiegelfläche der ganzen Schale als pressbares Höhenfeld für einen durchgehenden Blecheinleger (0,1 mm Alu).
Gegenüber v15b: Facetten längs y verschoben (Brennpunkt und Achse bleiben), damit die Stufen klein sind; Stufen als Rampen statt senkrechter Wände;
Kanten verrundet; außerhalb der Lichtöffnung glatter Auslauf als Ziehrand.
Aufruf: python3 blech_feld.py stufen | licht | dehnung
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy.ndimage import grey_dilation, grey_erosion, gaussian_filter, uniform_filter
import evaluate
from geom import Design, H, V

DES = os.path.join(HERE, 'design_v15b_blech.json')
IZ, IX = range(2, 7), range(2, 10)          # Blockzellen
RAMPE, SIG = 65.0, 0.30                     # Flankenwinkel der Rampen (Grad gegen die Facette), Verrundung (mm, Sigma)
T_BLECH, T_KLEB, T_FOLIE = 0.10, 0.05, 0.05 # Blech, Klebefuge, Schutzfolie beim Pressen
EPS = 1e-3

class BlechDesign(Design):
    delta = 0.0
    def axes(s):
        yw, pt = np.radians(s.yaw), np.radians(s.pit)
        a = np.stack([np.sin(yw)*np.cos(pt), np.cos(yw)*np.cos(pt), np.sin(pt)], -1); c = s.centers(); xc, zc = c[..., 0], c[..., 1]
        P = np.stack([xc, (xc**2 + zc**2)/(4*s.f) - s.f + s.delta, zc], -1)
        return a, (np.linalg.norm(P, axis=-1) - (P*a).sum(-1))/2

def design(delta=None):
    d = evaluate.load(DES if delta is None else os.path.join(HERE, "design_v15b.json")); d.__class__ = BlechDesign
    d.delta = np.array(json.load(open(DES))['blech']['dy_m']) if delta is None else np.full((d.nz, d.nx), float(delta))
    return d

def grenzen(d): return -d.R + IX[0]*d.dx, -d.R + (IX[-1] + 1)*d.dx, -d.Rz + IZ[0]*d.dz, 0.0

L_FL = 3.0                                  # Flansch: Länge der Rundung an der Spiegelkante
def feld(d, rampe=RAMPE, sig=SIG, g=0.1, ext=26.0, y_kappe=None, bereich='schale', flansch=False):
    """Sollfläche y(x, z) der Spiegelseite über Lichtöffnung + Ziehrand; Rampen je zur Hälfte aufgetragen/abgetragen.
    flansch: außerhalb der Spiegelkante flach auslaufend (Klemmrand der geteilten Lampe) statt weiter wie das Paraboloid."""
    x0, x1, z0, z1 = (-d.R, d.R, -d.Rz, 0.0) if bereich == 'schale' else grenzen(d); nx = int(round((x1 - x0 + 2*ext)/g)); nz = int(round((z1 - z0 + 2*ext)/g))
    x = np.linspace(x0 - ext, x1 + ext, nx + 1); z = np.linspace(z0 - ext, z1 + ext, nz + 1); X, Z = np.meshgrid(x, z, indexing='ij')
    if bereich == 'block': Xc, Zc = np.clip(X, x0 + EPS, x1 - EPS), np.clip(Z, z0 + EPS, z1 - EPS)      # Auslauf schon ab der Schlittenkante
    else: Zc = np.minimum(Z, -EPS); q = np.maximum(np.hypot(X/d.R, Zc/d.Rz)/0.9995, 1.0); Xc, Zc = X/q, np.minimum(Zc/q, -EPS)
    B = lambda X, Z: (X**2 + np.minimum(Z, 0)**2)/(4*d.f) - d.f
    r = np.hypot(X - Xc, Z - Zc); w = np.exp(-(r/5)**2); m = float(np.mean(d.delta[d.act]))
    Y = d.Y(Xc, Zc); Y = np.where(r > 0, w*(Y + B(X, Z) - B(Xc, Zc)) + (1 - w)*(B(X, Z) + m), Y)
    if flansch:                                                                                      # Steigung an der Kante läuft auf L_FL gegen null, Facettenstufen klingen auf 4 mm ab
        p = np.hypot(Xc, np.minimum(Zc, 0))/(2*d.f)*(r > 0); t = np.minimum(np.hypot(X - Xc, np.minimum(Z, 0) - np.minimum(Zc, 0)), L_FL); w = np.exp(-(r/1.6)**2)
        B0 = B; H = B0(Xc, Zc) + p*(t - t*t/(2*L_FL)); Y = np.where(r > 0, w*(d.Y(Xc, Zc) - B0(Xc, Zc)) + (1 - w)*m + H, Y); B = lambda X, Z: H
    if rampe:
        k = np.tan(np.radians(rampe)); n = int(np.ceil(2.4/k/g)) + 2; u = np.arange(-n, n + 1)*g
        W = -k*np.hypot(*np.meshgrid(u, u, indexing='ij')); Q = Y - B(X, Z)
        Y = (grey_dilation(Q, structure=W, mode='nearest') + grey_erosion(Q, structure=W, mode='nearest'))/2 + B(X, Z)
    if sig: Y = gaussian_filter(Y, sig/g, mode='nearest')
    if y_kappe is not None: Y = np.minimum(Y, y_kappe)
    return x, z, Y

def flansch_hoehe(d, X, Z):
    """Glatte Höhe des Klemmrands (ohne Rundung und Facettenstufen), auch nach innen und über z = 0 fortgesetzt"""
    Zm = np.minimum(Z, 0.0); q = np.maximum(np.hypot(X/d.R, Zm/d.Rz), .75); xc, zc = X/q, Zm/q; m = float(np.mean(d.delta[d.act]))
    return (xc**2 + zc**2)/(4*d.f) - d.f + m + np.hypot(xc, zc)/(2*d.f)*L_FL/2

def versatz(Y, g, r):
    """Parallelfläche im Abstand r (r < 0: ins Material hinein), Kugel als Strukturelement, auf feinerem Gitter ausgewertet."""
    a = abs(r); n = max(2, int(np.ceil(a/g))); u = np.arange(-n, n + 1)*g; q = np.hypot(*np.meshgrid(u, u, indexing='ij'))
    fp = q <= a + 1e-9; S = np.where(fp, np.sqrt(np.maximum(a*a - q*q, 0)), 0.0)
    return grey_dilation(Y, footprint=fp, structure=S, mode='nearest') if r > 0 else grey_erosion(Y, footprint=fp, structure=S, mode='nearest')

def stufen(d):
    s = []; t = np.linspace(0, 1, 9)
    for iz in range(d.nz):
        for ix in range(d.nx):
            for jz, jx in ((iz, ix + 1), (iz + 1, ix)):
                if jz >= d.nz or jx >= d.nx or not (d.act[iz, ix] and d.act[jz, jx]): continue
                x, z = (np.full(9, -d.R + jx*d.dx), -d.Rz + (iz + t)*d.dz) if jx > ix else (-d.R + (ix + t)*d.dx, np.full(9, -d.Rz + jz*d.dz)); m = d.inell(x, z)
                if m.sum() > 1: s.append(np.abs(d.Yc(iz, ix, x, z) - d.Yc(jz, jx, x, z))[m].max())
    return np.array(s)

# ---------------- Raytrace mit trace_feld.c ----------------
OM = np.radians(.5)*np.radians(.25)*np.cos(np.radians(V))[:, None]
def gridfile(d, x, z, Y, fn):
    x0, x1, z0, z1 = grenzen(d); x0, x1, z0 = -d.R - 0.5, d.R + 0.5, -d.Rz - 0.5; i = (x >= x0) & (x <= x1); j = (z >= z0) & (z <= 0.3)
    with open(fn, 'wb') as f: np.array([x[i][0], z[j][0], x[1] - x[0], i.sum(), j.sum()], float).tofile(f); Y[np.ix_(i, j)].astype(np.float32).tofile(f)
    return fn
def trace(d, dy, env, n=1_500_000, seed=11):
    exe = os.path.join(HERE, 'trace_feld')
    if not os.path.exists(exe): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-o', exe, exe + '.c', '-lm'], check=True)
    a, fi = d.axes(); cen = d.centers(); fn = os.path.join(HERE, f'_f{os.getpid()}_{seed}_{int(-dy*10)}')
    with open(fn + '.txt', 'w') as fh:
        fh.write(f"{d.f} {d.R} {d.yfront()} {d.nx} {d.nz} {d.src_off} {d.rho} {n} {seed} {d.dies} {d.die} {d.pitch} RZ {d.Rz} RAD 0 OY 0 WR 1 R {len(d.relief)} " + ' '.join(' '.join(map(str, b)) for b in d.relief) + '\n')
        for iz in range(d.nz):
            for ix in range(d.nx): fh.write(f"{int(d.act[iz, ix])} {a[iz, ix, 0]:.12f} {a[iz, ix, 1]:.12f} {a[iz, ix, 2]:.12f} {fi[iz, ix]:.12f} {d.cx[iz, ix]:.8f} {d.cz[iz, ix]:.8f} {cen[iz, ix, 0]:.6f} {cen[iz, ix, 1]:.6f}\n")
        fh.write('DY 1\n' + ' '.join(str(dy if iz in IZ and ix in IX else 0.0) for iz in range(d.nz) for ix in range(d.nx)) + '\n')
    subprocess.run([exe, fn + '.txt', fn + '.bin'], check=True, capture_output=True, env={**os.environ, **{k: str(v) for k, v in env.items()}, 'GDY': str(dy), 'GBLK': '%f %f %f' % grenzen(d)[:3]})
    h = np.fromfile(fn + '.bin', np.float32).reshape(-1, len(V), len(H)).sum(0)/n; os.remove(fn + '.txt'); os.remove(fn + '.bin')
    return h*1000/OM
def kennzahlen(name, d, env):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: lo, hi = ex.map(lambda y: trace(d, y, env), (0.0, -6.0))
    HH, VV = np.meshgrid(H, V); sm = lambda c: uniform_filter(c, size=(3, 5)); L = sm(lo)
    use = (lo/1000*OM)[(VV > -12) & (VV < 1) & (abs(HH) < 40)].sum(); bl = L[np.argmin(abs(V - .68)), np.argmin(abs(H + 4.4))]
    print(f'{name:44s} Abblend Spitze {L.max()/1000:5.1f} kcd/klm, nutzbar {100*use:4.1f} %, Blendpunkt {bl/1000:5.2f}, Seite ±30° {(L[np.argmin(abs(V + 5)), np.argmin(abs(H - 30))] + L[np.argmin(abs(V + 5)), np.argmin(abs(H + 30))])/2000:4.2f} | Fern Spitze {sm(hi).max()/1000:5.1f}', flush=True)
    return lo, hi

if __name__ == '__main__':
    d, d0 = design(), design(0.0)
    was = sys.argv[1] if len(sys.argv) > 1 else 'stufen'
    if was == 'stufen':
        for n, q in (('v15b', d0), ('Blech', d)): s = stufen(q); print(f'{n:6s} Stufen der ganzen Schale: Median {np.median(s):.2f}, max {s.max():.2f} mm, über 0,5 mm: {100*(s > .5).mean():.0f} %')
    if was == 'licht':
        kennzahlen('v15b Soll', d0, {})
        for n, q, r, s in (('v15b, Kontrolle über Höhenfeld ohne Rampen', d0, 0, 0), ('Blech (Rampen, Verrundung)', d, RAMPE, SIG)):
            x, z, Y = feld(q, r, s, ext=2.0); fn = f'/tmp/_feld{os.getpid()}.grid'; kennzahlen(n, q, {'GRID': gridfile(q, x, z, Y, fn)}); 
            if r: kennzahlen(n + ' + Welligkeit 0,25°', q, {'GRID': fn, 'SLOPE': .25})
            os.remove(fn)

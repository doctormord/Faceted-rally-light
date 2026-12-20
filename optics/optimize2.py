"""Optimierung v5: größere Öffnung, Stufenhöhen-Strafe, kein Ziel-Licht unter -15°.
Aufruf: python3 optimize2.py out.json [lambda_stufe]
"""
import numpy as np, json, sys, os
from concurrent.futures import ThreadPoolExecutor
from geom import Design, H, V, NH, NV
from config import relief_boxes

import os
F, R, RZ, NX, NZ = float(os.environ.get("RF", 20.0)), float(os.environ.get("RR", 65)), float(os.environ.get("RRZ", 80)), int(os.environ.get("RNX", 12)), int(os.environ.get("RNZ", 7))   # Öffnung: Halbellipse 2R breit × RZ hoch
YAWS = np.arange(-float(os.environ.get("YMAX", 30)), float(os.environ.get("YMAX", 30)) + 0.01, 2.5)
KMAX = 48
NRAYS = 1_500_000
OUT = sys.argv[1] if len(sys.argv) > 1 else "design_v5.json"
LAM = float(sys.argv[2]) if len(sys.argv) > 2 else 0.03          # waagerechte Stufen (zwischen Reihen)
LAMX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0         # senkrechte Stufen (zwischen Spalten)
NARROW = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0       # <1: schmalere Zielkeule
FAR = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0          # >0: Vorfeld (< -3°) abschwächen, Keule nach vorn
SPILL = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0        # >0: breites Seitenlicht im Vorfeld (Ränder, ±25..50°)
CACHE = (f"base_v5_{int(R)}_{int(RZ)}.npz" if F == 20.0 else f"base_v5_{int(R)}_{int(RZ)}_f{F:g}.npz").replace(".npz", "" if YAWS[-1] <= 30.01 else f"_y{int(YAWS[-1])}.npz") if YAWS[-1] > 30.01 else (f"base_v5_{int(R)}_{int(RZ)}.npz" if F == 20.0 else f"base_v5_{int(R)}_{int(RZ)}_f{F:g}.npz")

if (NX, NZ) != (12, 7): CACHE = CACHE.replace(".npz", f"_n{NX}x{NZ}.npz")
def mk():
    return Design(f=F, R=R, Rz=RZ, nx=NX, nz=NZ, relief=relief_boxes())

def target(aim=-0.57):
    hh, vv = np.meshgrid(H, V)
    def vprof(v, ramp, core_lo):
        g = np.abs(v + aim); out = np.where(v >= 0, 0.0, 1.0)
        out = np.where((v < 0) & (v > -ramp), -v/ramp, out)
        lo = v < core_lo; out = np.where(lo, (np.abs(core_lo + aim)/np.maximum(g, 1e-3))**3, out)
        return np.where(v < -15, 0.0, out)
    core = np.exp(-hh**2/(2*4.5**2))*vprof(vv, 0.3, -1.2)
    mid = np.exp(-hh**2/(2*(10.0*NARROW)**2))*vprof(vv, 0.4, -2.0)
    wide = np.exp(-hh**2/(2*(22.0*NARROW)**2))*vprof(vv, 0.5, -3.5)
    T = 1.0*core + 0.35*mid + 0.18*wide
    if FAR > 0:
        T = T*np.where(vv < -3.0, np.exp(-FAR*(-3.0 - vv)), 1.0)    # Vorfeld weich abfallen lassen
    return T

def spill_shape():   # flaches, breites Seitenlicht ins Vorfeld (Straßenrand, Kurven), nicht unter der Keule
    hh, vv = np.meshgrid(H, V)
    side = np.clip(np.exp(-hh**2/(2*38.0**2)) - np.exp(-hh**2/(2*14.0**2)), 0, None)
    vs = np.where((vv < -1.5) & (vv > -14), np.exp(-((vv + 5.0)/3.5)**2), 0.0)
    return side*vs

def shift(img, k):
    if k == 0: return img
    out = np.zeros_like(img); out[:-k] = img[k:]; return out

def facet_y(d, iz, ix, yaw, pit, x, z):
    """Höhenfeld einer Facette mit gegebenen Winkeln (ohne Wölbung)"""
    yw, pt = np.radians(yaw), np.radians(pit)
    a = np.array([np.sin(yw)*np.cos(pt), np.cos(yw)*np.cos(pt), np.sin(pt)])
    xc, zc = d.centers()[iz, ix]; yc = (xc**2+zc**2)/(4*d.f) - d.f
    P = np.array([xc, yc, zc]); f = (np.linalg.norm(P) - P@a)/2
    cc = a[0]*x + a[2]*z + 2*f; q = x*x + z*z - cc*cc
    return q/(a[1]*cc + np.sqrt(np.maximum(a[1]**2*cc*cc - (1 - a[1]**2)*q, 0)))

def main():
    d = mk()
    if os.path.exists(CACHE):
        z = np.load(CACHE); imgs = {i: z[str(i)] for i in range(len(YAWS))}
    else:
        def run(iy):
            dd = mk(); dd.yaw[:] = YAWS[iy]; h, st = dd.trace(NRAYS, seed=200 + iy); return iy, h
        imgs = {}
        with ThreadPoolExecutor(2) as ex:
            for iy, h in ex.map(run, range(len(YAWS))): imgs[iy] = h
        np.savez(CACHE, **{str(k): v for k, v in imgs.items()})
    nf = NX*NZ; direct = imgs[len(YAWS)//2][nf]
    half = NX//2
    pairs = [(iz, ix) for iz in range(NZ) for ix in range(half) if d.act[iz, ix]]
    idx = {p: j for j, p in enumerate(pairs)}
    P = np.zeros((len(pairs), len(YAWS), NV, NH), np.float32)
    for j, (iz, ix) in enumerate(pairs):
        for iy in range(len(YAWS)):
            im = imgs[iy][iz*NX + ix]; P[j, iy] = im + im[:, ::-1]
    T = target(); tot = P[:, len(YAWS)//2].sum() + direct.sum(); T = T/T.sum()*tot*0.97*(1 - SPILL)
    if SPILL > 0: Sp = spill_shape(); T = T + Sp/Sp.sum()*tot*0.97*SPILL   # SPILL = Anteil des Lichtstroms für die Ränder
    hh, vv = np.meshgrid(H, V)
    W = np.where(vv > 0, 5000.0, 1.0); W = np.where((vv > 0) & (vv <= 0.7), 800.0, W)
    if FAR > 0: W = np.where((vv < -3.5) & (vv > -15), 1.0 + 3.0*FAR, W)   # zu viel Vorfeld stärker bestrafen
    if SPILL > 0: W = W*(1.0 + float(os.environ.get('SPW', 30))*Sp/Sp.max())   # Seitenlicht ernst nehmen
    # Grenzpunkte zu Nachbarn (rechts, oben) für die Stufen-Strafe
    cen = d.centers(); bpts = {}
    for (iz, ix) in pairs:
        for (jz, jx) in ((iz, ix + 1), (iz + 1, ix), (iz, ix - 1), (iz - 1, ix)):
            if not (0 <= jz < NZ and 0 <= jx < NX) or not d.act[jz, jx]: continue
            if jx < ix or jz < iz:
                pass
            if jx != ix: xb = -R + max(ix, jx)*d.dx; zs = np.linspace(-RZ + jz*d.dz + 1, -RZ + (jz + 1)*d.dz - 1, 4); pts = np.stack([np.full(4, xb), zs], 1)
            else: zb = -RZ + max(iz, jz)*d.dz; xs = np.linspace(-R + ix*d.dx + 1, -R + (ix + 1)*d.dx - 1, 4); pts = np.stack([xs, np.full(4, zb)], 1)
            m = d.inell(pts[:, 0], pts[:, 1]);
            if m.any(): bpts.setdefault((iz, ix), []).append(((jz, jx), pts[m]))
    choice = [(len(YAWS)//2, 0)]*len(pairs)
    def angles(jz, jx):     # aktuelle Winkel einer beliebigen Facette (rechts gespiegelt)
        if jx >= half: k = idx[(jz, NX - 1 - jx)]; return -YAWS[choice[k][0]], -0.25*choice[k][1]
        k = idx[(jz, jx)]; return YAWS[choice[k][0]], -0.25*choice[k][1]
    def step_cost(j, yaw, pit):
        iz, ix = pairs[j]; c = 0.0
        for (jz, jx), pts in bpts.get((iz, ix), []):
            ny, npi = angles(jz, jx)
            if jx == NX - 1 - ix and jz == iz: ny, npi = -yaw, pit   # Spiegelpartner bewegt sich mit
            w = 1.0 if (jz != iz or (iz >= NZ - 3 and abs(ix - (NX - 1)/2) < 3.5)) else LAMX/max(LAM, 1e-9)   # unter der LED: alle Stufen klein
            c += w*np.abs(facet_y(d, iz, ix, yaw, pit, pts[:, 0], pts[:, 1]) - facet_y(d, jz, jx, ny, npi, pts[:, 0], pts[:, 1])).mean()
        return c
    img = lambda j, c: shift(P[j, c[0]], c[1])
    S = direct + sum(img(j, c) for j, c in enumerate(choice))
    err = lambda S: float((W*(T - S)**2).sum())
    e0 = err(S); lam = LAM*e0/len(pairs); print("start", e0)
    rng = np.random.default_rng(0)
    for sweep in range(8):
        changed = 0
        for j in rng.permutation(len(pairs)):
            Rj = T - (S - img(j, choice[j])); best = (None, np.inf)
            for iy in range(len(YAWS)):
                base = P[j, iy]; sc = {}
                for k in range(0, KMAX + 1):
                    e = float((W*(Rj - shift(base, k))**2).sum())
                    if e >= best[1]: continue
                    e += lam*step_cost(j, YAWS[iy], -0.25*k)
                    if e < best[1]: best = ((iy, k), e)
            if best[0] != choice[j]: changed += 1
            S = S - img(j, choice[j]) + img(j, best[0]); choice[j] = best[0]
        tsteps = sum(step_cost(j, YAWS[c[0]], -0.25*c[1]) for j, c in enumerate(choice))
        print("sweep", sweep, "err", err(S), "Stufen (Summe mittl. mm)", round(tsteps, 1), "geändert", changed, flush=True)
        if changed == 0: break
    res = {"f": F, "R": R, "Rz": RZ, "nx": NX, "nz": NZ, "facets": []}
    for j, (iz, ix) in enumerate(pairs):
        res["facets"].append({"iz": iz, "ix": ix, "yaw": float(YAWS[choice[j][0]]), "pitch": -0.25*choice[j][1]})
    json.dump(res, open(OUT, "w"), indent=1)

if __name__ == "__main__":
    main()

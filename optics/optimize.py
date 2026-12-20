"""Facetten-Optimierung: je symmetrischem Facettenpaar Gier- (yaw) und Nickwinkel (pitch)
so wählen, dass die Summe der LED-Bilder ein Ziel-Lichtverteilung trifft.
Pitch nur nach unten (<= 0) -> alle Bilder bleiben unter der HD-Grenze.
"""
import numpy as np, json, sys
from concurrent.futures import ThreadPoolExecutor
from geom import Design, H, V, NH, NV

F, R, NX, NZ = 20.0, 60.0, 10, 5
YAWS = np.arange(-30, 30.01, 2.5)
KMAX = 48
KUP = 24                       # bis 6° nach oben
SIGN = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0   # cd je 1000 lm im Schilderlicht                      # max. Pitch-Verschiebung in 0.25°-Schritten (12°)
NRAYS = 1_500_000
OUT = sys.argv[1] if len(sys.argv) > 1 else "design.json"

def target(aim=-0.57):
    """Ziel aus Fahrbahngeometrie: HD-Grenze bei 0°, Lampe so geneigt, dass die Grenze auf `aim` liegt.
    Kern (Keule) direkt unter der Grenze, darunter I ~ |Bodenwinkel|^-3 (gleichmäßige Fahrbahnhelligkeit)."""
    hh, vv = np.meshgrid(H, V)
    def vprof(v, ramp, core_lo):
        g = np.abs(v + aim)                       # Bodenwinkel (Lampe geneigt)
        out = np.where(v >= 0, 0.0, 1.0)
        out = np.where((v < 0) & (v > -ramp), -v/ramp, out)
        lo = v < core_lo
        out = np.where(lo, (np.abs(core_lo + aim)/np.maximum(g, 1e-3))**3, out)
        return out
    core = np.exp(-hh**2/(2*4.5**2)) * vprof(vv, 0.3, -1.2)
    mid  = np.exp(-hh**2/(2*10.0**2)) * vprof(vv, 0.4, -2.0)
    wide = np.exp(-hh**2/(2*22.0**2)) * vprof(vv, 0.5, -3.5)
    return 1.0*core + 0.35*mid + 0.18*wide

def base_images(d):
    imgs = {}
    def run(i_y):
        i, y = i_y
        dd = Design(f=d.f, R=d.R, nx=d.nx, nz=d.nz, src_off=d.src_off)
        dd.yaw[:] = y
        h, st = dd.trace(NRAYS, seed=100+i)
        return i, h
    with ThreadPoolExecutor(2) as ex:
        for i, h in ex.map(run, list(enumerate(YAWS))):
            imgs[i] = h
    return imgs

def shift_down(img, k):
    if k == 0: return img
    out = np.zeros_like(img)
    if k > 0: out[:-k] = img[k:]
    else: out[-k:] = img[:k]
    return out

def main():
    d = Design(f=F, R=R, nx=NX, nz=NZ)
    import os
    if os.path.exists("base_imgs.npz"):
        z = np.load("base_imgs.npz"); imgs = {i: z[str(i)] for i in range(len(YAWS))}
    else:
        imgs = base_images(d); np.savez("base_imgs.npz", **{str(k): v for k, v in imgs.items()})
    nf = NX*NZ
    direct = imgs[list(imgs)[len(YAWS)//2]][nf]          # Direktlicht (yaw 0)
    pairs = [(iz, ix) for iz in range(NZ) for ix in range(NX//2) if d.act[iz, ix]]
    # Paarbild: linke Facette + gespiegelte (rechte Facette mit -yaw)
    P = np.zeros((len(pairs), len(YAWS), NV, NH), np.float32)
    for j, (iz, ix) in enumerate(pairs):
        for iy in range(len(YAWS)):
            im = imgs[iy][iz*NX+ix]
            P[j, iy] = im + im[:, ::-1]
    T = target()
    tot = P[:, len(YAWS)//2].sum() + direct.sum()
    T = T / T.sum() * tot * 0.97
    # Schilderlicht: oberhalb der Grenze (+0,7° … +4,5°, ±14°) gezielt ~SIGN cd je 1000 lm
    om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
    hh, vv = np.meshgrid(H, V)
    zone = (vv > 0.7) & (vv < 4.5) & (np.abs(hh) < 14)
    tot_lm = tot*1000.0                           # Bezug: Gesamtfluss in den Histogrammen ~ Anteil je 1000 lm
    T = np.where(zone, SIGN*om/1000.0, T)
    W = np.where(vv > 0, 5000.0, 1.0)
    W = np.where((vv > 0) & (vv <= 0.7), 800.0, W)
    W = np.where(zone, 400.0, W)
    choice = [(len(YAWS)//2, 0)] * len(pairs)
    def img(j, c): return shift_down(P[j, c[0]], c[1])
    S = direct + sum(img(j, c) for j, c in enumerate(choice))
    def err(S): return float((W*(T-S)**2).sum())
    print("start err", err(S))
    rng = np.random.default_rng(0)
    for sweep in range(8):
        changed = 0
        for j in rng.permutation(len(pairs)):
            Rj = T - (S - img(j, choice[j]))
            best = (None, np.inf)
            for iy in range(len(YAWS)):
                base = P[j, iy]
                for k in range(-KUP, KMAX+1):
                    sh = shift_down(base, k)
                    e = float((W*(Rj - sh)**2).sum())
                    if e < best[1]: best = ((iy, k), e)
            if best[0] != choice[j]: changed += 1
            S = S - img(j, choice[j]) + img(j, best[0]); choice[j] = best[0]
        print("sweep", sweep, "err", err(S), "changed", changed, flush=True)
        if changed == 0: break
    res = {"f": F, "R": R, "nx": NX, "nz": NZ, "facets": []}
    for j, (iz, ix) in enumerate(pairs):
        y, p = float(YAWS[choice[j][0]]), -0.25*choice[j][1]
        res["facets"].append({"iz": iz, "ix": ix, "yaw": y, "pitch": p})
    json.dump(res, open(OUT, "w"), indent=1)
    np.save("pred.npy", S); np.save("target.npy", T)

if __name__ == "__main__":
    main()

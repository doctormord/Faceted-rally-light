import json, sys, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
import os
_bz = [int(x) for x in os.environ.get("BLOCKZ", "3-6").split("-")]; _bx = [int(x) for x in os.environ.get("BLOCKX", "3-8").split("-")]
CELLS = [(iz, ix) for iz in range(_bz[0], _bz[1] + 1) for ix in range(_bx[0], _bx[1] + 1)]
def tr(fn, dyv, n, seed=11):
    d = eval5.load(fn); d.wallref = True
    dy = np.zeros((d.nz, d.nx))
    for c in CELLS: dy[c] = dyv
    d.dy = dy; h, st = d.trace(n, seed=seed); return h.sum(0)*1000/om, st
def report(fn, n=2_000_000, save=None):
    lo, st = tr(fn, 0.0, n); hi, _ = tr(fn, -6.0, n, seed=12)
    if save: np.save(save + "_lo.npy", lo); np.save(save + "_hi.npy", hi)
    k = lambda cd: cd*3/1000
    L, Hh = k(lo), k(hi); sm = uniform_filter(L, size=(3, 5)); at = lambda v, hh: sm[np.argmin(abs(V - v)), np.argmin(abs(H - hh))]
    I = lo/1000*om; u = I[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum()
    pc = lambda cd: {v: round(float(np.interp(v, V, cd[:, np.abs(H) < 3].mean(1))), 1) for v in (-6, -2, -1, 0, 2, 4, 6, 8)}
    side = round(float((at(-5, 30) + at(-5, -30))/2), 2)
    print(f"{fn}: Abblend nutzbar {u*100:.1f}% | >3,4° max {L[V > 3.4].max():.2f} kcd | Blend {at(0.68, -4.4):.2f} | Seite ±30° {side}")
    print("   Abblend:", pc(L)); print("   Fern:   ", pc(Hh))
for fn in sys.argv[1:]: report(fn)

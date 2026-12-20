import json, numpy as np, eval5
from geom import H, V
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
def ev(dyval=0.0, cells=(), n=1_200_000):
    d = eval5.load("design.json"); d.wallref = True
    dy = np.zeros((d.nz, d.nx))
    for iz, ix in cells: dy[iz, ix] = dyval
    d.dy = dy
    h, st = d.trace(n, seed=5); cd = h.sum(0)*1000/om*3/1000
    c = cd[:, np.abs(H) < 3].mean(1); g = lambda v: round(float(np.interp(v, V, c)), 1)
    return {v: g(v) for v in (-6, -2, -1, 0, 2, 4, 6, 8)}, round(st["wall"]*100, 1) if "wall" in st else None
print("Abblendlicht           ", ev())
hb = np.load("cd_hb.npy")*3/1000; c = hb[:, np.abs(H) < 3].mean(1)
print("Schlitten 6 mm (Ref)   ", {v: round(float(np.interp(v, V, c)), 1) for v in (-6, -2, -1, 0, 2, 4, 6, 8)})
blocks = {"3x4 Mitte iz3-6 ix4-6": [(iz, ix) for iz in (3, 4, 5, 6) for ix in (4, 5, 6)],
          "4x4 Mitte iz3-6 ix4-7": [(iz, ix) for iz in (3, 4, 5, 6) for ix in (4, 5, 6, 7)],
          "6x4 iz3-6 ix3-8": [(iz, ix) for iz in (3, 4, 5, 6) for ix in range(3, 9)]}
for name, cells in blocks.items():
    for dyv in (+4.0, -3.0, -6.0):
        print(f"{name}  {'vor' if dyv > 0 else 'zurück'} {abs(dyv):.0f} mm", ev(dyv, cells), flush=True)

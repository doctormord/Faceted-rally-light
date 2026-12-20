import numpy as np, json, eval5
from geom import H, V
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
CELLS = [(iz, ix) for iz in (3, 4, 5, 6) for ix in range(3, 9)]
out = {}
for dyv in (0.0, -1.5, -3.0, -4.5, -6.0):
    acc = 0
    for sd in range(2):
        d = eval5.load("design_v14.json"); d.wallref = True
        dy = np.zeros((d.nz, d.nx))
        for c in CELLS: dy[c] = dyv
        d.dy = dy; h, st = d.trace(2_000_000, seed=700 + sd + int(-dyv*10)); acc = acc + h.sum(0)
    cd = acc/2*1000/om      # cd/klm
    out[dyv] = cd; print(dyv, round(float(cd.max()), 0), flush=True)
np.savez("block_tables.npz", **{str(k): v for k, v in out.items()})

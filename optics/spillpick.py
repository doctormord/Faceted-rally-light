import json, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
base = json.load(open("design.json"))
d = eval5.load("design.json"); d.wallref = True
h, st = d.trace(1_500_000, seed=9); NX, NZ = d.nx, d.nz
far = ((VV > -2.2) & (VV < -0.4) & (np.abs(HH) < 6)); fg = ((VV < -3.5) & (VV > -12) & (np.abs(HH) < 12))
F = h[:NX*NZ].reshape(NZ, NX, *h.shape[1:])
ff, gg = F[..., far].sum(-1), F[..., fg].sum(-1)
ratio = gg/(ff + 1e-6)
np.set_printoptions(linewidth=200)
print("Ferne %:"); print(np.round(ff*100, 2)); print("Vorfeld %:"); print(np.round(gg*100, 2))
order = sorted([(ratio[iz, ix], iz, ix) for iz in range(NZ) for ix in range(NX // 2) if gg[iz, ix] > 0.002], reverse=True)
print([(round(r, 1), iz, ix) for r, iz, ix in order[:14]])
json.dump([(int(iz), int(ix)) for r, iz, ix in order], open("spill_order.json", "w"))

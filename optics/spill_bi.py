import json, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
BLOCK = {(iz, ix) for iz in (3, 4, 5, 6) for ix in range(3, 9)}
base = json.load(open("design_bi_b0.json"))
d = eval5.load("design_bi_b0.json"); d.wallref = True; h, st = d.trace(1_500_000, seed=9)
far = ((VV > -2.2) & (VV < -0.4) & (np.abs(HH) < 6)); fg = ((VV < -3.5) & (VV > -12) & (np.abs(HH) < 12))
F = h[:d.nz*d.nx].reshape(d.nz, d.nx, *h.shape[1:]); ff, gg = F[..., far].sum(-1), F[..., fg].sum(-1)
cand = sorted([(gg[iz, ix]/(ff[iz, ix] + 1e-6), iz, ix) for iz in range(d.nz) for ix in range(6)
               if (iz, ix) not in BLOCK and (iz, ix) != (6, 0) and gg[iz, ix] > 0.002], reverse=True)
print([(round(r, 1), iz, ix) for r, iz, ix in cand[:10]])
def ev(r, n=1_200_000):
    json.dump(r, open("_sb.json", "w")); dd = eval5.load("_sb.json"); dd.wallref = True
    hh, s = dd.trace(n, seed=7); cd = hh.sum(0)*1000/om*3/1000; sm = uniform_filter(cd, size=(3, 5))
    at = lambda v, x: (sm[np.argmin(abs(V - v)), np.argmin(abs(H - x))] + sm[np.argmin(abs(V - v)), np.argmin(abs(H + x))])/2
    c = cd[:, np.abs(H) < 3].mean(1)
    return dict(m1=round(float(np.interp(-1, V, c)), 1), s20=round(float(at(-5, 20)), 2), s30=round(float(at(-5, 30)), 2),
                blend=round(float(sm[np.argmin(abs(V - 0.68)), np.argmin(abs(H + 4.4))]), 3), up=round(float(sm[V > 3.4].max()), 3))
print("ohne", ev(base))
for k in (3, 4, 6):
    for cx in (0.04, 0.06):
        sel = {(iz, ix) for _, iz, ix in cand[:k]}; r = json.loads(json.dumps(base))
        for f in r["facets"]:
            ixm = f["ix"] if f["ix"] < 6 else 11 - f["ix"]
            if (f["iz"], ixm) in sel: f["cx"] = cx; f["role"] = "Seitenlicht (horizontal gewölbt)"
        print(k, cx, ev(r), flush=True)

import json, sys, numpy as np, eval5, itertools
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
base = json.load(open("design.json"))
def ev(r, n=900_000):
    json.dump(r, open("_c.json", "w")); d = eval5.load("_c.json"); d.wallref = True
    h, st = d.trace(n, seed=7); I = h.sum(0); cd = I*1000/om*3/1000
    u = I[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum(); sm = uniform_filter(cd, size=(3, 5))
    at = lambda v, hh: (sm[np.argmin(abs(V - v)), np.argmin(abs(H - hh))] + sm[np.argmin(abs(V - v)), np.argmin(abs(H + hh))])/2
    c = cd[:, np.abs(H) < 2].mean(1)
    return u*100, c[np.argmin(abs(V + 1))], c[np.argmin(abs(V + 6))], at(-5, 20), at(-5, 30), at(-5, 40), cd[V > 3.4].max()
print("ref", np.round(ev(base), 2))
for rows, cols, cx in [((5, 6), range(2, 10), 0.03), ((5, 6), range(2, 10), 0.06), ((4, 5, 6), range(1, 11), 0.04), ((6,), range(1, 11), 0.08)]:
    r = json.loads(json.dumps(base))
    for fc in r["facets"]:
        if fc["iz"] in rows and fc["ix"] in cols: fc["cx"] = cx if fc["ix"] < 6 else cx
    print(rows, list(cols)[0], list(cols)[-1], cx, np.round(ev(r), 2), flush=True)

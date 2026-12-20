import json, numpy as np, eval5, sys
from geom import H, V
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
base = json.load(open("design.json"))
def ev(r, n=1_200_000):
    json.dump(r, open("_st.json", "w")); d = eval5.load("_st.json"); d.wallref = True
    h, st = d.trace(n, seed=5); I = h.sum(0); cd = I*1000/om*3/1000
    c = cd[:, np.abs(H) < 3].mean(1); g = lambda v: round(float(np.interp(v, V, c)), 1)
    return {v: g(v) for v in (-6, -2, -1, 0, 2, 4, 6, 8)}, I, h
p0, I0, h0 = ev(base)
NX = 12
F = h0[:-1].reshape(7, NX, *h0.shape[1:]) if h0.shape[0] == 7*NX + 1 else None
if F is not None:
    tot = F.sum((-1, -2)); print("Lichtstrom je Facette (% der LED), Zeilen iz 0..6:"); print(np.round(tot*100, 1))
print("Abblendlicht        ", p0)
hb = np.load("cd_hb.npy")*3/1000; c = hb[:, np.abs(H) < 3].mean(1)
print("Schlitten 6 mm (Ref)", {v: round(float(np.interp(v, V, c)), 1) for v in (-6, -2, -1, 0, 2, 4, 6, 8)})
groups = {"iz5-6, ix3-8 (12)": [(iz, ix) for iz in (5, 6) for ix in range(3, 9)],
          "iz4-6, ix2-9 (24)": [(iz, ix) for iz in (4, 5, 6) for ix in range(2, 10)],
          "iz3-6, ix2-9 (32)": [(iz, ix) for iz in (3, 4, 5, 6) for ix in range(2, 10)]}
for name, G in groups.items():
    for dp in (3.0, 5.0, 7.0):
        r = json.loads(json.dumps(base))
        for fc in r["facets"]:
            if (fc["iz"], fc["ix"]) in G: fc["pitch"] = fc["pitch"] + dp
        p, I, _ = ev(r); print(f"{name} +{dp:.0f}°  ", p, flush=True)

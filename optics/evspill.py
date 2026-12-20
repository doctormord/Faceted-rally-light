import json, sys, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
def run(fn, n=2_000_000, save=None):
    r = json.load(open(fn))
    for fc in r["facets"]:
        if fc["iz"] == 6 and fc["ix"] == 0: fc.update(pitch=4.0, yaw=0.0, cx=0.03, cz=-0.004, role="Schilderlicht (gewölbte Streufacette)")
    r["walls"] = "verchromt"; fn2 = fn.replace(".json", "_s.json"); json.dump(r, open(fn2, "w"), indent=1)
    d = eval5.load(fn2); d.wallref = True
    h, st = d.trace(n, seed=101); I = h.sum(0); cd = I*1000/om*3/1000   # kcd bei 3000 lm
    if save: np.save(save, I*1000/om)
    u = I[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum()
    sm = uniform_filter(cd, size=(3, 5)); at = lambda v, hh: sm[np.argmin(abs(V - v)), np.argmin(abs(H - hh))]
    c = cd[:, np.abs(H) < 2].mean(1)
    side = {f"±{a}°": round(float((at(-5, a) + at(-5, -a))/2), 2) for a in (15, 20, 30, 40, 50)}
    print(f"{fn}: nutzbar {u*100:.1f}% | Spitze {cd.max():.1f} kcd @v{V[np.argmax(c)]:.2f} | -1° {c[np.argmin(abs(V+1))]:.1f} | >3,4° max {cd[V>3.4].max():.2f} | Blend {at(0.68,-4.4):.2f} kcd")
    print("   Seitenlicht bei -5° (kcd):", side)
for fn in sys.argv[1:]: run(fn)

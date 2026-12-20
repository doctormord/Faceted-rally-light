import json, sys, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
def run(fn, n=2_000_000, sign=True, save=None):
    r = json.load(open(fn))
    if sign:
        for fc in r["facets"]:
            if fc["iz"] == 6 and fc["ix"] == 0: fc.update(pitch=4.0, yaw=0.0, cx=0.05, cz=-0.006, role="Schilderlicht (gewölbte Streufacette)")
        r["walls"] = "verchromt"; fn2 = fn.replace(".json", "_s.json"); json.dump(r, open(fn2, "w"), indent=1)
    d = eval5.load(fn2); d.wallref = True
    h, st = d.trace(n, seed=101); I = h.sum(0); cd = I*1000/om
    if save: np.save(save, cd)
    u = I[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum(); Ih = cd.max(0)
    sm = uniform_filter(cd, size=(1, 5)); at = lambda v, hh: sm[np.argmin(abs(V - v)), np.argmin(abs(H - hh))]
    c = cd[:, np.abs(H) < 2].mean(1); prof = {v: c[np.argmin(abs(V - v))] for v in (-1, -1.5, -2, -3, -4, -6, -9)}
    vpk = V[np.argmax(c)]
    E = lambda v: 3*prof[v]/(1/np.tan(np.radians(-v)))**2/np.tan(np.radians(-v))*np.tan(np.radians(-v))  # placeholder
    gl = lambda v: 3*prof[v]*1.0/((1/np.tan(np.radians(-v)))**3)   # Boden-lx bei 1 m, 3000 lm
    print(f"{fn}: nutzbar {u*100:.1f}% Spitze {cd.max():.0f} @v{vpk:.2f} | 10%-Breite ±{H[Ih>=.1*Ih.max()][-1]:.0f}° | >3,4° {cd[V>3.4].max():.0f} | v+4 {at(4,0):.0f} | Blend {at(0.68,-4.4):.0f}")
    print("   Profil", {k: int(v) for k, v in prof.items()}, "| Boden lx 57m/9,5m/6,3m:", round(gl(-1), 3), round(gl(-6), 1), round(gl(-9), 1), "| Verh.", int(gl(-6)/gl(-1)))
for fn in sys.argv[1:]: run(fn)

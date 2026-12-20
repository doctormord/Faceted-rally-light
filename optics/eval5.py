import numpy as np, json, sys, evaluate
from geom import H, V
from scipy.ndimage import uniform_filter
HH, VV = np.meshgrid(H, V); om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
def load(fn):
    import shutil; shutil.copy(fn, "_tmp_design.json")
    r = json.load(open(fn)); d = evaluate.Design(f=r["f"], R=r["R"], nx=r["nx"], nz=r["nz"], Rz=r.get("Rz"), relief=__import__("config").relief_boxes())
    for fc in r["facets"]:
        iz, ix = fc["iz"], fc["ix"]; j = d.nx - 1 - ix
        d.yaw[iz, ix], d.pit[iz, ix] = fc["yaw"], fc["pitch"]; d.yaw[iz, j], d.pit[iz, j] = -fc["yaw"], fc["pitch"]
        d.cx[iz, ix] = d.cx[iz, j] = fc.get("cx", 0.0); d.cz[iz, ix] = d.cz[iz, j] = fc.get("cz", 0.0)
    return d
def ev(fn, n=4_000_000, save=None):
    d = load(fn); hs = []; st = None
    for sd in range(2):
        h, s = d.trace(n//2, seed=70 + sd); hs.append(h.sum(0)); st = st or s
    I = sum(hs)/2; cd = I*1000/om
    if save: np.save(save, cd)
    u = I[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum(); core = I[(VV > -4) & (VV < 0.5) & (np.abs(HH) < 15)].sum()
    sm = uniform_filter(cd, size=(1, 5)); at = lambda v, h: sm[np.argmin(abs(V - v)), np.argmin(abs(H - h))]
    p = cd[:, np.abs(H) < 2].mean(1); Ih = cd.max(0)
    print(f"{fn}: nutzbar {u*100:.1f}%  Kern {core*100:.1f}%  | Spitze {cd.max():.0f} cd/klm bei {V[np.unravel_index(cd.argmax(), cd.shape)[0]]:+.2f}°")
    print(f"   Bilanz: reflektiert {st['refl_out']*100:.1f} direkt {st['direct']*100:.1f} absorbiert {st['refl_loss']*100:.1f} Wand-schwarz {st['wall']*100:.1f} oben {st['top']*100:.1f} | Breite 50% {Ih.max() and H[Ih>=.5*Ih.max()][[0,-1]]} 10% {H[Ih>=.1*Ih.max()][[0,-1]]}")
    print(f"   Grenze 50→1%: {V[np.where(p > .5*p.max())[0].max()]} → {V[np.where(p > .01*p.max())[0].max()]} | über +3,4°: {cd[V > 3.4].max():.0f}  Blendpunkt {at(0.68, -4.4):.0f}  Schild v+2: {at(2, 0):.0f} cd/klm")
    return d, cd
if __name__ == "__main__":
    for fn in sys.argv[1:]: ev(fn)

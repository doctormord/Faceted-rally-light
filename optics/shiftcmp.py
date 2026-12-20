import numpy as np, eval5, sys
from geom import H, V
from config import relief_boxes
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
for s_mm in map(float, sys.argv[1:]):
    off = 0.3 - s_mm
    d = eval5.load("design.json"); d.wallref = True; d.src_off = off
    d.relief = [(b[0], b[1], b[2]-off+0.3, b[3]-off+0.3, b[4]) for b in relief_boxes()]
    h, s = d.trace(2_000_000, seed=31); cd = h.sum(0)*1000/om*3/1000   # kcd bei 3000 lm
    c = cd[:, np.abs(H) < 3].mean(1); np.save(f"cd_s{s_mm:g}.npy", h.sum(0)*1000/om)
    up = h.sum(0)[(VV > 0)].sum()*100; vmax = V[np.where(c > 1.0)[0].max()]
    print(f"{s_mm} mm:", {v: round(float(c[np.argmin(abs(V - v))]), 1) for v in (-6, -2, 0, 2, 4, 6, 8, 10, 12)}, f"| über 0°: {up:.0f}% | >1 kcd bis +{vmax:.1f}° | off {s['off_grid']*100:.1f}%", flush=True)

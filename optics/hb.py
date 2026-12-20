import numpy as np, eval5, sys
from geom import H, V
from config import relief_boxes
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]; HH, VV = np.meshgrid(H, V)
for off in [0.3, -0.5, -1.0, -1.5, -2.0, -3.0, -4.4]:
    d = eval5.load("design.json"); d.wallref = True; d.src_off = off
    d.relief = [(b[0], b[1], b[2]-off+0.3, b[3]-off+0.3, b[4]) for b in relief_boxes()]
    h, s = d.trace(1_500_000, seed=11); cd = h.sum(0)*1000/om
    c = cd[:, np.abs(H) < 2].mean(1); g = lambda v: int(c[np.argmin(abs(V - v))])
    u = h.sum(0)[(VV > -12) & (VV < 4) & (np.abs(HH) < 40)].sum()
    print(f"src_off {off:+.1f} (LED {0.3-off:.1f} mm vor) | Spitze {int(cd.max())} @v{V[np.argmax(c)]:+.2f} | v+2 {g(2)} v+1 {g(1)} v0 {g(0)} v-1 {g(-1)} v-2 {g(-2)} v-4 {g(-4)} v-8 {g(-8)} | -12..+4 {u*100:.0f}%", flush=True)

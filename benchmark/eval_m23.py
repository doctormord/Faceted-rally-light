import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OPT = os.path.join(HERE, '../optics'); sys.path.insert(0, OPT); os.chdir(OPT)
__file__ = os.path.join(HERE, 'bench2.py'); exec(open(os.path.join(HERE, 'bench2.py')).read().split('def show(')[0])
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
import evbi2
from geom import H, V
from scipy.ndimage import uniform_filter
evbi2.CELLS = [(iz, ix) for iz in range(3, 8) for ix in range(3, 13)]
[evbi2.report(f, n=3_000_000, save=os.path.join(HERE, 'out', f[:-5])) for f in ('design_m2.json', 'design_m3.json')]
HH, VV = np.meshgrid(H, V); om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
print(f"\n{'':10s} {'nutzb.':>6} {'AbS30':>6} {'AbS20':>6} {'Blend':>6} {'>3,4':>5} {'FeS20':>6} {'FeS30':>6} | 116 W: {'Fern kcd':>8} {'1lx':>5} {'Korr≥3':>6} {'lm':>6} | {'Abbl kcd':>8} {'Korr≥3':>6} {'≥10':>5} | Fern 0/5/10/15/20/30° kcd")
for t in ['design_v15b', 'design_w1s', 'design_m1', 'design_m2', 'design_m3']:
    lo = np.load(os.path.join(HERE, 'out', f'{t}_lo.npy')); hi = np.load(os.path.join(HERE, 'out', f'{t}_hi.npy'))
    L = lo*3/1000; Hh = hi*3/1000; sm = uniform_filter(L, size=(3, 5)); smh = uniform_filter(Hh, size=(3, 5))
    at = lambda s, v, h: s[np.argmin(abs(V - v)), np.argmin(abs(H - h))]
    u = (lo/1000*om)[(VV > -12) & (VV < 1.0) & (np.abs(HH) < 40)].sum()*100
    lm = 12180; rf = metrics(hi[:200, :]*lm/1000, lm); rl = metrics(lo[:200, :]*lm/1000, lm); th = hi[:200, :]*lm/1000
    print(f"{t[7:]:10s} {u:6.1f} {(at(sm,-5,30)+at(sm,-5,-30))/2:6.2f} {(at(sm,-3,20)+at(sm,-3,-20))/2:6.2f} {at(sm,0.68,-4.4):6.2f} {L[V>3.4].max():5.2f} {(at(smh,-1,20)+at(smh,-1,-20))/2:6.2f} {(at(smh,-2,30)+at(smh,-2,-30))/2:6.2f} | {rf['Ipk']:8.0f} {rf['r1']:5.0f} {rf['A3c']:6.0f} {rf['Fc']:6.0f} | {rl['Ipk']:8.0f} {rl['A3c']:6.0f} {rl['A10c']:5.0f} |", ' '.join(f'{interp(th, h, -0.5)/1000:5.0f}' for h in (0, 5, 10, 15, 20, 30)))

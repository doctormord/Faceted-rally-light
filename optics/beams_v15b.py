"""Lichtverteilungen für die Reflektor-Simulation: Blockstellungen 0 … −6 mm, Design per Argument."""
import sys, json, base64, numpy as np
fn, out = sys.argv[1], sys.argv[2]; sys.argv = sys.argv[:1]   # evbi2 wertet sys.argv beim Import aus
import evbi2
dys = [0.0, -1.5, -3.0, -4.5, -6.0]
T = [evbi2.tr(fn, dy, 3_000_000, seed=11 + k)[0] for k, dy in enumerate(dys)]
from scipy.ndimage import gaussian_filter
T = np.clip(np.array(T), 0, None)
T = np.array([gaussian_filter(t, (0.3/0.25, 1.2/0.5), mode='constant') for t in T])   # wie lamps.json (Spiel, Lichttest)
mx = float(T.max())
q = np.round(np.log1p(T)/np.log1p(mx)*65535).astype('<u2')   # logarithmisch codiert (wie die Seite liest: expm1(u/65535·log1p(max)))
from geom import H, V
open(out + "/beams.bin", "wb").write(q.tobytes())
json.dump(dict(dy=dys, nv=len(V), nh=len(H), v0=float(V[0]), dv=float(V[1]-V[0]), h0=float(H[0]), dh=float(H[1]-H[0]), max=mx,
               data=base64.b64encode(q.tobytes()).decode()), open(out + "/beams.json", "w"))
print("max cd/klm", round(mx), [round(t.max()) for t in T])

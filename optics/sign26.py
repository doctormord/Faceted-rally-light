import json, itertools, numpy as np, eval5
from geom import H, V
from scipy.ndimage import uniform_filter
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
base = json.load(open("design_f26far.json")); res = []
for p, cx, cz in itertools.product([3.0, 4.0, 5.0], [0.03, 0.05, 0.08], [-0.004, -0.008]):
    r = json.loads(json.dumps(base))
    for fc in r["facets"]:
        if fc["iz"] == 6 and fc["ix"] == 0: fc.update(pitch=p, yaw=0.0, cx=cx, cz=cz)
    json.dump(r, open("_t.json", "w")); d = eval5.load("_t.json"); d.wallref = True
    h, st = d.trace(700_000, seed=3); cd = h.sum(0)*1000/om; sm = uniform_filter(cd, size=(3, 7))
    z = sm[(V > 1.2) & (V < 4.5)][:, np.abs(H) < 10]
    res.append((p, cx, cz, sm[np.argmin(abs(V-4)), 120], z.mean(), sm[V > 3.4].max(), sm[np.argmin(abs(V-0.68)), np.argmin(abs(H+4.4))]))
    print("p %.1f cx %.2f cz %.3f | v+4 %5.0f Zone %5.0f | >3,4 max %5.0f | Blend %5.0f" % res[-1], flush=True)

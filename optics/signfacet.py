import numpy as np, json, itertools, evaluate
from geom import H, V
om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
zone = (V[:, None] > 0.7) & (V[:, None] < 4.5) & (np.abs(H[None, :]) < 14)
band = ((V[:, None] > 0) & (V[:, None] <= 0.7)) & (H[None, :] < 1e9)
high = (V[:, None] >= 4.5) & (H[None, :] < 1e9)
IZ, IXL, IXR = 4, 0, 9
def run(p, y, cx, cz, n=600000):
    d = evaluate.load()
    d.pit[IZ, IXL] = d.pit[IZ, IXR] = p; d.yaw[IZ, IXL], d.yaw[IZ, IXR] = -y, y
    d.cx[IZ, IXL] = d.cx[IZ, IXR] = cx; d.cz[IZ, IXL] = d.cz[IZ, IXR] = cz
    h, st = d.trace(n, seed=5)
    cd = (h[IZ*10 + IXL] + h[IZ*10 + IXR])*1000/om
    return cd
res = []
for p, y, cx, cz in itertools.product([1.5, 2.25, 3.0], [0, 4], [0, 0.015, 0.03, -0.015], [0, 0.004, 0.01]):
    cd = run(p, y, cx, cz); z = cd[zone]
    res.append((p, y, cx, cz, z.mean(), np.percentile(z, 25), cd[band].max(), cd[high].max(), cd.sum()))
res.sort(key=lambda r: -(min(r[4], 70) + 0.5*r[5] - 0.4*max(0, r[6] - 80) - 2*r[7]))
for r in res[:8]: print("pitch %.2f yaw %d cx %+.3f cz %.3f | Zone Mittel %5.1f p25 %5.1f | Band max %6.1f | >4.5° max %5.1f" % r[:8])
json.dump([list(map(float, r[:4])) for r in res[:3]], open("signfacet_best.json", "w"))

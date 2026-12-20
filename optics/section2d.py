import numpy as np, manifold3d as m3
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import build_parts as bp
from config import *
def mf(fn):
    z = np.load(fn); return m3.Manifold(m3.Mesh(vert_properties=z["v"].astype(np.float32), tri_verts=z["f"].astype(np.uint32)))
B, Hs, L = mf("reflektor_koerper.npz"), mf("kuehlkoerper_alu.npz"), mf("led_2833_200W.npz")
def section(M, x):
    polys = M.rotate([0, -90, 0]).slice(x).to_polygons()
    return [np.c_[p[:, 1], -p[:, 0]] for p in polys]     # -> (y, z)
pitch = FIN_T + FIN_GAP
fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
for ax, xc in zip(axs, (0.0, 26.7)):
    xf = xc - pitch/2           # benachbarte Rippe (liegt hinter der Schnittebene)
    for p in section(B, xf): ax.add_patch(Polygon(p, closed=True, fc="#e5e7eb", ec="#9ca3af", lw=0.6, zorder=1))
    for M, fc in ((B, "#6b7280"), (Hs, "#93a8c4"), (L, "#f59e0b")):
        for p in section(M, xc): ax.add_patch(Polygon(p, closed=True, fc=fc, ec="k", lw=0.5, zorder=2))
    ax.plot([0], [0], "r+", ms=12, mew=2, zorder=5); ax.annotate("Brennpunkt", (0, 0), (6, -9), fontsize=8, color="r")
    # Luftweg im Kanal
    kw = dict(arrowstyle="-|>", mutation_scale=14, color="#2563eb", lw=1.6, zorder=6)
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch((20, -82), (-12, -55), connectionstyle="arc3,rad=-0.15", **kw))
    ax.add_patch(FancyArrowPatch((-12, -55), (-33, -8), connectionstyle="arc3,rad=-0.1", **kw))
    ax.add_patch(FancyArrowPatch((-33, -8), (-36, 30), **kw))
    ax.add_patch(FancyArrowPatch((-20, 50), (-20, 75), **dict(kw, color="#dc2626")))
    ax.text(-44, 33, "Austritt\noben", color="#2563eb", fontsize=9)
    ax.text(18, -88, "Zuluft unten", color="#2563eb", fontsize=9)
    ax.text(-18, 77, "Kühlkörper: Kamin nach oben", color="#dc2626", fontsize=9)
    ax.set_xlim(-50, 40); ax.set_ylim(-95, 85); ax.set_aspect("equal"); ax.grid(alpha=.3)
    ax.set_xlabel("y (vorn →) [mm]"); ax.set_ylabel("z [mm]")
    ax.set_title(f"Schnitt x = {xc:.1f} mm (dunkel); hell = Rippe dahinter bei x = {xf:.1f}", fontsize=10)
plt.suptitle("Seitenschnitt: Reflektorschale (grau), Rippenfläche (hell), Alu-Kühlkörper (blau), LED (orange)", fontsize=11)
plt.tight_layout(); plt.savefig("schnitt.png", dpi=90)

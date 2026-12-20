"""Lichtbild-Tafel: Lichtstärkeverteilung + Hersteller-Stil-Lichtbilder + Fahrbahn."""
import numpy as np, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from roadplot import plot_beam, plot, legend
from geom import H, V
cd = np.load("cd.npy"); pk = cd.max()
fig = plt.figure(figsize=(12, 15)); gs = fig.add_gridspec(4, 1, height_ratios=[1.1, 1, 1, 1])
ax = fig.add_subplot(gs[0]); lm = 3000; c = cd*lm/1000
im = ax.imshow(c/1000, origin="lower", extent=[H[0]-.25, H[-1]+.25, V[0]-.125, V[-1]+.125], aspect="auto", cmap="inferno")
ax.contour(H, V, c, levels=pk*lm/1000*np.array([.01, .05, .1, .25, .5, .75, .9]), colors="w", linewidths=.5)
ax.axhline(0, color="c", ls="--", lw=.8); ax.set_xlim(-45, 45); ax.set_ylim(-12, 3)
ax.set_xlabel("horizontal [°]"); ax.set_ylabel("vertikal [°]")
ax.set_title(f"Lichtstärke bei {lm} lm LED-Lichtstrom [kcd], Peak {pk*lm/1e6:.1f} kcd = {pk*lm/1e5:.0f} lx auf 10 m; Konturen 1/5/10/25/50/75/90 %")
plt.colorbar(im, ax=ax)
for i, lm in enumerate((3000, 15000)):
    a = fig.add_subplot(gs[1+i]); reach = round(np.sqrt(pk*lm/1000))
    plot_beam(a, cd*lm/1000, f"Lichtbild im Hersteller-Stil (E = I/d² senkrecht zum Strahl), {lm} lm LED – 1 lx bis {reach} m",
              xmax=40, ymax=450 if lm > 5000 else 200)
    legend(a)
a = fig.add_subplot(gs[3])
r = plot(a, cd*15, "Zum Vergleich: waagerechte Fahrbahn (streifend), 15000 lm, Lampe 1 m hoch, Grenze auf −0,57° geneigt",
         h=1.0, cut_aim=-0.57, xmax=20, ymax=120)
legend(a)
plt.tight_layout(); plt.savefig("lichtbild.png", dpi=85)

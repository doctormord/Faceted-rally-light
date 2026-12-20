"""Exakter Raytrace des optimierten Entwurfs + Plots (Intensität, Wand 10 m, Fahrbahn-Draufsicht)."""
import numpy as np, json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from geom import Design, H, V

def load(fn="design.json"):
    r = json.load(open(fn))
    d = Design(f=r["f"], R=r["R"], nx=r["nx"], nz=r["nz"], Rz=r.get("Rz"), relief=__import__("config").relief_boxes())
    for fc in r["facets"]:
        iz, ix = fc["iz"], fc["ix"]
        d.yaw[iz, ix], d.pit[iz, ix] = fc["yaw"], fc["pitch"]
        d.yaw[iz, d.nx-1-ix], d.pit[iz, d.nx-1-ix] = -fc["yaw"], fc["pitch"]
        d.cx[iz, ix] = d.cx[iz, d.nx-1-ix] = fc.get("cx", 0.0); d.cz[iz, ix] = d.cz[iz, d.nx-1-ix] = fc.get("cz", 0.0)
    return d

def main(lm=1000.0, mount_h=1.0, nrays=6_000_000):
    d = load()
    h, st = d.trace(nrays, seed=7)
    I = h.sum(0)
    om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(V))[:, None]
    cd = I*lm/om                              # cd pro 1000 lm LED-Lichtstrom
    up = cd[V > 0.5].max(); peak = cd.max()
    iv, ih = np.unravel_index(cd.argmax(), cd.shape)
    print(json.dumps(st)); print(f"Peak {peak:.0f} cd/klm at h={H[ih]:.2f} v={V[iv]:.2f}; max above +0.5°: {up:.1f} cd/klm")
    # Gradient an der Grenze (Mitte, |h|<2)
    prof = cd[:, np.abs(H) < 2].mean(1)
    np.save("cd.npy", cd)
    fig, ax = plt.subplots(3, 1, figsize=(10, 13))
    # 1) Isocandela
    lv = peak*np.array([0.01, 0.03, 0.1, 0.25, 0.5, 0.75, 0.9])
    im = ax[0].imshow(cd, origin="lower", extent=[H[0]-.25, H[-1]+.25, V[0]-.125, V[-1]+.125], aspect="auto", cmap="inferno")
    ax[0].contour(H, V, cd, levels=lv, colors="w", linewidths=0.6)
    ax[0].axhline(0, color="c", lw=0.8, ls="--"); ax[0].set_xlim(-45, 45); ax[0].set_ylim(-16, 4)
    ax[0].set_xlabel("horizontal [°]"); ax[0].set_ylabel("vertikal [°]")
    ax[0].set_title(f"Lichtstärke (cd je 1000 lm LED), Peak {peak:.0f} cd/klm, Konturen 1/3/10/25/50/75/90 %")
    plt.colorbar(im, ax=ax[0])
    # 2) vertikaler Schnitt Mitte
    ax[1].semilogy(V, np.maximum(prof, 1e-2), label="Mitte |h|<2°")
    for hh in (10, 20, 30):
        ax[1].semilogy(V, np.maximum(cd[:, np.abs(H-hh) < 1].mean(1), 1e-2), label=f"h={hh}°")
    ax[1].axvline(0, color="k", lw=0.7, ls="--"); ax[1].set_xlim(-15, 4); ax[1].set_ylim(0.5, peak*2)
    ax[1].set_xlabel("vertikal [°]"); ax[1].set_ylabel("cd/klm"); ax[1].legend(); ax[1].grid(alpha=.3)
    ax[1].set_title("Vertikalschnitte – Schärfe der Hell-Dunkel-Grenze")
    # 3) Fahrbahn-Draufsicht, Lampe in mount_h Höhe, ohne Neigung -> Grenze horizontal; 1° nach unten geneigt
    tilt = 1.0
    X = np.linspace(-15, 15, 301); Yd = np.linspace(2, 80, 391)
    XX, YY = np.meshgrid(X, Yd)
    hang = np.degrees(np.arctan2(XX, YY)); dist = np.hypot(XX, YY)
    vang = -np.degrees(np.arctan2(mount_h, dist)) + tilt
    from scipy.interpolate import RegularGridInterpolator
    f = RegularGridInterpolator((V, H), cd, bounds_error=False, fill_value=0)
    Ival = f(np.stack([vang, hang], -1))
    r2 = XX**2 + YY**2 + mount_h**2
    E = Ival*mount_h/r2**1.5
    im = ax[2].imshow(E, origin="lower", extent=[X[0], X[-1], Yd[0], Yd[-1]], aspect="auto", cmap="magma",
                      vmax=np.percentile(E, 99.5))
    cs = ax[2].contour(X, Yd, E, levels=[0.1, 0.3, 1, 3, 10], colors="w", linewidths=0.6)
    ax[2].clabel(cs, fmt="%g lx", fontsize=7)
    ax[2].set_xlabel("quer [m]"); ax[2].set_ylabel("voraus [m]")
    ax[2].set_title(f"Fahrbahn-Beleuchtungsstärke je 1000 lm, Lampe {mount_h} m hoch, 1° nach unten geneigt")
    plt.colorbar(im, ax=ax[2]); plt.tight_layout(); plt.savefig("beam.png", dpi=110)
    # Wand 10 m
    E10 = cd/100.0
    print(f"10 m Wand: Peak {E10.max():.1f} lx/klm")
    return d, cd, st

if __name__ == "__main__":
    main()

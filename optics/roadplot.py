"""Fahrbahn-Isolux in absoluten lx, Stil wie Hersteller-Lichtbilder."""
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from scipy.interpolate import RegularGridInterpolator
from geom import H, V

LEVELS = [1, 2, 5, 10, 20, 50]
COLORS = ["#fde68a", "#fcd34d", "#fbbf24", "#f59e0b", "#ea580c", "#b91c1c"]

def road_E(cd, h=1.0, cut_aim=-0.57, xmax=40, ymax=200):
    """cd: Lichtstärke [cd] auf (V,H)-Raster, HD-Grenze (0°) wird auf cut_aim geneigt."""
    X = np.linspace(-xmax, xmax, 401); Y = np.linspace(0.5, ymax, 800)
    XX, YY = np.meshgrid(X, Y)
    hang = np.degrees(np.arctan2(XX, YY))
    vang = -np.degrees(np.arctan2(h, np.hypot(XX, YY))) - cut_aim   # Lampenwinkel
    f = RegularGridInterpolator((V, H), cd, bounds_error=False, fill_value=0)
    I = f(np.stack([vang, hang], -1))
    r2 = XX**2 + YY**2 + h**2
    return X, Y, I*h/r2**1.5

def plot(ax, cd, title, h=1.0, cut_aim=-0.57, xmax=40, ymax=200):
    X, Y, E = road_E(cd, h, cut_aim, xmax, ymax)
    cmap = ListedColormap(COLORS); norm = BoundaryNorm(LEVELS + [1e9], len(COLORS))
    Em = np.ma.masked_less(E, LEVELS[0])
    ax.pcolormesh(Y, X, Em.T, cmap=cmap, norm=norm, shading="auto")
    ax.contour(Y, X, E.T, levels=LEVELS, colors="k", linewidths=0.4)
    ax.set_xlim(0, ymax); ax.set_ylim(-xmax, xmax); ax.set_aspect("auto")
    ax.grid(ls="--", alpha=.5); ax.set_xlabel("voraus [m]"); ax.set_ylabel("seitlich [m]")
    ax.set_title(title, fontsize=10)
    # Reichweiten auf der Mittellinie
    c = E[:, len(X)//2]
    reach = {L: (Y[c >= L].max() if (c >= L).any() else 0) for L in LEVELS}
    return reach

def legend(ax):
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=f"≥ {l} lx") for c, l in zip(COLORS, LEVELS)],
              loc="upper right", fontsize=8)

def plot_beam(ax, cd, title, xmax=40, ymax=400):
    """Hersteller-Stil (Fernscheinwerfer-Lichtbild): E = I/d² senkrecht zum Strahl,
    I(h) = Lichtstärke im Kern der Keule (Maximum über die Vertikale je Horizontalwinkel)."""
    Ih = cd.max(0)
    X = np.linspace(-xmax, xmax, 401); Y = np.linspace(0.5, ymax, 1200)
    XX, YY = np.meshgrid(X, Y)
    hang = np.degrees(np.arctan2(XX, YY))
    E = np.interp(hang, H, Ih) / (XX**2 + YY**2)
    cmap = ListedColormap(COLORS); norm = BoundaryNorm(LEVELS + [1e9], len(COLORS))
    ax.pcolormesh(Y, X, np.ma.masked_less(E, 1).T, cmap=cmap, norm=norm, shading="auto")
    ax.contour(Y, X, E.T, levels=LEVELS, colors="k", linewidths=0.4)
    ax.set_xlim(0, ymax); ax.set_ylim(-xmax, xmax)
    ax.grid(ls="--", alpha=.5); ax.set_xlabel("voraus [m]"); ax.set_ylabel("seitlich [m]"); ax.set_title(title, fontsize=10)
    return {L: round(float(np.sqrt(Ih.max()/L))) for L in LEVELS}

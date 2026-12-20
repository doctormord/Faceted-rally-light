"""Geometrie des facettierten Reflektors + Aufruf des C-Raytracers.
Koordinaten: x rechts, y nach vorn (Strahlrichtung), z nach oben. Brennpunkt F = Ursprung.
LED strahlt nach unten (-z), Vorderkante des Chip-Arrays liegt SRC_OFF hinter F.
Facette (iz, ix) = Paraboloid mit eigener Achse (+ optionale Wölbung cx, cz) als Höhenfeld y = Y_c(x,z).
radial=True: Zellgrenzen verlaufen auf Strahlen aus dem Brennpunkt (Zelle über die Projektion der Richtung
auf das Basis-Paraboloid), dadurch trifft Licht aus der LED kaum auf Stufenwände.
Öffnung: Halbellipse R (halbe Breite) × Rz (Tiefe nach unten) in der Basis-Projektion.
"""
import numpy as np, subprocess, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
NH, NV = 240, 201
H = -60 + 0.5*np.arange(NH) + 0.25
V = -30 + 0.25*np.arange(NV) + 0.125

class Design:
    def __init__(s, f=25.0, R=62.0, nx=10, nz=5, src_off=0.3, rho=0.85,
                 dies=6, die=1.2, pitch=1.4, relief=None, Rz=None, radial=False, oy=0.0):
        s.f, s.R, s.nx, s.nz = f, R, nx, nz
        s.Rz = R if Rz is None else Rz; s.radial = radial; s.oy = oy
        s.src_off, s.rho, s.dies, s.die, s.pitch = src_off, rho, dies, die, pitch
        s.relief = relief
        s.dx, s.dz = 2*R/nx, s.Rz/nz
        s.yaw = np.zeros((nz, nx)); s.pit = np.zeros((nz, nx)); s.cx = np.zeros((nz, nx)); s.cz = np.zeros((nz, nx))
        s.act = np.zeros((nz, nx), bool)
        for iz in range(nz):
            for ix in range(nx):
                x0, x1 = -R+ix*s.dx, -R+(ix+1)*s.dx
                z0, z1 = -s.Rz+iz*s.dz, -s.Rz+(iz+1)*s.dz
                xn = 0 if x0 < 0 < x1 else min(abs(x0), abs(x1))
                zn = min(abs(z0), abs(z1))
                s.act[iz, ix] = (xn/R)**2 + (zn/s.Rz)**2 < 0.999
        s._cen = None

    def inell(s, xb, zb): return ((xb/s.R)**2 + (zb/s.Rz)**2 <= 1) & (zb <= 0)

    def centers(s):
        if s._cen is not None: return s._cen
        out = np.zeros((s.nz, s.nx, 2))
        for iz in range(s.nz):
            for ix in range(s.nx):
                xs = np.linspace(-s.R+ix*s.dx, -s.R+(ix+1)*s.dx, 21)
                zs = np.linspace(-s.Rz+iz*s.dz, -s.Rz+(iz+1)*s.dz, 21)
                X, Z = np.meshgrid(xs, zs); m = s.inell(X, Z)
                out[iz, ix] = (X[m].mean(), Z[m].mean()) if m.any() else (xs.mean(), zs.mean())
        s._cen = out; return out

    def axes(s):
        yw, pt = np.radians(s.yaw), np.radians(s.pit)
        a = np.stack([np.sin(yw)*np.cos(pt), np.cos(yw)*np.cos(pt), np.sin(pt)], -1)
        c = s.centers(); xc, zc = c[..., 0], c[..., 1]
        yc = (xc**2+zc**2)/(4*s.f) - s.f
        P = np.stack([xc, yc, zc], -1)
        fi = (np.linalg.norm(P, axis=-1) - (P*a).sum(-1))/2
        return a, fi

    def Yc(s, iz, ix, x, z):
        """Höhenfeld der Facetten (iz, ix) an (x, z), vektorisiert"""
        a, fi = s.axes(); cen = s.centers()
        ax, ay, az, f = a[iz, ix, 0], a[iz, ix, 1], a[iz, ix, 2], fi[iz, ix]
        cc = ax*x + az*z + 2*f; q = x*x+z*z-cc*cc
        disc = np.maximum(ay*ay*cc*cc - (1-ay*ay)*q, 0)
        y = q/(ay*cc+np.sqrt(disc))
        return y + s.cx[iz, ix]*(x - cen[iz, ix, 0])**2 + s.cz[iz, ix]*(z - cen[iz, ix, 1])**2

    def cell_xz(s, xb, zb):
        zb = np.minimum(zb, -1e-9)
        ix = np.clip(np.floor((xb+s.R)/s.dx).astype(int), 0, s.nx-1)
        iz = np.clip(np.floor((zb+s.Rz)/s.dz).astype(int), 0, s.nz-1)
        return iz, ix

    def base_proj(s, x, y, z):
        vx, vy, vz = x, y - s.oy, z; r = np.sqrt(vx*vx + vy*vy + vz*vz) + 1e-12; ux, uy, uz = vx/r, vy/r, vz/r
        A = np.maximum((ux*ux + uz*uz)/(4*s.f), 1e-12); B = -uy; C = -s.f - s.oy
        t = (-B + np.sqrt(np.maximum(B*B - 4*A*C, 0)))/(2*A)
        return t*ux, t*uz

    def Y(s, x, z):
        """Höhenfeld-Modus: Fläche y(x,z) mit Zelle aus (x,z)"""
        x = np.asarray(x, float); z = np.asarray(z, float)
        iz, ix = s.cell_xz(x, z)
        return s.Yc(iz, ix, x, z)

    def material(s, x, y, z):
        """Liegt der Punkt hinter der Spiegelfläche (im Material)?"""
        if s.radial: xb, zb = s.base_proj(x, y, z)
        else: xb, zb = x, z
        iz, ix = s.cell_xz(xb, zb)
        return (y < s.Yc(iz, ix, x, z)) & s.inell(xb, np.minimum(zb, -1e-9))

    def surf(s, x, z, y_hi=None, y_lo=None, step=0.25):
        """Vorderste Spiegelfläche über (x,z) (Druckrichtung +y). NaN außerhalb der Öffnung."""
        if not s.radial: return s.Y(x, z)
        x = np.asarray(x, float); z = np.minimum(np.asarray(z, float), -1e-6)
        y_hi = s.yfront() + 1 if y_hi is None else y_hi; y_lo = -s.f - 8 if y_lo is None else y_lo
        out = np.full(x.shape, np.nan); hi = np.full(x.shape, y_hi); found = np.zeros(x.shape, bool)
        for y in np.arange(y_hi, y_lo, -step):
            m = (~found) & s.material(x, np.full(x.shape, y), z)
            out[m] = y; found |= m
        # verfeinern
        lo = out.copy(); up = out + step
        for _ in range(12):
            mid = 0.5*(lo + up); m = s.material(x, mid, z)
            lo = np.where(m, mid, lo); up = np.where(m, up, mid)
        return np.where(found, up, np.nan)

    def rim_points(s, n=2000):
        """Punkte der Spiegelfläche entlang der Öffnungskante (Richtung -> Fläche)"""
        t = np.linspace(np.pi, 2*np.pi, n)
        xb, zb = s.R*np.cos(t)*0.999, s.Rz*np.sin(t)*0.999
        return s._on_surface(xb, zb)

    def _on_surface(s, xb, zb):
        yb = (xb**2 + zb**2)/(4*s.f) - s.f
        u = np.stack([xb, yb - s.oy, zb]); u = u/np.linalg.norm(u, axis=0); O = np.array([0, s.oy, 0])[:, None]
        iz, ix = s.cell_xz(xb, zb)
        if not s.radial:
            return xb, s.Yc(iz, ix, xb, zb), zb
        lo = np.full(xb.shape, 1.0); hi = np.full(xb.shape, 400.0)
        for _ in range(40):
            r = 0.5*(lo + hi); P = O + u*r
            inmat = P[1] < s.Yc(iz, ix, P[0], P[2])
            hi = np.where(inmat, r, hi); lo = np.where(inmat, lo, r)
        P = O + u*hi; return P[0], P[1], P[2]

    def yfront(s):
        if not s.radial:
            th = np.linspace(np.pi, 2*np.pi, 721); r = np.linspace(0, 1, 200); T, Rr = np.meshgrid(th, r)
            return float(np.nanmax(s.Y(Rr*s.R*np.cos(T), Rr*s.Rz*np.sin(T)))) + 0.2
        th = np.linspace(np.pi, 2*np.pi, 241); r = np.linspace(0, 0.999, 120); T, Rr = np.meshgrid(th, r)
        x, y, z = s._on_surface((Rr*s.R*np.cos(T)).ravel(), (Rr*s.Rz*np.sin(T)).ravel())
        return float(np.max(y)) + 0.2

    def trace(s, nrays=1_000_000, seed=1, yaw_all=None):
        a, fi = s.axes()
        fn = os.path.join(HERE, f"_p{seed}.txt"); fo = os.path.join(HERE, f"_h{seed}.bin")
        with open(fn, "w") as fh:
            fh.write(f"{s.f} {s.R} {s.yfront()} {s.nx} {s.nz} {s.src_off} {s.rho} {nrays} {seed} "
                     f"{s.dies} {s.die} {s.pitch} RZ {s.Rz} RAD {int(s.radial)} OY {s.oy} WR {int(getattr(s, 'wallref', True))}"
                     + (f" R {len(s.relief)} " + " ".join(" ".join(str(v) for v in b) for b in s.relief) if s.relief else "") + "\n")
            cen = s.centers()
            for iz in range(s.nz):
                for ix in range(s.nx):
                    fh.write(f"{int(s.act[iz,ix])} {a[iz,ix,0]:.12f} {a[iz,ix,1]:.12f} {a[iz,ix,2]:.12f} {fi[iz,ix]:.12f} {s.cx[iz,ix]:.8f} {s.cz[iz,ix]:.8f} {cen[iz,ix,0]:.6f} {cen[iz,ix,1]:.6f}\n")
            dy = getattr(s, "dy", None)
            if dy is not None and np.any(dy != 0):
                fh.write("DY 1\n" + " ".join(f"{float(v):.6f}" for v in np.asarray(dy).ravel()) + "\n")
        out = subprocess.run([os.path.join(HERE, "trace"), fn, fo], capture_output=True, text=True, check=True).stdout
        st = json.loads(out)
        h = np.fromfile(fo, np.float32).reshape(s.nx*s.nz+1, NV, NH) / nrays
        os.remove(fn); os.remove(fo)
        return h, st

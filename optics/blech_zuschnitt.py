"""Zuschnitt und Membrandehnung des Blecheinlegers: Einschritt-Abwicklung (ARAP) der Sollfläche samt Ziehrand in die Ebene.
Idealisiert: das Blech fließt reibungsfrei nach. Gegenprobe 'geklemmt': jede Stufe holt sich ihr Material nur aus einer Facettenbreite.
Ausgabe: cad/variante_blecheinleger/dxf/zuschnitt_alu_0.1mm.dxf (1:1)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.interpolate import RectBivariateSpline
import blech_feld as BF
RAND, ECKE = 13.0, 12.0
R_MAX = 77.5         # unten außen: Blech endet vor der flachen Rahmenschulter (y = 34 mm)

def netz(x, z, Y):
    nx, nz = len(x), len(z); X, Z = np.meshgrid(x, z, indexing='ij'); P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(nz - 1), indexing='ij'); a = (i*nz + j).ravel(); b = a + nz; c = b + 1; e = a + 1; q = ((i + j) % 2).ravel() == 0
    return P, np.r_[np.c_[a, b, c][q], np.c_[a, c, e][q], np.c_[a, b, e][~q], np.c_[b, c, e][~q]]
def abwickeln(P, T, it=300):
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; l = np.linalg.norm(e1, axis=1); X = e1/l[:, None]
    n = np.cross(e1, e2); A = np.linalg.norm(n, axis=1)/2; Y = np.cross(n/(2*A[:, None]), X)
    D = np.zeros((len(T), 2, 2)); D[:, 0, 0] = l; D[:, 0, 1] = (e2*X).sum(1); D[:, 1, 1] = (e2*Y).sum(1); Di = np.linalg.inv(D)
    G = np.zeros((len(T), 3, 2)); G[:, 1], G[:, 2] = Di[:, 0], Di[:, 1]; G[:, 0] = -G[:, 1] - G[:, 2]
    r = np.repeat(np.arange(2*len(T)), 3); c = np.repeat(T, 2, axis=0).ravel(); M = sp.csr_matrix((G.transpose(0, 2, 1).ravel(), (r, c)), shape=(2*len(T), len(P)))
    W = sp.diags(np.repeat(A, 2)); L = (M.T@W@M).tolil(); L[0, 0] += 1; F = sl.factorized(L.tocsc()); w, V = np.linalg.eigh(np.cov((P - P.mean(0)).T)); U = (P - P.mean(0))@V[:, 1:]
    for _ in range(it):
        a, s, b = np.linalg.svd((M@U).reshape(-1, 2, 2).transpose(0, 2, 1)); f = np.linalg.det(a@b) < 0; a[f, :, 1] *= -1; R = a@b
        N = np.stack([F(M.T@(W@R[:, m].reshape(-1))) for m in (0, 1)], 1); d = np.abs((N - U) - (N - U).mean(0)).max(); U = N
        if d < 1e-4: break
    s = np.linalg.svd((M@U).reshape(-1, 2, 2).transpose(0, 2, 1), compute_uv=False); return U, 1/s[:, 1] - 1, 1/s[:, 0] - 1, A
if __name__ == '__main__':
    d = BF.design(); x0, x1, z0, z1 = BF.grenzen(d); x, z, Y = BF.feld(d, ext=16.0, y_kappe=None); S = RectBivariateSpline(x, z, Y)
    n = lambda a, b, h: np.linspace(a, b, int(round((b - a)/h)) + 1); xs, zs = n(x0 - RAND, x1 + RAND, .5), n(z0 - RAND, z1 + RAND - 1, .5)
    P, T = netz(xs, zs, S(xs, zs)); U, zug, stauch, A = abwickeln(P, T); c = P[T].mean(1); im = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 2] > z0) & (c[:, 2] < z1)
    q = lambda e, m, p: 100*np.percentile(e[m], p); print(f'Dehnung im Einleger, frei nachfließend: 95 % {q(zug, im, 95):.1f} %, 99 % {q(zug, im, 99):.1f} %, max {q(zug, im, 100):.1f} %; Stauchung 5 % {q(stauch, im, 5):.1f} %, max {q(stauch, im, 0):.1f} %')
    # geklemmt: Bogenlänge über eine Facettenbreite (Mitte zu Mitte) gegen die glatte Grundfläche
    B = lambda X, Z: (X**2 + np.minimum(Z, 0)**2)/(4*d.f) - d.f; e = []
    for iz in BF.IZ:
        for t in (.1, .3, .5, .7, .9):
            for ix in BF.IX[:-1]: xx = n(-d.R + (ix + .5)*d.dx, -d.R + (ix + 1.5)*d.dx, .02); zz = -d.Rz + (iz + t)*d.dz; L = lambda y: np.hypot(np.diff(xx), np.diff(y)).sum(); e.append(L(S(xx, zz)[:, 0])/L(B(xx, zz)) - 1)
    for ix in BF.IX:
        for t in (.1, .3, .5, .7, .9):
            for iz in BF.IZ[:-1]: zz = n(-d.Rz + (iz + .5)*d.dz, -d.Rz + (iz + 1.5)*d.dz, .02); xx = -d.R + (ix + t)*d.dx; L = lambda y: np.hypot(np.diff(zz), np.diff(y)).sum(); e.append(L(S(xx, zz)[0])/L(B(xx, zz)) - 1)
    e = np.array(e)*100; print(f'Gegenprobe geklemmt (Mittel über eine Facettenbreite): Median {np.median(e):.1f} %, 95 % {np.percentile(e, 95):.1f} %, max {e.max():.1f} %')
    # Umriss mit gerundeten Ecken
    ux, uz = (RectBivariateSpline(xs, zs, U[:, k].reshape(len(xs), len(zs))) for k in (0, 1)); a0, a1, b0, b1 = xs[0], xs[-1], zs[0], zs[-1]; pts = []
    for cx, cz, w0 in ((a1 - ECKE, b1 - ECKE, 0), (a0 + ECKE, b1 - ECKE, 90), (a0 + ECKE, b0 + ECKE, 180), (a1 - ECKE, b0 + ECKE, 270)): pts += [(cx + ECKE*np.cos(t), cz + ECKE*np.sin(t)) for t in np.radians(np.linspace(w0, w0 + 90, 13))]
    from shapely.geometry import Polygon, Point
    pts = list(Polygon(pts).intersection(Point(0, 0).buffer(R_MAX, 64)).exterior.coords)
    assert max(float(S(a, b)[0, 0]) for a, b in pts) < 33.9, 'Blech stößt an die Rahmenschulter'
    K = np.concatenate([np.linspace(p, r_, 12, endpoint=False) for p, r_ in zip(pts[:-1], pts[1:])]); K = np.array([(float(ux(a, b)[0, 0]), float(uz(a, b)[0, 0])) for a, b in K]); K -= (K.max(0) + K.min(0))/2
    if np.ptp(K[:, 0]) < np.ptp(K[:, 1]): K = K[:, ::-1]
    import ezdxf; o = os.path.join(ROOT, 'cad/variante_blecheinleger/dxf'); os.makedirs(o, exist_ok=True); doc = ezdxf.new(units=4); doc.modelspace().add_lwpolyline(K.tolist(), close=True); doc.saveas(f'{o}/zuschnitt_alu_0.1mm.dxf'); print(f'Zuschnitt {np.ptp(K[:, 0]):.1f} x {np.ptp(K[:, 1]):.1f} mm')

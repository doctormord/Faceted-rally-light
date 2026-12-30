"""Zuschnitt und Membrandehnung des Blecheinlegers: Einschritt-Abwicklung (ARAP) der Sollfläche samt Ziehrand in die Ebene.
Idealisiert: das Blech fließt reibungsfrei nach.
Ausgabe: cad/variante_blecheinleger/dxf/zuschnitt_alu_0.1mm.dxf (1:1). Aufruf: python3 blech_zuschnitt.py [geteilt]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.interpolate import RectBivariateSpline
import blech_feld as BF
RAND, KAPPE = 10.0, 54.0      # Ziehrand, flache Rahmenschulter der Matrize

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
def zuschnitt(flansch=False, ziel='cad/variante_blecheinleger/dxf'):
    from shapely.geometry import Polygon
    from shapely import contains_xy, segmentize
    import ezdxf
    d = BF.design(); h = .7; x, z, Y = BF.feld(d, ext=16.0, bereich='schale', flansch=flansch); S = RectBivariateSpline(x, z, Y); n = lambda p, q, h: np.linspace(p, q, int(round((q - p)/h)) + 1)
    t = np.linspace(np.pi, 2*np.pi, 181); teil = Polygon(np.c_[d.R*np.cos(t), d.Rz*np.sin(t)]); um = teil.buffer(RAND)
    K = np.array(segmentize(um, .5).exterior.coords); assert S(K[:, 0], K[:, 1], grid=False).max() < KAPPE - .1, 'Blech stößt an die Rahmenschulter'
    b = um.bounds; xs, zs = n(b[0] - 1, b[2] + 1, h), n(b[1] - 1, b[3] + 1, h); P, T = netz(xs, zs, S(xs, zs)); T = T[contains_xy(um.buffer(1.0), P[:, 0], P[:, 2])[T].all(1)]; u, inv = np.unique(T, return_inverse=True); P, T = P[u], inv.reshape(-1, 3)
    U, zug, stauch, A = abwickeln(P, T, 200); c = P[T].mean(1); im = contains_xy(teil, c[:, 0], c[:, 2]); q = lambda e, p: 100*np.percentile(e[im], p)
    print(f'Dehnung im Teil bei freiem Nachfließen: Median {q(zug, 50):.1f} %, 95 % {q(zug, 95):.1f} %, 99 % {q(zug, 99):.1f} %, max {q(zug, 100):.1f} %; Stauchung 5 % {q(stauch, 5):.1f} %, max {q(stauch, 0):.1f} %')
    from scipy.interpolate import LinearNDInterpolator; W = LinearNDInterpolator(P[:, [0, 2]], U)(K); assert np.isfinite(W).all(); W -= (W.max(0) + W.min(0))/2
    if np.ptp(W[:, 0]) < np.ptp(W[:, 1]): W = W[:, ::-1]
    o = os.path.join(ROOT, ziel); os.makedirs(o, exist_ok=True); doc = ezdxf.new(units=4); doc.modelspace().add_lwpolyline(W[:-1].tolist(), close=True); doc.saveas(f'{o}/zuschnitt_alu_0.1mm.dxf'); print(f'Zuschnitt {np.ptp(W[:, 0]):.1f} x {np.ptp(W[:, 1]):.1f} mm')
if __name__ == '__main__':
    zuschnitt(True, 'cad/variante_geteilt/dxf') if 'geteilt' in sys.argv else zuschnitt()

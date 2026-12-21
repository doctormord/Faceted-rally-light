"""OCC-Hilfen: Grundkörper, Drahtzüge, Flächen aus Höhenfeldern, Halbraum-Schnitte."""
import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)

import numpy as np, cadquery as cq
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.gp import gp_Pnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.GeomAbs import GeomAbs_C2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Splitter
from OCP.TopTools import TopTools_ListOfShape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
V = cq.Vector

def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def ycyl(x, z, y0, y1, d): return cq.Solid.makeCylinder(d/2, y1 - y0, V(x, y0, z), V(0, 1, 0))
def zcyl(x, y, z0, z1, d): return cq.Solid.makeCylinder(d/2, z1 - z0, V(x, y, z0), V(0, 0, 1))

def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    if len(shapes) == 1: return shapes[0]
    return shapes[0].fuse(*shapes[1:], glue=False).clean()

def wire_pts(pts3, closed=True):
    """Drahtzug aus 3D-Punkten: lange Kanten gerade, Läufe kurzer Kanten als Spline (glatte Kurven)."""
    P = [V(*map(float, p)) for p in pts3]
    if closed and (P[0] - P[-1]).Length < 1e-9: P = P[:-1]
    n = len(P); seg = [(P[(i + 1) % n] - P[i]).Length for i in range(n if closed else n - 1)]
    LONG = 2.5; edges = []; i = 0; m = len(seg)
    # Startpunkt auf eine lange Kante legen, damit Spline-Läufe nicht über den Anfang laufen
    start = next((k for k in range(m) if seg[k] >= LONG), 0)
    order = [(start + k) % m for k in range(m)]
    k = 0
    while k < m:
        s = order[k]
        if seg[s] >= LONG:
            edges.append(cq.Edge.makeLine(P[s], P[(s + 1) % n])); k += 1
        else:
            run = [P[s]]
            while k < m and seg[order[k]] < LONG:
                run.append(P[(order[k] + 1) % n]); k += 1
            edges.append(cq.Edge.makeSpline(run) if len(run) > 2 else cq.Edge.makeLine(run[0], run[-1]))
    return cq.Wire.assembleEdges(edges)

def prism(wire, vec): return cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), V(*vec))

def hf_face(fun, xa, xb, za, zb, nx=15, nz=15, tol=1e-4):
    """B-Spline-Fläche y = fun(x, z) über dem Rechteck (Punktgitter, Ausgleich)."""
    xs = np.linspace(xa, xb, nx); zs = np.linspace(za, zb, nz)
    arr = TColgp_Array2OfPnt(1, nx, 1, nz)
    X, Z = np.meshgrid(xs, zs, indexing="ij"); Y = fun(X, Z)
    for i in range(nx):
        for j in range(nz): arr.SetValue(i + 1, j + 1, gp_Pnt(float(X[i, j]), float(Y[i, j]), float(Z[i, j])))
    srf = GeomAPI_PointsToBSplineSurface(arr, 3, 8, GeomAbs_C2, tol).Surface()
    # Fit-Fehler zwischen den Stützstellen prüfen
    from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
    xt = np.linspace(xa, xb, 2*nx + 1)[1::2][::2]; zt = np.linspace(za, zb, 2*nz + 1)[1::2][::2]
    err = 0.0
    for x in xt:
        for z in zt:
            y = float(fun(np.array(x), np.array(z)))
            pr = GeomAPI_ProjectPointOnSurf(gp_Pnt(float(x), y, float(z)), srf)
            if pr.NbPoints(): err = max(err, pr.LowerDistance())
    return cq.Face(BRepBuilderAPI_MakeFace(srf, 1e-6).Face()), err

def split_keep(solid, face, keep_fun, allow_empty=False):
    """Körper mit Fläche teilen, Teile behalten, deren Schwerpunkt keep_fun(c) erfüllt."""
    sp = BRepAlgoAPI_Splitter(); a = TopTools_ListOfShape(); a.Append(solid.wrapped); t = TopTools_ListOfShape(); t.Append(face.wrapped)
    sp.SetArguments(a); sp.SetTools(t); sp.Build()
    ex = TopExp_Explorer(sp.Shape(), TopAbs_SOLID); keep = []
    while ex.More():
        s = cq.Solid(ex.Current()); c = s.Center()
        if keep_fun(c): keep.append(s)
        ex.Next()
    if not keep:
        if allow_empty: return None
        raise RuntimeError("Split ohne Treffer")
    return fuse(keep)

def paraboloid_face(a, k, xa, xb, za, zb):
    """Exakte Fläche y = a*(x² + z²) - k als Bézierfläche 2. Grades über dem Rechteck."""
    from OCP.Geom import Geom_BezierSurface
    arr = TColgp_Array2OfPnt(1, 3, 1, 3)
    xs = [xa, (xa + xb)/2, xb]; zs = [za, (za + zb)/2, zb]
    px = [xa*xa, xa*xb, xb*xb]; pz = [za*za, za*zb, zb*zb]
    for i in range(3):
        for j in range(3): arr.SetValue(i + 1, j + 1, gp_Pnt(xs[i], a*(px[i] + pz[j]) - k, zs[j]))
    return cq.Face(BRepBuilderAPI_MakeFace(Geom_BezierSurface(arr), 1e-7).Face())

import os
"""Reflektorkörper (ASA) mit Konvektionsrippen + Alu-Kühlkörper + Baugruppenprüfung.
Koordinaten: x rechts, y vorn, z oben, Brennpunkt = Ursprung, Emitterfläche z = 0.
"""
import numpy as np, json
import manifold3d as m3, trimesh
from config import *
from evaluate import load
from led_model import led, box, cyl_z

EPS = 0.01
BIG = 1000.0

def to_manifold(V, F):
    tm = trimesh.Trimesh(V, F, process=False)
    if tm.volume < 0: F = F[:, ::-1]
    mf = m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32)))
    if mf.status() != m3.Error.NoError: raise RuntimeError(mf.status())
    return mf

def hf_solid(Yfun, xs, zs, ycap, Ygrid=None):
    """Geschlossener Körper zwischen y = Yfun(x,z) und y = ycap über Raster xs × zs."""
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    Yb = np.minimum(Yfun(X, Z) if Ygrid is None else Ygrid, ycap - 0.05)
    nx, nz = X.shape
    V = np.vstack([np.stack([X, Yb, Z], -1).reshape(-1, 3), np.stack([X, np.full_like(X, ycap), Z], -1).reshape(-1, 3)])
    off = nx*nz; idx = np.arange(off).reshape(nx, nz)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[1:, 1:].ravel(); e = idx[:-1, 1:].ravel()
    F = [np.stack([a, e, c], 1), np.stack([a, c, b], 1), np.stack([a+off, c+off, e+off], 1), np.stack([a+off, b+off, c+off], 1)]
    def wall(line, flip):
        l0, l1 = line[:-1], line[1:]
        q = [np.stack([l0, l1, l1+off], 1), np.stack([l0, l1+off, l0+off], 1)]
        return [t[:, ::-1] if flip else t for t in q]
    F += wall(idx[:, 0], False) + wall(idx[:, -1], True) + wall(idx[0, :], True) + wall(idx[-1, :], False)
    return to_manifold(V, np.vstack(F))

def cell_nodes(lo, cell, n, step=0.4):
    out = []
    for k in range(n):
        a, b = lo + k*cell, lo + (k+1)*cell
        m = max(2, int(round((b-a)/step)))
        out.append(np.linspace(a + EPS, b - EPS, m+1))
    return np.concatenate(out)

def yell(a, b, y0=-BIG, y1=BIG, seg=720):
    return ycyl(a, y0, y1, seg).scale([1, 1, b/a]) if abs(b - a) > 1e-9 else ycyl(a, y0, y1, seg)

def ycyl(r, y0=-BIG, y1=BIG, seg=720):
    return m3.Manifold.cylinder(y1-y0, r, r, seg).rotate([-90, 0, 0]).translate([0, y0, 0])

def mesh_of(mf):
    mm = mf.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)

def build():
    d = load(os.environ.get("DESIGN", "design.json"))
    R = d.R
    Yf = lambda X, Z: d.Y(X, np.minimum(Z, -EPS))
    yfront = d.yfront()
    # ---------------- Kavität (optisch wirksam) ----------------
    RZ = d.Rz
    xs = cell_nodes(-R, d.dx, d.nx); zs = cell_nodes(-RZ, d.dz, d.nz); zs[-1] = ZP + 2
    hf = hf_solid(Yf, xs, zs, yfront + 10)
    lower = box(-BIG, BIG, -BIG, BIG, -BIG, 0)
    cav = (hf ^ yell(R, RZ) ^ lower) + (hf ^ box(-R, R, -BIG, BIG, -0.05, ZP + 1))
    # ---------------- Schale + Rippen ----------------
    # Außenflächen folgen dem GLATTEN Basis-Paraboloid (keine Facettenstufen außen).
    # Sicherheitsabstand m: so weit liegt die Facettenfläche maximal hinter dem Basis-Paraboloid.
    Yb = lambda X, Z: (X**2 + np.minimum(Z, 0)**2)/(4*d.f) - d.f
    gx = np.linspace(-R*1.02, R*1.02, 600); gz = np.linspace(-RZ*1.02, -EPS, 300); GX, GZ = np.meshgrid(gx, gz)
    inside = d.inell(GX, GZ) | ((GX/R)**2 + (GZ/RZ)**2 <= 1.0404)
    m = max(0.0, float(np.max((Yb(GX, GZ) - Yf(GX, GZ))[inside]))) + 0.3
    print(f"Sicherheitsabstand glatte Außenschale: {m:.2f} mm")
    ymin = -d.f - SHELL_T - m - FIN_H                     # hinterster Punkt (Rippen auf der Achse)
    depth = max(REFL_DEPTH, 5.0*np.ceil((yfront + 1.5 - ymin)/5.0)); yF = ymin + depth   # Tiefe auf 5 mm gerundet (v13: 85 mm)
    xe = np.arange(-R-32, R+32.01, 0.8); ze = np.arange(-RZ-32, ZP+2.01, 0.8)
    XE, ZE = np.meshgrid(xe, ze, indexing="ij")
    env_s = hf_solid(None, xe, ze, yF, Yb(XE, ZE) - SHELL_T - m) ^ yell(R + SHELL_T, RZ + SHELL_T)
    env_s = env_s ^ box(-BIG, BIG, -BIG, BIG, -BIG, ZP)
    env_f = hf_solid(None, xe, ze, yF, Yb(XE, ZE) - SHELL_T - m - FIN_H) ^ yell(R + SHELL_T + FIN_H, RZ + SHELL_T + FIN_H)
    pitch = FIN_T + FIN_GAP
    n = int((2*(R - 4)) // pitch)
    x0s = (np.arange(n) - (n-1)/2) * pitch
    slabs = m3.Manifold.batch_boolean([box(x-FIN_T/2, x+FIN_T/2, -BIG, yF, -BIG, FIN_TOP_Z) for x in x0s], m3.OpType.Add)
    fins = (slabs ^ (env_f - env_s)) ^ box(-BIG, BIG, -BIG, yF - 0.3, -BIG, BIG)
    fins = fins ^ yell(R + FRONT_W - 1.0, RZ + FRONT_W - 1.0)          # Rippen nicht über den Frontflansch hinaus (sonst Noppen am Rand)
    if os.environ.get("FIN_CUT"):                                        # Rippen vor einer angeformten Tasche sauber enden lassen: x0,x1,y_max
        fx0, fx1, fy, fz = map(float, os.environ["FIN_CUT"].split(","))
        # Rippen enden unter dem Taschenboden (z = fz) unter 45°: entfernt wird y + z < fy + fz  -> Stirnflächen druckbar, kein Sägezahn
        c = fy + fz
        wedge = m3.CrossSection([[(-5000.0, -3000.0), (c + 3000.0, -3000.0), (c - 3000.0, 3000.0), (-5000.0, 3000.0)]]).extrude(fx1 - fx0)
        wedge = wedge.transform([[0, 0, 1, fx0], [1, 0, 0, 0], [0, 1, 0, 0]])
        fins = fins - wedge
    if os.environ.get("NOFINS") == "1": fins = m3.Manifold()      # glatte Schale: ASA-Rippen bringen thermisch wenig (Wirkungsgrad ~0,4), machen das Teil unruhig
    shell = env_s
    # ---------------- Deckelrahmen (schmal, folgt der Öffnung) + Platinen-Lasche ----------------
    xr = np.linspace(-R, R, 241)
    edge = Yb(xr, np.zeros_like(xr)) - m          # glatte Kontur statt Facettenkante
    poly = [(x, y) for x, y in zip(xr, edge)] + [(R, yF), (-R, yF)]
    cs = m3.CrossSection([poly]).offset(FRAME_W, m3.JoinType.Round)
    yR = yF - HS_DEPTH                                   # Rückseite Kühlkörper / Lasche
    frame = cs.extrude(ZP - FRAME_Z0).translate([0, 0, FRAME_Z0])
    tab = box(-TAB_X, TAB_X, yR, 0, FRAME_Z0, ZP)
    frame = (frame + tab) ^ box(-BIG, BIG, -BIG, yF, -BIG, BIG)
    rb = relief_boxes()
    rcov = m3.Manifold.batch_boolean([box(b[0]-2, b[1]+2, b[2]-2, b[3]+2, b[4]-2, ZP) for b in rb], m3.OpType.Add)
    # ---------------- Frontring (D-Form) mit Domen für Einschmelzmuttern ----------------
    ring = (yell(R + FRONT_W, RZ + FRONT_W, yF - FRONT_T, yF) ^ box(-BIG, BIG, -BIG, BIG, -BIG, ZP)) \
         + box(-R-FRONT_W, R+FRONT_W, yF-FRONT_T, yF, FRAME_Z0, ZP)
    ring = ring + box(-R-FRONT_W, R+FRONT_W, yF-FRONT_T, yF, ZP - 0.5, ZP + LIP_H)          # Frontlippe über der Deckelebene
    def ycyl_at(x, z, y0, y1, dd, seg=40):
        return m3.Manifold.cylinder(y1-y0, dd/2, dd/2, seg).rotate([-90, 0, 0]).translate([x, y0, z])
    body = m3.Manifold.batch_boolean([shell, fins, frame, rcov, ring], m3.OpType.Add)
    if os.environ.get("GUSSET", "0") == "1":
        # 45°-Stützfase unter dem Frontflansch (Druck mit der Rückseite aufs Bett: Flanschunterseite ohne Stützen).
        # D-Form konvex -> Hülle aus Flanschkontur (hinten am Flansch) und Schalenkontur FRONT_W weiter hinten.
        def dslab(r, rz, ya, yb): return (yell(r, rz, ya, yb) ^ box(-BIG, BIG, -BIG, BIG, -BIG, ZP)) + box(-r, r, ya, yb, FRAME_Z0, ZP)
        g0 = dslab(R + FRONT_W, RZ + FRONT_W, yF - FRONT_T - 0.01, yF - FRONT_T + 0.01)
        GD = FRONT_W + 25.0; g1 = dslab(R + FRONT_W - GD, RZ + FRONT_W - GD, yF - FRONT_T - GD - 0.01, yF - FRONT_T - GD)   # Konus läuft überall in der Schale aus (keine Stufe)
        gus = m3.Manifold.batch_hull([g0, g1]) ^ box(-BIG, BIG, -BIG, BIG, -BIG, ZP)
        body = body + gus
    body = (body ^ box(-BIG, BIG, -BIG, yF, ZP - REFL_H, ZP)) + (ring ^ box(-BIG, BIG, -BIG, yF, ZP, ZP + LIP_H))
    # ---------------- Abzüge ----------------
    body = body - cav
    body = body + box(-R - 1, R + 1, yF - FRONT_CLOSE, yF, 0.0, ZP)       # Deckelebene vorn geschlossen
    sy0, sy1 = SL_Y0 - SL_CL - 2.0, SL_Y1 + STROKE + SL_CL + 8.0             # Bereich Leisten/Schlitten
    NOSLED = os.environ.get("NOSLED", "0") == "1"     # LED fest auf dem Kühlkörper (ab v15b): kein Schlittenhub, keine Halteleisten
    SLD = 0.0 if NOSLED else STROKE
    body = body - box(POCKET[0], POCKET[1], POCKET[2], POCKET[3] + SLD, POCKET[4], ZP + 1)
    if not NOSLED:
        body = body - box(-STRIP_X[1] - 0.5, STRIP_X[1] + 0.5, sy0, sy1, ZP - STRIP_T - 0.5, ZP + 1)   # Platz für Halteleisten
        body = body - m3.Manifold.batch_boolean([cyl_z(sx*26.4, y, ZP - STRIP_T - 2.2, ZP, 7.0) for sx in (-1, 1) for y in (sy0 + 3, (sy0 + sy1)/2, sy1 - 3)], m3.OpType.Add)   # Schraubenköpfe
    body = body - m3.Manifold.batch_boolean([box(b[0], b[1], b[2], b[3] + SLD, b[4], ZP + 1) for b in rb], m3.OpType.Add)
    # Kabelkanal nach hinten bis kurz vor die Rückwand, dort Kabelverschraubung M8 (statisch, Reflektorkörper)
    px0 = min(b[0] for b in rb[1:]) - 1; px1 = max(b[1] for b in rb[1:]) + 1
    ych = yR + 14.0
    body = body - box(px0, px1, ych, rb[1][3] + SLD, -2.0, ZP + 1)
    gx, gz = (px0 + px1)/2, -5.0
    body = body - ycyl_at(gx, gz, yR - 1, ych + 1, 6.8)                     # M8x1 Gewinde (Kernloch 6.8) für Kabelverschraubung
    # ---- statische Dichtung Kühlkörper/Reflektor: Innenbereich der Deckelebene ----
    inner = (m3.CrossSection([poly]) ^ m3.CrossSection.square([4*BIG, 4*BIG]).translate([-2*BIG, -2*BIG + 0]).translate([0, 0])) 
    inner = m3.CrossSection([poly]) - m3.CrossSection([[(-BIG, yF - FRONT_CLOSE), (BIG, yF - FRONT_CLOSE), (BIG, BIG), (-BIG, BIG)]])
    inner = inner + m3.CrossSection([[(-STRIP_X[1] - 0.5, sy0), (STRIP_X[1] + 0.5, sy0), (STRIP_X[1] + 0.5, sy1), (-STRIP_X[1] - 0.5, sy1)]])
    inner = inner + m3.CrossSection([[(px0, ych), (px1, ych), (px1, sy0 + 1), (px0, sy0 + 1)]])
    inner = inner.hull()                                     # glatte, konvexe Dichtlinie (keine Knicke)
    groove_cs = inner.offset(GROOVE_C + GROOVE_W/2, m3.JoinType.Round) - inner.offset(GROOVE_C - GROOVE_W/2, m3.JoinType.Round)
    if os.environ.get("GROOVE_HS", "0") != "1":                     # GROOVE_HS=1: Nut im Alu-Kühlkörper statt im Reflektor (glatte Auflage im ASA)
        body = body - groove_cs.extrude(GROOVE_D + 1).translate([0, 0, ZP - GROOVE_D])
    # ---- Schraubenpositionen Kühlkörper: auf dem "Grat" mit größtem Abstand zu allen Kanten ----
    # erlaubter Bereich in der Deckelebene: Rahmen+Lasche, hinter der Frontlippe, außerhalb Dichtnut,
    # nicht über dem vorderen Streifen (darunter liegt die Lichtöffnung)
    allowed = (cs + m3.CrossSection([[(-TAB_X, yR), (TAB_X, yR), (TAB_X, 0), (-TAB_X, 0)]]))
    allowed = allowed ^ m3.CrossSection([[(-BIG, yR), (BIG, yR), (BIG, yF - FRONT_T), (-BIG, yF - FRONT_T)]])
    allowed = allowed - inner.offset(GROOVE_C + GROOVE_W/2, m3.JoinType.Round)
    allowed = allowed - m3.CrossSection([[(-R - 0.5, yF - FRONT_CLOSE), (R + 0.5, yF - FRONT_CLOSE), (R + 0.5, BIG), (-R - 0.5, BIG)]])
    if os.environ.get("SCREW_KEEPOUT"):      # Sperrzone (z. B. Magnettasche der Block-Variante) x0,y0,x1,y1
        kx0, ky0, kx1, ky1 = map(float, os.environ["SCREW_KEEPOUT"].split(","))
        allowed = allowed - m3.CrossSection([[(kx0, ky0), (kx1, ky0), (kx1, ky1), (kx0, ky1)]])
    rings = [np.asarray(p) for p in allowed.to_polygons()]
    def clear(pts):     # Abstand Punkt -> Rand des erlaubten Bereichs (negativ = außerhalb)
        pts = np.atleast_2d(pts); d = np.full(len(pts), np.inf)
        for r in rings:
            A, B = r, np.roll(r, -1, axis=0); AB = B - A; L2 = (AB**2).sum(1) + 1e-12
            t = np.clip(((pts[:, None, :] - A[None])*AB[None]).sum(2)/L2[None], 0, 1)
            d = np.minimum(d, np.sqrt(((pts[:, None, :] - (A[None] + t[..., None]*AB[None]))**2).sum(2)).min(1))
        ins = np.array([allowed.contains if False else 0 for _ in pts])
        return d
    from matplotlib.path import Path
    def inside(pts):
        cnt = np.zeros(len(pts), int)
        for r in rings: cnt += Path(r).contains_points(pts)
        return cnt % 2 == 1
    base = np.asarray(max(inner.offset(GROOVE_C + GROOVE_W/2 + 6.0, m3.JoinType.Round).to_polygons(), key=len))
    base = base[base[:, 0] >= -1e-6] if False else base
    # Grat: von jedem Punkt der Basislinie nach außen suchen, wo der Randabstand maximal ist
    P = np.vstack([base, base[:1]]); seg = np.hypot(*np.diff(P, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
    ts = np.linspace(0, cum[-1], 900, endpoint=False); ridge, cval = [], []
    ctr = np.array([0.0, (yR + yF)/2])
    for t in ts:
        i = np.searchsorted(cum, t, side="right") - 1; u = (t - cum[i])/seg[i]; p = P[i] + u*(P[i + 1] - P[i])
        tg = (P[i + 1] - P[i])/seg[i]; nrm = np.array([tg[1], -tg[0]])
        if np.dot(nrm, p - ctr) < 0: nrm = -nrm
        cand = p[None] + np.linspace(-4, 12, 65)[:, None]*nrm[None]
        cl = np.where(inside(cand), clear(cand), -1.0); k = int(np.argmax(cl)); ridge.append(cand[k]); cval.append(cl[k])
    ridge, cval = np.array(ridge), np.array(cval)
    need = INSERT_D/2 + WALL_ASA
    # rechte Hälfte, von hinten Mitte nach vorn, Abstand ~SCREW_PITCH, nur gültige Punkte; dann spiegeln
    half = np.where(ridge[:, 0] > 0)[0]; half = half[np.argsort(np.arctan2(ridge[half, 1] - ctr[1], ridge[half, 0]))]
    hp_ = ridge[half]; hc = cval[half]; hl = np.r_[0, np.cumsum(np.hypot(*np.diff(hp_, axis=0).T))]
    sel = []; nxt = SCREW_PITCH/2
    for j in range(len(hp_)):
        if hl[j] >= nxt and hc[j] >= need:
            sel.append(j); nxt = hl[j] + SCREW_PITCH
    lastv = np.where(hc >= need)[0]
    if len(lastv) and (not sel or hl[lastv[-1]] - hl[sel[-1]] > 0.5*SCREW_PITCH): sel.append(int(lastv[-1]))
    pts = [hp_[j] for j in sel]; cls = [float(hc[j]) for j in sel]
    # vordere Ecke (außerhalb der Lichtöffnung, vor dem letzten Grat-Punkt) per Rastersuche
    gx_, gy_ = np.meshgrid(np.arange(R, R + FRAME_W, 0.25), np.arange(pts[-1][1] + 8.0, yF - FRONT_T, 0.25))
    cand = np.c_[gx_.ravel(), gy_.ravel()]
    if len(cand):
        cl = np.where(inside(cand), clear(cand), -1.0); k = int(np.argmax(cl))
        if cl[k] >= need: pts.append(cand[k]); cls.append(float(cl[k]))
    tpos = [tuple(p) for p in pts] + [(-p[0], p[1]) for p in pts]
    screw_clear = [round(c - INSERT_D/2, 2) for c in cls]
    holes = [cyl_z(x, y, ZP - INSERT_L, ZP + 1, INSERT_D) for x, y in tpos]
    body = body - m3.Manifold.batch_boolean(holes, m3.OpType.Add)
    # ---------------- Frontscheibe: Stufe, Dichtnut, Schrauben ----------------
    th = np.linspace(np.pi, 2*np.pi, 181)
    D = m3.CrossSection([[(R*np.cos(t), RZ*np.sin(t)) for t in th]])          # Lichtöffnung in x-z (z <= 0)
    def xz_solid(cs2, y0, y1):     # CrossSection in (x, z) -> Körper zwischen y0 und y1
        return cs2.extrude(y1 - y0).rotate([90, 0, 0]).mirror([0, 1, 0]).translate([0, y0, 0])
    off = lambda d: D.offset(d, m3.JoinType.Round)
    body = body - xz_solid(off(REC_OFF), yF - GL_T, yF + 1)
    body = body - xz_solid(off(FG_C + FG_W/2) - off(FG_C - FG_W/2), yF - GL_T - FG_D, yF - GL_T + 0.01)
    floop = max(off(FS_OFF).to_polygons(), key=len); floop = np.asarray(floop); FP = np.vstack([floop, floop[:1]])
    fl = np.hypot(*np.diff(FP, axis=0).T); fcum = np.r_[0, np.cumsum(fl)]; nfs = 2*int(round(fcum[-1]/FS_PITCH/2)); fpos = []
    fcr = [(fcum[i] + (-FP[i, 0])/(FP[i + 1, 0] - FP[i, 0])*fl[i], FP[i, 1]) for i in range(len(FP) - 1) if FP[i, 0]*FP[i + 1, 0] < 0]
    ft0 = min(fcr, key=lambda c: c[1])[0]       # Start unten Mitte -> symmetrisch
    for k in range(nfs):
        t = (ft0 + (k + 0.5)*fcum[-1]/nfs) % fcum[-1]; i = np.searchsorted(fcum, t) - 1; u = (t - fcum[i])/fl[i]; fpos.append(tuple(FP[i] + u*(FP[i + 1] - FP[i])))
    body = body - m3.Manifold.batch_boolean([ycyl_at(x, z, yF - INSERT_L, yF + 1, INSERT_D) for x, z in fpos], m3.OpType.Add)
    glass = xz_solid(off(GL_OFF), yF - GL_T, yF)
    clamp = xz_solid(off(FR_OUT) - off(FR_IN), yF, yF + FR_T)
    clamp = clamp ^ box(-R - FRONT_W, R + FRONT_W, -BIG, BIG, -RZ - FRONT_W, ZP + LIP_H)
    clamp = clamp - m3.Manifold.batch_boolean([ycyl_at(x, z, yF - 1, yF + FR_T + 1, 3.4) for x, z in fpos], m3.OpType.Add)
    # ---------------- Kühlkörper (Alu): fest, Kontur = Deckelrahmen + Lasche ----------------
    hs_cs = cs + m3.CrossSection([[(-TAB_X, yR), (TAB_X, yR), (TAB_X, 0), (-TAB_X, 0)]])
    clipy = box(-BIG, BIG, yR, yF - FRONT_T, -BIG, BIG)
    hs_base = hs_cs.extrude(HS_BASE).translate([0, 0, ZP]) ^ clipy
    hp = HS_FIN_T + HS_FIN_GAP
    nh = int((2*(R + FRAME_W)) // hp)
    hx = (np.arange(nh) - (nh-1)/2) * hp
    hcl = hs_cs.extrude(HS_FIN_H + 1).translate([0, 0, ZP + HS_BASE - 0.5]) ^ clipy
    hf_l = [box(x-HS_FIN_T/2, x+HS_FIN_T/2, -BIG, BIG, ZP + HS_BASE - 0.5, ZP + HS_BASE + HS_FIN_H) ^ hcl for x in hx]
    vmax = max(f.volume() for f in hf_l)
    hfin = m3.Manifold.batch_boolean([f for f in hf_l if f.volume() >= 0.6*vmax], m3.OpType.Add)   # keine kurzen Stummel-Rippen am Rand
    # Stangenblock hinten: Stopfbuchse (M6 Druckschraube hohl + O-Ring 2.8x1). Endlagen = Taschenwände (harte Anschläge)
    zr = ZP + ROD_Z
    rblock = box(-5, 5, yR - 10, yR + 0.5, ZP, ZP + HS_BASE)
    hs = hs_base + hfin + rblock
    hs = hs - box(-SL_X - SL_CL, SL_X + SL_CL, SL_Y0, SL_Y1 + STROKE, ZP - 1, ZP + SL_T)   # Schlittentasche
    hs = hs - ycyl_at(0, zr, yR - 11, SL_Y0, ROD_D + 0.1)                   # Stangenbohrung
    hs = hs - ycyl_at(0, zr, yR - 11, yR - 4, 5.0)
    zv = ZP + HS_BASE/2
    hs = hs - ycyl_at(VENT_X, zv, yR - 1, yR + 6, 5.2)                     # M6x0.75 Druckausgleich (Kernloch 5.2)
    hs = hs - ycyl_at(VENT_X, zv, yR + 5, SL_Y0 + 1, 3.0)                   # Verbindung zur Schlittentasche (dichter Raum)                          # M6 Gewinde (Kernloch 5.0) für hohle Druckschraube
    # Schraubenlöcher Ø3.4 + Freistich Ø9 in den Rippen
    hs = hs - m3.Manifold.batch_boolean([cyl_z(x, y, ZP - 1, ZP + HS_BASE + 1, 3.4) for x, y in tpos], m3.OpType.Add)
    hs = hs - m3.Manifold.batch_boolean([cyl_z(x, y, ZP + HS_BASE - 0.6, ZP + HS_BASE + HS_FIN_H + 1, 9.0) for x, y in tpos], m3.OpType.Add)
    # Halteleisten-Gewinde M3 (Kernloch 2.5), je Seite 3 Stück
    lpos = [(sx*26.4, y) for sx in (-1, 1) for y in (sy0 + 3, (sy0 + sy1)/2, sy1 - 3)]
    hs = hs - m3.Manifold.batch_boolean([cyl_z(x, y, ZP - 1, ZP + 7, 2.5) for x, y in lpos], m3.OpType.Add)
    # ---------------- Schlitten (Cu), Leisten, Stange ----------------
    def slider_at(dy):
        sl = box(-SL_X, SL_X, SL_Y0 + dy, SL_Y1 + dy, ZP, ZP + SL_T)
        sl = sl - m3.Manifold.batch_boolean([cyl_z(sx*HOLE_DX, EC_Y + dy, ZP - 1, ZP + 6, 2.5) for sx in (-1, 1)], m3.OpType.Add)   # M3 LED
        return sl - ycyl_at(0, zr, SL_Y0 + dy - 1, SL_Y0 + dy + 6, 2.5)    # M3 für Schubstange
    slider = slider_at(0)
    strips = m3.Manifold.batch_boolean([box(min(sx*STRIP_X[0], sx*STRIP_X[1]), max(sx*STRIP_X[0], sx*STRIP_X[1]), sy0 + 0.5, sy1 - 0.5, ZP - STRIP_T, ZP)
                                        for sx in (-1, 1)], m3.OpType.Add)
    strips = strips - m3.Manifold.batch_boolean([cyl_z(x, y, ZP - 2, ZP + 1, 3.4) for x, y in lpos], m3.OpType.Add)
    rod = ycyl_at(0, zr, yR - 30, SL_Y0 + 6, ROD_D, 24)
    xc = yc = 0.0
    # ---------------- Prüfungen ----------------
    L = led()
    checks = {
        "LED∩Reflektor [mm³]": round((L ^ body).volume(), 3),
        "LED∩Kühlkörper [mm³]": round((L ^ hs).volume(), 3),
        "Reflektor∩Kühlkörper [mm³]": round((body ^ hs).volume(), 3),
    }
    # Spiel Platinenrückseite / Kühlkörper und Emitter / Brennpunkt
    mL = mesh_of(L)
    checks["Emitter-Unterseite z [mm]"] = round(float(mL.bounds[0][2]), 2)
    checks["Platinenrückseite z = Kühlkörperunterseite"] = (round(EMIT_H + BOARD_T, 2), ZP)
    checks["Vorderkante Chip-Array y (Brennpunkt y=0)"] = round(EC_Y + ARRAY/2, 2)
    # Mindestabstände (manifold min_gap)
    parts = led(parts=True)
    for k in ("conn", "pads", "screws", "board", "dam"):
        checks[f"Spalt {k} ↔ Reflektor [mm]"] = round(parts[k].min_gap(body, 10.0), 2)
    checks["Spalt Platine ↔ Kühlkörper [mm]"] = round(parts["board"].min_gap(hs, 5.0), 3)
    LF = L.translate([0, STROKE, 0]); slF = slider_at(STROKE); rodF = rod.translate([0, STROKE, 0])
    checks["LED∩Schlitten [mm³]"] = round((L ^ slider).volume(), 3)
    checks["Schlitten∩Kühlkörper (Abblend/Fern) [mm³]"] = (round((slider ^ hs).volume(), 3), round((slF ^ hs).volume(), 3))
    checks["Schlitten∩Reflektor (Abblend/Fern) [mm³]"] = (round((slider ^ body).volume(), 3), round((slF ^ body).volume(), 3))
    checks["Leisten∩Reflektor/Kühlkörper [mm³]"] = (round((strips ^ body).volume(), 3), round((strips ^ hs).volume(), 3))
    checks["Stange∩Kühlkörper (Abblend/Fern) [mm³]"] = (round((rod ^ hs).volume(), 3), round((rodF ^ hs).volume(), 3))
    checks["Fernlicht: LED∩Reflektor [mm³]"] = round((LF ^ body).volume(), 3)
    partsF = {k: v.translate([0, STROKE, 0]) for k, v in parts.items()}
    for k in ("conn", "pads", "screws", "board"):
        checks[f"Fernlicht: Spalt {k} ↔ Reflektor [mm]"] = round(partsF[k].min_gap(body, 10.0), 2)
    checks["Spalt Schlitten ↔ Leisten / Kühlkörper oben"] = (round(slider.min_gap(strips, 2.0), 3), round(slider.min_gap(hs, 2.0), 3))
    checks["Schrauben Kühlkörper (Anzahl)"] = len(tpos)
    checks["Dichtnut Länge [mm]"] = round(float(np.sum(np.hypot(*np.diff(np.array(max(inner.offset(GROOVE_C, m3.JoinType.Round).to_polygons(), key=len)), axis=0).T))), 0)
    meta = dict(yF=yF, R=R, RZ=RZ, fins_reflector=len(x0s), fin_pitch=pitch, hs_fins=nh)
    checks["Frontscheibe∩Reflektor / Klemmrahmen∩Reflektor [mm³]"] = (round((glass ^ body).volume(), 3), round((clamp ^ body).volume(), 3))
    checks["Klemmrahmen-Schrauben M2.5 (Anzahl)"] = len(fpos)
    def wall(c_outer, solid):    # Anteil Material im Ring um die Mutter (1.0 = rundum >= 1.2 mm Wand)
        return round(min((c ^ solid).volume()/c.volume() for c in c_outer), 2)
    checks["Wand um Muttern Kühlkörper (Reflektor / Kühlkörper)"] = (
        wall([cyl_z(x, y, ZP - INSERT_L, ZP - 0.1, INSERT_D + 2.4) - cyl_z(x, y, ZP - INSERT_L - 1, ZP + 1, INSERT_D) for x, y in tpos], body),
        wall([cyl_z(x, y, ZP + 0.1, ZP + HS_BASE - 1, 3.4 + 2.4) - cyl_z(x, y, ZP - 1, ZP + HS_BASE, 3.4) for x, y in tpos], hs))
    checks["Wand um Muttern Front"] = wall([ycyl_at(x, z, yF - INSERT_L, yF - 0.1, INSERT_D + 2.0) - ycyl_at(x, z, yF - INSERT_L - 1, yF + 1, INSERT_D) for x, z in fpos], body)
    checks["Dichtnut Front Länge [mm]"] = round(float(np.sum(np.hypot(*np.diff(np.array(max(off(FG_C).to_polygons(), key=len)), axis=0).T))), 0)
    checks["Kühlkörper Front y / Lippe hinten y"] = (round(yF - FRONT_T, 2), round(yF - FRONT_T, 2))
    meta.update(Yf=Yf, tpos=tpos, fpos=fpos, lpos=lpos, gland=(gx, gz), yR=yR, zr=zr, zv=zv, slider=slider, clamp=clamp)
    meta['parts'] = dict(schlitten=slider, leisten=strips, stange=rod, scheibe=glass, klemmrahmen=clamp)
    meta['dxf'] = dict(scheibe=off(GL_OFF), klemmrahmen=(off(FR_OUT), off(FR_IN), fpos))
    meta['screw_wall_asa'] = screw_clear
    meta['groove_cs'] = groove_cs; meta['seal_inner'] = inner      # Dichtnut Kühlkörper (für spätere Anbauten neu schneiden)
    return body, hs, L, cav, checks, meta, (shell, fins)

if __name__ == "__main__":
    body, hs, L, cav, checks, meta, _ = build()
    for k, v in checks.items(): print(f"{k}: {v}")
    ex = meta.pop("parts"); dx = meta.pop("dxf"); print(meta)
    import ezdxf
    def poly_dxf(msp, cs2, clip=None):
        for p in cs2.to_polygons():
            pts = [(float(x), float(z)) for x, z in p]; msp.add_lwpolyline(pts, close=True)
    doc = ezdxf.new(); msp = doc.modelspace(); poly_dxf(msp, dx["scheibe"]); doc.saveas("frontscheibe_pc_3mm.dxf")
    o, i, fp = dx["klemmrahmen"]; Rm = meta['R']; clipc = m3.CrossSection.square([2*(Rm + FRONT_W), meta['RZ'] + FRONT_W + ZP + LIP_H]).translate([-(Rm + FRONT_W), -(meta['RZ'] + FRONT_W)])
    doc = ezdxf.new(); msp = doc.modelspace(); poly_dxf(msp, (o ^ clipc) - i)
    for x, z in fp: msp.add_circle((float(x), float(z)), 1.35)
    doc.saveas("klemmrahmen_alu_2mm.dxf")
    for name, mf in [("reflektor_koerper", body), ("kuehlkoerper_alu", hs), ("led_2833_200W", L), ("schlitten_cu", ex["schlitten"]), ("halteleisten", ex["leisten"]), ("schubstange", ex["stange"]), ("frontscheibe_pc", ex["scheibe"]), ("klemmrahmen_alu", ex["klemmrahmen"])]:
        tm = mesh_of(mf); tm.export(f"{name}_design.stl"); np.savez(f"{name}.npz", v=tm.vertices, f=tm.faces)
        print(name, "watertight", tm.is_watertight, "Vol cm³", round(tm.volume/1000, 1), "Maße", np.round(tm.extents, 1), "Fläche cm²", round(tm.area/100))
    # Druckorientierung Reflektor: Rückseite aufs Bett (+y -> +Z)
    tm = mesh_of(body)
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    tm.apply_transform(T); tm.apply_translation([0, 0, -tm.bounds[0][2]]); tm.export("reflektor_koerper_druck.stl")

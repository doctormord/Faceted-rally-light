"""Gemeinsame Optimierung Abblend-/Fernlicht mit beweglichem Facettenblock.

Abblendlicht: Block bündig (dy = 0). Fernlicht: Block um BLOCK_DY längs zurück (dy < 0).
Für jede Facettenpaarung wird (Gier, Nick) so gewählt, dass
    E = Fehler_Abblend(T_low, W_low) + ALPHA * Fehler_Fern(T_high, W_high) + Stufenstrafe
minimal wird. Facetten außerhalb des Blocks wirken in beiden Zuständen gleich,
Blockfacetten haben im Fernlicht eigene, vorab gerechnete Bilder.
Aufruf: RF=26 YMAX=45 python3 optimize_bi.py out.json [ALPHA] [BLOCK_DY]
"""
import os, sys, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("RF", "26"); os.environ.setdefault("YMAX", "45")
_a = sys.argv[1:]
OUT = _a[0] if len(_a) > 0 else "design_bi.json"
ALPHA = float(_a[1]) if len(_a) > 1 else 1.0
BLOCK_DY = float(_a[2]) if len(_a) > 2 else -6.0
sys.argv = [sys.argv[0], "_dummy.json", "0.05", "0.004", "0.6", "0.35", "0"]
import optimize2 as o2
from geom import H, V
NX, NZ, YAWS = o2.NX, o2.NZ, o2.YAWS
_bz = [int(x) for x in os.environ.get("BLOCKZ", "3-6").split("-")]; _bx = [int(x) for x in os.environ.get("BLOCKX", "3-8").split("-")]
BLOCK = {(iz, ix) for iz in range(_bz[0], _bz[1] + 1) for ix in range(_bx[0], _bx[1] + 1)}
BTAG = f"z{_bz[0]}{_bz[1]}x{_bx[0]}{_bx[1]}"
SIGN = (6, 0)

def shift_any(img, k):
    if k == 0: return img
    out = np.zeros_like(img)
    if k > 0: out[:-k] = img[k:]
    else: out[-k:] = img[:k]
    return out

def main():
    d = o2.mk()
    if not os.path.exists(o2.CACHE):   # Basisbilder für neue Geometrie erzeugen (wie optimize2.main)
        def run0(iy):
            dd = o2.mk(); dd.yaw[:] = YAWS[iy]; h, st = dd.trace(o2.NRAYS, seed=200 + iy); return iy, h
        im0 = {}
        with ThreadPoolExecutor(2) as ex:
            for iy, h in ex.map(run0, range(len(YAWS))): im0[iy] = h; print("Basisbild Gier", YAWS[iy], flush=True)
        np.savez(o2.CACHE, **{str(k): v for k, v in im0.items()})
    z = np.load(o2.CACHE); imgs = {i: z[str(i)] for i in range(len(YAWS))}
    nf = NX*NZ; direct = imgs[len(YAWS)//2][nf]; half = NX//2
    pairs = [(iz, ix) for iz in range(NZ) for ix in range(half) if d.act[iz, ix]]
    idx = {p: j for j, p in enumerate(pairs)}
    P = np.zeros((len(pairs), len(YAWS), o2.NV, o2.NH), np.float32)
    for j, (iz, ix) in enumerate(pairs):
        for iy in range(len(YAWS)):
            im = imgs[iy][iz*NX + ix]; P[j, iy] = im + im[:, ::-1]
    del imgs, z
    # ---- Fernlicht-Bilder der Blockfacetten (Block um BLOCK_DY verschoben) ----
    cache_hi = f"block_hi_f{o2.F:g}_y{int(YAWS[-1])}_dy{BLOCK_DY:g}_{BTAG}.npz" if (o2.R, o2.RZ, NX, NZ) == (65.0, 80.0, 12, 7) else f"block_hi_R{int(o2.R)}x{int(o2.RZ)}_n{NX}x{NZ}_f{o2.F:g}_dy{BLOCK_DY:g}_{BTAG}.npz"
    bj = [j for j, p in enumerate(pairs) if p in BLOCK]
    if os.path.exists(cache_hi):
        zh = np.load(cache_hi); PH = zh["PH"]
    else:
        dyarr = np.zeros((NZ, NX))
        for iz, ix in BLOCK: dyarr[iz, ix] = BLOCK_DY
        def run(iy):
            dd = o2.mk(); dd.yaw[:] = YAWS[iy]; dd.dy = dyarr
            h, st = dd.trace(1_200_000, seed=500 + iy); return iy, h
        PH = np.zeros((len(bj), len(YAWS), o2.NV, o2.NH), np.float32)
        with ThreadPoolExecutor(2) as ex:
            for iy, h in ex.map(run, range(len(YAWS))):
                for q, j in enumerate(bj):
                    iz, ix = pairs[j]; im = h[iz*NX + ix]; PH[q, iy] = im + im[:, ::-1]
                print("Fernlicht-Bild Gier", YAWS[iy], flush=True)
        np.savez(cache_hi, PH=PH)
    qof = {j: q for q, j in enumerate(bj)}
    tot = P[:, len(YAWS)//2].sum() + direct.sum()
    hh, vv = np.meshgrid(H, V)
    # ---- Ziele ----
    TL = o2.target(); SPF = float(os.environ.get("SPF", 0)); TL = TL/TL.sum()*tot*0.97*(1 - SPF)
    Sp = o2.spill_shape()
    if SPF > 0: TL = TL + Sp/Sp.sum()*tot*0.97*SPF
    beta = float(P[bj, len(YAWS)//2].sum()/tot)
    HS, V0, VS = float(os.environ.get("HSIG", 11)), float(os.environ.get("HV0", 1.5)), float(os.environ.get("HVS", 2.8))
    U = np.exp(-hh**2/(2*HS**2))*np.exp(-((vv - V0)/VS)**2)*(vv > -1.5)
    TH = TL*(1 - beta) + U/U.sum()*tot*0.97*beta
    GLW = float(os.environ.get("GLW", 5000)); WL = np.where(vv > 0, GLW, 1.0); WL = np.where((vv > 0) & (vv <= 0.7), GLW*0.16, WL)
    WL = np.where((vv < -3.5) & (vv > -15), 1.0 + 3.0*o2.FAR, WL)
    WL = np.where((vv > 0.3) & (vv < 1.3) & (np.abs(hh) < 12), float(os.environ.get("BLW", GLW)), WL)   # Blendband knapp über der Grenze
    if SPF > 0: WL = WL*(1.0 + float(os.environ.get("SPW", 30))*Sp/Sp.max())
    WH = np.where(vv > -1.5, 3.0, 1.0)
    print(f"Block: {len(bj)} Paare, {beta*100:.0f} % des Lichtstroms; ALPHA {ALPHA}, Hub {BLOCK_DY} mm", flush=True)
    # ---- Start: aktuelles Design ----
    cur = {(f["iz"], f["ix"]): f for f in json.load(open("design.json"))["facets"]}
    choice = []
    for (iz, ix) in pairs:
        f = cur.get((iz, ix), {"yaw": 0.0, "pitch": 0.0})
        iy = int(np.argmin(np.abs(YAWS - f["yaw"]))); k = int(round(-f["pitch"]/0.25))
        choice.append((iy, k))
    # Stufenstrafe wie in optimize2 (Abblendstellung, Block bündig)
    cen = d.centers(); bpts = {}
    for (iz, ix) in pairs:
        for (jz, jx) in ((iz, ix + 1), (iz + 1, ix), (iz, ix - 1), (iz - 1, ix)):
            if not (0 <= jz < NZ and 0 <= jx < NX) or not d.act[jz, jx]: continue
            if jx != ix: xb = -o2.R + max(ix, jx)*d.dx; zs = np.linspace(-o2.RZ + jz*d.dz + 1, -o2.RZ + (jz + 1)*d.dz - 1, 4); pts = np.stack([np.full(4, xb), zs], 1)
            else: zb = -o2.RZ + max(iz, jz)*d.dz; xs = np.linspace(-o2.R + ix*d.dx + 1, -o2.R + (ix + 1)*d.dx - 1, 4); pts = np.stack([xs, np.full(4, zb)], 1)
            m = d.inell(pts[:, 0], pts[:, 1])
            if m.any(): bpts.setdefault((iz, ix), []).append(((jz, jx), pts[m]))
    def angles(jz, jx):
        if jx >= half: k = idx[(jz, NX - 1 - jx)]; return -YAWS[choice[k][0]], -0.25*choice[k][1]
        k = idx[(jz, jx)]; return YAWS[choice[k][0]], -0.25*choice[k][1]
    def step_cost(j, yaw, pit):
        iz, ix = pairs[j]; c = 0.0
        for (jz, jx), pts in bpts.get((iz, ix), []):
            ny, npi = angles(jz, jx)
            if jx == NX - 1 - ix and jz == iz: ny, npi = -yaw, pit
            w = 1.0 if (jz != iz or (iz >= NZ - 3 and abs(ix - (NX - 1)/2) < 3.5)) else o2.LAMX/max(o2.LAM, 1e-9)
            c += w*np.abs(o2.facet_y(d, iz, ix, yaw, pit, pts[:, 0], pts[:, 1]) - o2.facet_y(d, jz, jx, ny, npi, pts[:, 0], pts[:, 1])).mean()
        return c
    lo = lambda j, c: shift_any(P[j, c[0]], c[1])
    hi = lambda j, c: shift_any(PH[qof[j], c[0]], c[1]) if j in qof else lo(j, c)
    SL = direct + sum(lo(j, c) for j, c in enumerate(choice))
    SH = direct + sum(hi(j, c) for j, c in enumerate(choice))
    E = lambda SL, SH: float((WL*(TL - SL)**2).sum() + ALPHA*(WH*(TH - SH)**2).sum())
    e0 = E(SL, SH); lam = float(os.environ.get("LAMB", o2.LAM))*e0/len(pairs); print("start", e0, flush=True)
    rng = np.random.default_rng(1)
    for sweep in range(8):
        changed = 0
        for j in rng.permutation(len(pairs)):
            if pairs[j] == SIGN: continue
            RL = TL - (SL - lo(j, choice[j])); RH = TH - (SH - hi(j, choice[j])); best = (None, np.inf)
            for iy in range(len(YAWS)):
                bl = P[j, iy]; bh = PH[qof[j], iy] if j in qof else bl
                for k in range(0, o2.KMAX + 1):
                    a = shift_any(bl, k); e = float((WL*(RL - a)**2).sum())
                    if e >= best[1]: continue
                    b = shift_any(bh, k) if j in qof else a
                    e += ALPHA*float((WH*(RH - b)**2).sum())
                    if e >= best[1]: continue
                    e += lam*step_cost(j, YAWS[iy], -0.25*k)
                    if e < best[1]: best = ((iy, k), e)
            if best[0] != choice[j]: changed += 1
            SL = SL - lo(j, choice[j]) + lo(j, best[0]); SH = SH - hi(j, choice[j]) + hi(j, best[0]); choice[j] = best[0]
        print("sweep", sweep, "E", round(E(SL, SH), 1), "geändert", changed, flush=True)
        if changed == 0: break
    if (o2.R, o2.RZ, NX, NZ) == (65.0, 80.0, 12, 7): res = json.load(open("design.json"))
    else: res = {"f": o2.F, "R": o2.R, "Rz": o2.RZ, "nx": NX, "nz": NZ, "walls": "verchromt", "facets": [{"iz": iz, "ix": ix, "yaw": 0.0, "pitch": 0.0} for (iz, ix) in pairs]}   # neues Raster
    res["note"] = f"Bi-Funktion: Block {BTAG} fährt {abs(BLOCK_DY):g} mm zurück für Fernlicht; gemeinsam optimiert (ALPHA {ALPHA})"
    res["block"] = dict(cells=sorted([list(c) for c in BLOCK]), dy=BLOCK_DY)
    for f in res["facets"]:
        p = (f["iz"], f["ix"])
        if p == SIGN or p not in idx: continue
        c = choice[idx[p]]; f["yaw"] = float(YAWS[c[0]]); f["pitch"] = -0.25*c[1]
        if p in BLOCK or f.get("cx", 0) == 0.05: f["cx"] = 0.0; f.pop("role", None)
    json.dump(res, open(OUT, "w"), indent=1); print("geschrieben", OUT)

if __name__ == "__main__":
    main()

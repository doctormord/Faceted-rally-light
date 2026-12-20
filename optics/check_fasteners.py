"""Mindestwand um jede Schraubverbindung: Ring um die Bohrung wird so lange verbreitert, bis er das Bauteil verlässt."""
import numpy as np, manifold3d as m3
import build_parts as bp
from config import *
body, hs, L, cav, checks, meta, _ = bp.build()
yF, yR, zr, zv = meta['yF'], meta['yR'], meta['zr'], meta['zv']; sl, clamp = meta['slider'], meta['clamp']
def zc(x, y, z0, z1, r): return m3.Manifold.cylinder(z1 - z0, r, r, 48).translate([x, y, z0])
def yc(x, z, y0, y1, r): return m3.Manifold.cylinder(y1 - y0, r, r, 48).rotate([-90, 0, 0]).translate([x, y0, z])
def wall(mk, r, solid):
    w = 0.0
    for step in np.arange(0.2, 6.01, 0.1):
        ring = mk(r + step) - mk(r + 0.08)
        if (ring ^ solid).volume() < ring.volume()*0.995: break
        w = step
    return round(w, 1)
rows = []
def add(name, req, items):
    ws = [wall(mk, r, so) for mk, r, so in items]; rows.append((name, req, min(ws), len(ws), ws))
add("M3-Einschmelzmutter Kühlkörper → Reflektor (ASA)", WALL_ASA, [(lambda rr, x=x, y=y: zc(x, y, ZP - INSERT_L, ZP - 0.1, rr), INSERT_D/2, body) for x, y in meta['tpos']])
add("M3-Durchgang Ø3.4 im Kühlkörper (Alu)", WALL_AL, [(lambda rr, x=x, y=y: zc(x, y, ZP + 0.1, ZP + HS_BASE - 1.0, rr), 1.7, hs) for x, y in meta['tpos']])
add("M3-Einschmelzmutter Klemmrahmen → Frontring (ASA)", WALL_ASA, [(lambda rr, x=x, z=z: yc(x, z, yF - INSERT_L, yF - 0.1, rr), INSERT_D/2, body) for x, z in meta['fpos']])
add("M3-Bohrung Ø3.4 im Klemmrahmen (Alu 2 mm)", WALL_AL, [(lambda rr, x=x, z=z: yc(x, z, yF + 0.1, yF + FR_T - 0.1, rr), 1.7, clamp) for x, z in meta['fpos']])
add("M3-Gewinde Halteleisten im Kühlkörper (Alu)", WALL_AL, [(lambda rr, x=x, y=y: zc(x, y, ZP + 0.1, ZP + 6.0, rr), 1.25, hs) for x, y in meta['lpos']])
add("M3-Gewinde LED im Cu-Schlitten", 1.0, [(lambda rr, sx=sx: zc(sx*HOLE_DX, EC_Y, ZP + 0.1, ZP + 5.0, rr), 1.25, sl) for sx in (-1, 1)])
add("M3-Gewinde Schubstange im Cu-Schlitten", 1.0, [(lambda rr: yc(0, zr, SL_Y0 + 0.1, SL_Y0 + 5.5, rr), 1.25, sl)])
add("M6-Gewinde Stopfbuchse im Stangenblock (Alu)", WALL_AL, [(lambda rr: yc(0, zr, yR - 9.9, yR - 4.1, rr), 2.5, hs)])
add("M6×0.75 Druckausgleich im Kühlkörper (Alu)", WALL_AL, [(lambda rr: yc(VENT_X, zv, yR + 0.1, yR + 5.9, rr), 2.6, hs)])
gx, gz = meta['gland']
add("M8 Kabelverschraubung im Reflektor (ASA)", WALL_ASA, [(lambda rr: yc(gx, gz, yR + 0.1, yR + 8.0, rr), 3.4, body)])
print(f"{'Verbindung':52s} {'Soll':>5s} {'Ist min':>7s}  n   OK")
for n, req, w, k, ws in rows: print(f"{n:52s} {req:5.1f} {w:7.1f} {k:3d}  {'ja' if w >= req else 'NEIN'}   {ws}")
print("Kühlkörperschrauben:", [tuple(np.round(p, 1)) for p in meta['tpos']])

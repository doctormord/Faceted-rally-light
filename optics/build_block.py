"""ALTERNATIVE (Bi-Funktion mit Facettenblock) – lässt das bisherige Design (build_parts.py, Cu-Schlitten) unverändert.

- LED wieder fest auf dem Kühlkörper (keine Tasche, keine Schubstange).
- Mittlerer Facettenblock (Zellen iz 3..6, ix 3..8, Alu) fährt für Fernlicht 6 mm nach hinten.
- Hinter der Öffnung eine angeformte, geschlossene Tasche in der Reflektorschale (keine zusätzliche Dichtung):
  darin zwei Edelstahlstäbe Ø4 (Führung) und ein bistabiler Hubmagnet; nach außen nur Kabelverschraubung M8
  und Druckausgleich M6 (beide statisch).
- Endlage Abblendlicht: Bund am Block liegt an der Schale um die Öffnung an (harter Anschlag).
  Endlage Fernlicht: Hubende des Magneten bzw. Stellringe auf den Stäben.
Montage von vorn (vor der Frontscheibe): Magnet, Stäbe, Block einsetzen.
"""
import os
os.environ.setdefault("DESIGN", "design_v14.json")
os.environ.setdefault("TAB_X", "47.5")
os.environ.setdefault("SCREW_KEEPOUT", "-36.4,-80,36.4,-27.6")   # Magnettasche (innen) unter der Deckelebene
import numpy as np, manifold3d as m3, trimesh, json
import build_parts as bp
from config import *

BLOCK_IZ, BLOCK_IX = (3, 6), (3, 8)          # Zellbereich (inklusive)
CL = 0.25                                    # Spiel Block in der Öffnung
FLANGE = 3.0                                 # Bund rundum am Blockende (Anschlag)
FL_T = 4.0                                   # Bunddicke (y)
BACK = 6.0                                   # Blockrücken: so weit hinter dem tiefsten Facettenpunkt
SOL = dict(w=20.0, h=18.0, l=24.0, stroke=10.0)   # Hüllmaß bistabiler Push-Pull-Hubmagnet (Typ noch festlegen)
ROD_D, ROD_X = 4.0, 23.0
WALL = 3.5

def build_variant():
    body, hs, L, cav, checks, meta, _ = bp.build()
    yF, Yf, R, RZ_ = meta['yF'], meta['Yf'], meta['R'], meta['RZ']
    dx, dz = 2*R/12, RZ_/7
    x0, x1 = -R + BLOCK_IX[0]*dx, -R + (BLOCK_IX[1] + 1)*dx
    z0, z1 = -RZ_ + BLOCK_IZ[0]*dz, 0.0
    xs = np.linspace(x0, x1, 131); zs = np.linspace(z0, z1, 93)
    X, Z = np.meshgrid(xs, zs, indexing="ij"); Yg = Yf(X, Z)
    y_min, y_max = float(Yg.min()), float(Yg.max())
    y_bk = y_min - BACK                                   # Blockrücken (Abblendstellung)
    zc = (z0 + z1)/2
    def B(a, b, c, d, e, f): return m3.Manifold.cube([b - a, d - c, f - e]).translate([a, c, e])
    def ycyl(x, z, ya, yb, dd, seg=40): return m3.Manifold.cylinder(yb - ya, dd/2, dd/2, seg).rotate([-90, 0, 0]).translate([x, ya, z])
    # ---------------- Block (Alu) ----------------
    # Facettenfläche vorn (Höhenfeld) bis Rücken y_bk; Bund am hinteren Ende
    front = bp.hf_solid(None, xs, zs, -y_bk, Ygrid=-Yg).mirror([0, 1, 0])   # Körper zwischen Rücken y_bk und Facettenfläche Yf
    blk = front
    blk = blk + B(x0 - FLANGE, x1 + FLANGE, y_bk, y_bk + FL_T, z0 - FLANGE, z1 - 0.3)   # Bund (oben nicht über z1, dort liegt die Deckelebene)
    # Führungsbohrungen hinten (Gleitbuchsen iglidur Ø4/Ø5.5, 14 tief) + Gewinde M4 für Kupplung zum Magnetstößel
    blk = blk - ycyl(-ROD_X, zc, y_bk - 1, y_bk + 14, 5.5) - ycyl(ROD_X, zc, y_bk - 1, y_bk + 14, 5.5)
    blk = blk - ycyl(0, zc, y_bk - 1, y_bk + 8, 3.3)
    # Gewicht sparen: Tasche im Rücken zwischen den Bohrungen (mind. 4 mm unter der Facettenfläche)
    pk = B(-ROD_X + 5, ROD_X - 5, y_bk - 1, y_min - 4.0, z0 + 4, z1 - 4) - ycyl(0, zc, y_bk - 2, y_bk + 12, 10)
    blk = blk - pk
    # ---------------- Reflektor: Öffnung + angeformte Tasche ----------------
    hole = B(x0 - CL, x1 + CL, y_bk + FL_T, y_max + 2, z0 - CL, z1 + 0.2)               # Durchbruch für den Block
    y_s1 = y_bk - 6.0 - 3.0                                                               # Magnet-Vorderseite (bei eingefahrenem Block 3 mm Luft)
    y_s0 = y_s1 - SOL['l']
    y_end = y_s0 - 1.0                                                                    # Taschenboden innen
    inner = B(x0 - FLANGE - 0.4, x1 + FLANGE + 0.4, y_end, y_bk + FL_T, z0 - FLANGE - 0.4, z1 + 0.2)
    RW = 8.0                                                                              # Taschenboden dicker: Muttern/Stäbe als Sacklöcher
    xo0, xo1, zo0 = x0 - FLANGE - 0.4 - WALL, x1 + FLANGE + 0.4 + WALL, z0 - FLANGE - 0.4 - WALL
    outer = B(xo0, xo1, y_end - RW, y_bk + FL_T + WALL, zo0, ZP) \
          + B(xo0, xo1, y_bk + FL_T + WALL - 0.01, y_max + 2.0, zo0, 0.0)   # vorn nur bis zur Deckelebene: umschließt den Durchbruch, LED-Bereich bleibt frei
    body2 = (body + outer) - cav - inner - hole
    # Stäbe: im Taschenboden eingepresst (Bohrung Ø3.95), Magnet mit 2 x M3 von innen an den Boden
    body2 = body2 - ycyl(-ROD_X, zc, y_end - 7.0, y_end + 0.1, 3.95) - ycyl(ROD_X, zc, y_end - 7.0, y_end + 0.1, 3.95)   # Stäbe: Sackloch 7 tief
    body2 = body2 - ycyl(-7, zc, y_end - INSERT_L, y_end + 0.1, INSERT_D) - ycyl(7, zc, y_end - INSERT_L, y_end + 0.1, INSERT_D)   # Magnet: M3-Einschmelzmuttern von innen, Sackloch
    # Kabelverschraubung M8 (unten in der Taschenwand) und Druckausgleich M6x0.75 (seitlich, nach unten geneigt -> hier waagerecht)
    zb = z0 - FLANGE - 0.4 - WALL
    body2 = body2 - m3.Manifold.cylinder(WALL + 2, 4.1, 4.1, 40).translate([10, (y_end + y_bk)/2 - 6, zb - 1])   # M8-Kabelverschraubung mit Gegenmutter innen
    body2 = body2 - m3.Manifold.cylinder(WALL + 2, 3.1, 3.1, 40).translate([-10, (y_end + y_bk)/2 - 6, zb - 1])   # Druckausgleich M6 mit Mutter innen
    # ---------------- Kühlkörper: LED wieder fest ----------------
    def fill(a, b_, c, d, e, f): return B(a, b_, c, d, e, f)
    yR = meta['yR']; zr = meta['zr']; zv = meta['zv']
    hs2 = hs + fill(-SL_X - SL_CL - 0.01, SL_X + SL_CL + 0.01, SL_Y0 - 0.01, SL_Y1 + STROKE + 0.01, ZP, ZP + SL_T + 0.01)   # Schlittentasche zu
    hs2 = hs2 + fill(-1.6, 1.6, yR, SL_Y0 + 0.1, zr - 1.6, zr + 1.6)                      # Stangenbohrung zu
    hs2 = hs2 + fill(VENT_X - 2.7, VENT_X + 2.7, yR, SL_Y0 + 1.1, zv - 2.7, zv + 2.7)     # alter Druckausgleich zu
    for x, y in meta['lpos']: hs2 = hs2 + fill(x - 1.3, x + 1.3, y - 1.3, y + 1.3, ZP, ZP + 7.01)
    hs2 = hs2 - B(-5.05, 5.05, yR - 10.05, yR - 0.001, ZP - 1, ZP + HS_BASE + 1)           # Stangenblock weg
    hs2 = hs2 - m3.Manifold.batch_boolean([m3.Manifold.cylinder(7, 1.25, 1.25, 30).translate([sx*HOLE_DX, EC_Y, ZP]) for sx in (-1, 1)], m3.OpType.Add)   # M3 für LED
    # ---------------- Normteile als Hüllkörper ----------------
    rods = ycyl(-ROD_X, zc, y_end - 7.0, y_bk + 7, ROD_D, 24) + ycyl(ROD_X, zc, y_end - 7.0, y_bk + 7, ROD_D, 24)
    sol = B(-SOL['w']/2, SOL['w']/2, y_s0, y_s1, zc - SOL['h']/2, zc + SOL['h']/2)
    plunger = ycyl(0, zc, y_s1 - 2, y_bk + 6, 4.0, 24)     # Stößel + Kupplung, bewegt sich mit dem Block
    # ---------------- Prüfungen ----------------
    blkF = blk.translate([0, -6.0, 0])
    ck = {}
    ck["Block∩Reflektor (Abblend / Fern) [mm³]"] = (round((blk ^ body2).volume(), 2), round((blkF ^ body2).volume(), 2))
    ck["Block∩LED / Kühlkörper [mm³]"] = (round((blk ^ L).volume(), 2), round((blk ^ hs2).volume(), 2))
    ck["Magnet∩Block (Fern) / ∩Reflektor [mm³]"] = (round((sol ^ blkF).volume(), 2), round((sol ^ body2).volume(), 2))
    ck["Stößel∩Reflektor (Abblend/Fern) [mm³]"] = (round((plunger ^ body2).volume(), 2), round((plunger.translate([0, -6, 0]) ^ body2).volume(), 2))
    ck["Stäbe∩Block (Abblend/Fern) [mm³]"] = (round((rods ^ blk).volume(), 2), round((rods ^ blkF).volume(), 2))
    ck["LED∩Kühlkörper / ∩Reflektor [mm³]"] = (round((L ^ hs2).volume(), 2), round((L ^ body2).volume(), 2))
    ck["Spalt Block ↔ Reflektor (Abblend) [mm]"] = round(blk.min_gap(body2, 3.0), 2)
    ck["Bund liegt an (Anschlag) – Abstand Bund/Schale [mm]"] = round(B(x0 - FLANGE, x1 + FLANGE, y_bk + FL_T - 0.01, y_bk + FL_T + 0.3, z0 - FLANGE, z0 - 0.5).min_gap(body2, 2.0), 2)
    ck["Block Masse Alu [g]"] = round(blk.volume()/1000*2.70, 0)
    ck["Block Fläche/Lage: x, z, y Facetten, y Rücken"] = (round(x0, 1), round(x1, 1), round(z0, 1), round(y_min, 1), round(y_max, 1), round(y_bk, 1))
    sol = sol + plunger
    meta['plugs_alt'] = [m3.Manifold.cylinder(WALL + 2, 4.2, 4.2, 40).translate([10, (y_end + y_bk)/2 - 6, zb - 1]), m3.Manifold.cylinder(WALL + 2, 3.2, 3.2, 40).translate([-10, (y_end + y_bk)/2 - 6, zb - 1])]
    return body2, hs2, L, blk, rods, sol, ck, meta

if __name__ == "__main__":
    body2, hs2, L, blk, rods, sol, ck, meta = build_variant()
    for k, v in ck.items(): print(k, v)
    for name, mf in [("alt_reflektor_block", body2), ("alt_kuehlkoerper_fest", hs2), ("alt_facettenblock_alu", blk), ("alt_staebe", rods), ("alt_hubmagnet_huelle", sol), ("alt_led", L)]:
        m = mf.to_mesh(); tm = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
        tm.export(f"{name}.stl"); print(name, "watertight", tm.is_watertight, "Maße", np.round(tm.extents, 1), "Vol cm³", round(tm.volume/1000, 1))

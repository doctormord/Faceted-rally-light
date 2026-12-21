"""M1: Reflektor 170 × 85 mm mit verschiebbarem Facettenblock (Bi-Funktion), komplette Baugruppe + Prüfungen.

Aufbau (wie Alternative v14, verallgemeinert auf beliebiges Facettenraster und Blockzellen aus dem Design):
- LED fest auf dem Alu-Kühlkörper (Kupfer-Heatspreader des Moduls darunter), Kühlkörper fest auf dem Reflektor, statische Dichtschnur.
- Facettenblock (Zellen laut design_m1.json["block"]) fährt für Fernlicht 6 mm nach hinten.
- Hinter der Öffnung eine angeformte, geschlossene Tasche in der Reflektorschale (keine bewegte Dichtung):
  zwei Edelstahlstäbe Ø5 h8 (Führung, im Taschenboden eingepresst), Gleitlager im Block, bistabiler Hubmagnet.
- Endlage Abblendlicht: Bund am Block liegt rundum an der Schale an (harter Anschlag, Lage optisch definiert).
  Endlage Fernlicht: Hubende des Magneten (Hub >= 6 mm) bzw. Stellringe auf den Stäben.
- Durchführungen nur statisch: Kabelverschraubung M8 (LED + Magnet), Druckausgleich M6 × 0,75.
Aufruf: DESIGN=design_m1.json REFL_H=110 TAB_X=... SCREW_KEEPOUT=... python3 build_m1.py
"""
import os, json
os.environ.setdefault("DESIGN", "design_m1.json")
os.environ.setdefault("REFL_H", "110")
os.environ.setdefault("TAB_X", "47.5")
os.environ.setdefault("NOSLED", "1")
os.environ.setdefault("GROOVE_HS", "1")       # Dichtnut Kühlkörper/Reflektor im Alu (unter der Nut liegt hinten nur die 2,4 mm Taschendecke)          # LED fest: keine Schlitten-Altlasten (Halteleisten-Schlitz, Schraubenkopf-Kerben, Hubverlängerung)
import numpy as np, manifold3d as m3, trimesh
import build_parts as bp
from config import *

STROKE_B = 6.0                               # Blockhub (Fernlicht)
CL = 0.25                                    # Spiel Block in der Öffnung
FLANGE = 3.0                                 # Bund rundum am Blockende (Anschlag)
FL_T = 4.0                                   # Bunddicke (y)
BACK = 6.0                                   # Blockrücken: so weit hinter dem tiefsten Facettenpunkt
SOL = dict(w=26.0, h=26.0, l=35.0, stroke=6.0)    # Hüllmaß bistabiler Push-Pull-Hubmagnet 12 V, Hub 6 mm (= Fernlicht-Endlage), Typ festlegen
ROD_D, ROD_X = 5.0, float(os.environ.get('ROD_X', 36.0))                    # Führungsstäbe Ø5 h8 Edelstahl, Abstand ±36 mm
BUSH_D, BUSH_L = 7.0, 10.0                   # Gleitlager (z. B. iglidur J, Ø5 × 7 × 10) im Block
INS4_D, INS4_L = 5.6, 8.0                    # Einschmelzmutter M4 im Block (Kupplung zum Magnetstößel)
WALL = 3.5                                   # Taschenwand
RW = 9.0                                     # Taschendeckel (Sacklöcher für Stäbe 6 tief und Magnet-Einschmelzmuttern 6,5 tief)
LIP_W, LIP_T = 15.5, 9.0                     # Rand hinten an der Tasche für die Deckelschrauben (Breite um den Innenraum, Tiefe y)
COV_PITCH = float(os.environ.get("COV_PITCH", 35.0))                            # Deckelschrauben M3 etwa alle 35 mm
ROD_PRESS = 6.0                              # Einpresstiefe der Stäbe
COL_D, COL_B, OVERTRAVEL = 10.0, 6.0, 0.5    # Stellring DIN 705 für Ø5 als Überhubschutz (greift 0,5 mm nach dem Magnet-Hubende)
GAP_SOL = 2.0                                # Luft Blockrücken ↔ Magnet in Fernlichtstellung
BLOCK_MAT = dict(ASA=1.07, Alu=2.70)

def block_cells(design):
    r = json.load(open(design)); cells = r["block"]["cells"]
    iz = [c[0] for c in cells]; ix = [c[1] for c in cells]
    return (min(iz), max(iz)), (min(ix), max(ix)), r

def build_variant():
    body, hs, L, cav, checks, meta, _ = bp.build()
    (iz0, iz1), (ix0, ix1), r = block_cells(os.environ["DESIGN"])
    nx, nz = r["nx"], r["nz"]
    yF, Yf, R, RZ_ = meta['yF'], meta['Yf'], meta['R'], meta['RZ']
    dx, dz = 2*R/nx, RZ_/nz
    x0, x1 = -R + ix0*dx, -R + (ix1 + 1)*dx
    z0, z1 = -RZ_ + iz0*dz, 0.0
    xs = np.linspace(x0, x1, 181); zs = np.linspace(z0, z1, 101)
    X, Z = np.meshgrid(xs, zs, indexing="ij"); Yg = Yf(X, Z)
    y_min, y_max = float(Yg.min()), float(Yg.max())
    y_bk = y_min - BACK                                   # Blockrücken (Abblendstellung)
    zc = (z0 + z1)/2
    def B(a, b, c, d, e, f): return m3.Manifold.cube([b - a, d - c, f - e]).translate([a, c, e])
    def ycyl(x, z, ya, yb, dd, seg=40): return m3.Manifold.cylinder(yb - ya, dd/2, dd/2, seg).rotate([-90, 0, 0]).translate([x, ya, z])
    # ---------------- Block ----------------
    blk = bp.hf_solid(None, xs, zs, -y_bk, Ygrid=-Yg).mirror([0, 1, 0])          # Körper zwischen Rücken und Facettenfläche
    blk = blk + B(x0 - FLANGE, x1 + FLANGE, y_bk, y_bk + FL_T, z0 - FLANGE, z1 - 0.3)   # Bund (oben nicht über die Deckelebene)
    blk = blk - ycyl(-ROD_X, zc, y_bk - 1, y_bk + BUSH_L, BUSH_D) - ycyl(ROD_X, zc, y_bk - 1, y_bk + BUSH_L, BUSH_D)   # Gleitlager
    y_fr = y_bk + BUSH_L + STROKE_B + 1.0                                          # Stabfreigang hinter dem Lager: Hub + 1 mm
    blk = blk - ycyl(-ROD_X, zc, y_bk - 1, y_fr, ROD_D + 0.6) - ycyl(ROD_X, zc, y_bk - 1, y_fr, ROD_D + 0.6)
    blk = blk - m3.Manifold.batch_boolean([B(b_[0], b_[1], b_[2], b_[3], b_[4], ZP + 1) for b_ in relief_boxes()], m3.OpType.Add)   # gleiche Freischnitte wie Reflektor (Stecker, Lötpads)
    blk = blk - ycyl(0, zc, y_bk - 1, y_bk + INS4_L, INS4_D)                      # M4-Einschmelzmutter für die Kupplung
    pk = B(-ROD_X + 7, ROD_X - 7, y_bk - 1, y_min - 4.0, z0 + 4, z1 - 4) - ycyl(0, zc, y_bk - 2, y_bk + INS4_L + 4, INS4_D + 6)
    if x1 - 4 > ROD_X + 7 + 3:                                                       # Seitentaschen nur, wenn genug Platz außerhalb der Stäbe
      for sx in (-1, 1): pk = pk + B(sx*(ROD_X + 7) if sx > 0 else x0 + 4, x1 - 4 if sx > 0 else -(ROD_X + 7), y_bk - 1, y_min - 4.0, z0 + 4, z1 - 4)
    if (y_min - 4.0) - (y_bk - 1) >= 8.0:                                            # nur wenn die Tasche wirklich tief wird (sonst flache Brücke beim Druck)
      blk = blk - pk                                                                  # Gewicht sparen: Taschen im Rücken, mind. 4 mm unter den Facetten
    # ---------------- Reflektor: Durchbruch + angeformte Tasche ----------------
    hole = B(x0 - CL, x1 + CL, y_bk + FL_T, y_max + 2, z0 - CL, z1 + 0.2)
    y_s1 = y_bk - STROKE_B - GAP_SOL                       # Magnet-Vorderseite
    y_s0 = y_s1 - SOL['l']
    y_end = y_s0 - 1.0                                     # Taschenboden innen
    inner = B(x0 - FLANGE - 0.4, x1 + FLANGE + 0.4, y_end, y_bk + FL_T, z0 - FLANGE - 0.4, z1 + 0.2)
    xi0, xi1, zi0, zi1 = x0 - FLANGE - 0.4, x1 + FLANGE + 0.4, z0 - FLANGE - 0.4, z1 + 0.2     # Tasche innen
    xo0, xo1, zo0 = xi0 - WALL, xi1 + WALL, zi0 - WALL
    outer = B(xo0, xo1, y_end, y_bk + FL_T + WALL, zo0, ZP) + B(xo0, xo1, y_bk + FL_T + WALL - 0.01, y_max + 2.0, zo0, 0.0)
    lip = B(xi0 - LIP_W, xi1 + LIP_W, y_end, y_end + LIP_T, zi0 - LIP_W, zi1 + LIP_W)       # Rand hinten (Deckelflansch)
    # Druck (Rückseite aufs Bett): Stege vom Taschenrand bis unter die Lasche, damit dort nichts frei hängt
    web = m3.Manifold.batch_boolean([B(min(sx*(xo1 - 0.01), sx*(xi1 + LIP_W)), max(sx*(xo1 - 0.01), sx*(xi1 + LIP_W)), y_end + LIP_T - 0.01, -41.3, FRAME_Z0, ZP) for sx in (-1, 1)], m3.OpType.Add)
    body2 = (body + ((outer + lip + web) - cav)) - inner - hole       # cav nur von den Anbauten: vorderer Deckelsteg (FRONT_CLOSE) bleibt
    # Deckel-Dichtung: Nut im Rand um den Innenraum (Silikonschnur Ø2,5), Schrauben M3 außerhalb der Nut
    rect = m3.CrossSection([[(xi0, zi0), (xi1, zi0), (xi1, zi1), (xi0, zi1)]])
    def xz_solid(cs2, ya, yb): return cs2.extrude(yb - ya).rotate([90, 0, 0]).mirror([0, 1, 0]).translate([0, ya, 0])
    groove = xz_solid(rect.offset(GROOVE_C + GROOVE_W/2, m3.JoinType.Round) - rect.offset(GROOVE_C - GROOVE_W/2, m3.JoinType.Round), y_end - 0.01, y_end + GROOVE_D)
    body2 = body2 - groove
    loop = np.asarray(max(rect.offset(GROOVE_C + GROOVE_W/2 + WALL_ASA + 0.3 + INSERT_D/2, m3.JoinType.Round).to_polygons(), key=len)); LP = np.vstack([loop, loop[:1]])
    seg = np.hypot(*np.diff(LP, axis=0).T); cum = np.r_[0, np.cumsum(seg)]; ncs = 2*int(np.ceil(cum[-1]/COV_PITCH/2))
    t0 = [cum[i] + (-LP[i, 0])/(LP[i + 1, 0] - LP[i, 0])*seg[i] for i in range(len(LP) - 1) if LP[i, 0]*LP[i + 1, 0] < 0 and LP[i, 1] < 0][0]   # unten Mitte -> symmetrisch
    cpos = []
    for k in range(ncs):
        t = (t0 + (k + 0.5)*cum[-1]/ncs) % cum[-1]; i = np.searchsorted(cum, t) - 1; u = (t - cum[i])/seg[i]; cpos.append(tuple(LP[i] + u*(LP[i + 1] - LP[i])))
    body2 = body2 - m3.Manifold.batch_boolean([ycyl(x, z, y_end - 0.1, y_end + INSERT_L, INSERT_D) for x, z in cpos], m3.OpType.Add)   # M3-Einschmelzmuttern im Rand
    # Deckel (ASA): trägt Stäbe (eingepresst) und Magnet (2 × M3-Einschmelzmutter von innen)
    cover = B(xi0 - LIP_W, xi1 + LIP_W, y_end - RW, y_end, zi0 - LIP_W, zi1 + LIP_W)
    cover = cover - ycyl(-ROD_X, zc, y_end - ROD_PRESS, y_end + 0.1, ROD_D - 0.05) - ycyl(ROD_X, zc, y_end - ROD_PRESS, y_end + 0.1, ROD_D - 0.05)
    msx = 11.0
    cover = cover - ycyl(-msx, zc, y_end - INSERT_L, y_end + 0.1, INSERT_D) - ycyl(msx, zc, y_end - INSERT_L, y_end + 0.1, INSERT_D)
    cover = cover - m3.Manifold.batch_boolean([ycyl(x, z, y_end - RW - 1, y_end + 0.1, 3.4) for x, z in cpos], m3.OpType.Add)
    zb = zo0                                                                        # Unterseite der Tasche
    ygl = (y_end + y_bk)/2
    gland = (12.0, ygl); vent = (-12.0, ygl)
    body2 = body2 - m3.Manifold.cylinder(WALL + 2, 3.4, 3.4, 40).translate([gland[0], gland[1], zb - 1])   # M8 × 1 Kernloch 6.8 (Kabelverschraubung)
    body2 = body2 - m3.Manifold.cylinder(WALL + 2, 2.6, 2.6, 40).translate([vent[0], vent[1], zb - 1])    # M6 × 0,75 Kernloch 5.2 (Druckausgleich)
    # ---------------- Kühlkörper: LED fest, Schlittentasche/Stange zu ----------------
    yR = meta['yR']; zr = meta['zr']; zv = meta['zv']
    hs2 = hs + B(-SL_X - SL_CL - 0.01, SL_X + SL_CL + 0.01, SL_Y0 - 0.01, SL_Y1 + STROKE + 0.01, ZP, ZP + SL_T + 0.01)
    hs2 = hs2 + B(-1.6, 1.6, yR, SL_Y0 + 0.1, zr - 1.6, zr + 1.6)
    hs2 = hs2 + B(VENT_X - 2.7, VENT_X + 2.7, yR, SL_Y0 + 1.1, zv - 2.7, zv + 2.7)
    for x, y in meta['lpos']: hs2 = hs2 + B(x - 1.3, x + 1.3, y - 1.3, y + 1.3, ZP, ZP + 7.01)
    hs2 = hs2 - B(-5.05, 5.05, yR - 10.05, yR - 0.001, ZP - 1, ZP + HS_BASE + 1)
    hs2 = hs2 - meta['groove_cs'].extrude(GROOVE_D + 0.5).translate([0, 0, ZP - 0.5])         # Dichtnut Ø2,5-Schnur in der Kühlkörper-Unterseite
    hs2 = hs2 - m3.Manifold.batch_boolean([m3.Manifold.cylinder(7, 1.25, 1.25, 30).translate([sx*HOLE_DX, EC_Y, ZP]) for sx in (-1, 1)], m3.OpType.Add)   # M3 für LED (Kernloch 2.5)
    # ---------------- Normteile (Hüllkörper) ----------------
    rods = ycyl(-ROD_X, zc, y_end - ROD_PRESS, y_bk + BUSH_L, ROD_D, 32) + ycyl(ROD_X, zc, y_end - ROD_PRESS, y_bk + BUSH_L, ROD_D, 32)   # Stabende = Lagerende in Abblendstellung
    sol = B(-SOL['w']/2, SOL['w']/2, y_s0, y_s1, zc - SOL['h']/2, zc + SOL['h']/2)
    plunger = ycyl(0, zc, y_s1 - 2, y_bk + 4, 4.0, 24)                                 # Stößel M4, bewegt sich mit dem Block
    bush = ycyl(-ROD_X, zc, y_bk, y_bk + BUSH_L, BUSH_D - 0.02, 32) + ycyl(ROD_X, zc, y_bk, y_bk + BUSH_L, BUSH_D - 0.02, 32)
    bush = bush - ycyl(-ROD_X, zc, y_bk - 1, y_bk + BUSH_L + 1, ROD_D + 0.05, 32) - ycyl(ROD_X, zc, y_bk - 1, y_bk + BUSH_L + 1, ROD_D + 0.05, 32)
    ycol = y_bk - STROKE_B - OVERTRAVEL                                                 # Vorderseite Stellring
    collars = ycyl(-ROD_X, zc, ycol - COL_B, ycol, COL_D, 40) + ycyl(ROD_X, zc, ycol - COL_B, ycol, COL_D, 40)
    collars = collars - ycyl(-ROD_X, zc, ycol - COL_B - 1, ycol + 1, ROD_D + 0.02, 32) - ycyl(ROD_X, zc, ycol - COL_B - 1, ycol + 1, ROD_D + 0.02, 32)
    ex = meta['parts']
    # ---------------- Prüfungen ----------------
    F = lambda mf: mf.translate([0, -STROKE_B, 0])
    blkF, bushF, plF = F(blk), F(bush), F(plunger)
    vol = lambda a, b: round((a ^ b).volume(), 2)
    ck = {}
    ck["Block∩Reflektor (Abblend / Fern) [mm³]"] = (vol(blk, body2), vol(blkF, body2))
    ck["Block∩LED / ∩Kühlkörper / ∩Scheibe [mm³]"] = (vol(blk, L), vol(blk, hs2), vol(blk, ex['scheibe']))
    ck["Magnet∩Block (Abblend / Fern) / ∩Reflektor [mm³]"] = (vol(sol, blk), vol(sol, blkF), vol(sol, body2))
    ck["Stößel∩Reflektor (Abblend / Fern) [mm³]"] = (vol(plunger, body2), vol(plF, body2))
    ck["Stäbe∩Block (Abblend / Fern) [mm³]"] = (vol(rods, blk), vol(rods, blkF))
    ck["Lager∩Block / Lager∩Stäbe [mm³]"] = (vol(bush, blk), vol(bush, rods))
    ck["Lager-Überdeckung auf dem Stab (Abblend / Fern) [mm]"] = (round(min(y_bk + BUSH_L, y_bk + BUSH_L) - y_bk, 1), round(min(y_bk + BUSH_L, y_bk - STROKE_B + BUSH_L) - (y_bk - STROKE_B), 1))
    ck["Stab-Ende ↔ Freigang im Block in Fernlicht [mm]"] = round((y_fr - STROKE_B) - (y_bk + BUSH_L), 1)
    ck["Restwand Freigang ↔ Facettenfläche [mm]"] = round(float(min(Yf(np.array([sx*ROD_X + dd for dd in (-3.3, 0, 3.3)]), np.full(3, zc)).min() for sx in (-1, 1))) - y_fr, 1)
    ck["LED∩Kühlkörper / ∩Reflektor [mm³]"] = (vol(L, hs2), vol(L, body2))
    ck["Reflektor∩Kühlkörper / ∩Scheibe / ∩Klemmrahmen [mm³]"] = (vol(body2, hs2), vol(body2, ex['scheibe']), vol(body2, ex['klemmrahmen']))
    nofl = blk ^ B(x0 - 0.01, x1 + 0.01, y_bk + FL_T + 0.01, 1e3, z0 - 0.01, 1.0)   # Block ohne Bund
    ck["Spalt Block (ohne Bund) ↔ Reflektor (Abblend / Fern) [mm]"] = (round(nofl.min_gap(body2, 3.0), 2), round(F(nofl).min_gap(body2, 8.0), 2))
    parts = __import__("led_model").led(parts=True)
    for k_ in ("conn", "pads", "screws", "board", "dam"): ck[f"Spalt Block ↔ LED {k_} (Abblend) [mm]"] = round(parts[k_].min_gap(blk, 10.0), 2)
    ck["Bund-Anschlag: Abstand Bund ↔ Schale in Abblendstellung [mm]"] = round(B(x0 - FLANGE, x1 + FLANGE, y_bk + FL_T - 0.01, y_bk + FL_T + 0.3, z0 - FLANGE, z0 - 0.5).min_gap(body2, 2.0), 2)
    ck["Luft Blockrücken ↔ Magnet in Fernlicht [mm]"] = round(blkF.min_gap(sol, 10.0), 2)
    ck["Stellring ↔ Block (Abblend / Fern) [mm]"] = (round(collars.min_gap(blk, 10.0), 2), round(collars.min_gap(blkF, 10.0), 2))
    ck["Stellring∩Reflektor / ∩Magnet [mm³]"] = (vol(collars, body2), vol(collars, sol))
    for k, dens in BLOCK_MAT.items(): ck[f"Block Masse {k} [g]"] = round(blk.volume()/1000*dens, 0)
    ck["Block x / z / y Facetten / y Rücken [mm]"] = (round(x0, 1), round(x1, 1), round(z0, 1), round(y_min, 1), round(y_max, 1), round(y_bk, 1))
    ck["Deckel∩Reflektor / ∩Magnet / ∩Stäbe(ohne Presssitz) [mm³]"] = (vol(cover, body2), vol(cover, sol), vol(cover, rods ^ B(-1e3, 1e3, y_end, 1e3, -1e3, 1e3)))
    ck["Deckelschrauben M3 (Anzahl)"] = len(cpos)
    # ---- Dichtung Kühlkörper/Reflektor wirklich prüfen (die Luftprüfung wertet Berührflächen als dicht) ----
    gcs = meta['groove_cs']; nring = len(gcs.to_polygons()); gA = gcs.area()
    G = lambda z0, z1: gcs.extrude(z1 - z0).translate([0, 0, z0])
    ring_out = gcs.offset(1.2, m3.JoinType.Round) - gcs                                  # 1,2 mm Steg beidseits der Nut
    sup = (G(ZP - 1.5, ZP - 0.02) ^ body2).volume() / max(1e-9, G(ZP - 1.5, ZP - 0.02).volume())   # Auflage unter der Schnur im ASA
    emp = 1 - (G(ZP + 0.05, ZP + GROOVE_D - 0.05) ^ hs2).volume() / max(1e-9, G(ZP + 0.05, ZP + GROOVE_D - 0.05).volume())
    walls = (ring_out.extrude(GROOVE_D - 0.1).translate([0, 0, ZP + 0.05]) ^ hs2).volume() / max(1e-9, ring_out.extrude(GROOVE_D - 0.1).translate([0, 0, ZP + 0.05]).volume())
    # Öffnungen in der Deckelebene außerhalb des Dichtrings (unter dem Kühlkörper): nur Schraubenlöcher erlaubt
    sec = body2.slice(ZP - 0.05); hsfoot = hs2.slice(ZP + 0.05)
    inside = meta['seal_inner'].offset(GROOVE_C + GROOVE_W/2, m3.JoinType.Round)
    opn = (hsfoot - sec) - inside
    big = [p for p in opn.decompose() if p.area() > 25.0]
    ck["Dichtring Kühlkörper: Konturen (2 = geschlossener Ring)"] = nring
    ck["Dichtring: Auflage unter der Schnur im ASA (Anteil, Soll 1.0)"] = round(sup, 3)
    ck["Dichtring: Nut frei / Stege beidseits (Anteil, Soll 1.0)"] = (round(emp, 3), round(walls, 3))
    ck["Dichtring: Öffnungen außerhalb unter dem Kühlkörper > 25 mm² (Soll 0)"] = len(big)
    meta['seal_ok'] = nring == 2 and sup > 0.995 and emp > 0.995 and walls > 0.98 and len(big) == 0
    ck["Tasche y (Deckel außen … Front) / x / z [mm]"] = (round(y_end - RW, 1), round(y_bk + FL_T + WALL, 1), round(xo0, 1), round(xo1, 1), round(zo0, 1))
    meta.update(block=dict(x0=x0, x1=x1, z0=z0, y_min=y_min, y_max=y_max, y_bk=y_bk, zc=zc, y_end=y_end, y_s0=y_s0, y_s1=y_s1, msx=msx, gland=gland, vent=vent, zb=zb,
                           pocket=(xo0, xo1, zo0, y_end - RW, y_bk + FL_T + WALL), cpos=cpos))
    meta['cover'] = cover
    meta['plugs'] = [m3.Manifold.cylinder(WALL + 2, 3.5, 3.5, 40).translate([gland[0], gland[1], zb - 1]), m3.Manifold.cylinder(WALL + 2, 2.7, 2.7, 40).translate([vent[0], vent[1], zb - 1])]
    meta['collars'] = collars
    return body2, hs2, L, blk, rods, sol + plunger, bush, ck, meta

def wall_checks(body2, hs2, blk, meta):
    """Mindestwand um jede Schraub-/Steckverbindung (Ring wird verbreitert, bis er das Bauteil verlässt)."""
    b = meta['block']; yF = meta['yF']; clamp = meta['parts']['klemmrahmen']
    def zcy(x, y, z0, z1, r): return m3.Manifold.cylinder(z1 - z0, r, r, 48).translate([x, y, z0])
    def ycy(x, z, y0, y1, r): return m3.Manifold.cylinder(y1 - y0, r, r, 48).rotate([-90, 0, 0]).translate([x, y0, z])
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
    add("M3-Einschmelzmutter Kühlkörper → Reflektor (ASA)", WALL_ASA, [(lambda rr, x=x, y=y: zcy(x, y, ZP - INSERT_L, ZP - 0.1, rr), INSERT_D/2, body2) for x, y in meta['tpos']])
    add("M3-Durchgang Ø3.4 im Kühlkörper (Alu)", WALL_AL, [(lambda rr, x=x, y=y: zcy(x, y, ZP + 0.1, ZP + HS_BASE - 1.0, rr), 1.7, hs2) for x, y in meta['tpos']])
    add("M3-Einschmelzmutter Klemmrahmen → Frontring (ASA)", WALL_ASA, [(lambda rr, x=x, z=z: ycy(x, z, yF - INSERT_L, yF - 0.1, rr), INSERT_D/2, body2) for x, z in meta['fpos']])
    add("M3-Bohrung Ø3.4 im Klemmrahmen (Alu 2 mm)", WALL_AL, [(lambda rr, x=x, z=z: ycy(x, z, yF + 0.1, yF + FR_T - 0.1, rr), 1.7, clamp) for x, z in meta['fpos']])
    add("M3-Gewinde LED im Kühlkörper (Alu)", WALL_AL, [(lambda rr, sx=sx: zcy(sx*HOLE_DX, EC_Y, ZP + 0.1, ZP + 6.0, rr), 1.25, hs2) for sx in (-1, 1)])
    cov = meta['cover']
    add("Stab Ø5 Presssitz im Deckel (ASA)", WALL_ASA, [(lambda rr, sx=sx: ycy(sx*ROD_X, b['zc'], b['y_end'] - ROD_PRESS + 0.1, b['y_end'] - 0.1, rr), ROD_D/2, cov) for sx in (-1, 1)])
    add("M3-Einschmelzmutter Deckel → Rand (ASA)", WALL_ASA, [(lambda rr, x=x, z=z: ycy(x, z, b['y_end'] + 0.1, b['y_end'] + INSERT_L - 0.1, rr), INSERT_D/2, body2) for x, z in b['cpos']])
    add("M3-Durchgang Ø3.4 im Deckel (ASA)", 2.0, [(lambda rr, x=x, z=z: ycy(x, z, b['y_end'] - RW + 0.1, b['y_end'] - 0.1, rr), 1.7, cov) for x, z in b['cpos']])
    add("M3-Einschmelzmutter Magnet im Deckel (ASA)", WALL_ASA, [(lambda rr, sx=sx: ycy(sx*b['msx'], b['zc'], b['y_end'] - INSERT_L + 0.1, b['y_end'] - 0.1, rr), INSERT_D/2, cov) for sx in (-1, 1)])
    add("Restboden hinter Magnet-Mutter / Stab im Deckel [mm]", 2.0, [(lambda rr: ycy(0, -9999, 0, 1, rr), 0, cov)]) if False else None
    add("Gleitlager Ø7 im Block", 2.0, [(lambda rr, sx=sx: ycy(sx*ROD_X, b['zc'], b['y_bk'] + 0.1, b['y_bk'] + BUSH_L - 0.1, rr), BUSH_D/2, blk) for sx in (-1, 1)])
    add("M4-Einschmelzmutter Kupplung im Block", 2.0, [(lambda rr: ycy(0, b['zc'], b['y_bk'] + 0.1, b['y_bk'] + INS4_L - 0.1, rr), INS4_D/2, blk)])
    add("M8 Kabelverschraubung in der Tasche (ASA)", WALL_ASA, [(lambda rr: zcy(b['gland'][0], b['gland'][1], b['zb'] + 0.1, b['zb'] + WALL - 0.1, rr), 3.4, body2)])
    add("M6 Druckausgleich in der Tasche (ASA)", WALL_ASA, [(lambda rr: zcy(b['vent'][0], b['vent'][1], b['zb'] + 0.1, b['zb'] + WALL - 0.1, rr), 2.6, body2)])
    return rows

def mesh_of(mf):
    mm = mf.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)

if __name__ == "__main__":
    import sys, check_seal
    body2, hs2, L, blk, rods, sol, bush, ck, meta = build_variant()
    print("\n=== Kollisionen, Spalte, Anschläge ===")
    for k, v in ck.items(): print(f"{k}: {v}")
    print("\n=== Wandstärken ===")
    rows = wall_checks(body2, hs2, blk, meta)
    for n, req, w, k, ws in rows: print(f"{n:52s} Soll {req:3.1f}  Ist min {w:4.1f}  n={k:2d}  {'ok' if w >= req else 'ZU DÜNN'}")
    ex = meta['parts']
    print("\n=== Dichtheit ===")
    print("Dichtring Kühlkörper/Reflektor:", "geschlossen, aufliegend" if meta.get("seal_ok") else "UNDICHT (Ring offen, Auflage fehlt oder Öffnung außerhalb)")
    for dy, nm in ((0.0, "Abblendstellung"), (-6.0, "Fernlichtstellung")):
        check_seal.seal_check([body2, hs2, L, ex['scheibe'], ex['klemmrahmen'], blk.translate([0, dy, 0]), rods, sol, meta['collars'], meta['cover']], meta['plugs'] + [m3.Manifold.cylinder(meta['block']['y_end'] - (meta['block']['y_end'] - RW) + INSERT_L + 0.2, 1.75, 1.75, 24).rotate([-90, 0, 0]).translate([x, meta['block']['y_end'] - RW - 0.1, z]) for x, z in meta['block']['cpos']], (0, -10, -15), nm)
    if "export" in sys.argv:
        out = os.environ.get("OUT", "m1")
        os.makedirs(out, exist_ok=True)
        for name, mf in [("reflektor_koerper", body2), ("kuehlkoerper_alu", hs2), ("facettenblock", blk), ("fuehrungsstaebe", rods), ("hubmagnet_huelle", sol), ("gleitlager", bush), ("stellringe", meta["collars"]), ("taschendeckel", meta["cover"]),
                         ("led_2833_200W", L), ("frontscheibe_pc", ex['scheibe']), ("klemmrahmen_alu", ex['klemmrahmen'])]:
            tm = mesh_of(mf); tm.export(f"{out}/{name}_design.stl")
            print(f"{name:22s} dicht {tm.is_watertight}  Maße {np.round(tm.extents, 1)}  Vol {tm.volume/1000:.1f} cm³")
        # Druckorientierung: Reflektor Rückseite aufs Bett (+y → +Z); Block Facetten nach oben
        T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        for name, mf in (("reflektor_koerper", body2), ("facettenblock", blk), ("taschendeckel", meta["cover"])):
            tm = mesh_of(mf); tm.apply_transform(T); tm.apply_translation([0, 0, -tm.bounds[0][2]]); tm.export(f"{out}/{name}_druck.stl")
        import ezdxf
        dx = meta['dxf']
        def poly_dxf(msp, cs2):
            for p in cs2.to_polygons(): msp.add_lwpolyline([(float(x), float(z)) for x, z in p], close=True)
        doc = ezdxf.new(); poly_dxf(doc.modelspace(), dx["scheibe"]); doc.saveas(f"{out}/frontscheibe_pc_3mm.dxf")
        o, i, fp = dx["klemmrahmen"]; Rm = meta['R']
        clipc = m3.CrossSection.square([2*(Rm + FRONT_W), meta['RZ'] + FRONT_W + ZP + LIP_H]).translate([-(Rm + FRONT_W), -(meta['RZ'] + FRONT_W)])
        doc = ezdxf.new(); msp = doc.modelspace(); poly_dxf(msp, (o ^ clipc) - i)
        for x, z in fp: msp.add_circle((float(x), float(z)), 1.7)
        doc.saveas(f"{out}/klemmrahmen_alu_2mm.dxf")
        json.dump(dict(checks={k: v for k, v in ck.items()}, walls=[(n, req, w, k) for n, req, w, k, _ in rows], tpos=[list(map(float, p)) for p in meta['tpos']], fpos=[list(map(float, p)) for p in meta['fpos']],
                       block={k: (list(v) if isinstance(v, tuple) else v) for k, v in meta['block'].items()}, yF=meta['yF'], yR=meta['yR']), open(f"{out}/pruefung.json", "w"), indent=1, default=float)

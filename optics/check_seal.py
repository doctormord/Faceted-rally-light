"""Dichtheitsprüfung: Ist der Luftraum um die LED mit der Außenluft verbunden?
Luft = großer Quader minus alle Bauteile (Durchführungen mit ihren Normteilen verschlossen).
Zerfällt die Luft in getrennte Teile und liegt die LED nicht im äußeren Teil, ist das Gehäuse dicht."""
import numpy as np, manifold3d as m3
def seal_check(solids, plugs, inside_pt, name):
    allm = m3.Manifold.batch_boolean(list(solids) + list(plugs), m3.OpType.Add)
    bb = allm.bounding_box(); lo, hi = np.array(bb[:3]) - 20, np.array(bb[3:]) + 20
    air = m3.Manifold.cube((hi - lo).tolist()).translate(lo.tolist()) - allm
    parts = air.decompose()
    probe = m3.Manifold.sphere(0.3, 12).translate(list(inside_pt))
    corner = m3.Manifold.sphere(0.3, 12).translate((lo + 5).tolist())
    comp_in = [i for i, p in enumerate(parts) if (p ^ probe).volume() > 1e-6]
    comp_out = [i for i, p in enumerate(parts) if (p ^ corner).volume() > 1e-6]
    ok = bool(comp_in) and comp_in != comp_out
    vol = parts[comp_in[0]].volume()/1000 if comp_in else None
    print(f"Dichtheit {name}: {'DICHT' if ok else 'UNDICHT – Innenraum mit Außenluft verbunden'} | Luftteile: {len(parts)} | Innenvolumen {vol and round(vol, 1)} cm³")
    return ok
if __name__ == "__main__":
    import sys
    from config import *
    if "alt" in sys.argv:
        import build_block as bb
        body2, hs2, L, blk, rods, sol, ck, meta = bb.build_variant()
        ex = meta['parts']
        seal_check([body2, hs2, L, ex['scheibe'], ex['klemmrahmen'], blk, rods, sol], meta['plugs_alt'], (0, -10, -15), "Alternative (Facettenblock)")
    else:
        import build_parts as bp
        body, hs, L, cav, checks, meta, _ = bp.build()
        ex = meta['parts']; yR, zr, zv = meta['yR'], meta['zr'], meta['zv']; gx, gz = meta['gland']
        def ycyl(x, z, y0, y1, dd): return m3.Manifold.cylinder(y1 - y0, dd/2, dd/2, 40).rotate([-90, 0, 0]).translate([x, y0, z])
        plugs = [ycyl(gx, gz, yR - 1, meta['yR'] + 15, 7.0),          # Kabelverschraubung M8
                 ycyl(VENT_X, zv, yR - 1, yR + 6, 5.4),                # Druckausgleich M6
                 ycyl(0, zr, yR - 12, yR - 3.9, 5.2)]                  # Stopfbuchse (Stange + O-Ring)
        seal_check([body, hs, L, ex['scheibe'], ex['klemmrahmen'], ex['schlitten'], ex['leisten'], ex['stange']], plugs, (0, -10, -15), "bisheriges Design (v13, Schlitten)")

"""3D-Modell der LED 2833-6C6B-200 in Einbaulage (Emitterfläche bei z=0, zeigt nach unten)."""
import numpy as np
import manifold3d as m3
from config import *

def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])

def cyl_z(x, y, z0, z1, d, seg=40):
    return m3.Manifold.cylinder(z1-z0, d/2, d/2, seg).translate([x, y, z0])

def led(with_screws=True, parts=False):
    e = EMIT_H
    # Platine (Kupferkern) z: e .. e+BOARD_T
    board = box(BOARD_X[0], BOARD_X[1], EC_Y-BOARD_YB, EC_Y+BOARD_YF, e, e+BOARD_T)
    for sx in (-1, 1):
        board = board - cyl_z(sx*HOLE_DX, EC_Y, e-1, e+BOARD_T+1, HOLE_D)
    # Keramik-/Dammrahmen, Oberkante = Emitterebene z=0
    dam = box(-DAM_OUT[0]/2, DAM_OUT[0]/2, EC_Y-DAM_OUT[1]/2, EC_Y+DAM_OUT[1]/2, 0.0, e+0.05) \
        - box(-DAM_IN/2, DAM_IN/2, EC_Y-DAM_IN/2, EC_Y+DAM_IN/2, -1, e+1)
    # Chips 6x6, Oberfläche z=0
    p = 1.4; d = 1.2; dies = []
    for i in range(6):
        for j in range(6):
            x0 = -ARRAY/2 + i*p; y0 = EC_Y - ARRAY/2 + j*p
            dies.append(box(x0, x0+d, y0, y0+d, 0.0, e))
    dies = m3.Manifold.batch_boolean(dies, m3.OpType.Add)
    base = box(-DAM_IN/2-0.05, DAM_IN/2+0.05, EC_Y-DAM_IN/2-0.05, EC_Y+DAM_IN/2+0.05, 0.15, e+0.05)   # Substrat unter den Chips
    conn = box(CONN_X[0], CONN_X[1], EC_Y+CONN_Y[0], EC_Y+CONN_Y[1], e-CONN_H, e+0.05)
    pads = [box(x0, x1, EC_Y+y0, EC_Y+y1, e-PAD_H, e+0.05) for (x0, x1), (y0, y1) in PADS]
    out = {"board": board, "dam": dam + base, "dies": dies, "conn": conn, "pads": m3.Manifold.batch_boolean(pads, m3.OpType.Add)}
    if with_screws:
        D, hh = SCREW_HEAD
        out["screws"] = m3.Manifold.batch_boolean([cyl_z(sx*HOLE_DX, EC_Y, e-hh, e+0.05, D) for sx in (-1, 1)], m3.OpType.Add)
    if parts: return out
    return m3.Manifold.batch_boolean(list(out.values()), m3.OpType.Add)

if __name__ == "__main__":
    import trimesh
    L = led()
    mm = L.to_mesh(); tm = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
    tm.export("led_2833_200W.stl"); print(tm.is_watertight, tm.bounds)

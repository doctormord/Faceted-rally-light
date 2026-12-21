import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)
import numpy as np, trimesh, manifold3d as m3, glob, os, sys, cadquery as cq

from PIL import Image, ImageDraw, ImageFont
from render_asm import render_col
OUT = _o.path.join(ROOT, 'cad/v15b/step')
def ld(n):
    p = f'/tmp/v_{n}.stl'
    if not os.path.exists(p): cq.exporters.export(cq.importers.importStep(f'{OUT}/{n}.step').val(), p, tolerance=0.05, angularTolerance=0.15)
    return trimesh.load(p, force='mesh')
GREY = (0.82, 0.82, 0.86); ALU = (0.62, 0.70, 0.80); LEDC = (1.0, 0.78, 0.25); STEEL = (0.3, 0.3, 0.32); BLK = (0.95, 0.6, 0.2); SOLC = (0.35, 0.5, 0.38); BUSH = (0.85, 0.85, 0.3); COV = (0.55, 0.55, 0.6); SPC = (0.45, 0.62, 0.5)
body, hs, led, blk, bush, col = (ld(n) for n in ('reflektor_koerper', 'kuehlkoerper_alu', 'led_2833_200W', 'facettenblock', 'gleitlager', 'stellringe'))
lid0, lid35, sp35, sp10, rods0, rods35, sol, push = (ld(n) for n in ('deckel_H0', 'deckel_H35', 'spacer_35mm', 'spacer_10mm', 'fuehrungsstaebe_H0', 'fuehrungsstaebe_H35', 'hubmagnet_huelle_H35', 'schubstange_M4'))
def to_mf(t):
    try: return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    except Exception: return None
def to_tm(mf): mm = mf.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
def moved(t, dy): t = t.copy(); t.apply_translation([0, dy, 0]); return t
def halfcut(parts):
    out = []
    for m, c in parts:
        mf = to_mf(m)
        if mf is None:   # nicht dichtes Netz: per Flächenauswahl halbieren
            sel = np.where(m.triangles_center[:, 0] < 0)[0]
            if len(sel): out.append((m.submesh([sel], append=True), c)); continue
        else:
            mm = mf ^ m3.Manifold.cube([1000, 1000, 1000]).translate([-1000, -500, -500])
            if mm.num_vert() > 0: out.append((to_tm(mm), c))
    return out
views = [
    ([(body, GREY), (hs, ALU), (led, LEDC), (blk, BLK)], -18, 200, 'von vorn: Facettenblock (orange), Abblendlicht'),
    ([(body, GREY), (hs, ALU), (lid0, COV)], -28, 35, 'H 0: Deckel direkt am Taschenrand (Schubstange/fest)'),
    ([(body, GREY), (hs, ALU), (sp35, SPC), (lid35, COV)], -28, 35, 'H 35: Spacer 35 mm (grün) + Deckel, Hubmagnet innen'),
    (halfcut([(body, GREY), (hs, ALU), (led, LEDC), (blk, BLK), (rods0, STEEL), (bush, BUSH), (lid0, COV), (push, STEEL)]), 8, 262, 'Schnitt H 0, Abblend: Schubstange M4 durch M8-Verschraubung'),
    (halfcut([(body, GREY), (hs, ALU), (led, LEDC), (moved(blk, -6), BLK), (rods35, STEEL), (moved(bush, -6), BUSH), (col, STEEL), (sp35, SPC), (lid35, COV), (sol, SOLC)]), 8, 262, 'Schnitt H 35, Fernlicht: Block 6 mm zurück'),
    ([(body, GREY), (hs, ALU), (moved(sp35, -40), SPC), (moved(lid35, -80), COV), (moved(rods35, -80), STEEL), (moved(sol, -80), SOLC)], -20, 30, 'Explosion: Reflektor | Spacer 35 | Deckel mit Stäben und Magnet'),
]
W = 760; tiles = []
font = ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)[0], 16)
for meshes, el, az, title in views:
    im = render_col(meshes, el, az, W); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, W, 26], fill=(255, 255, 255)); dr.text((8, 4), title, fill=(0, 0, 0), font=font); tiles.append(im)
out = Image.new('RGB', (2*W, 3*W), (255, 255, 255))
for i, t in enumerate(tiles): out.paste(t, ((i % 2)*W, (i//2)*W))
out.save(f'{OUT}/v15b_spacer_ansichten.png'); print('ok')

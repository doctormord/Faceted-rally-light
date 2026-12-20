"""Ansichten der M1-Baugruppe (aus m1/*_design.stl): vorn, hinten unten, Schnitt Abblend, Schnitt Fern."""
import numpy as np, trimesh, manifold3d as m3, glob, os
from PIL import Image, ImageDraw, ImageFont
from render_asm import render_col
D = os.environ.get("OUT", "m1")
ld = lambda n: trimesh.load(f"{D}/{n}_design.stl", force="mesh")
GREY = (0.82, 0.82, 0.86); ALU = (0.62, 0.70, 0.80); LEDC = (1.0, 0.78, 0.25); STEEL = (0.3, 0.3, 0.32); BLK = (0.95, 0.6, 0.2); SOLC = (0.35, 0.5, 0.38); BUSH = (0.85, 0.85, 0.3)
body, hs, led, blk, rods, sol, bush, col = (ld(n) for n in ("reflektor_koerper", "kuehlkoerper_alu", "led_2833_200W", "facettenblock", "fuehrungsstaebe", "hubmagnet_huelle", "gleitlager", "stellringe"))
cov = ld("taschendeckel"); COV = (0.55, 0.55, 0.6)
def to_mf(t): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def to_tm(mf): mm = mf.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
half = m3.Manifold.cube([1000, 1000, 1000]).translate([-1000, -500, -500])
def moved(t, dy): t = t.copy(); t.apply_translation([0, dy, 0]); return t
def cut(dy):
    parts = [(body, GREY), (hs, ALU), (led, LEDC), (moved(blk, dy), BLK), (rods, STEEL), (sol, SOLC), (moved(bush, dy), BUSH), (col, STEEL), (cov, COV)]
    out = []
    for m, c in parts:
        mm = to_mf(m) ^ half
        if mm.num_vert() > 0: out.append((to_tm(mm), c))
    return out
views = [
    ([(body, GREY), (hs, ALU), (led, LEDC), (blk, BLK)], -18, 200, "von vorn: Facettenblock (orange) bündig, Abblendlicht"),
    ([(body, GREY), (hs, ALU), (cov, COV)], -28, 35, f"von hinten unten: Taschendeckel ({os.environ.get(\"NCOV\", \"12\")}× M3), M8 + Druckausgleich"),
    (cut(0.0), 8, 262, "Schnitt Mitte, Abblendlicht: Bund am Anschlag"),
    (cut(-6.0), 8, 262, "Schnitt Mitte, Fernlicht: Block 6 mm zurück (Magnet-Hubende)"),
]
# Montage-Ansicht: Modul (Deckel + Stäbe + Magnet + Stellringe + Block) vor der Tasche, 45 mm nach hinten gezogen
mod = [(moved(m, -45), c) for m, c in [(cov, COV), (rods, STEEL), (sol, SOLC), (col, STEEL), (blk, BLK), (bush, BUSH)]]
views.append(([(body, GREY), (hs, ALU)] + mod, -20, 30, "Montage: Mechanik-Modul auf dem Deckel, von hinten eingesetzt"))
views.append(([(cov, COV), (rods, STEEL), (sol, SOLC), (col, STEEL), (blk, BLK), (bush, BUSH)], 15, 150, "Mechanik-Modul einzeln (Deckel innen)"))
W = 760; tiles = []
font = ImageFont.truetype(glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True)[0], 16)
for meshes, el, az, title in views:
    im = render_col(meshes, el, az, W); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, W, 26], fill=(255, 255, 255)); dr.text((8, 4), title, fill=(0, 0, 0), font=font); tiles.append(im)
out = Image.new("RGB", (2*W, 3*W), (255, 255, 255))
for i, t in enumerate(tiles): out.paste(t, ((i % 2)*W, (i//2)*W))
out.save(f"{D}/{os.environ.get("NAME", "m1")}_ansichten.png"); print("ok")

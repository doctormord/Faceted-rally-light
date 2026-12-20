import numpy as np, trimesh, manifold3d as m3, glob
from PIL import Image, ImageDraw, ImageFont
from render_asm import render_col
load = lambda fn: trimesh.load(fn, force="mesh")
GREY = (0.82, 0.82, 0.86); ALU = (0.62, 0.70, 0.80); LEDC = (1.0, 0.78, 0.25); STEEL = (0.3, 0.3, 0.32); BLK = (0.95, 0.6, 0.2); SOLC = (0.35, 0.45, 0.35)
body = load("alt_reflektor_block.stl"); hs = load("alt_kuehlkoerper_fest.stl"); led = load("alt_led.stl"); blk = load("alt_facettenblock_alu.stl"); rods = load("alt_staebe.stl"); sol = load("alt_hubmagnet_huelle.stl")
def to_mf(t): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def to_tm(mf): mm = mf.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
half = m3.Manifold.cube([1000, 1000, 1000]).translate([-1000, -500, -500])
def cut(dy):
    b = blk.copy(); b.apply_translation([0, dy, 0]); s = sol.copy()
    return [(to_tm(to_mf(m) ^ half), c) for m, c in [(body, GREY), (hs, ALU), (led, LEDC), (b, BLK), (rods, STEEL), (sol, SOLC)]]
views = [
    ([(body, GREY), (hs, ALU), (led, LEDC), (blk, BLK)], -20, 200, "von vorn: Facettenblock (orange) in der Mitte, bündig"),
    ([(body, GREY), (hs, ALU)], -25, 30, "von hinten unten: angeformte Tasche für Hubmagnet + Stäbe"),
    (cut(0.0), 10, 255, "Schnitt Mitte, Abblendlicht: Block vorn am Anschlag"),
    (cut(-6.0), 10, 255, "Schnitt Mitte, Fernlicht: Block 6 mm zurück"),
]
W = 760; tiles = []
font = ImageFont.truetype(glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True)[0], 16)
for meshes, el, az, title in views:
    im = render_col(meshes, el, az, W); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, W, 26], fill=(255, 255, 255)); dr.text((8, 4), title, fill=(0, 0, 0), font=font); tiles.append(im)
out = Image.new("RGB", (2*W, 2*W), (255, 255, 255))
for i, t in enumerate(tiles): out.paste(t, ((i % 2)*W, (i//2)*W))
out.save("alt_block_ansichten.png")

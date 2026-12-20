import numpy as np, trimesh, manifold3d as m3
from PIL import Image, ImageDraw, ImageFont
from render_asm import render_col, load
GREY = (0.82, 0.82, 0.86); ALU = (0.62, 0.70, 0.80); LEDC = (1.0, 0.78, 0.25)
body = load("reflektor_koerper_design.stl"); hs = load("kuehlkoerper_alu_design.stl"); led = load("led_2833_200W_design.stl"); sl = load("schlitten_cu_design.stl"); st = load("halteleisten_design.stl"); rod = load("schubstange_design.stl"); gl = load("frontscheibe_pc_design.stl"); cl = load("klemmrahmen_alu_design.stl")
GLASS = (0.55, 0.75, 0.9)
CU = (0.85, 0.5, 0.3); STEEL = (0.3, 0.3, 0.32)
def to_mf(t): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def to_tm(mf): mm = mf.to_mesh(); return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
half = m3.Manifold.cube([1000, 1000, 1000]).translate([-1000, -500, -500])    # x < 0 behalten
cut = [(to_tm(to_mf(m) ^ half), c) for m, c in [(body, GREY), (hs, ALU), (led, LEDC), (sl, CU), (st, STEEL), (rod, STEEL), (gl, GLASS), (cl, ALU)]]
views = [
    ([(body, GREY), (hs, ALU), (led, LEDC), (gl, GLASS), (cl, ALU)], -25, 205, "von vorn unten: Scheibe + Klemmrahmen (12 x M2.5)"),
    ([(body, GREY), (hs, ALU), (led, LEDC)], -30, 35, "von hinten unten: Rippenkanäle unten + hinten offen"),
    ([(body, GREY), (led, LEDC)], 62, 200, "ohne Kühlkörper/Scheibe: Dichtnut oben (glatt) + Stufe/Nut vorn"),
    (cut, 12, 255, "Schnitt Mitte: Cu-Schlitten unter dem Kühlkörper, Schubstange hinten"),
]
W = 760; tiles = []
import glob
font = ImageFont.truetype(glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True)[0], 16)
for meshes, el, az, title in views:
    im = render_col(meshes, el, az, W)
    dr = ImageDraw.Draw(im); dr.rectangle([0, 0, W, 26], fill=(255, 255, 255)); dr.text((8, 4), title, fill=(0, 0, 0), font=font)
    tiles.append(im)
out = Image.new("RGB", (2*W, 2*W), (255, 255, 255))
for i, t in enumerate(tiles): out.paste(t, ((i % 2)*W, (i//2)*W))
out.save("baugruppe.png")

#!/usr/bin/env python3
"""Baut fein_bundle.js: kleine Oberflächen und Abendhimmel für die feine Darstellung.
Aufruf: python3 -I fein_bauen.py <Ordner public/ aus github.com/marginsystems/rainline> <Ziel fein_bundle.js> 4 6.7
(4 und 6.7: Verstärkung und Blendenstufen, mit denen der Himmel dort gespeichert ist)
Alle Vorlagen sind CC0 von Poly Haven, dort schon verkleinert (Nachweise: README.md, „Quellen und Lizenzen“)."""
import base64, io, json, sys
import numpy as np
from PIL import Image

Q, ZIEL = sys.argv[1].rstrip('/') + '/', sys.argv[2]
N = 1024
# Name, Farbe, Relief. Das Mauerwerk rechnet das Spiel selbst (FEINB.mauerwerk)
SCHICHTEN = [
    ('fels', 'mirage/land/sandstone-colour.webp', 'mirage/land/sandstone-normal.webp'),
    ('boden', 'textures/road_shoulder_diff.jpg', 'textures/road_shoulder_nor_gl.jpg'),
    ('asphalt', 'textures/asphalt_diff.jpg', 'textures/asphalt_nor_gl.jpg'),
    ('gras', 'textures/grass_diff.jpg', 'textures/grass_nor_gl.jpg'),
]


def linear(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def webp(im, guete):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=guete, method=6)
    return base64.b64encode(b.getvalue()).decode(), len(b.getvalue())


J = {'g': N, 'schichten': []}
for name, farbe, relief in SCHICHTEN:
    c = Image.open(Q + farbe).convert('RGB').resize((N, N), Image.LANCZOS)
    n = Image.open(Q + relief).convert('RGB').resize((N, N), Image.LANCZOS)
    m = linear(np.asarray(c, float)).reshape(-1, 3).mean(0)
    cb, cl = webp(c, 72)
    nb, nl = webp(n, 74)
    J['schichten'].append({'name': name, 'mittel': [round(float(x), 5) for x in m], 'f': cb, 'n': nb})
    print(name, 'Mittel', m.round(3), 'Farbe', cl // 1024, 'KB, Relief', nl // 1024, 'KB')
# Himmel: nur die obere Hälfte, logarithmisch gespeichert wie in der Vorlage
GAIN, STUFEN = float(sys.argv[3]), float(sys.argv[4])
h = Image.open(Q + 'mirage/sky/sunset.webp').convert('RGB')
W, H = h.size
h = h.crop((0, 0, W, H // 2)).resize((2048, 512), Image.LANCZOS)
a = np.asarray(h, float) / 255
L = (np.exp2(a * STUFEN) - 1) / GAIN
hell = L.sum(2)
y, x = np.unravel_index(hell.argmax(), hell.shape)
hb, hl = webp(h, 82)
zeile = lambda v0, v1: [round(float(t), 4) for t in np.minimum(L[int(v0 * 512):int(v1 * 512)], 4).reshape(-1, 3).mean(0)]
J['himmel'] = {'f': hb, 'gain': GAIN, 'stufen': STUFEN, 'sonne': round((x + 0.5) / 2048, 4), 'hor': zeile(0.86, 0.97), 'zen': zeile(0.0, 0.45)}
print('Himmel', hl // 1024, 'KB', {k: v for k, v in J['himmel'].items() if k != 'f'}, 'Sonnenhöhe', round(90 - (y + .5) / 512 * 90, 1), 'Spitze', L[y, x].round(1))
s = 'window.NACHTRALLY_FEIN=' + json.dumps(J, separators=(',', ':')) + ';\n'
open(ZIEL, 'w').write(s)
print('gesamt', len(s) // 1024, 'KB')

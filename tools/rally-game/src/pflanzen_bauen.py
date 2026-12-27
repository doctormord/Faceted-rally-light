"""Baut die Pflanzen aus Zweigkarten samt Fernbildern, je Landschaft ein Bündel: pflanzen_bundle.js (Weinküste) und pflanzen_pass_bundle.js (Felsenpass).
Aufruf: python3 pflanzen_bauen.py <Ordner mit den Pflanzen (SM_*_0.glb, T_*.png, laub.json)> kueste|pass [ausgabe.js]
Je Art ein Netz: Zweigkarten und Rinde zusammen, die Bilder liegen als Schichten in einer Texturliste. Daraus bildet das Spiel selbst die gröberen Stufen.
Aufbau wie szene_bundle.js: Länge, Kopf als JSON, Zahlenfelder; [Anfang, Anzahl] in Bytes und Elementen. Bilder als WebP, Farbe und Deckung getrennt, damit die Ränder nicht dunkel werden."""
import base64, gzip, io, json, math, os, struct, sys
import numpy as np
from PIL import Image
E, SATZ = sys.argv[1:3]; DATEI, NAME = {'kueste': ('pflanzen_bundle.js', 'NACHTRALLY_PFLANZEN'), 'pass': ('pflanzen_pass_bundle.js', 'NACHTRALLY_PFLANZEN_PASS')}[SATZ]
AUS = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', DATEI)
J = json.load(open(os.path.join(E, 'laub.json'), encoding='utf-8'))['netze']
D = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
# Genau sieben Zweigkarten zuerst (Schicht 3 ist immer die Macchia, so steht es im Shader), dahinter die Rinden, die die Netze brauchen
SCHICHT = {'kueste': ['Karte_Pinie', 'Karte_Zypresse', 'Karte_Olive', 'Karte_Macchia', 'Karte_Alpenrose', 'weiss', 'Karte_Bergahorn'],
           'pass': ['Karte_Buche', 'Karte_Buche_b', 'Karte_Ahorn_rot', 'Karte_Macchia', 'Karte_Ahorn_gelb', 'Karte_Kirsche', 'Karte_Alpenrose']}[SATZ]
FERN = [n for n in {'kueste': [f'SM_{a}_{b}' for a in ('Pinie', 'Zypresse', 'Olive') for b in 'abc'], 'pass': ['SM_Buche_a', 'SM_Buche_b', 'SM_Buche_c', 'SM_Ahorn_rot', 'SM_Ahorn_gelb', 'SM_Kirsche']}[SATZ] if n in J]   # nimmt, was da ist: neue Formen einfach dazulegen und neu bauen
BUSCH = [n for n in ('SM_Macchia', 'SM_Macchia_b', 'SM_Macchia_c') if n in J]
TIEFE = {'Karte_Alpenrose': .8, 'Karte_Macchia': .85, 'Karte_Olive': .82}   # offene Sträucher, sonst nachts heller als das Gras daneben
lin = lambda v: np.where(v < .04045, v/12.92, ((v + .055)/1.055)**2.4); srgb = lambda v: np.where(v < .0031308, v*12.92, 1.055*np.maximum(v, 1e-9)**(1/2.4) - .055)
buf = bytearray(); kopf = {'netze': {}, 'fern': {}, 'schichten': [], 'fernbilder': []}
def ab(roh, n):
    while len(buf) % 4: buf.append(0)
    a = len(buf); buf.extend(roh); return [a, n]
def feld(x, typ): x = np.ascontiguousarray(x, typ); return ab(x.tobytes(), x.size)
def bild(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return ab(b.getvalue(), len(b.getvalue()))
def lies(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def A(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = K[a['type']]; d = np.dtype(D[a['componentType']]); x = np.ndarray((a['count'], k), d, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or d.itemsize*k, d.itemsize))
        return x.astype(float)/(np.iinfo(d).max if a.get('normalized') else 1)
    return [(j['materials'][p['material']]['name'], {k: A(v) for k, v in p['attributes'].items()}, A(p['indices']).ravel().astype(int)) for m in j['meshes'] for p in m['primitives']]
def farbe(name, mittel):
    """Eckfarbe: Verdeckung im Kroneninneren, Zufall je Zweig, an der Rinde Algen am Fuß; wird im Spiel mal 1,2 genommen"""
    c, tief, algen = mittel
    def f(V):
        R, G = V[:, :1], V[:, 1:2]
        if name.startswith('Karte'): q = np.repeat((.36 + .64*R)*(.82 + .33*G)*tief, 3, 1)
        else: q = (.5 + .5*R)*(1 + (np.array([.070, .095, .045])/c - 1)*G*.6)
        return np.clip(q/1.2, 0, 1)
    return f
MITTEL = {}
def schichtbild(n):
    a = Image.open(os.path.join(E, f'T_{"Karte_Alpenrose" if n == "weiss" else n}_C.png'))
    if n == 'weiss':   # derselbe Strauch mit weißen Blüten
        x = np.asarray(a).astype(float); m = np.clip((x[..., 0] - x[..., 1] - 45)/50, 0, 1)[..., None]; h = x[..., :3].max(-1, keepdims=True); x[..., :3] = x[..., :3]*(1 - m) + m*np.clip(h*np.array([1.18, 1.16, 1.06]), 0, 235); a = Image.fromarray(np.uint8(x), 'RGBA')
    elif n == 'Karte_Alpenrose': x = np.asarray(a).astype(float); m = np.clip((x[..., 0] - x[..., 1] - 45)/50, 0, 1)[..., None]; x[..., :3] = np.clip(x[..., :3]*(1 + m*np.array([.35, .75, .55])), 0, 245); a = Image.fromarray(np.uint8(x), 'RGBA')   # Blüten heller, sonst gehen sie in der Dämmerung unter
    rgb = np.asarray(a.convert('RGB')).astype(float)/255; MITTEL[n] = lin(rgb).reshape(-1, 3).mean(0); return a
NETZE = {n: lies(os.path.join(E, n + '_0.glb')) for n in FERN + BUSCH + ['SM_Alpenrose']}
for q in NETZE.values(): SCHICHT += [m for m, _, _ in q if m.startswith('Rinde') and m not in SCHICHT]
for n in SCHICHT:
    a = schichtbild(n); g = 1024 if a.mode == 'RGBA' else 512
    kopf['schichten'].append({'n': n, 'f': bild(a.convert('RGB').resize((g, g)), 78), 'a': bild(a.getchannel('A').resize((g, g)).convert('RGB'), 80) if a.mode == 'RGBA' else None})
def lege(name, teile, tausch=None):
    P, N, C, T, I = [], [], [], [], []; o = 0
    for m, a, i in teile:
        s = SCHICHT.index(tausch if tausch and m.startswith('Karte') else m); p = a['POSITION']; P.append(p); n = a['NORMAL']; N.append(n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)); C.append(farbe(m, (MITTEL[m], TIEFE.get(m, 1.), 0))(a['COLOR_0'])); T.append(np.c_[a['TEXCOORD_0'], np.full(len(p), s)]); I.append(i + o); o += len(p)
    P, N, C, T, I = np.concatenate(P), np.concatenate(N), np.concatenate(C), np.concatenate(T), np.concatenate(I); lo, sp = P.min(0), np.ptp(P, 0); assert o < 65536
    kopf['netze'][name] = {'z': o, 'lo': lo.round(4).tolist(), 'sp': sp.round(4).tolist(), 'p': feld((P - lo)/sp*65535 + .5, '<u2'), 'n': feld(np.round(N*127), 'i1'), 'c': feld(np.round(C*255), 'u1'), 't': feld(T, '<f4'), 'i': feld(I, '<u2')}; print(name, len(I)//3, 'Dreiecke', o, 'Ecken')
for n in FERN + BUSCH: lege(n, NETZE[n])
if SATZ == 'pass': lege('SM_Alpenrose', NETZE['SM_Alpenrose'])
else: lege('SM_Oleander_rosa', NETZE['SM_Alpenrose']); lege('SM_Oleander_weiss', NETZE['SM_Alpenrose'], 'weiss')
# Rebzeile, 8 m: Zweige mit gelapptem Laub hängen an Drähten zwischen den Pfosten (Pfosten kommen aus dem einfachen Netz)
if SATZ == 'kueste':
    r = np.random.default_rng(12); P, N, C, T, I = [], [], [], [], []; Z = json.load(open(os.path.join(E, 'laub.json'), encoding='utf-8'))['atlanten']['Karte_Bergahorn']['zellen']
    for k in range(150):
        z = k % 4; bb, hh = .58, .87; x = (k + r.random())/150*8.0; y = .72 + 1.15*r.beta(1.5, 1.2); seite = 1 if k % 2 else -1; w = r.normal()*.55; neig = r.uniform(.1, .6)*seite; dreh = r.uniform(-1.3, 1.3) + (math.pi if r.random() < .35 else 0)
        a = np.array([math.cos(w), 0, math.sin(w)]); q = np.array([-math.sin(w), 0, math.cos(w)]); h = np.array([0, math.cos(neig), 0]) + q*math.sin(neig); u = a*math.cos(dreh) + h*math.sin(dreh); v = h*math.cos(dreh) - a*math.sin(dreh); m = np.array([x, y, r.uniform(.03, .20)*seite]); s = r.uniform(.72, 1.05); o = len(P); f = .35 + .65*min(1, abs(m[2])/.17)*(.55 + .45*(y - .7)/1.15); g = r.random()
        cu, cv = z % 3/3, z//3/2
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
            p = m + u*(i - .5)*bb*s + v*(.5 - j)*hh*s; P.append(p); n = np.array([0, .35, seite]) + np.array([(p[0] - m[0])*.8, (p[1] - 1.3)*.5, 0]); N.append(n); C.append([f, g, 0, 1]); T.append([cu + i/3, cv + j/2])
        I += [o, o + 1, o + 2, o + 2, o + 1, o + 3]
    lege('SM_Rebzeile_a', [('Karte_Bergahorn', dict(POSITION=np.array(P), NORMAL=np.array(N), COLOR_0=np.array(C), TEXCOORD_0=np.array(T)), np.array(I))])
for n in FERN:   # Fernbilder: 32 Ansichten rundum, 8 mal 4
    q = J[n]['bildkarte']; a = Image.open(os.path.join(E, q['farbe'] + '.png')); nm = Image.open(os.path.join(E, q['normalen'] + '.png')).convert('RGB'); x = np.asarray(a.convert('RGB')).astype(float)/255; t = (J[n].get('kartentiefe') or .75*TIEFE.get(J[n]['atlas'], 1.))
    kopf['fern'][n] = {'b': q['breite_cm']/100, 'y0': q['z0_cm']/100, 'y1': q['z1_cm']/100, 't': round(t, 3), 's': FERN.index(n)}
    kopf['fernbilder'].append({'f': bild(a.convert('RGB').resize((1024, 1024), Image.LANCZOS), 76), 'a': bild(a.getchannel('A').resize((1024, 1024), Image.LANCZOS).convert('RGB'), 80), 'n': bild(nm.resize((512, 512), Image.LANCZOS), 70)})
k = json.dumps(kopf, separators=(',', ':')).encode(); g = gzip.compress(struct.pack('<I', len(k)) + k + b'\0'*(-(4 + len(k)) % 4) + bytes(buf), 9)
open(AUS, 'w').write(f'window.{NAME}="' + base64.b64encode(g).decode() + '";\n'); print('Bündel', round(os.path.getsize(AUS)/1e6, 2), 'MB', 'Bilder', round(sum(x[y][1] for x in kopf['schichten'] + kopf['fernbilder'] for y in x if y in 'fan' and x[y] and isinstance(x[y], list))/1e6, 2))

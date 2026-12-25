"""Macht aus models/subaru das feinere Modell models/subaru_fein/scene.glb.

Aufruf: python3 subaru_fein.py
Das Original bleibt unverändert. Neu sind: gerundete Flächen (PN-Dreiecke mit Knickkanten),
kreisrunde Radläufe, neu gezeichnete Textur in 2048 px und eine Teilemaske
(R = Glas, G = glänzend, B = offen, z. B. Kühlergrill) im occlusionTexture-Platz.
"""
import io, json, os, struct
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__)); ALT = HIER + '/../subaru/'; NEU = HIER + '/../subaru_fein/'
TEILE, KNICK, K, S = 4, np.cos(np.radians(40)), 4, 2          # Unterteilung je Kante, Knickwinkel, Texturfaktor, Kantenglättung
RAD_Y, RAD_R, RAD_Z = 0.31, 0.388, (1.255, -1.245)

# ---------- Original laden und in die Lage des Spiels bringen ----------
b = open(ALT + 'scene.bin', 'rb').read()
I = np.frombuffer(b, np.uint32, 3516, 0).reshape(-1, 3).astype(int)
UV = np.frombuffer(b, np.float32, 2420, 14064).reshape(-1, 2)
P = np.frombuffer(b, np.float32, 3630, 23744).reshape(-1, 3)
Q = np.stack([-P[:, 0], P[:, 2], P[:, 1]], 1).astype(float)
Q *= 4.36/np.ptp(Q[:, 2]); Q[:, 1] -= Q[:, 1].min(); Q[:, 2] -= (Q[:, 2].max() + Q[:, 2].min())/2; Q[:, 0] -= (Q[:, 0].max() + Q[:, 0].min())/2
key = {}; ecke = np.array([key.setdefault(tuple(q), len(key)) for q in np.round(Q, 3)]); X = np.zeros((len(key), 3)); X[ecke] = Q; F = ecke[I]
kanten = defaultdict(list)
for k, t in enumerate(F):
    for i in range(3): kanten[tuple(sorted((t[i], t[(i + 1) % 3])))].append(k)
par = list(range(len(X)))
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for t in F: par[f(t[1])] = f(t[0]); par[f(t[2])] = f(t[0])
insel = defaultdict(list)
for k, t in enumerate(F): insel[f(t[0])].append(k)
gross = max(insel, key=lambda r: len(insel[r]))
raeder = {k for r, l in insel.items() if len(l) == 68 for k in l}

# ---------- Radläufe auf einen Kreis setzen ----------
lauf = {}
for v, x in enumerate(X):
    if f(v) != gross or abs(x[0]) < 0.4 or not 0.1 < x[1] < 0.76: continue
    z0 = min(RAD_Z, key=lambda z: abs(z - x[2])); dy, dz = x[1] - RAD_Y, x[2] - z0; r = np.hypot(dy, dz)
    if not 0.32 < r < 0.41: continue
    if dy > 0: X[v, 1:] = RAD_Y + dy/r*RAD_R, z0 + dz/r*RAD_R
    else: X[v, 2] = z0 + np.sign(dz)*RAD_R
    lauf[v] = (z0, dy > 0)

# ---------- Normalen je Ecke mit Knickkanten ----------
A = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-12
um = defaultdict(list)
for k, t in enumerate(F):
    for i in range(3): um[t[i]].append((k, i))
weich = {e: len(l) == 2 and A[l[0]] @ A[l[1]] > KNICK and not (e[0] in lauf and e[1] in lauf and abs(A[l[0]] @ A[l[1]]) < 0.94) for e, l in kanten.items()}
EN = np.zeros((len(F), 3, 3))
for v, l in um.items():
    g = {k: k for k, _ in l}
    def h(x):
        while g[x] != x: x = g[x]
        return x
    for k, i in l:
        for o in (F[k][(i + 1) % 3], F[k][(i + 2) % 3]):
            e = tuple(sorted((v, o)))
            if weich[e]:
                a, c = kanten[e]; g[h(a)] = h(c)
    summe = defaultdict(lambda: np.zeros(3))
    for k, i in l:
        p, q = X[F[k][(i + 1) % 3]] - X[v], X[F[k][(i + 2) % 3]] - X[v]
        summe[h(k)] += A[k]*np.arccos(np.clip(p @ q/(np.linalg.norm(p)*np.linalg.norm(q) + 1e-12), -1, 1))
    for k, i in l: n = summe[h(k)]; EN[k, i] = n/(np.linalg.norm(n) + 1e-12)

# ---------- PN-Dreiecke: Kantenpunkte je gerichteter Kante, an Knicken gemittelt (bleibt dicht) ----------
stuetz = defaultdict(list)
for k, t in enumerate(F):
    for i in range(3):
        for j in ((i + 1) % 3, (i + 2) % 3):
            a, c = X[t[i]], X[t[j]]; stuetz[(t[i], t[j])].append((2*a + c - ((c - a) @ EN[k, i])*EN[k, i])/3)
def stuetze(a, c):
    if a in lauf and c in lauf and lauf[a][0] == lauf[c][0] and lauf[a][1] and lauf[c][1] and abs(X[a][0] - X[c][0]) < 0.09:   # Kreisbogen
        z0 = lauf[a][0]; w = [np.arctan2(X[v][1] - RAD_Y, X[v][2] - z0) for v in (a, c)]; d = w[1] - w[0]
        if 0.02 < abs(d) < 1.2:
            l = 4/3*np.tan(d/4)*RAD_R; return np.array([X[a][0] + (X[c][0] - X[a][0])/3, X[a][1] + np.cos(w[0])*l, X[a][2] - np.sin(w[0])*l])
    return np.mean(stuetz[(a, c)], 0)
pos, nor, uv, tri = [], [], [], []; neu = {}
for k, t in enumerate(F):
    n = 1 if k in raeder else TEILE; a, c, d = t; p = X[t]; ab, ba, bc, cb, ca, ac = stuetze(a, c), stuetze(c, a), stuetze(c, d), stuetze(d, c), stuetze(d, a), stuetze(a, d)
    m = (ab + ba + bc + cb + ca + ac)/6; m = m + (m - p.mean(0))/2; feld = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            v, w = i/n, j/n; u = 1 - v - w
            q = p[0]*u**3 + p[1]*v**3 + p[2]*w**3 + 3*(ab*u*u*v + ba*u*v*v + bc*v*v*w + cb*v*w*w + ca*w*w*u + ac*w*u*u) + 6*m*u*v*w if n > 1 else p[0]*u + p[1]*v + p[2]*w
            nn = EN[k, 0]*u + EN[k, 1]*v + EN[k, 2]*w; nn /= np.linalg.norm(nn) + 1e-12; tt = UV[I[k, 0]]*u + UV[I[k, 1]]*v + UV[I[k, 2]]*w
            s = (*np.round(q, 5), *np.round(nn, 2), *np.round(tt, 5))
            if s not in neu: neu[s] = len(pos); pos.append(q); nor.append(nn); uv.append(tt)
            feld[i, j] = neu[s]
    for i in range(n):
        for j in range(n - i):
            tri.append((feld[i, j], feld[i + 1, j], feld[i, j + 1]))
            if i + j < n - 1: tri.append((feld[i + 1, j], feld[i + 1, j + 1], feld[i, j + 1]))
pos, nor, uv, tri = np.array(pos, np.float32), np.array(nor, np.float32), np.array(uv, np.float32), np.array(tri, np.uint32)
print('Ecken', len(pos), 'Dreiecke', len(tri))

# ---------- Textur ----------
T = Image.open(ALT + 'textures/mat1_baseColor.jpeg').convert('RGB'); R = np.asarray(T).astype(np.float32); N = 512
# Lack: alte Textur ohne aufgemalte Teile, innerhalb jeder Abwicklung weich geglättet
abw = Image.new('I', (N, N)); d = ImageDraw.Draw(abw); gp = {}; up = list(range(len(UV)))
def fu(x):
    while up[x] != x: up[x] = up[up[x]]; x = up[x]
    return x
uk = {}
for q, w in enumerate(UV):
    z = uk.setdefault(tuple(np.round(w, 4)), q)
    if z != q: up[fu(q)] = fu(z)
for t in I: up[fu(t[1])] = fu(t[0]); up[fu(t[2])] = fu(t[0])
for t in I: d.polygon([tuple(UV[i]*N) for i in t], fill=gp.setdefault(fu(t[0]), len(gp) + 1), outline=gp[fu(t[0])])
abw = np.array(abw)
mx, mn = R.max(2), R.min(2); lack = (R[..., 2] > 150) & (R[..., 2] > 1.35*R[..., 1]) & (R[..., 0] < 0.45*R[..., 2]) | (R[..., 2] > 215) & (R[..., 2] > 1.12*R[..., 1]) & (R[..., 0] < 0.45*R[..., 2])
lackvoll = lack; lack = np.asarray(Image.fromarray((lack*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0
def weichz(a, s):
    q = np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(2*N)[:, None]**2 + np.fft.rfftfreq(2*N)[None]**2)); return np.maximum(0, np.fft.irfft2(np.fft.rfft2(a, (2*N, 2*N))*q, (2*N, 2*N))[:N, :N])
grund = R.copy()
gemalt = {'seite': (10, 50), 'vorn': (170, 215), 'heck': (400, 440), 'wind': (344, 200), 'heckscheibe': (375, 280), 'haube': (290, 220), 'dach': (27, 300)}
for name, (x, y) in gemalt.items():
    g = abw[y, x]
    if not g:
        ys, xs = np.nonzero(abw[max(0, y - 25):y + 25, max(0, x - 25):x + 25]); g = abw[max(0, y - 25) + ys[0], max(0, x - 25) + xs[0]]
    m = (abw == g); w = (m & lack).astype(np.float32); print(name, g, int(m.sum()), int(w.sum())); neu_ = np.zeros_like(R); gew = np.zeros((N, N), np.float32)
    for s, st in ((5, 1), (14, 0.05), (60, 0.002), (200, 1e-5)):
        ww = weichz(w, s)*st; gew += ww
        for c in range(3): neu_[..., c] += weichz(w*R[..., c], s)*st
    neu_ /= gew[..., None] + 1e-9; nah = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
    if name in ('seite', 'vorn', 'heck'):                                                              # nur der Verlauf von unten nach oben, keine Flecken
        z = np.arange(N); q = np.exp(-0.5*((z[:, None] - z[None])/6)**2) + 1e-4*np.exp(-0.5*((z[:, None] - z[None])/40)**2); ww = w*(R[..., 0] < 40); zeile = np.stack([q @ (ww*R[..., c]).sum(1)/(q @ ww.sum(1) + 1e-9) for c in range(3)], 1); neu_ = np.repeat(zeile[:, None], N, 1)
    andere = (abw > 0) & (abw != g); nah &= ~andere; grund[nah] = neu_[nah]
bild = Image.fromarray(np.clip(grund, 0, 255).astype(np.uint8)).resize((N*K*S, N*K*S), Image.BICUBIC)
G = Image.new('L', bild.size, 0); Gl = Image.new('L', bild.size, 0); O = Image.new('L', bild.size, 0)     # glänzend, Glas, offen
Z = ImageDraw.Draw(bild); zG, zL, zO = map(ImageDraw.Draw, (G, Gl, O)); e = K*S
wl = weichz((lackvoll | np.isin(abw, [abw[y, x] for x, y in gemalt.values() if abw[y, x]])).astype(np.float32), 0.6)
G.paste(Image.fromarray((np.clip(wl, 0, 1)*255).astype(np.uint8)).resize(G.size, Image.BICUBIC)); zG = ImageDraw.Draw(G)

def rund(p, r):
    """Vieleck mit gerundeten Ecken (Radius je Ecke oder einer für alle)"""
    p = [np.array(q, float) for q in p]; aus = []; r = [r]*len(p) if np.isscalar(r) else r
    for i, q in enumerate(p):
        a, c = p[i - 1] - q, p[(i + 1) % len(p)] - q; la, lc = np.linalg.norm(a), np.linalg.norm(c); s = min(r[i], la*0.49, lc*0.49); a, c = q + a/la*s, q + c/lc*s
        aus += [tuple(((1 - t)**2*a + 2*t*(1 - t)*q + t*t*c)) for t in np.linspace(0, 1, 9)]
    return aus
def enger(p, k):
    """Vieleck um k nach innen versetzt"""
    p = [np.array(q, float) for q in p]; m = len(p); fl = sum(p[i - 1][0]*p[i][1] - p[i][0]*p[i - 1][1] for i in range(m)); s = np.sign(fl); aus = []
    for i in range(m):
        a, c = p[i] - p[i - 1], p[(i + 1) % m] - p[i]; na, nc = (np.array([-x[1], x[0]])/(np.linalg.norm(x) + 1e-9)*s for x in (a, c)); n = na + nc; n /= max(0.35, n @ n/2)
        aus.append(tuple(p[i] + n*k))
    return aus
hoch = lambda p: [(x*e, y*e) for x, y in p]
def flaeche(p, farbe, glanz=None, glas=None, offen=None):
    p = hoch(p); Z.polygon(p, fill=farbe)
    if glanz is not None: zG.polygon(p, fill=glanz)
    if glas is not None: zL.polygon(p, fill=glas)
    if offen is not None: zO.polygon(p, fill=offen)
def linie(p, farbe, b_, glanz=None):
    p = hoch(p); w = max(1, round(b_*e)); Z.line(p, fill=farbe, width=w, joint='curve')
    if glanz is not None: zG.line(p, fill=glanz, width=w, joint='curve')
def kurve(p, n=10):
    p = [np.array(q, float) for q in p]; p = [2*p[0] - p[1]] + p + [2*p[-1] - p[-2]]; aus = []
    for i in range(1, len(p) - 2):
        for t in np.arange(n)/n: aus.append(tuple(0.5*(2*p[i] + (p[i + 1] - p[i - 1])*t + (2*p[i - 1] - 5*p[i] + 4*p[i + 1] - p[i + 2])*t*t + (3*p[i] - p[i - 1] - 3*p[i + 1] + p[i + 2])*t**3)))
    return aus + [tuple(p[-2])]
def fuge(p, b_=0.75, hell=(0.35, 0)):
    p = kurve(p); linie([(x + hell[0]*b_*2, y + hell[1]*b_*2) for x, y in p], (70, 140, 250), b_*0.6); linie(p, (3, 9, 26), b_, 30)
def mitte(p): return p
SCHWARZ = (9, 10, 12)

# Seite (y = 0 Schweller, y = 160 Dach)
fuge([(-2, 0), (10, 2.5), (22, 7.2), (60, 7.4), (187, 7.2), (205, 6), (235, 0)], 0.7, (0, 0.6))
fuge([(22, 7.2), (20.4, 25), (20, 45), (20.6, 65), (23.5, 84), (31, 98)]); fuge([(187, 7.2), (189.6, 25), (190.6, 50), (190.4, 75), (187.5, 97)])
linie([(0, 35.6), (238, 36.6)], (0, 38, 118), 1.5); linie([(0, 37.6), (238, 38.4)], (22, 92, 214), 1.0)
flaeche(rund([(162, 80.5), (183, 80.5), (183, 88), (162, 88)], 2.5), (2, 26, 84), 90); flaeche(rund([(163.5, 83), (182, 83), (182, 87.4), (163.5, 87.4)], 1.6), (16, 96, 236), 255); linie([(165, 86.6), (180, 86.6)], (120, 180, 255), 0.5)
dichtung = [(29.5, 96.8), (274.5, 98.2), (277.5, 104), (241, 145.5), (222, 152), (112, 151.5), (98, 146.5)]
flaeche(rund(dichtung, [2, 3, 6, 16, 20, 18, 12]), SCHWARZ, 35)
flaeche(rund([(39, 100.4), (182.5, 101.2), (180.5, 147.6), (114, 147.8), (102, 143.6)], [3, 2, 2, 12, 12]), (20, 22, 24), 255, 255)
flaeche(rund([(188.8, 101.4), (270, 102), (272, 104.2), (238, 142.4), (221, 148), (187, 147.6)], [2, 2, 3, 14, 16, 2]), (20, 22, 24), 255, 255)
linie([(36, 98.6), (273, 99.6)], (66, 70, 76), 0.5, 200)                                              # Zierleiste unten am Glas

# Front (x = 0 Mitte, y = 180 unten, y = 270 Haubenkante); wird links gespiegelt
fuge([(-2, 232.4), (60, 232.4), (122, 232.6), (152, 232.4), (206, 232.2)], 0.8, (0, 0.6))
ein = [(-3, 189.5), (57, 189.5), (64, 192), (79, 222.5), (-3, 222.5)]; flaeche(rund(ein, [0, 3, 4, 3, 0]), (6, 20, 60), 120); flaeche(rund(enger(ein, 1.6), [0, 3, 4, 3, 0]), SCHWARZ, 20, offen=255)
nebel = [(101 + 14.5*np.cos(w), 206.5 + 14.5*np.sin(w)) for w in np.linspace(0, 2*np.pi, 64, endpoint=False)]
flaeche([(101 + (x - 101)*1.13, 206.5 + (y - 206.5)*1.13) for x, y in nebel], (4, 22, 78), 160); flaeche(nebel, SCHWARZ, 80); flaeche([(101 + (x - 101)*0.9, 206.5 + (y - 206.5)*0.9) for x, y in nebel], (20, 20, 20), 255, 255)
bl = [(119.5, 211.5), (128, 211.8), (134.5, 216), (138.5, 224.8), (119.5, 224.8)]; flaeche(rund(bl, 2), SCHWARZ, 90)
flaeche(rund(enger(bl, 1.1), 1.6), (236, 146, 34), 255)
for x in np.arange(121, 138, 1.5): linie([(x, 213.4 + max(0, x - 128)*0.95), (x, 223.6)], (250, 176, 66), 0.35)
kg = [(-3, 243.6), (47, 243.6), (55, 246), (64.5, 262), (62, 266), (-3, 266)]; flaeche(rund(kg, [0, 5, 6, 3, 2, 0]), (176, 182, 190), 255); flaeche(rund(enger(kg, 1.0), [0, 5, 6, 3, 2, 0]), SCHWARZ, 40); flaeche(rund(enger(kg, 1.9), [0, 5, 6, 3, 2, 0]), SCHWARZ, 0, offen=255)
def waben(bereich, g, breite, farbe):
    """Wabengitter in eine offene Fläche"""
    x0, y0, x1, y1 = bereich; m = Image.new('L', bild.size, 0); q = ImageDraw.Draw(m); h = g*np.sqrt(3)/2
    for r_ in range(int((y1 - y0)/h) + 2):
        for s_ in range(int((x1 - x0)/(1.5*g*1.1547)) + 2):
            cx, cy = x0 + s_*g*np.sqrt(3)*1.0, y0 + r_*g*1.5/1.0
            cx += (r_ % 2)*g*np.sqrt(3)/2; q.line([((cx + g*np.sin(w))*e, (cy + g*np.cos(w))*e) for w in np.linspace(0, 2*np.pi, 7)], fill=255, width=round(breite*e))
    m = np.minimum(np.array(m), np.array(O)); bild.paste(Image.new('RGB', bild.size, farbe), mask=Image.fromarray(m)); a = np.array(O); a[m > 0] = 0; O.paste(Image.fromarray(a)); a = np.array(G); a[m > 0] = 120; G.paste(Image.fromarray(a))
waben((0, 244, 66, 268), 2.3, 0.55, (58, 62, 70)); waben((0, 188, 80, 224), 2.9, 0.6, (34, 36, 40)); Z, zG, zL, zO = map(ImageDraw.Draw, (bild, G, Gl, O))
sw = [(71, 243.6), (128, 243.4), (134.4, 246), (134, 260), (131, 266.6), (119.5, 268.4), (79, 261.6)]; flaeche(rund(sw, [3, 5, 5, 6, 6, 6, 5]), SCHWARZ, 110)
flaeche(rund([(73, 245), (121.6, 244.8), (121.6, 266.8), (118.5, 267), (80.4, 260.2)], [3, 1, 1, 3, 5]), (24, 26, 30), 255, 255)
bk = rund([(123.6, 244.8), (128, 244.8), (133, 247), (132.6, 259.6), (130, 265.2), (123.6, 266.4)], [1, 4, 4, 5, 5, 1]); flaeche(bk, (226, 150, 58), 255)
for y in np.arange(246, 266, 1.4): linie([(124.4, y), (132 if y < 260 else 130, y)], (244, 186, 100), 0.35)

# Heck (y = 337 unten, y = 505 Kante der Heckklappe)
flaeche(rund([(52, 330), (312, 330), (308, 351), (56, 351)], [0, 0, 8, 8]), (12, 13, 15), 10)
for x in np.arange(80, 290, 21): linie([(x, 331), (x, 348)], (34, 36, 40), 0.9)
fuge([(0, 392.8), (90, 393), (270, 393), (466, 393)], 0.8, (0, 0.6))
flaeche(rund([(97.5, 395), (103, 354), (257, 354), (268, 395)], [3, 6, 6, 3]), (7, 9, 14), 60)
linie([(103, 403.6), (322, 403.6)], (0, 60, 176), 1.2); linie([(103, 405), (322, 405)], (70, 150, 255), 0.7)
fuge([(88, 423.4), (181, 423.4), (274, 423.4)], 0.8, (0, 0.6)); fuge([(33.6, 471), (34.6, 490), (36, 508)]); fuge([(328.4, 471), (327.6, 490), (326, 508)])
flaeche(rund([(163, 428), (199, 428), (199, 436), (163, 436)], 2.5), (2, 30, 100), 200)               # Griffmulde
def ruecklicht(sp):
    q = (lambda p: [(362 - x, y) for x, y in p]) if sp else mitte
    a = [(273, 422.6), (372, 422.6), (371.4, 456), (366, 468), (357, 473), (290, 473), (279.5, 463)]; flaeche(q(rund(a, [2, 2, 8, 8, 6, 9, 8])), SCHWARZ, 110)
    flaeche(q(rund([(275.6, 425), (369.6, 425), (369.2, 444.6), (278, 444.6)], [1.5, 1.5, 1, 1])), (150, 10, 12), 255)
    flaeche(q(rund([(278.6, 447.4), (369.2, 447.4), (368.6, 456), (364.4, 466), (356.4, 470.6), (290.8, 470.6), (281.6, 461.6)], [1, 1, 6, 6, 5, 7, 6])), (188, 14, 14), 255)
    flaeche(q([(312, 425), (369.6, 425), (369.2, 444.6), (312, 444.6)]), (226, 138, 30), 255); flaeche(q(rund([(280.6, 428.6), (308, 428.6), (308, 441.8), (281.6, 441.8)], 2.2)), (232, 234, 236), 255)
    for x in np.arange(279, 369, 1.7):
        u, o_, w = max(448, 0), 469 - max(0, 294 - x)*0.85 - max(0, x - 354)*0.75, (222, 34, 28); linie(q([(x, u), (x, o_)]), w, 0.42)
        linie(q([(x, 425.6), (x, 444)]), (246, 168, 66) if x > 312.6 else (206, 208, 212) if 281.4 < x < 307.4 else (176, 22, 20), 0.36)
    for y in np.arange(429.4, 441.8, 1.9): linie(q([(281.4, y), (307.4, y)]), (200, 204, 210), 0.3)
    for cx in (303, 342):                                                                              # zwei runde Leuchten im roten Glas
        for r_, c_ in ((9.6, (120, 6, 8)), (8.9, (232, 44, 34)), (6.4, (206, 22, 20)), (3.4, (250, 74, 58))): flaeche(q([(cx + r_*np.cos(w), 459 + r_*np.sin(w)) for w in np.linspace(0, 2*np.pi, 40, endpoint=False)]), c_, 255)
ruecklicht(False); ruecklicht(True)

# Front- und Heckscheibe: schwarzer Rand, klares Glas
fs = [(345.4, 154.6), (502.6, 154.6), (485.6, 215.4), (362.6, 215.4)]; flaeche(rund(fs, [3, 3, 5, 5]), SCHWARZ, 35); flaeche(rund(enger(fs, 3.4), [4, 4, 5, 5]), (20, 22, 24), 255, 255)
hs = [(371, 247.6), (497.4, 247.6), (481.4, 310.6), (387, 310.6)]; flaeche(rund(hs, [8, 8, 9, 9]), SCHWARZ, 35); flaeche(rund(enger(hs, 4), [7, 7, 8, 8]), (20, 22, 24), 255, 255)
gr = (N*K, N*K); bild = bild.resize(gr, Image.LANCZOS); maske = Image.merge('RGB', [m.resize(gr, Image.BOX) for m in (Gl, G, O)])
rng = np.random.default_rng(3); a = np.asarray(bild).astype(np.float32); a += rng.normal(0, 0.7, a.shape[:2])[..., None]; bild = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
os.makedirs(NEU, exist_ok=True); bild.save(NEU + 'lack.jpg', quality=88, subsampling=0); maske = maske.resize((1024, 1024), Image.BOX); maske = Image.fromarray((np.round(np.asarray(maske)/17)*17).astype(np.uint8)); maske.save(NEU + 'teile.png')

# ---------- GLB schreiben ----------
teile = [tri.astype(np.uint16 if len(pos) < 65536 else np.uint32).tobytes(), pos.tobytes(), nor.tobytes(), uv.tobytes(), open(NEU + 'lack.jpg', 'rb').read(), open(NEU + 'teile.png', 'rb').read()]
bv, blob = [], b''
for t in teile: bv.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(t)}); blob += t + b'\0'*(-len(t) % 4)
quelle = json.load(open(ALT + 'scene.gltf'))['asset']; quelle['extras'] = dict(quelle.get('extras', {}), aenderungen='Flaechen gerundet, Radlaeufe rund, Textur neu gezeichnet, Logos entfernt')
js = {'asset': quelle, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'karosserie_fein'}],
  'meshes': [{'primitives': [{'attributes': {'POSITION': 1, 'NORMAL': 2, 'TEXCOORD_0': 3}, 'indices': 0, 'material': 0}]}],
  'materials': [{'name': 'fein', 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 0.6}, 'occlusionTexture': {'index': 1}}],
  'textures': [{'source': 0, 'sampler': 0}, {'source': 1, 'sampler': 0}], 'images': [{'bufferView': 4, 'mimeType': 'image/jpeg'}, {'bufferView': 5, 'mimeType': 'image/png'}], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}],
  'accessors': [{'bufferView': 0, 'componentType': 5123 if len(pos) < 65536 else 5125, 'count': int(tri.size), 'type': 'SCALAR'}] + [{'bufferView': i, 'componentType': 5126, 'count': len(pos), 'type': t, **({'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()} if i == 1 else {})} for i, t in ((1, 'VEC3'), (2, 'VEC3'), (3, 'VEC2'))],
  'bufferViews': bv, 'buffers': [{'byteLength': len(blob)}]}
j = json.dumps(js, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
open(NEU + 'scene.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
if '--bilder' not in __import__('sys').argv:                                                        # Einzelbilder nur auf Wunsch behalten
    for n in ('lack.jpg', 'teile.png'): os.remove(NEU + n)
print({n: os.path.getsize(NEU + n)//1024 for n in sorted(os.listdir(NEU))}, 'KB')

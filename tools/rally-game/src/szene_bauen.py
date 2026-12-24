"""Baut szene_bundle.js aus den Paketdaten der Unreal-Fassung (Strecken, Gelaende, Bauten, Netze, Himmel).
Aufruf: python3 szene_bauen.py <Ordner Quelle> <Ausgabe szene_bundle.js>
Koordinaten: Unreal x/y/z (cm) wird X = x, Z = y, Y = z (m). Kurs im Spiel H = yaw + 90 Grad.
Stand: Paket 5 (Festivals, Zuschauer-Arenen, Schlagloecher)."""
import base64, collections, gzip, json, math, os, struct, sys
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
Q, AUS = sys.argv[1].rstrip('/') + '/', sys.argv[2]
WPS = tuple(sys.argv[3].split(',')) if len(sys.argv) > 3 else ('wald', 'kamm', 'kehre', 'steppe', 'berg', 'see', 'kueste', 'gipfel', 'pass')   # drittes Argument: nur diese Strecken (danach mit szene_tausch.py einsetzen)
WEG = {'SM_Bohrinsel', 'SM_Tafel', 'trabant', 'SM_Flamme'}
F = json.load(open(Q + 'bauten/leben_farben.json')); HI = json.load(open(Q + 'himmel/himmel.json'))
EXT = dict(Beton=[.16, .155, .145], Metall_weiss=[.55, .55, .56], Metall_weiss_rost=[.40, .34, .29], Metall=[.09, .095, .11], Rot=[.42, .012, .015], Gummi=[.012, .012, .013], Putz=[.42, .36, .27], Fenster_dunkel=[.02, .025, .035], Holz=[.11, .062, .032], Holz_hell=[.24, .155, .085], Dach=[.14, .035, .025], Ziegel=[.2, .07, .045], Tuer=[.06, .033, .018], Blech=[.3, .31, .32], Stroh=[.42, .3, .1], Reflex=[.7, .1, .03], Fels=[.24, .18, .115], Fels_grau=[.10, .10, .105], Zelt=[.6, .59, .56], Absperr=[.6, .1, .05], Fell=[.2, .11, .05], Auge=[.01, .01, .01], Horn=[.2, .15, .1])
for k, v in F['fest'].items(): EXT[k] = v[:3]
for n in ('weht', 'vorschau_fest'): EXT.update(F[n])
for k, v in HI['farben'].items(): EXT[k] = v[:3]
EXT.update(HI['laub'])
GL = dict(Fenster=(34, 19, 7), Neon=(150, 143, 128), Lampe_warm=(260, 170, 80), Anzeige=(5, 14, 7), Lampe_natrium=(300, 140, 34), Anzeige_warm=(14, 9, 4)); GL.update(F['glut']); GL.update(F['vorschau'])
BILD = {'Schilder': 'T_Schilder.png', 'Zeppelin': 'T_Zeppelin.png', 'Schild_Tank': 'T_Schild_Tank.png', 'Schild_Preis': 'T_Schild_Preis.png', 'Orte': 'T_Orte.png', 'Pass': 'T_Pass.png'}
KACHEL = {'Schild_Tank': (7, 1.1), 'Schild_Preis': (2.6, 3.5)}
FARBIG = {'Lack', 'Jacke', 'Zeltstoff'}   # Farbe je Instanz
SONDER = {'Strahl', 'Blinklicht', 'Warnlicht', 'Blitzlicht', 'Blitz', 'Fallwasser', 'Furtwasser', 'Propeller'}   # eigene Materialien (Bewegung, Blinken)

BLOB = bytearray()
def lege(a):
    while len(BLOB) % 4: BLOB.append(0)
    o = len(BLOB); BLOB.extend(np.ascontiguousarray(a).tobytes()); return [o, int(a.size)]

def lies(f):
    """GLB: Liste (Material, Punkte, Normalen, UV, Dreiecke)"""
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]; L = []
    T = {5126: ('<f4', 4), 5125: ('<u4', 4), 5123: ('<u2', 2)}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t, _ = T[a['componentType']]; k = K[a['type']]; return np.frombuffer(B, t, a['count']*k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in J['meshes']:
        for p in m['primitives']: A = p['attributes']; L.append((J['materials'][p['material']]['name'], acc(A['POSITION']).astype(float), acc(A['NORMAL']).astype(float), acc(A['TEXCOORD_0']).astype(float), acc(p['indices']).reshape(-1, 3).astype(int)))
    return L

def raster(P, N, C, I, z):
    """Punkte in Wuerfeln der Kantenlaenge z zusammenlegen (Vereinfachung fuer Figuren und Felsen)"""
    k = np.c_[np.floor(P/z).astype(int), (C*50).astype(int)]; _, inv, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); m = len(n)
    s = lambda A: np.stack([np.bincount(inv, A[:, j], m)/n for j in range(3)], 1); I = inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    N = s(N); return s(P), N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6), s(C), I

def laub(P, N, U, I, anteil, gross, R):
    """nur einen Teil der Blaetter behalten, dafuer groesser"""
    n = len(P); e = np.r_[I[:, [0, 1]], I[:, [1, 2]]]; k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)
    if k < 40: return P, N, U, I
    ja = R.random(k) < anteil; z = np.stack([np.bincount(lab, P[:, j], k)/np.bincount(lab, minlength=k) for j in range(3)], 1); P = z[lab] + (P - z[lab])*gross
    I = I[ja[lab[I[:, 0]]]]; b = np.unique(I); neu = np.zeros(n, int); neu[b] = np.arange(len(b)); return P[b], N[b], U[b], neu[I]

LAUBWERK = {'SM_Pinie_a': (.075, 3.4), 'SM_Pinie_b': (.075, 3.4), 'SM_Zypresse_a': (.08, 3.2), 'SM_Zypresse_b': (.08, 3.2), 'SM_Laubbaum': (.09, 3.2), 'SM_Macchia': (.09, 3.0), 'SM_Oleander_rosa': (.09, 3.), 'SM_Oleander_weiss': (.09, 3.), 'SM_Alpenrose': (.09, 3.), 'SM_Bougainvillea': (.09, 3.2), 'SM_Baum_halb': (.2, 2.2), 'SM_Laeufer': (.12, 1.6), 'SM_Olive_a': (.055, 3.9), 'SM_Olive_b': (.055, 3.9), 'SM_Rebzeile_a': (.075, 2.4), 'SM_Terrakotta': (.15, 2.4), 'SM_Buche_a': (.07, 3.6), 'SM_Buche_b': (.075, 3.5), 'SM_Ahorn_gelb': (.085, 3.3), 'SM_Ahorn_rot': (.085, 3.3), 'SM_Kirsche': (.10, 3.0)}
SCHLANK = {'SM_Rebzeile_a': ('Holz_grau', 'Rinde')}   # nur das Laub: Pfosten und dichter Kern kommen aus SM_Rebzeile_einfach
def netz(name, f, sprosse='', heben=None):
    R = np.random.default_rng(len(name)); S = {}
    for m, P, N, U, I in lies(f):
        if heben and m == 'Fallwasser': P = heben(P)
        if m == 'Fels' and f.endswith('strecken/gipfel/Fels_Fall.glb'):
            Na = N; P, N = fels_einbetten('gipfel', P, I); N *= np.sign((N*Na).sum()) or 1
        if m in SCHLANK.get(name, ()): continue
        if m == 'Fels' and 'Schlucht' not in f and 'Bogen' not in f: m = 'Fels_grau'
        if name in LAUBWERK and (m.startswith(('Laub', 'Bluete')) or m == 'Stroh'):
            a, g = LAUBWERK[name]
            if sprosse == 'fern': a, g = a*.3, g*1.75
            P, N, U, I = laub(P, N, U, I, a, g, R)
        if m in FARBIG: art = 'farbe:' + m; C = np.ones((len(P), 3))
        elif m in SONDER: art = m; C = np.ones((len(P), 3))
        elif m in BILD: art = 'bild:' + m; C = np.ones((len(P), 3)); U = U/np.array(KACHEL.get(m, (1, 1)))
        elif m in GL: art = 'glut'; C = np.tile(np.array(GL[m], float)*.15, (len(P), 1))
        else: art = 'fest'; C = np.tile(np.array(EXT.get(m) or sys.exit('Farbe fehlt: ' + m), float), (len(P), 1))
        S.setdefault(art, []).append((P, N, U, C, I))
    out = []; dreiecke = 0
    for art, L in S.items():
        o = np.cumsum([0] + [len(x[0]) for x in L]); P, N, U, C = (np.concatenate([x[j] for x in L]) for j in range(4)); I = np.concatenate([x[4] + o[i] for i, x in enumerate(L)])
        ziel = dict(Zuschauer=800, Mensch=1100, Crew=1100, Fuchs=700, Hase=600, Katze=600, Hund=800, Kuh=900, Schaf=700, Igel=500, Posten=1100, Reh=900).get(name.split('_')[1] if name.startswith('SM_') else '', 0)
        if name.startswith('Fels_'): ziel = 9000
        if name in LAUBWERK: ziel = 0
        if ziel and (art == 'fest' or art.startswith('farbe')) and len(I) > ziel*1.3:
            z = np.ptp(P, 0).max()/120
            for _ in range(24):
                E = raster(P, N, C, I, z)
                if len(E[3]) <= ziel*1.1: break
                z *= 1.18
            P, N, C, I = E; U = np.zeros((len(P), 2))
        lo, hi = P.min(0), P.max(0); sp = np.maximum(hi - lo, 1e-6); g = dict(art=art, lo=lo.round(4).tolist(), sp=sp.round(4).tolist(), p=lege(((P - lo)/sp*65535).round().astype('<u2')), n=lege((N*127).round().astype('i1')), i=lege(I.ravel().astype('<u4' if len(P) > 65535 else '<u2')), z=len(P))
        if art == 'fest': g['c'] = lege((np.sqrt(np.clip(C, 0, 1))*255).round().astype('u1'))
        elif art == 'glut': g['c'] = lege((np.sqrt(np.clip(C, 0, 64)/64)*255).round().astype('u1'))
        elif art.startswith('bild') or art in ('Fallwasser', 'Furtwasser'): g['u'] = lege(U.astype('<f4'))
        out.append(g); dreiecke += len(I)
    return out, dreiecke

FEST = ('SM_Stuetz', 'SM_Tal', 'SM_Leitplanke', 'SM_Kurvenstab', 'SM_Gelaender', 'SM_Leitung', 'Tunnel', 'Gitter', 'Wege', 'SM_Block', 'SM_Bruestung', 'Bruecke')   # am Felsenpass auf Höhe der Straße gebaut: nicht ans gröbere Gelände anpassen
GROB = {}   # Geländeraster, wie es im Spiel ankommt
def bach_heben(i, n, P):
    """Wasserlauf am Hang: knapp über das gröbere Gelände des Spiels heben, sonst taucht er stellenweise unter"""
    G, z, e = GROB[i]; b = T[i]['bau'][n][0]
    if b[3] % 360 or b[5] != 1 or n != 'Fall_gipfel': return P
    a, c = (P[:, 0] + b[0] + e)/z, (P[:, 2] + b[2] + e)/z; u, v = a.astype(int), c.astype(int); f, g = a - u, c - v
    h = (G[v, u]*(1 - f) + G[v, u + 1]*f)*(1 - g) + (G[v + 1, u]*(1 - f) + G[v + 1, u + 1]*f)*g + .18 - b[1]; P = P.copy(); nah = np.abs(P[:, 1] - h) < 2.5; P[nah, 1] = np.maximum(P[nah, 1], h[nah]); return P

def fels_einbetten(i, P, I):
    """Felswand am Wasserfall: nur neben dem Wasser steil, zu den Seiten läuft sie in den Hang aus (keine freistehende Platte)"""
    G, z, e = GROB[i]; b = T[i]['bau']['Fels_Fall'][0]; W = np.concatenate([p for m, p, *_ in lies(Q + f'strecken/{i}/Fall_{i}.glb') if m == 'Fallwasser'])
    a, c = (P[:, 0] + b[0] + e)/z, (P[:, 2] + b[2] + e)/z; u, v = a.astype(int), c.astype(int); f, g = a - u, c - v
    h = (G[v, u]*(1 - f) + G[v, u + 1]*f)*(1 - g) + (G[v + 1, u]*(1 - f) + G[v + 1, u + 1]*f)*g - b[1]; d = cKDTree(W[:, [0, 2]]).query(P[:, [0, 2]])[0]; t = np.clip((d - 2.5)/6.5, 0, 1); t = t*t*(3 - 2*t)
    P = P.copy(); P[:, 1] = P[:, 1]*(1 - t) + np.minimum(P[:, 1], h - 2.5)*t; n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, I[:, k], n)
    return P, N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

def strecke(id):
    o = Q + f'strecken/{id}/{id}'; J = json.load(open(o + '.json')); B = json.load(open(o + '_bauten.json')); W = json.load(open(o + '_bewuchs.json')); L = json.load(open(o + '_leben.json')); D = np.fromfile(o + '_bewuchs.f32', '<f4').reshape(-1, 9)
    M = np.loadtxt(o + '_mittellinie_ue_cm.csv', delimiter=',', skiprows=1); g = J['landscape']; cs = g['scale_xy']/100; U = np.fromfile(o + '_gelaende.u16', '<u2').reshape(2017, 2017); H = (U/256. - 128)*g['scale_z']/50; ecke = 1008*cs
    def h(x, y):
        a, b = np.clip((x + ecke)/cs, 0, 2015.99), np.clip((y + ecke)/cs, 0, 2015.99); i, j = a.astype(int), b.astype(int); u, v = a - i, b - j
        return (H[j, i]*(1 - u) + H[j, i + 1]*u)*(1 - v) + (H[j + 1, i]*(1 - u) + H[j + 1, i + 1]*u)*v
    k = {.5: 6, 2.: 2}.get(cs, 2 if J.get('tunnel') else 4); G = H[::k, ::k]; lo = float(G.min()); q = np.round((G - lo)*50).astype(int); d = np.diff(q, axis=1, prepend=0); d[:, 0] = np.diff(q[:, 0], prepend=0)   # Zeilen als Differenzen: packt gut
    GROB[id] = (G, cs*k, ecke)
    X = M[:, 1]/100; Y = M[:, 2]/100; baum = cKDTree(np.c_[X, Y])
    # Schlagloecher: zusammenhaengende Stellen, die im neuen Profil tiefer liegen als im geglaetteten Umfeld -> [Weg, Ablage, halbe Laenge, halbe Breite, Tiefe]
    pr = np.fromfile(o + '_profil.f32', '<f4').reshape(-1, 129); glatt = ndimage.percentile_filter(pr[:, 28:101], 70, size=(17, 25)); lt = glatt - pr[:, 28:101]; lab, nl = ndimage.label(lt > 1.6); loch = []
    for a, b in ndimage.find_objects(lab):
        t = lt[a, b]; ls, lq = (a.stop - a.start)*.1, (b.stop - b.start)*.05
        if t.max() < 2.6 or ls < .15 or lq < .1 or ls > 2.2 or not 12 < a.start/5 < len(M) - 12 or J.get('tunnel') and J['tunnel'][0] - 2 < a.start/5 < J['tunnel'][1] + 2: continue
        loch.append([round((a.start + a.stop - 1)/10, 1), round(((b.start + b.stop - 1)/2 + 28)*.1 - 6.4, 2), round(ls, 2), round(lq, 2), round(float(t.max())/100, 3)])
    bau = collections.defaultdict(list)
    for b in B['bauten']:
        n = b['netz']; x, y, z = b['x']/100, b['y']/100, b['z']/100
        if n in WEG: continue
        s = b['skala']; s = s if isinstance(s, list) else [s]*3; dz = z - float(h(np.array([x]), np.array([y]))[0]); w = baum.query((x, y))[0]
        bau[n].append([round(x, 2), round(z, 2), round(y, 2), round(b['yaw'], 1), round(b.get('neig', 0), 1), round(s[0], 3), round(s[2], 3), round(s[1], 3), round(dz, 2) if abs(dz) < 1.2 and w < 14 and not n.startswith(('Fels', 'Fall', 'Neben', 'Galerie', *(FEST if J.get('tunnel') else ()))) else None])
    for gr in W['gruppen']:   # Rebzeilen: 8-m-Stücke, in Kacheln zusammengefasst
        if gr['name'].startswith('SM_Rebzeile'):
            for t in D[gr['ab']:gr['ab'] + gr['anzahl']]: bau['SM_Rebzeile_einfach'].append([round(float(t[0])/100, 2), round(float(t[2])/100, 2), round(float(t[1])/100, 2), round(float(t[3]), 1), round(float(t[4]), 1), 1, round(float(t[8]), 2), 1, None])
    art = {}
    for gr in W['gruppen']:
        n = gr['name']; a = 0 if 'Hemlock' in n else {'SM_Laubbaum': 2, 'SM_Pinie_a': 3, 'SM_Pinie_b': 4, 'SM_Zypresse_a': 5, 'SM_Zypresse_b': 6, 'SM_Macchia': 7, 'SM_Oleander_rosa': 8, 'SM_Oleander_weiss': 9, 'SM_Alpenrose': 10, 'SM_Rebzeile_a': 12, 'SM_Rebzeile_b': 12, 'SM_Olive_a': 13, 'SM_Olive_b': 14, 'SM_Buche_a': 15, 'SM_Buche_b': 16, 'SM_Ahorn_gelb': 17, 'SM_Ahorn_rot': 18, 'SM_Kirsche': 19}.get(n)
        if n == 'Frost_DeadTree': a = 1
        if n.startswith('Frost_Rock'): a = 11
        if a is not None: art.setdefault(a, []).append(D[gr['ab']:gr['ab'] + gr['anzahl']])
    pfl = []; alle = np.concatenate([np.concatenate(T)[:, :3] for T in art.values()])/100.; gross = np.abs(alle).max() > 1020   # Strecken über ±1 km: Lage in 1/8 m statt 1/32 m, Höhe um die Mitte
    ps = 8 if gross else 32; py = float(np.round((alle[:, 2].min() + alle[:, 2].max())/2)) if gross else 0.0; assert np.abs(alle[:, :2]).max()*ps < 32767 and np.abs(alle[:, 2] - py).max()*32 < 32767, 'Strecke zu groß'
    for a, T in sorted(art.items()):
        T = np.concatenate(T); xy = T[:, :2]/100.; w = baum.query(xy)[0]; ja = np.ones(len(T), bool)
        if a == 0: ja = (w < 95) | (np.random.default_rng(3).random(len(T)) < (.55 if J.get('land') else .3))   # fern ausgeduennt
        if a in (7, 8, 9, 10): ja = w < 120
        if a == 11: ja = (w < 150) & (T[:, 6] > .7)
        T = T[ja]
        if a == 12: T = T.copy(); T[:, 6] = np.clip((T[:, 4] + 16)*8, 0, 255)/40   # statt der Größe die Längsneigung
        pfl += [np.c_[np.round(T[:, 0]/100*ps), np.round((T[:, 2]/100 - py)*32), np.round(T[:, 1]/100*ps), np.full(len(T), a)*256 + np.clip(np.round(T[:, 6]*40), 0, 255), np.round(T[:, 3] % 360*100)]]
    pfl = np.concatenate(pfl)
    K = B['kreise']
    li = [[round(l['x']/100, 1), round(l['z']/100, 1), round(l['y']/100, 1), l['cd'], *l['farbe'], round(l['radius']/100, 1)] for l in B['lichter']]
    feuer = [[round(b['x']/100, 2), round(b['z']/100, 2), round(b['y']/100, 2)] for b in B['bauten'] if b['netz'] == 'SM_Lagerfeuer']
    e = dict(id=id, name=J['name'], N=len(M), W=J['breite_m'], offen=J['offen'], land=J.get('land'), zeit=J['zeit'], az=J.get('sonne_az', 260), wasser=J.get('wasser_m'), cps=[*J['checkpoints_s_m'], J['ziel_s_m']], belag=J['belaege'], furt=J.get('furten', []), leit=J.get('leit', []), galerie=J.get('galerie'), notes=J['ansagen'], kurven=J['kurven'], kuppen=J['kuppen'], frei=J.get('frei', []), ausw=J.get('ausweichen', []),
             m=lege(np.c_[X, M[:, 3]/100, Y, np.unwrap(np.radians(M[:, 4]))].astype('<f4')), g=lege(d.astype('<i2')), gn=G.shape[0], gz=cs*k, ge=ecke, glo=lo, bau=dict(bau), pfl=lege(pfl.astype('<u2') if False else pfl.astype('<i4').astype('<u2')), kreise=lege(np.array(K).astype('<f4')), licht=li, feuer=feuer,
             fackeln=[[round(f[0]/100, 2), round(f[2]/100, 2), round(f[1]/100, 2)] for f in W['fackeln']], rauch=[[r[0], round(r[1]/100, 1), round(r[3]/100, 1), round(r[2]/100, 1)] for r in L['rauch']], loch=loch, nebel=L['nebel'], laeufer=L['laeufer'], tiere=L['tiere'])
    f = Q + f'strecken/{id}/Ferne_{id}.glb'
    if os.path.exists(f):
        P = np.concatenate([x[1] for x in lies(f)]); r = float(np.abs(P[:, [0, 2]]).max()); n = 150; a = np.linspace(-1, 1, n); a = np.sign(a)*np.abs(a)**1.6*r; gx, gy = np.meshgrid(a, a); dd, ii = cKDTree(P[:, [0, 2]]).query(np.c_[gx.ravel(), gy.ravel()], k=3); w = 1/(dd + 1); y = (P[ii, 1]*w).sum(1)/w.sum(1); innen = (np.abs(gx.ravel()) < ecke - 1) & (np.abs(gy.ravel()) < ecke - 1); y[innen] = h(gx.ravel()[innen], gy.ravel()[innen])
        e['fern'] = dict(n=n, r=r, lo=float(y.min()), y=lege(np.round((y - y.min())*20).astype('<u2')))
    if 'baumgrenze_m' in J: e['grenze'] = J['baumgrenze_m']
    if L.get('feuerwerk'): e['feuerwerk'] = L['feuerwerk']   # [x, z, Höhe der Kugeln, Weg beim Zünden, Boden]
    if J.get('wetterleuchten'): e['wetterleuchten'] = J['wetterleuchten']
    for k in ('tunnel', 'kreuz', 'mittelstrich', 'bremsfelder', 'linienreserve'):
        if J.get(k): e[k] = J[k]
    if gross: e.update(ps=ps, py=py)
    print(id, 'Bauten', sum(map(len, bau.values())), 'Pflanzen', len(pfl), 'Kreise', len(K), 'Lichter', len(li), 'Loecher', len(loch)); return e

T = {i: strecke(i) for i in WPS}; namen = sorted({n for t in T.values() for n in t['bau']} | {'SM_Pinie_a', 'SM_Pinie_b', 'SM_Zypresse_a', 'SM_Zypresse_b', 'SM_Laubbaum', 'SM_Macchia', 'SM_Oleander_rosa', 'SM_Oleander_weiss', 'SM_Alpenrose', *(n for n in ('SM_Olive_a', 'SM_Olive_b', 'SM_Rebzeile_a', 'SM_Buche_a', 'SM_Buche_b', 'SM_Ahorn_gelb', 'SM_Ahorn_rot', 'SM_Kirsche') if os.path.exists(Q + f'bauten/{n}.glb')), 'SM_Flugzeug', 'SM_Zeppelin', 'SM_Schwarm', 'SM_Laeufer', 'SM_Blitz_0', 'SM_Blitz_1', 'SM_Blitz_2', 'SM_Igel', 'SM_Reh_a', 'SM_Reh_b'} | {f'SM_{n}_{k}' for n in ('Hase', 'Fuchs', 'Katze') for k in 'ab'})
NETZE = {}; summe = 0
for n in namen:
    f = Q + f'bauten/{n}.glb'; orte = [i for i in WPS if os.path.exists(Q + f'strecken/{i}/{n}.glb')]
    if not os.path.exists(f):
        for i in [i for i in orte if n in T[i]['bau']]: NETZE[f'{i}/{n}'], d = netz(n, Q + f'strecken/{i}/{n}.glb', heben=(lambda P: bach_heben(i, n, P)) if n.startswith('Fall_') else None); summe += d
        continue
    NETZE[n], d = netz(n, f); summe += d
    if n in LAUBWERK and n not in ('SM_Baum_halb', 'SM_Laeufer', 'SM_Bougainvillea', 'SM_Terrakotta', 'SM_Rebzeile_a'): NETZE[n + '#fern'], _ = netz(n, f, 'fern')
bilder = {k: base64.b64encode(open(Q + 'bauten/' + v, 'rb').read()).decode() for k, v in BILD.items() if os.path.exists(Q + 'bauten/' + v)}
from PIL import Image; import io
w = Image.open(Q + 'himmel/T_Wolken.png').convert('RGB').resize((512, 512), Image.LANCZOS); b = io.BytesIO(); w.save(b, 'WEBP', quality=82); bilder['Wolken'] = base64.b64encode(b.getvalue()).decode()
kopf = json.dumps(dict(strecken=T, netze=NETZE, bilder=bilder, zeiten=HI['zeiten']), separators=(',', ':'), ensure_ascii=False).encode()
roh = struct.pack('<I', len(kopf)) + kopf; roh += b' '*(-len(roh) % 4) + bytes(BLOB); z = gzip.compress(roh, 9, mtime=0)
open(AUS, 'w').write('window.NACHTRALLY_SZENE="' + base64.b64encode(z).decode() + '";\n'); print('Netze', len(NETZE), 'Dreiecke', summe, 'roh MB', round(len(roh)/1e6, 1), 'Datei MB', round(os.path.getsize(AUS)/1e6, 2))

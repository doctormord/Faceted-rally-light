"""Baut klang_bundle.js: Umgebungs- und Schadensgeraeusche (Opus, mono), Tonquellen je Strecke und die Besatzung.
Aufruf: python3 klang_bauen.py <Ordner Quelle> <Ordner umgebung mit WAV> <Ausgabe klang_bundle.js>; braucht ffmpeg mit libopus und numpy."""
import base64, json, os, struct, subprocess, sys
import numpy as np
Q, W, AUS = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/', sys.argv[3]
WPS = ('wald', 'kamm', 'kehre', 'steppe', 'berg', 'see', 'kueste', 'gipfel', 'pass')
SCHLEIFEN = 'bach wasserfall brandung feuer grill blaetter voegel grillen moewen frosch nacht hund kuhglocken schafe stimmen menge traktor generator maschine propeller zeppelin party motor_klopfen motor_heulen dampf_zischen rad_schleifen platt schnee naesse'.split()
EINMAL = 'eule schwarm jubel_1 jubel_2 jubel_3 glas platsch schwall laeufer donner_1 donner_2 donner_3'.split()
klang = {}
for n in SCHLEIFEN + EINMAL:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', W + n + '.wav', '-ac', '1', '-ar', '48000', '-c:a', 'libopus', '-b:a', '56k' if n == 'party' else '34k', '-f', 'ogg', '-'], capture_output=True, check=True).stdout
    klang[n] = [int(n in SCHLEIFEN), base64.b64encode(r).decode()]
orte = {}
for i in WPS:
    L = json.load(open(Q + f'strecken/{i}/{i}_leben.json'))
    orte[i] = dict(t=[[t['klang'], t['x'], t['z'], t['y'], t['laut'], t['radius']] for t in L['toene']], m=[[round(m[1], 1), round(m[3], 1), round(m[2], 1), m[4]] for m in L['menge']])   # x, Hoehe, z
# Besatzung (nur die selbst erzeugten Figuren): Teil 0 Koerper, 1 Kopf
FARBE = dict(Overall=[.035, .05, .16], Handschuh=[.02, .02, .022], Helm=[.62, .62, .64], Visier=[.012, .014, .02], Waesche_weiss=[.6, .6, .56])
def lies(f):
    d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]; T = {5126: '<f4', 5125: '<u4', 5123: '<u2'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = K[a['type']]; return np.frombuffer(B, T[a['componentType']], a['count']*k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    return [(J['materials'][p['material']]['name'], acc(p['attributes']['POSITION']), acc(p['attributes']['NORMAL']), acc(p['indices']).ravel()) for m in J['meshes'] for p in m['primitives']]
crew = {}; b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
for r in ('fahrer', 'beifahrer'):
    teile = [([], [], [], []), ([], [], [], [])]; ab = [0, 0]
    for m, P, N, I in lies(Q + f'bauten/SM_Crew_trabant_{r}.glb'):
        k = int(m in ('Helm', 'Visier')); p, n, c, i = teile[k]; p.append(P); n.append(N); c.append(np.tile(FARBE[m], (len(P), 1))); i.append(I + ab[k]); ab[k] += len(P)
    crew[r] = [dict(p=b64(np.round(np.concatenate(p)*10000).astype('<i2')), n=b64(np.round(np.concatenate(n)*127).astype('i1')), c=b64((np.sqrt(np.concatenate(c))*255).round().astype('u1')), i=b64(np.concatenate(i).astype('<u2'))) for p, n, c, i in teile]
open(AUS, 'w').write('window.NACHTRALLY_KLANG=' + json.dumps(dict(klang=klang, orte=orte, crew=crew), separators=(',', ':')) + ';\n'); print('Klaenge', len(klang), 'MB', round(os.path.getsize(AUS)/1e6, 2))

"""Setzt einzelne neu gebaute Strecken in ein vorhandenes szene_bundle.js ein, ohne die übrigen anzufassen.
Aufruf: python3 szene_tausch.py <altes Bundle> <Teil-Bundle aus szene_bauen.py> <Ausgabe>"""
import base64, gzip, json, struct, sys
def lade(f):
    s = open(f).read(); z = gzip.decompress(base64.b64decode(s[s.index('"') + 1:s.rindex('"')])); n = struct.unpack('<I', z[:4])[0]; return json.loads(z[4:4 + n]), z[(7 + n)//4*4:]
BLOB = bytearray(); FELD = {'p', 'n', 'i', 'c', 'u', 'm', 'g', 'pfl', 'kreise', 'y'}   # Schluessel, deren Wert [Anfang, Anzahl] auf den Zahlenblock zeigt
def feld(k, v): return k in FELD and isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v)
def anfaenge(o, S):
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o)):
        if feld(k, v): S.add(v[0])
        elif isinstance(v, (dict, list)): anfaenge(v, S)
def zieh(o, B, E):
    """Felder in den neuen Block kopieren; das Ende eines Feldes ist der Anfang des naechsten"""
    if isinstance(o, dict): return {k: neu(v, B, E) if feld(k, v) else zieh(v, B, E) if isinstance(v, (dict, list)) else v for k, v in o.items()}
    return [zieh(v, B, E) if isinstance(v, (dict, list)) else v for v in o]
def neu(v, B, E):
    while len(BLOB) % 4: BLOB.append(0)
    o = len(BLOB); BLOB.extend(B[v[0]:E[v[0]]]); return [o, v[1]]
def enden(J, B): S = set(); anfaenge(J['strecken'], S); anfaenge(J['netze'], S); L = sorted(S) + [len(B)]; return dict(zip(L, L[1:]))
A, BA = lade(sys.argv[1]); T, BT = lade(sys.argv[2]); EA, ET = enden(A, BA), enden(T, BT)
S = {k: zieh(T['strecken'][k], BT, ET) if k in T['strecken'] else zieh(v, BA, EA) for k, v in A['strecken'].items()}
S.update({k: zieh(v, BT, ET) for k, v in T['strecken'].items() if k not in S})   # neue Strecken hinten anfügen
weg = tuple(k + '/' for k in T['strecken']); N = {k: zieh(v, BA, EA) for k, v in A['netze'].items() if not k.startswith(weg)}; dazu = [k for k in T['netze'] if k not in N]; N.update({k: zieh(T['netze'][k], BT, ET) for k in dazu})
kopf = json.dumps(dict(strecken=S, netze=N, bilder={**A['bilder'], **{k: v for k, v in T['bilder'].items() if k not in A['bilder']}}, zeiten=A['zeiten']), separators=(',', ':'), ensure_ascii=False).encode()
roh = struct.pack('<I', len(kopf)) + kopf; roh += b' '*(-len(roh) % 4) + bytes(BLOB)
open(sys.argv[3], 'w').write('window.NACHTRALLY_SZENE="' + base64.b64encode(gzip.compress(roh, 9, mtime=0)).decode() + '";\n'); print('neue Netze', dazu, 'roh MB', round(len(roh)/1e6, 1))

# Fasst die Teilstücke aus verdeckt_backen.cjs zu verdeckt_bundle.js zusammen: python3 verdeckt_packen.py <Ordner mit vd_*.json> ../verdeckt_bundle.js
import base64, glob, gzip, json, os, sys
J = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'vd_*.json'))):
    d = json.load(open(f)); e = J.setdefault(os.path.basename(f)[3:-5].rsplit('_', 1)[0], {'n': d['n'], 'k': d['k'], 'o': {}})
    assert e['k'] == d['k'] and e['n'] == d['n'], f
    for i, b in enumerate(d['o']): e['o'][d['von'] + i] = b
aus = {}
if os.path.exists(sys.argv[2]): t = open(sys.argv[2]).read(); aus = json.loads(gzip.decompress(base64.b64decode(t[t.index('"') + 1:t.rindex('"')])))   # nicht neu berechnete Strecken bleiben
for t, e in J.items():
    if sorted(e['o']) != list(range(e['n'])): print('unvollständig, ausgelassen:', t, len(e['o']), 'von', e['n']); continue
    # mehrere Gruppen am selben Ort teilen sich einen Schlüssel: sichtbar, sobald eine sichtbar ist
    k = list(dict.fromkeys(e['k'])); ix = {x: i for i, x in enumerate(k)}; w = (len(k) + 7)//8; B = bytearray(w*e['n'])
    for p in range(e['n']):
        for j, x in enumerate(e['k']):
            if e['o'][p][j >> 3] >> (j & 7) & 1: B[p*w + (ix[x] >> 3)] |= 1 << (ix[x] & 7)
    aus[t] = {'n': e['n'], 'k': k, 'b': base64.b64encode(B).decode()}; print(t, e['n'], 'Stellen,', len(k), 'Gruppen, sichtbar im Mittel %.0f %%' % (100*sum(bin(x).count('1') for x in B)/(len(k)*e['n'])))
open(sys.argv[2], 'w').write('window.NACHTRALLY_VERDECKT="' + base64.b64encode(gzip.compress(json.dumps(aus, separators=(',', ':')).encode(), 9, mtime=0)).decode() + '";\n'); print(os.path.getsize(sys.argv[2])//1024, 'KB')

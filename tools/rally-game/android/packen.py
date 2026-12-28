#!/usr/bin/env python3
"""Packt szene_bundle.js verlustfrei dichter für die App. packen.py <szene_bundle.js> <ausgabe.js>
Der entpackte Block wird in Stücke zu 64 KB geteilt. Je Stück wird die Vorbehandlung gewählt, die am kleinsten packt: Differenz zum Byte w Stellen vorher,
danach nach Stellen sortiert (alle ersten Bytes, alle zweiten ...). w = 0 lässt das Stück, wie es ist. Aufbau: "NRF1", Länge, je Stück ein Byte w (Bit 7: ohne Differenz), Daten; alles in gzip.
Gegenstück: entfiltern() in index.html."""
import base64, gzip, re, struct, sys, zlib
from multiprocessing import Pool
import numpy as np
BL, W = 65536, (2, 4, 8, 12, 16)

def hin(a, w, diff):
    b = a.copy()
    if diff: b[w:] = a[w:] - a[:-w]
    return np.concatenate([b[i::w] for i in range(w)])

def zurueck(b, w, diff):
    a = np.empty_like(b); o = 0
    for i in range(w):
        n = len(a[i::w]); s = b[o:o + n]; a[i::w] = np.cumsum(s, dtype=np.uint8) if diff else s; o += n
    return a

def waehle(t):
    a = np.frombuffer(t, np.uint8); best = (len(zlib.compress(t, 6)), 0, a)
    for w in W:
        for diff in (True, False):
            b = hin(a, w, diff); n = len(zlib.compress(b.tobytes(), 6))
            if n < best[0]*0.99: best = (n, w | (0 if diff else 128), b)
    if best[1]: assert (zurueck(best[2], best[1] & 127, best[1] < 128) == a).all()
    return best[1], best[2].tobytes()

if __name__ == '__main__':
    s = open(sys.argv[1]).read(); m = re.fullmatch(r'\s*(window\.\w+)="([A-Za-z0-9+/=]+)";?\s*', s); roh = gzip.decompress(base64.b64decode(m[2]))
    with Pool() as p: L = p.map(waehle, [roh[i:i + BL] for i in range(0, len(roh), BL)], chunksize=8)
    neu = b'NRF1' + struct.pack('<I', len(roh)) + bytes(w for w, _ in L) + b''.join(d for _, d in L); g = gzip.compress(neu, 9, mtime=0)
    open(sys.argv[2], 'w').write(f'{m[1]}="{base64.b64encode(g).decode()}";\n'); print('Szene gepackt:', len(m[2])*3//4, '->', len(g))

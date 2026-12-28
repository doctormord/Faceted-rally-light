#!/usr/bin/env python3
"""Baut aus einzelnen Aufnahmen die Ansagen des Beifahrers: je Stimme eine JSON-Datei {Schlüssel: [[ruhig ...], [angespannt ...], [gerufen ...]]}, jede Fassung als Ogg Opus (mono, 24 kbit/s) in Base64.
ansage_bauen.py <aufnahmen.json> <ausgabeordner>
aufnahmen.json: {"de_frau": [["Links 3", Lage 0 bis 2, "datei.wav"], ...], ...}, gleiche Schlüssel sind weitere Fassungen. Wortlaute und Vorsätze: ansage_texte.py. Den Funkklang macht erst das Spiel
Jede Ansage: Stille ab, Tiefen unter 130 Hz weg, Präsenz um 3 kHz etwas angehoben, verdichtet, alle auf dieselbe Lautheit gebracht. Die Stimmen sind mit Supertonic 3 (OpenRAIL-M) erzeugt."""
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
RATE, ZIEL = 24000, 10**(-15/20)

def schneiden(x, sr):
    n = int(sr*0.01); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')); a = np.flatnonzero(r > 0.012*r.max())
    return x[max(0, a[0] - int(0.02*sr)):a[-1] + int(0.05*sr)]

def verdichten(x, sr):
    n = int(sr*0.012); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')) + 1e-6; s = 10**(-24/20)
    return x*np.where(r > s, (r/s)**(1/2.5 - 1), 1)

def laut(x, sr):
    n = int(sr*0.05); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')); return np.sqrt(np.mean(r[r > 0.3*r.max()]**2))   # nur die gesprochenen Teile

def eine(datei, lage=0):
    roh = subprocess.run(['ffmpeg', '-v', 'error', '-i', datei, '-af', 'highpass=f=130,equalizer=f=3000:t=q:w=0.9:g=4,equalizer=f=300:t=q:w=1:g=-2', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = schneiden(np.frombuffer(roh, np.float32).astype(float), RATE); x *= 0.2/laut(x, RATE); x = verdichten(x, RATE); x *= ZIEL/laut(x, RATE); x = np.tanh(x*(1.6 if lage == 2 else 1.05))/1.05*0.95   # Gerufenes knapp 3 dB lauter
    k = int(0.006*RATE); x[:k] *= np.linspace(0, 1, k); x[-k*3:] *= np.linspace(1, 0, k*3)
    o = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-', '-c:a', 'libopus', '-b:a', '24k', '-frame_duration', '40', '-page_duration', '2000000', '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'ogg', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return base64.b64encode(o).decode(), len(x)/RATE

def main(ein, aus):
    os.makedirs(aus, exist_ok=True)
    for name, eintraege in json.load(open(ein)).items():
        L, s = {}, 0
        with ThreadPoolExecutor(os.cpu_count()) as p:
            for (key, lage, _), (b, d) in zip(eintraege, p.map(lambda e: eine(e[2], e[1]), eintraege)): L.setdefault(key, [[], [], []])[lage].append(b); s += d
        json.dump(L, open(f'{aus}/{name}.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(name, len(L), 'Ansagen,', len(eintraege), 'Fassungen,', round(s), 's,', os.path.getsize(f'{aus}/{name}.json')//1024, 'KB')

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])

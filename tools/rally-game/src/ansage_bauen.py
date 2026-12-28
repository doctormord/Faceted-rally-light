#!/usr/bin/env python3
"""Baut aus einzelnen Aufnahmen die Ansagen des Beifahrers: je Stimme eine MP3-Datei (mono, 64 kbit/s) und eine gemeinsame Schnittliste.
ansage_bauen.py <aufnahmen.json> <ausgabeordner>
aufnahmen.json: {"de_frau": [["Links 3", "datei.wav"], ...], ...}. Ein Schlüssel mit „> “ davor ist dieselbe Ansage mit „dann“ davor.
Jede Ansage: Stille ab, Tiefen unter 130 Hz weg, Präsenz um 3 kHz etwas angehoben, verdichtet, alle auf dieselbe Lautheit gebracht. Die Stimmen sind mit Supertonic 3 (OpenRAIL-M) erzeugt."""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
RATE, LUECKE, ZIEL = 44100, 0.12, 10**(-15/20)

def schneiden(x, sr):
    n = int(sr*0.01); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')); a = np.flatnonzero(r > 0.012*r.max())
    return x[max(0, a[0] - int(0.02*sr)):a[-1] + int(0.05*sr)]

def verdichten(x, sr):
    n = int(sr*0.012); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')) + 1e-6; s = 10**(-24/20)
    return x*np.where(r > s, (r/s)**(1/2.5 - 1), 1)

def laut(x, sr):
    n = int(sr*0.05); r = np.sqrt(np.convolve(x**2, np.ones(n)/n, 'same')); return np.sqrt(np.mean(r[r > 0.3*r.max()]**2))   # nur die gesprochenen Teile

def main(ein, aus):
    os.makedirs(aus, exist_ok=True); L = {}
    for name, eintraege in json.load(open(ein)).items():
        teile, t, L[name] = [np.zeros(int(LUECKE*RATE))], LUECKE, {}
        for key, datei in eintraege:
            roh = subprocess.run(['ffmpeg', '-v', 'error', '-i', datei, '-af', 'highpass=f=130,equalizer=f=3000:t=q:w=0.9:g=4,equalizer=f=300:t=q:w=1:g=-2', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
            x = schneiden(np.frombuffer(roh, np.float32).astype(float), RATE); x *= 0.2/laut(x, RATE); x = verdichten(x, RATE); x *= ZIEL/laut(x, RATE); x = np.tanh(x*1.05)/1.05*0.95
            k = int(0.006*RATE); x[:k] *= np.linspace(0, 1, k); x[-k*3:] *= np.linspace(1, 0, k*3)
            L[name][key] = [round(t, 3), round(len(x)/RATE, 3)]; teile += [x, np.zeros(int(LUECKE*RATE))]; t += len(x)/RATE + LUECKE; t = sum(map(len, teile))/RATE
        with tempfile.NamedTemporaryFile(suffix='.wav') as f:
            sf.write(f.name, np.concatenate(teile), RATE); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-c:a', 'libmp3lame', '-b:a', '64k', '-map_metadata', '-1', f'{aus}/{name}.mp3'], check=True)
        d = [v[1] for v in L[name].values()]; print(name, len(d), 'Ansagen', round(t, 1), 's, längste', max(d), 's')
    json.dump(L, open(f'{aus}/ansage.json', 'w'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])

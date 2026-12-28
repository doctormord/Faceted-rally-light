# Bereitet „Argent“ von thodd (https://thodd.itch.io/argent) fürs Spiel vor: python3 musik_bauen.py <Ordner mit den fünf MP3> <Zielordner musik/>
# Stille an den Enden weg, Lautheit auf -16 LUFS, Spitzen höchstens -1.5 dB, 112 kbit/s. Braucht ffmpeg
import json, os, re, subprocess, sys
ein, aus = sys.argv[1], sys.argv[2]; os.makedirs(aus, exist_ok=True)
D = [f for f in os.listdir(ein) if f.lower().endswith('.mp3')]; ganz = 0
STILLE = 'silenceremove=start_periods=1:start_threshold=-55dB,areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse,'
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-y', *a], capture_output=True, text=True, check=True).stderr
def dauer(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
for i, k in enumerate(['warm', 'poolside', 'powder', '5pm', 'comesit'], 1):
    t = [f for f in D if k in re.sub(r'[^a-z0-9]', '', f.lower())]
    if len(t) != 1: sys.exit(f'Stück „{k}“ nicht eindeutig: {t}')
    q, z = os.path.join(ein, t[0]), os.path.join(aus, f'argent_{i}.mp3'); LN = 'loudnorm=I=-16:TP=-1.5:LRA=11'
    m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', ff('-i', q, '-af', STILLE + LN + ':print_format=json', '-f', 'null', '-')).group(0))
    # Reine Verstärkung, solange die Spitzen passen; sonst fängt der Begrenzer sie ab
    ff('-i', q, '-map', '0:a', '-map_metadata', '-1', '-af', f"{STILLE}volume={-16 - float(m['input_i']):.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=disabled", '-ar', '44100', '-ac', '2', '-b:a', '112k', z)
    g = os.path.getsize(z); ganz += g; print(f"{t[0]}: {m['input_i']} LUFS, Spitze {m['input_tp']} dB -> {dauer(z):.0f} s, {g/1e6:.1f} MB")
print(f'zusammen {ganz/1e6:.1f} MB')

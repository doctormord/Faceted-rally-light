import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OPT = os.path.join(HERE, '../optics'); sys.path.insert(0, OPT); os.chdir(OPT)
__file__ = os.path.join(HERE, 'bench2.py'); exec(open(os.path.join(HERE, 'bench2.py')).read().split('def show(')[0])
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); import evbi2
VAR = [('v15b (rund 130×80, Block mittig)', 'design_v15b.json', '2-6', '2-9', {}),
       ('W1 (200×90, Block mittig)', 'design_w1.json', '3-7', '4-13', dict(RR='100', RRZ='90', RNX='18', RNZ='8')),
       ('W2 (200×90, Block unten volle Breite)', 'design_w2.json', '0-4', '0-17', dict(RR='100', RRZ='90', RNX='18', RNZ='8')),
       ('W1s (wie W1, Seitenlicht stärker)', 'design_w1s.json', '3-7', '4-13', {}), ('W2s (wie W2, Seitenlicht stärker)', 'design_w2s.json', '0-4', '0-17', {})]
out = {}
SKIP = set()   # Designs, deren Tabellen schon in benchmark/out liegen, hier eintragen
for name, fn, bz, bx, env in VAR:
    if not os.path.exists(fn): print('fehlt', fn); continue
    evbi2.CELLS = [(iz, ix) for iz in range(int(bz.split('-')[0]), int(bz.split('-')[1]) + 1) for ix in range(int(bx.split('-')[0]), int(bx.split('-')[1]) + 1)]
    tag = fn.replace('.json', '')
    if fn not in SKIP: print('\n' + name); evbi2.report(fn, n=3_000_000, save=os.path.join(HERE, 'out', tag))
    lo = np.load(os.path.join(HERE, 'out', tag) + '_lo.npy'); hi = np.load(os.path.join(HERE, 'out', tag) + '_hi.npy'); out[name] = (lo[:len(vs), :len(hs)], hi[:len(vs), :len(hs)])   # Raytracer-Raster 201 × 240 → Vergleichsraster
print('\n=== faire Kennzahlen je Lampe (Tabellen in cd/klm × Lichtstrom) ===')
print(f"{'':52s} {'kcd':>6} {'1lx m':>5} | {'Str ≥1':>6} {'≥3':>6} | {'Korr ≥1':>6} {'≥3':>6} {'≥10':>6} | {'lm auf':>6} {'Ant.':>6} | {'Obj 0/5/10 m':>17} | {'oben':>4}")
for lm, lab in ((2760, '23 W'), (6000, '6000 lm'), (12180, '116 W')):
    print(f'--- {lab} ({lm} lm) ---')
    for name, (lo, hi) in out.items():
        for k, t in (('Fern', hi), ('Abbl', lo)):
            r = metrics(t*lm/1000, lm); print(f"{name[:38]+' '+k:52s} {r['Ipk']:6.0f} {r['r1']:5.0f} | {r['A1r']:6.0f} {r['A3r']:6.0f} | {r['A1c']:6.0f} {r['A3c']:6.0f} {r['A10c']:6.0f} | {r['Fc']:6.0f} {r['eta_c']:5.1f}% | {r['det0']:5.0f} {r['det5']:5.0f} {r['det10']:5.0f} | {r['up']:4.0f}%")
    if lab == '23 W':
        for ss in (3.0,): I = lazer(ss, boost=False)[0]; r = metrics(I, 2049); print(f"{'Lazer Low σ=3°':52s} {r['Ipk']:6.0f} {r['r1']:5.0f} | {r['A1r']:6.0f} {r['A3r']:6.0f} | {r['A1c']:6.0f} {r['A3c']:6.0f} {r['A10c']:6.0f} | {r['Fc']:6.0f} {r['eta_c']:5.1f}% | {r['det0']:5.0f} {r['det5']:5.0f} {r['det10']:5.0f} | {r['up']:4.0f}%")
    if lab == '116 W':
        I = lazer(3.0)[0]; r = metrics(I, 10248); print(f"{'Lazer Boost σ=3°':52s} {r['Ipk']:6.0f} {r['r1']:5.0f} | {r['A1r']:6.0f} {r['A3r']:6.0f} | {r['A1c']:6.0f} {r['A3c']:6.0f} {r['A10c']:6.0f} | {r['Fc']:6.0f} {r['eta_c']:5.1f}% | {r['det0']:5.0f} {r['det5']:5.0f} {r['det10']:5.0f} | {r['up']:4.0f}%")
# Seitenprofil Fernlicht je Lampe bei 116 W, v = -0.5°
print('\nFernlicht je Lampe bei 116 W, kcd bei v=-0,5°, Seitenwinkel 0/5/10/15/20/30°:')
for name, (lo, hi) in out.items(): t = hi*12180/1000; print(f'  {name:40s}', ' '.join(f'{interp(t, h, -0.5)/1000:6.1f}' for h in (0, 5, 10, 15, 20, 30)))
I = lazer(3.0)[0]; print(f"  {'Lazer Boost σ=3°':40s}", ' '.join(f'{interp(I, h, -0.5)/1000:6.1f}' for h in (0, 5, 10, 15, 20, 30)))

import numpy as np, json
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bench.py')).read().split("rows = []")[0])   # own(), lazer(), interp(), Gitter
hgt = 0.62
def ground(I, X=np.arange(2, 400, 1.0), Y=np.arange(-25, 25.01, 0.5)):
    Xg, Yg = np.meshgrid(X, Y); d = np.sqrt(Xg**2 + Yg**2 + hgt**2); v = -np.degrees(np.arctan(hgt/np.hypot(Xg, Yg))); h = np.degrees(np.arctan2(Yg, Xg))
    from scipy.interpolate import RegularGridInterpolator as RGI
    f = RGI((vs, hs), I, bounds_error=False, fill_value=0.0); Iv = f(np.stack([v, h], -1)); return Xg, Yg, Iv*hgt/d**3, Iv
def metrics(I, lm_led):
    Xg, Yg, E, Iv = ground(I); dA = 1.0*0.5
    road = np.abs(Yg) <= 4; corr = np.abs(Yg) <= 12
    A = lambda thr, m: (m & (E >= thr)).sum()*dA
    flux_road = (E*road).sum()*dA; flux_corr = (E*corr).sum()*dA
    # senkrechte Beleuchtungsstärke auf ein Objekt (1 m hoch, Blick zur Lampe): Erkennungsweite für 1 lx
    def det(y, thr=1.0):
        best = 0
        for x in np.arange(5, 1500, 1.0):
            d = np.sqrt(x*x + y*y + (1 - hgt)**2); v = np.degrees(np.arctan((1 - hgt)/np.hypot(x, y))); h = np.degrees(np.arctan2(y, x))
            if interp(I, h, v)/d**2 >= thr: best = x
        return best
    # Lichtstrom oberhalb des Horizonts (Bäume, Schilder, Gelände; bei Gegenverkehr blendend)
    om = np.radians(0.5)*np.radians(0.25)*np.cos(np.radians(Vv)); up = (I*om*(Vv > 0.5)).sum(); tot = (I*om).sum()
    return dict(Ipk=I.max()/1000, r1=np.sqrt(I.max()), A1r=A(1, road), A3r=A(3, road), A10c=A(10, corr), A1c=A(1, corr), A3c=A(3, corr),
                Fr=flux_road, Fc=flux_corr, eta_c=flux_corr/lm_led*100, det0=det(0), det5=det(5), det10=det(10), up=up/tot*100 if tot else 0, out=tot)
def show(name, r): print(f"{name:40s} {r['Ipk']:6.0f} {r['r1']:5.0f} | {r['A1r']:6.0f} {r['A3r']:6.0f} | {r['A1c']:6.0f} {r['A3c']:6.0f} {r['A10c']:6.0f} | {r['Fc']:6.0f} {r['eta_c']:5.1f}% | {r['det0']:5.0f} {r['det5']:5.0f} {r['det10']:5.0f} | {r['up']:4.0f}%")
print(f"{'je Lampe':40s} {'kcd':>6} {'1lx m':>5} | {'Straße ±4 m: m² ≥1lx':>13} {'≥3lx':>6} | {'Korridor ±12 m ≥1lx':>6} {'≥3':>6} {'≥10':>6} | {'lm auf':>6} {'Ant.':>6} | {'Objekt 1 lx bei y=0/5/10 m':>17} | {'oben':>4}")
res = {}
for mode, W, lz_lm in (('BOOST', 116, 10248), ('LOW', 23, 2049)):
    print(f'\n=== {mode}: gleiche el. Leistung {W} W ===')
    eff = {'BOOST': (95, 105, 120), 'LOW': (105, 120, 130)}[mode]
    for e in eff:
        lm = W*e
        r = metrics(own('own15_hb', lm)[2], lm); show(f'Eigenbau v15 Fernlicht {e} lm/W ({lm:.0f} lm)', r); res[f'{mode}_hb_{e}'] = r
    lm = W*eff[1]; r = metrics(own('own15', lm)[2], lm); show(f'Eigenbau v15 Abblend {eff[1]} lm/W ({lm:.0f} lm)', r); res[f'{mode}_lb'] = r
    for ss in (2.0, 3.0, 4.0):
        I = lazer(ss, boost=(mode == 'BOOST'))[0]; r = metrics(I, lz_lm); show(f'Lazer S7 Elite {mode} σ={ss}°', r); res[f'{mode}_lz_{ss}'] = r
print('\n=== gleicher LED-Lichtstrom 10 248 lm ===')
show('Eigenbau v15 Fernlicht 10 248 lm', metrics(own('own15_hb', 10248)[2], 10248)); show('Lazer Boost σ=3°', metrics(lazer(3.0)[0], 10248))
r = metrics(own('h7hb', 1000)[2], 1500); show('H7 Fernlicht (Bezug, 55 W)', r)
json.dump(res, open('res2.json', 'w'), default=float)

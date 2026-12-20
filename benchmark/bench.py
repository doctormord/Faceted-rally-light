import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
L = {l['id']: l for l in json.load(open(os.path.join(HERE, '../tools/rally-game/lamps.json')))['lamps']}
def own(id, flux):
    import base64; l = L[id]; u = np.frombuffer(base64.b64decode(l['data']), dtype='<u2').astype(float)/65535
    a = u.reshape(l['nv'], l['nh'])*((l['cdPerKlm']*flux/1000) if l.get('cdPerKlm') else l['Imax'])
    h1 = l['h0'] + l['dh']*np.arange(l['nh']); v1 = l['v0'] + l['dv']*np.arange(l['nv'])
    from scipy.interpolate import RegularGridInterpolator as RGI
    f = RGI((v1, h1), a, bounds_error=False, fill_value=0.0); Hh, Vg = np.meshgrid(np.arange(-59.75, 60, 0.5), np.arange(-29.875, 20.1, 0.25))
    return None, None, f(np.stack([Vg, Hh], -1))
hs = np.arange(-59.75, 60, 0.5); vs = np.arange(-29.875, 20.1, 0.25); H, Vv = np.meshgrid(hs, vs)
def lazer(sig_s, sig_v=2.0, aim=-0.3, boost=True):
    Ipk = (616**2 if boost else 276**2); flux = 6380 if boost else 1276   # Herstellerangaben: 1-lx-Linie, Lichtstrom im Sichtfeld
    sh, sv = np.radians(sig_s), np.radians(sig_v); swh, swv = np.radians(65/2/2.146), np.radians(18/2/2.146)   # 65°×18° volle Breite bei 10 %
    # I_s + I_w = Ipk,  Fluss = I_s*2π σh σv + I_w*2π σwh σwv  -> lösen
    a1, a2 = 2*np.pi*sh*sv, 2*np.pi*swh*swv; Iw = (flux - Ipk*a1)/(a2 - a1); Is = Ipk - Iw
    V = Vv - aim; return Is*np.exp(-H**2/(2*sig_s**2) - V**2/(2*sig_v**2)) + Iw*np.exp(-H**2/(2*(65/2/2.146)**2) - V**2/(2*(18/2/2.146)**2)), Is, Iw
def interp(I, h, v):
    i = np.clip((v - vs[0])/0.25, 0, len(vs) - 1.001); j = np.clip((h - hs[0])/0.5, 0, len(hs) - 1.001); i0, j0 = int(i), int(j); fi, fj = i - i0, j - j0
    return (I[i0, j0]*(1 - fi)*(1 - fj) + I[i0 + 1, j0]*fi*(1 - fj) + I[i0, j0 + 1]*(1 - fi)*fj + I[i0 + 1, j0 + 1]*fi*fj)
def metrics(I, name, n=2, hgt=0.62, sep=0.9, tilt=0.0):
    # Paar von Lampen; Fahrbahn-Beleuchtungsstärke auf dem Boden (horizontal), Strahl-Werte senkrecht
    Ipk = I.max()*n; Ihor = max(interp(I, h, 0) for h in np.arange(-2, 2.1, 0.5))*n
    def Eg(x, y):
        e = 0
        for dx in ([-sep/2, sep/2] if n == 2 else [0]):
            yy = y - dx; d = np.sqrt(x*x + yy*yy + hgt*hgt); v = -np.degrees(np.arctan(hgt/np.hypot(x, yy))) - tilt; h = np.degrees(np.arctan2(yy, x)); e += interp(I, h, v)*hgt/d**3
        return e
    width = lambda frac: 2*max(h for h in hs if max(I[:, list(hs).index(h)]) >= frac*I.max())
    row = dict(name=name, Ipk=Ipk/1000, Ihor=Ihor/1000, r1lx=np.sqrt(Ipk), w50=width(0.5), w10=width(0.1),
               E25=Eg(25, 0), E50=Eg(50, 0), E100=Eg(100, 0), E200=Eg(200, 0), E50s=min(Eg(50, -5), Eg(50, 5)), E30s=min(Eg(30, -12), Eg(30, 12)), E15s=min(Eg(15, -10), Eg(15, 10)))
    return row
rows = []
for fl in (3000, 6000):
    hb = own('own15_hb', fl)[2]; rows.append(metrics(hb, f'Eigenbau v15 Fernlicht 2×{fl} lm'))
h7 = [k for k in L if k.startswith('h7')]; print('H7-Tabellen:', h7)
for k in ('h7hb',):
    if k in L: rows.append(metrics(own(k, 1000)[2], 'H7 Fernlicht (Tabelle)'))
for ss in (2.0, 3.0, 4.0):
    I, Is, Iw = lazer(ss); r = metrics(I, f'Lazer S7 Elite Boost 2×, Spot σ={ss}°'); r['Is'], r['Iw'] = Is/1000, Iw/1000; rows.append(r)
I, Is, Iw = lazer(3.0, boost=False); rows.append(metrics(I, 'Lazer S7 Elite E-Mark 2×, σ=3°'))
I, Is, Iw = lazer(3.0); rows.append(metrics(I, 'Lazer S7 Elite Boost 1× (Mitte)', n=1))
fmt = '{name:44s} {Ipk:7.0f} {Ihor:7.0f} {r1lx:6.0f} {w50:5.0f} {w10:5.0f} {E25:7.1f} {E50:6.1f} {E100:6.2f} {E200:6.2f} {E50s:6.1f} {E30s:6.1f} {E15s:6.1f}'
print(f"{'':44s} {'Ipk':>7} {'Ihor':>7} {'1lx m':>6} {'B50°':>5} {'B10°':>5} {'E25':>7} {'E50':>6} {'E100':>6} {'E200':>6} {'50±5':>6} {'30±12':>6} {'15±10':>6}")
for r in rows: print(fmt.format(**r), (f"  Spot {r['Is']:.0f} kcd + Breit {r['Iw']:.1f} kcd" if 'Is' in r else ''))
json.dump(rows, open('rows.json', 'w'), default=float)

print('\nLichtstärke je Paar in kcd bei v = -0,5° (Seitenwinkel h):')
hl = [0, 3, 5, 10, 15, 20, 30, 45]
print(f"{'':44s}" + ''.join(f'{h:>7}°' for h in hl))
cases = [('Eigenbau v15 Fernlicht 2×6000 lm', own('own15_hb', 6000)[2]), ('H7 Fernlicht', own('h7hb', 1000)[2])]
for ss in (2.0, 3.0, 4.0): cases.append((f'Lazer Boost σ={ss}°', lazer(ss)[0]))
for name, I in cases: print(f'{name:44s}' + ''.join(f'{2*interp(I, h, -0.5)/1000:8.1f}' for h in hl))
# Lichtstrom im Fernlichtfeld (±30° h, -6..+3° v) je Lampe
def fl(I, h0=30, va=-6, vb=3):
    m = (np.abs(H) <= h0) & (Vv >= va) & (Vv <= vb); return (I[m]*np.cos(np.radians(Vv[m]))).sum()*np.radians(0.5)*np.radians(0.25)
print('\nLichtstrom je Lampe im Fernlichtfeld (±30° h, -6..+3° v):')
for name, I in cases: print(f'  {name:42s} {fl(I):7.0f} lm   (gesamt in Tabelle {fl(I, 60, -30, 20):7.0f} lm)')

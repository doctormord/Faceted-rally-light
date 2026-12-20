"""Erzeugt lamps.json für die 3D-Teststrecke.
Eigenbau: Simulationsergebnis (cd.npy, cd je 1000 lm). Vergleichslampen: parametrische Näherung aus
Herstellerangaben (Lux auf 10 m -> Imax = 100 * lx) und Lichtbild-Fotos – keine Messdaten.
Konvention: v = 0 ist die Hell-Dunkel-Grenze (links bei asymmetrischem Kfz-Licht), h > 0 rechts.
"""
import numpy as np, json, base64
from geom import H as HS, V as VS

def enc(I):
    I = np.clip(I/I.max(), 0, 1)
    return base64.b64encode(np.round(I*65535).astype("<u2").tobytes()).decode()

Hp = np.arange(-60, 60.01, 1.0); Vp = np.arange(-30, 8.01, 0.25)
HH, VV = np.meshgrid(Hp, Vp)

def cutoff_lamp(vmax=-1.2, wh=10, nh=2.0, p=2.0, a=1.5, side=0.06, wside=35, glare=0.003, cut=None, hoff=0.0, kick=0.0):
    c = np.zeros_like(HH) if cut is None else cut(HH)
    U = c - VV                                   # Tiefe unter der Grenze
    upk = -vmax
    t = np.clip(U/upk, 0, 1); ramp = t*t*(3 - 2*t)
    fall = ((a + upk)/(a + np.maximum(U, upk)))**p
    f = np.where(U < 0, glare*np.exp(U/1.0), np.where(U < upk, ramp, fall))
    Hh = np.exp(-(np.abs(HH - hoff)/wh)**nh) + side*np.exp(-(HH/wside)**2)
    if kick: Hh = Hh + kick*np.exp(-((HH - 12)/8)**2)
    return f*Hh

def round_lamp(sig=6.0, spill=0.08, sspill=20.0):
    r2 = HH**2 + VV**2
    return np.exp(-r2/(2*sig**2)) + spill*np.exp(-r2/(2*sspill**2))

def car_cut(h):   # ECE rechts: Grenze links bei 0, ab Knick 15° Anstieg bis +1°
    return np.where(h <= 0, 0.0, np.minimum(h*np.tan(np.radians(15)), 1.0))

lamps = []
def add(id, name, group, note, I, Imax, vmax, veh="bike", height=1.0, units=(0.0,), grid="p", **kw):
    d = dict(id=id, name=name, group=group, note=note, vehicle=veh, height=height, units=list(units),
             Imax=float(Imax), vmax=float(vmax), **kw)
    if grid == "p":
        d.update(h0=float(Hp[0]), dh=1.0, nh=len(Hp), v0=float(Vp[0]), dv=0.25, nv=len(Vp))
    lamps.append((d, I))

# ---- Eigenbau ----
from scipy.ndimage import gaussian_filter
SMOOTH = (0.3/0.25, 1.2/0.5)                # Weichzeichnung: σ 0,3° vertikal (Grenze bleibt scharf), 1,2° horizontal
cd = gaussian_filter(np.load("cd.npy"), SMOOTH, mode="constant")   # (NV=145, NH=240) cd je 1000 lm
iv, ih = np.unravel_index(cd.argmax(), cd.shape)
own = dict(id="own", name="Eigenbau Facettenreflektor (200-W-COB)", group="Eigenbau",
           note="Simulation (Raytrace) Reflektor v14 (Bi-Funktion): Öffnung 130 × 80 mm, Brennweite 26 mm, Abblend- und Fernlicht gemeinsam optimiert, Facettenblock in der Mitte bündig, Schilderlicht-Streufacetten, ganz verchromt. Lichtstrom der LED einstellbar.",
           vehicle="bike", height=1.0, units=[0.0], Imax=float(cd.max()*3), vmax=float(VS[iv]),
           cdPerKlm=float(cd.max()), flux=3000, h0=float(HS[0]), dh=0.5, nh=len(HS), v0=float(VS[0]), dv=0.25, nv=len(VS))
lamps.append((own, cd))
          # Reihenfolge src_off: -6, -4.4, -3, -2, -1, 0.3
c = gaussian_filter(np.load("cd_hb.npy"), SMOOTH, mode="constant"); iv2, _ = np.unravel_index(c.argmax(), c.shape)
o2 = dict(own); o2.update(id="own_hb", name="Eigenbau – Fernlicht (Facettenblock 6 mm zurück)",
          note="Reflektor v14: Der mittlere Facettenblock (6 × 4 Facetten, Alu) fährt per Hubmagnet 6 mm nach hinten. LED und Kühlkörper bleiben fest. Seine Facetten sind so berechnet, dass sie bündig zum Abblendlicht beitragen und zurückgezogen Licht bis etwa +6° über den Horizont bringen (Raytrace).",
          cdPerKlm=float(c.max()), Imax=float(c.max()*3), vmax=float(VS[iv2]))
lamps.append((o2, c))

src = "Näherung aus Herstellerangabe (lx auf 10 m) und Lichtbild-Foto, keine Messdaten"
add("m99mini", "Supernova M99 Mini Pure (Abblendlicht, 150 lx)", "Fahrrad", src + ". 450 lm, 5,2 W.",
    cutoff_lamp(vmax=-1.0, wh=13, nh=2.4, p=1.8, side=0.12, wside=40), 15000, -1.0)
hb = cutoff_lamp(vmax=-1.0, wh=13, nh=2.4, p=1.8, side=0.12, wside=40) + 1.2*np.exp(-(HH**2/(2*5**2) + (VV+0.3)**2/(2*2.0**2)))
add("m99pro_hb", "Supernova M99 Mini Pro (Fernlicht, 270 lx)", "Fahrrad", src + ". Abblend- plus Fernlicht, ca. 1200 lm.",
    hb, 27000, -0.3)
add("iqxl", "B&M IQ-XL (300 lx)", "Fahrrad", src + ". Extrem breite Ausleuchtung.",
    cutoff_lamp(vmax=-1.0, wh=16, nh=2.6, p=1.7, side=0.15, wside=45), 30000, -1.0)
add("iqx", "B&M IQ-X E (150 lx)", "Fahrrad", src + ". Breit, seitliche Abstrahlung.",
    cutoff_lamp(vmax=-1.2, wh=11, nh=2.2, p=2.0, side=0.12, wside=40), 15000, -1.2)
add("iqxs", "B&M IQ-XS (80 lx)", "Fahrrad", src + ".",
    cutoff_lamp(vmax=-1.2, wh=10, nh=2.0, p=2.0, side=0.10, wside=35), 8000, -1.2)
add("eyc", "B&M Eyc (50 lx)", "Fahrrad", src + ". Typischer Nabendynamo-Scheinwerfer.",
    cutoff_lamp(vmax=-1.4, wh=8, nh=2.0, p=2.2, side=0.08, wside=30), 5000, -1.4)
add("dopp", "B&M Dopp (35 lx)", "Fahrrad", src + ". Kleine Linsenoptik, schmal.",
    cutoff_lamp(vmax=-1.5, wh=6, nh=2.0, p=2.3, side=0.05, wside=25), 3500, -1.5)
add("stvzo_min", "StVZO-Minimum (10 lx, 6 V/3 W-Klasse)", "Fahrrad",
    "Näherung an die Mindestwerte der TA 23 (HV ≥ 10 lx, Zone über 3,4° ≤ 2 lx).",
    cutoff_lamp(vmax=-1.5, wh=7, nh=2.0, p=2.2, side=0.05, wside=25, glare=0.01), 1500, -1.5)
add("torch", "Akku-Rundstrahler ohne HD-Grenze (ca. 1000 lm)", "Fahrrad",
    "Typische Lampe ohne Zulassung: rotationssymmetrischer Spot mit Hof – blendet den Gegenverkehr.",
    round_lamp(sig=5.0, spill=0.06, sspill=18.0), 8000, 0.0)
add("moped", "Moped/Roller Abblendlicht (ECE, symmetrisch)", "Kraftrad",
    "Typische Werte, Näherung. Symmetrische Hell-Dunkel-Grenze.",
    cutoff_lamp(vmax=-1.0, wh=12, nh=2.0, p=2.0, side=0.10, wside=35), 10000, -1.0, veh="moped", height=0.85)
add("h7lb", "Pkw H7-Halogen Abblendlicht (ECE, asymmetrisch)", "Pkw",
    "Typische Werte je Scheinwerfer, Näherung. Zwei Scheinwerfer, 0,65 m hoch, 1,4 m Abstand.",
    cutoff_lamp(vmax=-1.0, wh=11, nh=1.8, p=2.0, side=0.12, wside=40, glare=0.004, cut=car_cut, hoff=2.0, kick=0.25),
    20000, -1.0, veh="car", height=0.65, units=(-0.7, 0.7))
add("ledlb", "Pkw LED-Abblendlicht (ECE, asymmetrisch)", "Pkw",
    "Typische Werte je Scheinwerfer, Näherung. Breiter und homogener als Halogen.",
    cutoff_lamp(vmax=-0.8, wh=15, nh=2.4, p=1.9, side=0.15, wside=45, glare=0.003, cut=car_cut, hoff=2.0, kick=0.3),
    40000, -0.8, veh="car", height=0.65, units=(-0.7, 0.7))
hbcar = cutoff_lamp(vmax=-1.0, wh=11, nh=1.8, p=2.0, side=0.12, wside=40, cut=car_cut, hoff=2.0, kick=0.25)*0.3 \
      + np.exp(-(HH**2/(2*4.0**2) + VV**2/(2*1.8**2))) + 0.15*np.exp(-(HH**2/(2*12**2) + VV**2/(2*4**2)))
add("h7hb", "Pkw H7-Halogen Fernlicht", "Pkw",
    "ECE verlangt ≥ 40 500 cd je Scheinwerfer; hier 75 000 cd angenommen. Zwei Scheinwerfer.",
    hbcar, 75000, 0.0, veh="car", height=0.65, units=(-0.7, 0.7))

out = []
for d, I in lamps:
    d["data"] = enc(I); out.append(d)
json.dump({"generated": "2026-12-15", "lamps": out}, open("lamps.json", "w"), separators=(",", ":"), ensure_ascii=False)
import os; print(len(out), "Lampen,", os.path.getsize("lamps.json")//1024, "KB")

"""Wärmebilanz: Alu-Kühlkörper (LED) und ASA-Reflektor (absorbiertes Licht).
Freie Konvektion: Bar-Cohen & Rohsenow (senkrechte Plattenkanäle, symmetrisch beheizt).
Fahrtwind: laminare Platte, Faktor 0.6 für Bypass/Einlauf. Strahlung auf Hüllfläche.
"""
import numpy as np, json, trimesh
from config import *
import evaluate
from geom import V

SIG = 5.67e-8
T_AMB = 25.0
ETA_RAD = 0.35          # Anteil der el. Leistung als Licht (weiße High-Power-COB, Annahme)
K_ASA, K_AL = 0.17, 200.0

def air(Tf):
    T = Tf + 273.15
    nu = 1.57e-5*(T/300)**1.75; k = 0.0263*(T/300)**0.85; Pr = 0.71
    return nu, k, nu/Pr, Pr, 1/T

def h_channel(S, L, dT):
    nu, k, a, Pr, beta = air(T_AMB + dT/2)
    Ra = 9.81*beta*dT*S**3/(nu*a); El = Ra*S/L
    Nu = (576/El**2 + 2.873/El**0.5)**-0.5
    return Nu*k/S

def h_rad(Ts, eps):
    T1, T2 = Ts + 273.15, T_AMB + 273.15
    return eps*SIG*(T1**2 + T2**2)*(T1 + T2)

def h_wind(v, L, Tf=50):
    nu, k, a, Pr, _ = air(Tf)
    Re = v*L/nu
    return 0.6*0.664*Re**0.5*Pr**(1/3)*k/L

def fin_eta(h, k, t, Lf):
    m = np.sqrt(2*h/(k*t)); return np.tanh(m*Lf)/(m*Lf)

def heatsink_G(h_conv, hs_area, env_area, dT):
    eta = fin_eta(h_conv, K_AL, HS_FIN_T*1e-3, HS_FIN_H*1e-3)
    return (h_conv*hs_area*eta + h_rad(T_AMB + dT, 0.85)*env_area)

def main():
    z = np.load("kuehlkoerper_alu.npz"); hs = trimesh.Trimesh(z["v"], z["f"], process=False)
    A_hs = hs.area*1e-6                                  # alle Flächen
    A_bottom = hs.area_faces[hs.face_normals[:, 2] < -0.9].sum()*1e-6   # Unterseite (liegt auf)
    A_wet = A_hs - A_bottom
    ext = hs.extents*1e-3
    A_env = ext[0]*ext[1] + 2*(ext[0] + ext[1])*ext[2]
    out = {"Kühlkörper benetzte Fläche [cm²]": round(A_wet*1e4), "Hüllfläche (Strahlung) [cm²]": round(A_env*1e4)}
    dT = 50.0       # Kühlkörper 75 °C bei 25 °C Umgebung -> Platine ~80 °C
    hc = h_channel(HS_FIN_GAP*1e-3, HS_FIN_H*1e-3, dT)
    G = heatsink_G(hc, A_wet, A_env, dT)
    rows = [("Stand (freie Konvektion + Strahlung)", hc, G*dT)]
    for kmh in (15, 25, 50, 100):
        hw = h_wind(kmh/3.6, ext[1]); Gw = heatsink_G(hw, A_wet, A_env, dT)
        rows.append((f"Fahrtwind {kmh} km/h", hw, Gw*dT))
    out["Kühlkörper"] = [{"Fall": r[0], "h [W/m²K]": round(r[1], 1), "Q bei ΔT=50 K [W]": round(r[2]),
                          "max. P_el [W]": round(r[2]/(1-ETA_RAD))} for r in rows]
    # ---------------- Reflektor: absorbiertes Licht ----------------
    d = evaluate.load(); d.relief = relief_boxes()
    h, st = d.trace(2_000_000, seed=21)
    nf = d.nx*d.nz
    exitf = h[:nf].sum((1, 2))                       # pro Facette ausgetretener Anteil (nach 1 Reflexion ~ rho)
    inc = exitf/d.rho
    # Facettenfläche
    areas = np.zeros(nf)
    for iz in range(d.nz):
        for ix in range(d.nx):
            xs = np.linspace(-d.R+ix*d.dx, -d.R+(ix+1)*d.dx, 61); zs = np.linspace(-d.R+iz*d.dz, -d.R+(iz+1)*d.dz, 61)
            X, Z = np.meshgrid(xs, zs, indexing="ij"); m = (X**2+Z**2 <= d.R**2)
            Y = d.Y(X, np.minimum(Z, -1e-6)); gy, gx = np.gradient(Y, xs, axis=0), np.gradient(Y, zs, axis=1)
            dA = np.sqrt(1 + gy**2 + gx**2)*(xs[1]-xs[0])*(zs[1]-zs[0])
            areas[iz*d.nx+ix] = (dA*m).sum()*1e-6
    A_refl = areas.sum()
    absorbed_frac = st["refl_loss"] + st["wall"]      # alles, was im Reflektorkörper hängen bleibt (rho=0.85)
    hits = st["refl_loss"]/(1-d.rho)
    refl = []
    pitch = FIN_T + FIN_GAP
    for name, rho in (("Alu bedampft (ρ≈0.85)", 0.85), ("Chromspray (ρ≈0.65)", 0.65)):
        fr = hits*(1-rho) + st["wall"]
        qpk = np.max(inc/np.maximum(areas, 1e-9)*(1-rho))      # W/m² je W Licht
        for P_el in (30, 60, 100, 200):
            P_opt = ETA_RAD*P_el
            Q = fr*P_opt
            res = {}
            for case, hconv in (("Stand", None), ("25 km/h", h_wind(25/3.6, 0.06))):
                # iterativ: h hängt von dT ab
                dTs = 30.0
                for _ in range(20):
                    hb = (h_channel(FIN_GAP*1e-3, 0.06, max(dTs, 1)) if hconv is None else hconv)
                    eta = fin_eta(hb, K_ASA, FIN_T*1e-3, FIN_H*1e-3)
                    heff = hb*(FIN_GAP/pitch + eta*2*FIN_H/pitch) + h_rad(T_AMB + dTs, 0.9)
                    q_pk = qpk*P_opt
                    dTs_new = q_pk/heff
                    dTs = 0.5*dTs + 0.5*dTs_new
                dT_wall = q_pk*(SHELL_T*0.8e-3)/K_ASA
                res[case] = round(T_AMB + dTs + dT_wall)
            refl.append({"Spiegel": name, "P_el [W]": P_el, "Licht absorbiert [W]": round(Q, 1),
                         "Hotspot Innenfläche Stand [°C]": res["Stand"], "bei 25 km/h [°C]": res["25 km/h"]})
    out["Reflektor"] = refl
    out["Reflektorfläche [cm²]"] = round(A_refl*1e4)
    out["Annahmen"] = f"T_amb {T_AMB} °C, {int(ETA_RAD*100)} % der el. Leistung als Licht, ASA k=0.17 W/mK, Alu k=200, ε=0.85 (eloxiert schwarz)"
    json.dump(out, open("thermal.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()

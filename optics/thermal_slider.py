"""Wärmepfad LED -> Kühlkörperbasis: festgeschraubt (v8) gegen Cu-Schlitten (v9).
Spreizwiderstand nach Lee/Song/Au (1995), Ersatzradien flächengleich. Grob, aber für den Vergleich gut."""
import numpy as np
def R_spread(As, Ap, t, k, h):
    a, b = np.sqrt(As/np.pi), np.sqrt(Ap/np.pi); eps, tau, Bi = a/b, t/b, h*b/k
    lam = np.pi + 1/(np.sqrt(np.pi)*eps); phi = (np.tanh(lam*tau) + lam/Bi)/(1 + lam/Bi*np.tanh(lam*tau))
    psi = eps*tau/np.sqrt(np.pi) + (1 - eps)*phi/np.sqrt(np.pi)
    return psi/(np.sqrt(np.pi)*k*a)
TIM = lambda A, d, k=3.0: d/(k*A)
A_led, A_sl, A_hs = 33.5e-3*27.8e-3, 46e-3*30e-3, 0.155*0.080
k_al, k_cu = 167.0, 390.0
for lab, Rsa in (("Stand (freie Konvektion)", 1.1), ("Fahrt 25 km/h", 0.30)):
    h = 1/(Rsa*A_hs)
    fixed = TIM(A_led, 50e-6) + R_spread(A_led, A_hs, 6e-3, k_al, h)
    base13 = R_spread(A_sl, A_hs, 13e-3, k_al, h)
    cu = R_spread(A_led, A_sl, 8e-3, k_cu, 1/(TIM(A_sl, 75e-6)*A_sl + base13*A_sl))   # Cu-Block auf "weicher" Unterlage
    for d in (50e-6, 100e-6):
        sl = TIM(A_led, 50e-6) + cu + TIM(A_sl, d) + base13
        print(f"{lab}: fest {fixed*1000:.0f} mK/W | Schlitten (Gleitfuge {d*1e6:.0f} µm) {sl*1000:.0f} mK/W | Mehr-Erwärmung bei 130 W: {(sl - fixed)*130:+.1f} K, bei 35 W: {(sl - fixed)*35:+.1f} K")

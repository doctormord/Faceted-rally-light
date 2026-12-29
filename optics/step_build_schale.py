"""Geteilte Lampe (Einteiler mit Blech): Die Reflektorschale ist selbst die Matrize, Frontrahmen mit Balken und Scheibensitz ist ein eigenes Teil.
Teile Lampe: schale, frontrahmen, klemmrahmen, scheibe. Werkzeug: auflage (ersetzt beim Formen den Kühlkörper als Stütze oben), niederhalter, stempel.
Front liegt VOR mm weiter vorn als bei v15b, sonst bliebe unten kein Material für den Rahmen. Kühlkörper, LED, Schraubenlagen unverändert.
Aufruf: python3 step_build_schale.py [L] [W]   (L = Lampe, W = Werkzeug)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
os.environ.setdefault('OUT', os.path.join(ROOT, 'cad/variante_geteilt/step'))
from step_build_pressblech import *
import step_build_pressblech as PB

VOR = 2.5                      # Front weiter nach vorn
FUGE = 0.05                    # Rahmen liegt außen hart auf dem Flansch (Rechenspalt)
BLECH_S, FREI = 4.7, 0.35      # so weit reicht der Blechrand unter den Rahmen; dort ist der Rahmen freigestellt, damit er nicht auf dem Blech aufsitzt
NUT_B, NUT_T = 3.2, 1.85       # Nut im Rahmen für Rundschnur 2,5 mm, rund 24 % Pressung
NUT_S, NUT_O = 6.8, GROOVE_C   # Nutmitte neben der Spiegelkante; oben schwenkt sie auf die Nut zum Kühlkörper ein, damit sich beide Schnüre treffen
XA, ZA, ZO = 100.0, 112.0, 14.0   # Rechengebiet der Trennfläche; ZO = Oberkante Klemmrand
RAND_NH = 0.25                 # Luft Stempel im Niederhalter
Y_ST = 86.0                    # Oberkante Stempel
Y_NH = 52.0                    # Vorderkante Niederhalter

def flansch():
    x, z, Y = BF.feld(d, g=g, ext=38.0, flansch=True); log('Feld mit Klemmrand'); return Feld(x, z, Y)
S_FEIN, STUFE = 4.0, 0.10      # bis 4 mm neben der Spiegelkante gilt das genaue Feld, weiter außen der glatte Klemmrand, 0,1 mm tiefer
def glatt(r, h=2.0):              # Klemmrand als grobe, glatte Fläche
    a = np.arange(-XA - 6, XA + 6.1, .5); b = np.arange(-ZA - 6, 36.1, .5); X, Z = np.meshgrid(a, b, indexing='ij')
    G = Feld(a, b, BF.flansch_hoehe(d, X, Z) + r - STUFE); return G, G.flaeche(0, -XA - 1, XA + 1, -ZA - 1, 31.0, h)
def D_innen(y1, zo): return fuse([S.ell_cyl(R + S_FEIN, RZ + S_FEIN, -60, y1).intersect(box(-XA, XA, -61, y1 + 1, -ZA, 0.0)), box(-R - S_FEIN, R + S_FEIN, -60, y1, -.01, zo)])
def ueber_innen(F, r, y1=70.0, zo=6.0): return teil(D_innen(y1, zo), F.flaeche(r, -R - 6, R + 6, -RZ - 6, zo + 1, .4), True)
def ueber_aussen(r, y1=70.0): return teil(box(-XA, XA, -60, y1, -ZA, 30.0), glatt(r)[1], True)
FL_D = 8.0                       # Dicke des Schalenflansches außen, nach innen 45° dicker (ohne Stützen druckbar)
def flanschkoerper():
    """Voller Ring neben der Spiegelkante, gibt Schale und Rahmen Material an den Schrauben (oberhalb z = -4 schon vorhanden)"""
    a = np.arange(-XA - 6, XA + 6.1, .5); b = np.arange(-ZA - 6, 36.1, .5); X, Zg = np.meshgrid(a, b, indexing='ij'); Zm = np.minimum(Zg, 0)
    q = np.maximum(np.hypot(X/R, Zm/RZ), 1.0); s_ = np.clip(np.hypot(X, Zm)*(1 - 1/q), 0, S.FRONT_W); G = Feld(a, b, BF.flansch_hoehe(d, X, Zg) - STUFE - FL_D - (S.FRONT_W - s_))
    ring = S.D_slab(R + S.FRONT_W, RZ + S.FRONT_W, -30, S.yF - 6, -4.1).cut(S.ell_cyl(R - .5, RZ - .5, -40, 80))
    return ring.intersect(teil(box(-XA, XA, -60, 70, -ZA, 30.0), G.flaeche(0, -XA - 1, XA + 1, -ZA - 1, 31.0, 2.0), True))
def schrauben(F):                                # untere sechs Frontschrauben gehen durch den Rahmen in die Schale
    sp = glatt(SITZ)[0].spline(0); return [(x, z, float(sp(x, z)[0, 0])) for x, z in S.fpos if z < -5]
def roh():
    """Einteiler mit VOR mm längerer Front, Kavität noch voll (sie entsteht erst durch die Trennfläche)"""
    sp0 = 40.0; S.yF += VOR; S.FRONT_T += VOR; S.FRONT_CLOSE += VOR
    klotz = lambda *a: [box(-1, 1, 10, 12, -20, -18)]
    S.cav_cells, S.strip_cells = (lambda y_cap, need: (klotz(), 0.0)), klotz; S.y_max = max(S.y_max, sp0)
    _, _, fest = S.build_reflector(); fest = fuse([fest, flanschkoerper()]); log('Rohkörper mit verlängerter Front und Flansch', len(fest.Solids())); return fest
def rillengrund():
    """Grund der Schneidrille: Rundung neben der Spiegelkante ohne Facettenstufen, RILLE_T unter dem Blechsitz"""
    a = np.arange(-XA - 6, XA + 6.1, .5); b = np.arange(-ZA - 6, 36.1, .5); X, Z = np.meshgrid(a, b, indexing='ij'); Zm = np.minimum(Z, 0); q = np.maximum(np.hypot(X/R, Zm/RZ), .75); xc, zc = X/q, Zm/q
    t = np.clip(np.hypot(X, Zm)*(1 - 1/q), 0, BF.L_FL); Y = BF.flansch_hoehe(d, X, Z) + np.hypot(xc, zc)/(2*d.f)*(t - t*t/(2*BF.L_FL) - BF.L_FL/2); return Feld(a, b, Y + SITZ - RILLE_T).flaeche(0, -XA - 1, XA + 1, -ZA - 1, 31.0, 2.0)
def bau_schale(fest, F):
    s = fest.cut(ueber_aussen(SITZ).cut(D_innen(75, 40.0))); log('außen', len(s.Solids())); s = s.cut(ueber_innen(F, SITZ)).cut(box(-R - 6, R + 6, 20, 75, 5.0, 40)); log('Schale getrennt', len(s.Solids()))
    L = schnittlinie(); s = s.cut(band(L[1:-1], -.1, RILLE_B - .1, 0, 60).intersect(teil(box(-XA, XA, -60, 70, -ZA, 30.0), rillengrund(), True))); log('Schneidrille', len(s.Solids()))
    return s.cut(fuse([q for x, z, y in schrauben(F) for q in (ycyl(x, z, y - INSERT_L, y + 3, INSERT_D), ycyl(x, z, y - 10, y, 3.4))]))      # hinter der Mutter 3,5 mm Freiraum für die Schraubenspitze
def nutlinie(n=161):
    """Mittellinie der Dichtnut (x, z): Halbellipse im Abstand NUT_S, in den obersten 16 mm auf NUT_O einschwenkend, dann senkrecht bis zum Kühlkörper"""
    t = np.linspace(np.pi, 2*np.pi, n); x, z = R*np.cos(t), RZ*np.sin(t); nx, nz = x/R**2, z/RZ**2; h = np.hypot(nx, nz); u = np.clip((-2.0 - z)/14.0, 0, 1); a = NUT_O + (NUT_S - NUT_O)*u*u*(3 - 2*u)
    P = np.c_[x + a*nx/h, z + a*nz/h]; o = ZP + .5; return np.r_[[[P[0, 0], o]], P, [[P[-1, 0], o]]]
def band(L, ia, ib, y0, y1):      # Streifen zwischen zwei Parallelen der Linie als Prisma längs y
    d_ = np.gradient(L, axis=0); d_ /= np.hypot(*d_.T)[:, None]; N = np.c_[d_[:, 1], -d_[:, 0]]; A, B = L + ia*N, L + ib*N
    e = lambda Q: cq.Edge.makeSpline([V(a, y0, b) for a, b in Q[::2]]); w = cq.Wire.assembleEdges([e(A), cq.Edge.makeLine(V(A[-1, 0], y0, A[-1, 1]), V(B[-1, 0], y0, B[-1, 1])), e(B[::-1]), cq.Edge.makeLine(V(B[0, 0], y0, B[0, 1]), V(A[0, 0], y0, A[0, 1]))])
    return prism(w, (0, y1 - y0, 0))
def unter_aussen(r): return teil(box(-XA, XA, -60, 70, -ZA, 30.0), glatt(r)[1], False)
def bau_rahmen(fest, F):
    s = fest.intersect(ueber_aussen(SITZ + FUGE)); log('Rahmen getrennt', len(s.Solids()))
    s = s.cut(S.ell_cyl(R, RZ, -60, 70).intersect(box(-R - 1, R + 1, -60, 70, -RZ - 1, S.Z_CEIL))).cut(box(-R, R, -60, S.yF - S.FRONT_CLOSE, S.Z_CEIL - .01, ZP + 1))      # Öffnung unter dem Balken, Raum hinter dem Balken
    innen = fuse([S.ell_cyl(R + BLECH_S, RZ + BLECH_S, 0, 60).intersect(box(-XA, XA, -1, 61, -ZA, 0.0)), box(-R - BLECH_S, R + BLECH_S, 0, 60, -.01, ZP + .5)])
    s = s.cut(innen.intersect(unter_aussen(SITZ + FREI))); log('Blechrand freigestellt', len(s.Solids()))
    s = s.cut(band(nutlinie(), -NUT_B/2, NUT_B/2, 0, 60).intersect(unter_aussen(SITZ + FUGE + NUT_T))); log('Dichtnut', len(s.Solids()), f'Schnur {np.hypot(*np.diff(nutlinie(), axis=0).T).sum():.0f} mm (Draufsicht)')
    return s.cut(fuse([ycyl(x, z, y - 1, S.yF + 1, 3.4) for x, z, y in schrauben(F)]))
RILLE_B, RILLE_T = 0.6, 0.6      # Schneidrille in der Schale unter der Schnittlinie: führt die Klingenspitze, bleibt innerhalb der Dichtschnur
SCH_H, SCH_B = 10.0, 14.0      # Schneidschablone: Höhe der Führungswand, Ringbreite nach innen
def schnittlinie(n=161):
    """Blechrand (x, z): 4 mm neben der Spiegelkante, oben mit der Dichtnut auf 1,1 mm auslaufend, Ende bei z = -0,3"""
    t = np.linspace(np.pi, 2*np.pi, n)[1:-1]; x, z = R*np.cos(t), RZ*np.sin(t); nx, nz = x/R**2, z/RZ**2; h = np.hypot(nx, nz); u = np.clip((-2.0 - z)/14.0, 0, 1)
    m = np.minimum(S_FEIN - .02, NUT_O + (NUT_S - NUT_O)*u*u*(3 - 2*u) - NUT_B/2 - .4); P = np.c_[x + m*nx/h, z + m*nz/h]; P = P[P[:, 1] < -1.2]
    return np.r_[[[P[0, 0], -.3]], P, [[P[-1, 0], -.3]]]
def bau_schablone(F):
    """Sitzt formschlüssig im gepressten Blech, die Außenwand ist die Schnittkante samt Aussparung für den LED-Anschluss"""
    L = schnittlinie(); y0, y1 = -40.0, 60.0; a, b = L[0], L[-1]; q = [(b[0], -.3), (AUS[1], -.3), (AUS[1], AUS[2]), (AUS[0], AUS[2]), (AUS[0], -.3), (a[0], -.3)]
    w = cq.Wire.assembleEdges([cq.Edge.makeSpline([V(u, y0, v) for u, v in L[::2]])] + [cq.Edge.makeLine(V(c[0], y0, c[1]), V(e[0], y0, e[1])) for c, e in zip(q[:-1], q[1:])])
    voll = prism(w, (0, y1 - y0, 0)); loch = S.ell_cyl(R - SCH_B, RZ - SCH_B, y0 - 1, y1 + 1).intersect(box(-R, R, y0 - 2, y1 + 2, -RZ, -20.0))
    ring = teil(voll.cut(loch), glatt(SCH_H + STUFE, 2.0)[1], False); log('Schablone Ring', len(ring.Solids()))
    steg = box(-R + 6, R - 6, 0.0, 26.0, -54.0, -40.0).intersect(S.ell_cyl(R - 4, RZ - 4, -5, 40)); s = teil(fuse([ring, steg]), F.flaeche(STEMP, -R - 6, R + 6, -RZ - 6, 1.5, .4), True); log('Schablone', len(s.Solids())); return s
def bau_stempel(F):
    """Voller Stempel ohne Aussparung (die sitzt in der Schneidschablone), oben bis z = 0, damit überall Druck ankommt"""
    st = teil(D_prisma(-.1, -35, Y_ST), F.flaeche(STEMP, -R - 6, R + 6, -RZ - 6, 1.5, .4), True); return st.cut(fuse([ycyl(s*40, -20, Y_ST - INSERT_L, Y_ST + 1, INSERT_D) for s in (-1, 1)]))
def _teil(a):
    n, fn = a; F = flansch(); fest = cq.Shape.importBrep(fn); S.yF += 0 if S.FRONT_T > 9 else VOR
    if S.FRONT_T < 9: S.FRONT_T += VOR; S.FRONT_CLOSE += VOR
    ausgabe({n: dict(schale=bau_schale, frontrahmen=bau_rahmen)[n](fest, F)})
def bau_L():
    from concurrent.futures import ProcessPoolExecutor; import tempfile, multiprocessing as mp      # spawn: ein Fork nach OCC-Aufrufen hängt
    fn = os.path.join(tempfile.gettempdir(), f'_roh{os.getpid()}.brep'); roh().exportBrep(fn)
    with ProcessPoolExecutor(2, mp_context=mp.get_context('spawn')) as ex: list(ex.map(_teil, [('schale', fn), ('frontrahmen', fn)]))
    os.remove(fn); glas, klemm = S.build_front(); ausgabe(dict(scheibe=glas, klemmrahmen=klemm))
    F = flansch()
    for x, z, y in schrauben(F): log(f'Schraube x {x:.1f} z {z:.1f}: Rahmendicke {S.yF - y - FUGE:.1f} mm, Klemmlänge mit Klemmrahmen {S.yF + FR_T - y:.1f} mm')

def bau_W():
    F = flansch(); S6 = schrauben(F); loch = lambda y0, y1, D: fuse([ycyl(x, z, y0, y1, D) for x, z, _ in S6]); aussen = S.D_slab(R + S.FRONT_W, RZ + S.FRONT_W, -60, 150)
    aussen = fuse([aussen, box(-R - S.FRONT_W, R + S.FRONT_W, -60, 150, -1.0, ZO)])
    yR = S.yR; TX = 62.31497444751392; TY = -10.21928742508471; ox = (-50.0, 50.0); ya = float(glatt(SITZ)[0].spline(0)(75.0, 8.5)[0, 0])
    au = box(-R - S.FRONT_W, R + S.FRONT_W, yR, 60, ZP, ZO); au = au.cut(ueber_aussen(SITZ).cut(D_innen(75, 40.0))).cut(ueber_innen(F, SITZ, 70.0, ZO + 1)); au = au.cut(fuse([zcyl(s*TX, TY, ZP - 1, ZO + 1, 3.4) for s in (-1, 1)] + [zcyl(s*TX, TY, ZO - 4, ZO + 1, 6.5) for s in (-1, 1)]))
    au = au.cut(fuse([ycyl(s*75.0, 8.5, ya - INSERT_L, 60, INSERT_D) for s in (-1, 1)])); log('Auflage')
    ring = aussen.intersect(box(-XA, XA, -40, Y_NH, -ZA, ZO)).cut(D_prisma(RAND_NH, -60, 100)).cut(box(-R - RAND_NH, R + RAND_NH, -60, 100, -.1, ZO - 14 + .25))
    nh = fuse([ring.intersect(ueber_aussen(STEMP)).cut(D_innen(75, 40.0)), ring.intersect(ueber_innen(F, STEMP, 70.0, ZO + 1))]); nh = nh.cut(loch(-40, 100, 3.4)).cut(fuse([ycyl(s*75.0, 8.5, -40, 100, 3.4) for s in (-1, 1)])); log('Niederhalter')
    ausgabe(dict(auflage=au, niederhalter=nh, schneidschablone=bau_schablone(F), stempel=bau_stempel(F)))

if __name__ == '__main__':
    for k in (sys.argv[1:] or ['L', 'W']): {'L': bau_L, 'W': bau_W}[k]()

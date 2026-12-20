"""Gemeinsame Maße. Koordinaten: x rechts, y vorn (Strahl), z oben, Brennpunkt = Ursprung.
LED-Maße aus dem Produktfoto (Maßstab über 18 mm Lochabstand) – vor dem Druck nachmessen!
"""
# ---- LED (2833-6C6B-200) ---------------------------------------------------
SRC_OFF   = 0.3          # Vorderkante Chip-Array liegt 0.3 mm hinter dem Brennpunkt
ARRAY     = 8.2          # Kantenlänge Chip-Array (6 x 6 Chips)
EC_Y      = -SRC_OFF - ARRAY/2      # Emittermitte y = -4.4
EMIT_H    = 0.6          # Emitter (Damm/Phosphor) über Platinenvorderseite
BOARD_T   = 2.0          # Kupferkern-Platine
ZP        = EMIT_H + BOARD_T        # Platinenrückseite = Kühlkörperunterseite (z)
BOARD_X   = (-16.9, 16.6)           # in Einbaulage (Foto von unten gesehen -> x gespiegelt)
BOARD_YF, BOARD_YB = 8.2, 19.6      # Platine vor / hinter Emittermitte
HOLE_DX, HOLE_D = 9.0, 3.2          # Befestigungslöcher, auf der Emitterachse
DAM_OUT   = (12.3, 11.9)            # Keramik-/Dammrahmen außen (x, y)
DAM_IN    = 10.2
# Bauteile auf der Vorderseite (zeigen in den Reflektor!)
CONN_X, CONN_Y, CONN_H = (-15.6, -7.4), (-18.9, -12.6), 6.0      # JST-Stecker (y relativ Emittermitte)
PADS = [((6.4, 13.2), (-18.7, -13.0)), ((-4.0, 2.6), (-18.7, -13.0))]
PAD_H     = 1.5          # Lötzinn + flach angelötete Litze
SCREW_HEAD = (5.7, 1.65)            # ISO 7380 M3 Linsenkopf (D, h)

# Aussparungen im Reflektor (mit Spiel), auch als Lichtfalle im Raytracer
def relief_boxes(cl=0.5):
    b = []
    b.append((CONN_X[0]-cl, CONN_X[1]+cl, EC_Y+CONN_Y[0]-cl, EC_Y+CONN_Y[1]+cl, EMIT_H-CONN_H-0.6))
    for (x0, x1), (y0, y1) in PADS:
        b.append((x0-cl, x1+cl, EC_Y+y0-cl, EC_Y+y1+cl, EMIT_H-PAD_H-1.0))
    return b
POCKET = (BOARD_X[0]-0.5, BOARD_X[1]+0.5, EC_Y-BOARD_YB-0.5, EC_Y+BOARD_YF+0.5, EMIT_H-0.3)

# ---- Reflektorkörper (ASA-Druck) ------------------------------------------
SHELL_T   = 3.0          # Schale, axial gemessen
FIN_T     = 2.4          # Rippendicke (6 Linien à 0.4)
FIN_GAP   = 6.5          # Spaltweite ~ Optimum freie Konvektion (Bar-Cohen/Rohsenow, L~60 mm, dT 20-40 K)
FIN_H     = 16.0         # Rippenhöhe über der Schale
FIN_TOP_Z = -1.0         # Rippen enden hier -> Kanäle oben offen
FRAME_W   = 17.5         # Deckelrahmen um die Öffnung
FRAME_Z0  = ZP - 14.0        # Rahmenunterkante
FRONT_T   = 8.0          # Frontring/Frontlippe (Tiefe in y), trägt M3-Einschmelzmuttern 6 mm tief
FRONT_W   = 17.5
INSERT_D, INSERT_L = 4.5, 6.5   # M3 Einschmelzmutter (Ruthex M3x5.7 o.ä.)

# ---- Kühlkörper (Alu) --------------------------------------------------------
HS_BASE   = 15.0
HS_FIN_T  = 2.0
HS_FIN_GAP = 6.0
import os as _osf
HS_FIN_H  = float(_osf.environ.get("HS_FIN_H", 40.0))   # Rippenhöhe Kühlkörper (v15b-Satz: kürzer)

# ---- Fernlicht-Schlitten ------------------------------------------------------
# LED sitzt auf einem Kupferschlitten in einer Tasche unter dem Kühlkörper (innen, im dichten Raum).
# Kühlkörper fest auf dem Reflektor (statischer O-Ring). Betätigung: Schubstange Ø3 mit Stopfbuchse.
STROKE    = 6.0
SL_X, SL_Y0, SL_Y1, SL_T = 23.0, -25.0, 5.0, 8.0   # Schlitten: x ±23, y -25..5 (Abblendstellung), 8 mm dick
SL_CL     = 0.15         # Spiel Schlitten in der Tasche (seitlich/vorn/hinten)
STRIP_X   = (19.2, 30.5) # Federstahl-Halteleisten 1 mm unter dem Schlitten (x-Bereich je Seite)
STRIP_T   = 1.0
ROD_D, ROD_Z = 3.0, 4.5  # Schubstange Ø3 (Edelstahl), Achse ZP + 4.5
GROOVE_W, GROOVE_D, GROOVE_C = 3.2, 1.9, 3.1   # O-Ring-Schnur Ø2.5 (Silikon), Nutmitte 3.1 mm neben der Innenkante
SCREW_PITCH = 40.0       # Kühlkörperschrauben M3 ca. alle 40 mm, Lage per Mindestwand bestimmt
WALL_ASA, WALL_AL = 3.0, 1.5   # Mindestwand um Muttern im Druckteil / um Bohrungen im Alu
FRONT_CLOSE = 17.0       # vorderster Streifen der Deckelebene ist Reflektormaterial (Dichtring läuft dahinter)

# ---- Rastermaße (auf 5 mm gerundet) -------------------------------------------
REFL_DEPTH = 85.0        # Reflektorkörper Tiefe (y)
import os as _os0
REFL_H    = float(_os0.environ.get('REFL_H', 100.0))   # unter der Deckelebene; mit Frontlippe (15 mm) gesamt 115 mm (M1: 110)
HS_DEPTH  = 83.0         # Rückseite Lasche/Kühlkörper ab Front; Kühlkörper selbst 75 mm (endet hinter der 8-mm-Lippe)
import os as _os
TAB_X     = float(_os.environ.get("TAB_X", 42.5))   # Lasche hinten: Breite 85 mm (Block-Variante: 95 mm)

# ---- Frontscheibe ---------------------------------------------------------------
# Scheibe (PC 3 mm, hartbeschichtet + beidseitig entspiegelt) liegt auf Block in einer Stufe der Frontfläche,
# darunter Silikonschnur Ø2.5 in einer Nut. Klemmrahmen 2 mm Alu (gelasert) liegt auf der Frontfläche auf.
# Alle Konturen als Abstand zur D-förmigen Lichtöffnung (Halbellipse 130 x 80 + Oberkante z = 0).
GL_T      = 3.0          # Scheibendicke = Stufentiefe
GL_OFF    = 5.5          # Scheibenkontur
REC_OFF   = 6.0          # Stufenkontur (0.5 mm Spiel rundum, PC dehnt sich ~0.5 mm auf 130 mm bei 60 K)
FG_C, FG_W, FG_D = 2.6, 3.2, 1.9   # Dichtnut in der Auflage: Mitte, Breite, Tiefe (Schnur Ø2.5, ~24 % Verpressung)
FS_OFF, FS_PITCH = 11.75, 40.0      # Schrauben M3 (Einschmelzmutter wie oben) für den Klemmrahmen
FR_IN, FR_T = 3.0, 2.0
FR_OUT    = 17.5         # Klemmrahmen Außenkante = Frontring   # Klemmrahmen: Innenkante (überdeckt Scheibe 2.5 mm, schattet die Öffnung nicht ab), Dicke
LIP_H     = 15.0         # Frontlippe über der Deckelebene (bündig mit Oberseite Kühlkörper-Grundplatte)
VENT_X    = -12.0        # Druckausgleich M6x0.75 hinten im Kühlkörper (Gore PolyVent XS o.ä.)

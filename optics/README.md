# Facettenreflektor für 200-W-LED (2833-6C6B-200), Abblendlicht mit Keule

> Hinweis: Die Werte unten gehören zum Stand **v13** (CAD-Basis, `design.json`). Aktueller Optik-Stand ist v15b (Bi-Funktion mit verschiebbarem Facettenblock), siehe Haupt-README und `docs/handover.md`. CAD-Dateien liegen im Repo unter `cad/`; `build_parts.py` schreibt sie in diesen Ordner.

## Dateien
| Datei | Inhalt |
|---|---|
| `reflektor_koerper_druck.stl` | Reflektor (ASA), druckfertig: Rückseite aufs Bett, Spiegelfläche zeigt nach oben. Stützen nur unter den Rippenkanten (Tree/Organic), nie auf der Spiegelfläche |
| `reflektor_koerper_design.stl` | gleicher Körper in Designkoordinaten |
| `kuehlkoerper_alu_design.stl` | Alu-Kühlkörper (CNC), Rippen nach oben, Kontur = Deckelrahmen |
| `led_2833_200W_design.stl` | LED-Modell in Einbaulage (Platine, Damm, 6×6 Chips, Stecker, Pads, Schraubenköpfe) |
| `design.json` | Facettenwinkel (Gier/Nick je Facettenpaar) |
| `config.py` | alle Maße (LED, Rippen, Kühlkörper) – **LED-Maße sind aus dem Foto, nachmessen!** |
| `trace.c`, `geom.py`, `optimize.py`, `evaluate.py` | Raytracer und Optimierung |
| `build_parts.py`, `led_model.py` | CAD (manifold3d), inkl. Kollisions-/Spaltprüfung |
| `thermal.py`, `lichtbild.py`, `section2d.py` | Wärmebilanz, Lichtbild, Schnitt |

Ablauf: `gcc -O3 -o trace trace.c -lm; python3 optimize.py; python3 build_parts.py; python3 thermal.py`

## Koordinaten
x rechts, y vorn, z oben; Brennpunkt im Ursprung. Emitterfläche bei z = 0, Vorderkante Chip-Array 0,3 mm hinter dem Brennpunkt,
Platinenrückseite (= Kühlkörperunterseite) bei z = 2,6 mm (Platine 2,0 + Emitter 0,6 angenommen).
Befestigungslöcher der LED quer zur Fahrtrichtung, Stecker/Pads nach hinten.

## Optik (Simulation, 85 % Spiegelreflexion)
- Spitze 9100 cd je 1000 lm LED-Lichtstrom, bei −1,6° unter der Hell-Dunkel-Grenze
- 3000 lm: 27 kcd, 272 lx auf 10 m, 1 lx bis 165 m (senkrecht zum Strahl)
- 15000 lm: 136 kcd, 1360 lx auf 10 m, 1 lx bis 369 m
- Breite: 50 % bei ±6°, 10 % bei ±32°
- Grenze: 50 % → 1 % innerhalb 1°; über +1° kein Licht

## Wärme (ΔT Kühlkörper 50 K, 35 % der el. Leistung als Licht)
- Kühlkörper: Stand ≈ 35 W Wärme ≈ 54 W el.; 25 km/h ≈ 135 W; 50 km/h ≈ 180 W; 100 km/h ≈ 240 W
- ASA-Reflektor: Hotspot der Spiegelfläche (unter der LED) wird durch absorbiertes Licht heiß.
  Grenze 85 °C an der heißesten Stelle (1D-Abschätzung ohne Querwärmeleitung):
  Alu bedampft ~45 W el. im Stand / ~80 W bei 25 km/h; Chromspray ~20 W / ~35 W.
  Für 200 W muss der Reflektor aus Aluminium sein.

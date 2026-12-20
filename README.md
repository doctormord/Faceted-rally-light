# Faceted Rally Light

Eigenbau-Scheinwerfer mit **facettiertem Reflektor** (Prinzip wie Supernova M99) für eine **200-W-COB-LED**, mit Abblend- und Fernlicht aus **einer** LED: Für das Fernlicht fährt ein Facettenblock im Reflektor 6 mm zurück und verändert so das Lichtbild (Bi-Funktion ohne zweite LED, ohne Blende).

Dazu gehören ein eigener Raytracer mit Optimierer, CAD-Daten für den Druck und vier Browser-Werkzeuge, mit denen sich die gerechneten Lichtverteilungen ansehen, vergleichen und im Fahrbetrieb erleben lassen, bis hin zu einem Nacht-Rallye-Spiel.

![Lichtbild Abblend-/Fernlicht](docs/images/lichtbild.png)

## Stand auf einen Blick

| Bereich | Stand |
|---|---|
| Optik | **M1** (gewählt): Öffnung 170 × 85 mm, Facettenblock 10 × 5 fährt für das Fernlicht 6 mm zurück. Bei 116 W: Fernlicht 257 kcd, Abblendlicht 216 kcd, 14 % mehr Licht auf der Fläche als v15b (130 × 80 mm). Weitere gerechnete Varianten: v15b, W1s (200 × 90), M2/M3 |
| CAD | **M1 komplett** in `cad/m1/`: Reflektor, Kühlkörper, Facettenblock, Mechanik-Modul auf verschraubtem Taschendeckel (Hubmagnet, Führungsstäbe, Gleitlager), Stückliste, Montage. Kollisionen, Wandstärken, Montageweg und Dichtheit geprüft. Ältere Stände: v13 in `cad/stl/`, v14 als Archiv |
| Werkzeuge | Lichttest-Strecke, Reflektor-Simulation, Nachtrally (Spiel), Sound-Generator: alle lauffähig |
| Vergleich | Benchmark gegen Lazer Sentinel 7" Elite bei gleicher Leistung: `docs/benchmark_lazer.md` |
| Nächste Schritte | `docs/backlog.md`, Übergabe: `docs/handover.md`, Verlauf: `docs/history.md` |

## Optik (Simulation)

Raytracer mit 85 % Spiegelreflexion, Lambert-Strahler 8,2 × 8,2 mm (6 × 6 Chips), Brennweite 26 mm.

| M1 (170 × 85 mm, 16 × 8 Facetten) | je 1000 lm LED | bei 3000 lm | bei 6000 lm |
|---|---|---|---|
| Fernlicht Spitze | 21,1 kcd | 63,4 kcd | 127 kcd |
| Abblendlicht Spitze (unter der Hell-Dunkel-Grenze) | 17,8 kcd | 53,3 kcd | 107 kcd |
| 1 lx Reichweite Fernlicht (Paar, senkrecht) | | 356 m | 504 m |

Vorgänger v15b: Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten (spiegelsymmetrische Paare).

| v15b | je 1000 lm LED | bei 3000 lm | bei 6000 lm |
|---|---|---|---|
| Fernlicht Spitze | 18,5 kcd | 55,6 kcd | 111 kcd |
| Abblendlicht Spitze (unter der Hell-Dunkel-Grenze) | 13,4 kcd | 40,3 kcd | 81 kcd |
| 1 lx Reichweite Fernlicht (Paar, senkrecht) | | 333 m | 471 m |

Zum Vergleich ein H7-Fernlicht (Tabelle, Paar): 148 kcd, 1 lx bis 385 m. Ab etwa 2 × 4000 lm liegt das Eigenbau-Fernlicht über H7.

![Strahl](docs/images/beam.png)

**Realistisch erwarten:** Gedruckter, verchromter Reflektor statt 85 % Spiegel und idealer Facetten → etwa 55–75 % der simulierten Spitzenwerte. **Wärme** begrenzt die Leistung: Ein verchromter ASA-Reflektor verträgt nur etwa 20 W im Stand und 35 W bei 25 km/h, ein alu-bedampfter ASA-Reflektor etwa 45 bzw. 80 W (Hotspot unter der LED). Für 100–200 W braucht es einen Aluminium-Reflektor (`optics/thermal.py`).

## Repository

```
tools/
  rally-game/          Nachtrally: Rallye-Spiel mit den echten Lichtverteilungen (three.js), 9-Layer-Motor-DSP
  light-test-track/    Lichttest-Strecke: Lampen A/B im Vergleich, Falschfarben, Lux im Luftraum
  reflector-sim/       Reflektor mit Facettenblock interaktiv: Abblend/Fernlicht, Blockstellung, 3D-Lichtkegel
  sound-generator/     Rallye 9-Layer DSP Soundgenerator (Mixer, 4 Motoren, Turbo Surge/BOV)
optics/                Raytracer (trace.c), Geometrie, Optimierer, Auswertung, Lichtbild, Thermik, CAD-Erzeugung
  designs/archive/     ältere Facetten-Designs (v1 … v12, Parameterstudien)
  tables/              Lichtstärketabellen (cd je 1000 lm) der wichtigsten Stände
  logs/                Optimierer-Logs
cad/
  m1/                  aktueller Satz M1: STL, DXF, Prüfprotokoll, Stückliste, Montage (README)
  stl/                 ältere druckfertige / Design-STLs Stand v13 (Reflektor, Kühlkörper, LED-Modell, Scheibe, Rahmen, Schlitten)
  dxf/                 Laserzuschnitt Frontscheibe PC 3 mm, Klemmrahmen Alu 2 mm
  checks/              Stückliste Schrauben/Normteile, Prüfung Einschraubtiefen und Wandstärken
  alternative_blockverschiebung_v14/   erste Konstruktion mit verschiebbarem Facettenblock
  archive_v12/         ältere Reflektorstände
benchmark/             Vergleich gegen Lazer Sentinel 7" Elite (Modell aus Herstellerdaten), Kennzahlen Fläche/Reichweite
docs/                  history.md, handover.md, backlog.md, benchmark_lazer.md, Bilder
```

## Werkzeuge starten

Alle Werkzeuge sind einzelne HTML-Seiten und laden ihre Daten relativ. Sie brauchen einen lokalen Webserver (wegen `fetch`), three.js kommt vom CDN:

```bash
python3 -m http.server 8000
# dann im Browser:
#   http://localhost:8000/tools/rally-game/
#   http://localhost:8000/tools/light-test-track/
#   http://localhost:8000/tools/reflector-sim/
#   http://localhost:8000/tools/sound-generator/
```

| Lichttest-Strecke | Reflektor-Simulation |
|---|---|
| ![](docs/images/tool_lichttest_strecke.png) | ![](docs/images/tool_reflektor_sim.png) |

### Nachtrally

Wertungsprüfungen bei Nacht mit den im Raytracer gerechneten Lichtverteilungen: Wer die Kurve zu spät sieht, landet im Wald. Rallyeauto (Allrad, Fahrwerk mit Federung, Handbremse, sequenzielles Getriebe) oder Trabant 800 RS (Frontantrieb, 720 kg), Downhill-Bike, fünf Prüfungen, Nacht/Dämmerung, Regen/Schnee, Lampenwechsel während der Fahrt (L), Fernlicht (H). Motorsound aus dem 9-Layer-DSP im Audio-Thread, Menü „Motor & Sound“ mit Mixer. Grafik „Hoch“/„Mobil“, Touch- und Neigungssteuerung.

![Vorher/Nachher Grafik](docs/images/game_vorher_nachher.png)

| Dämmerung | Nacht |
|---|---|
| ![](docs/images/game_daemmerung.png) | ![](docs/images/game_nacht.png) |

## Optik rechnen

```bash
cd optics
gcc -O3 -o trace trace.c -lm
pip install numpy scipy matplotlib pillow trimesh manifold3d
# M1 neu rechnen: ./run_m.sh  (Öffnung 170 × 85, Bild-Caches ~1 GB beim ersten Lauf)
# Bi-Funktion optimieren (Stand v15b), ca. 2–5 min; Bild-Caches (*.npz, mehrere 100 MB) werden beim ersten Lauf erzeugt
RF=26 YMAX=45 SPF=0.05 SPW=20 GLW=20000 LAMB=0.05 BLOCKZ=2-6 BLOCKX=2-9 HSIG=7 HV0=0.8 HVS=1.8 \
  python3 optimize_bi2.py design_neu.json
# auswerten (Abblend- und Fernlicht, Blockzellen per BLOCKZ/BLOCKX)
BLOCKZ=2-6 BLOCKX=2-9 python3 evbi2.py design_neu.json
```

Öffnung und Facettenraster sind per Umgebungsvariable einstellbar (`RR` halbe Breite, `RRZ` Höhe in mm, `RNX`/`RNZ` Facetten); Standard ist 65/80/12/7. Details zu Raytracer, Koordinaten und CAD-Erzeugung: `optics/README.md`.

## Hardware

- LED: COB 2833-6C6B-200 (200 W, 6 × 6 Chips, Feld 8,2 mm), auf massivem Kupfer-Heatspreader, Lochabstand 18 mm
- Reflektor: ASA gedruckt, gefüllert, verchromt (Test); für hohe Leistung Aluminium
- Kühlkörper Alu CNC, Frontscheibe PC 3 mm hartbeschichtet, Klemmrahmen Alu 2 mm, Silikon-Rundschnur, Druckausgleich M6 × 0,75
- Stückliste und Prüfungen M1: `cad/m1/` (ältere Stände: `cad/checks/`)

### M1 (aktuell)

![M1 Ansichten](docs/images/m1_ansichten.png)

Stückliste, Anforderungen an den Hubmagneten, Montage und Justage: [`cad/m1/README.md`](cad/m1/README.md). Im Spiel (Abblend oben, Fernlicht unten):

![M1 im Spiel](docs/images/m1_spiel_abblend_fern.png)

Älterer Stand v13:

![Baugruppe](docs/images/baugruppe.png)

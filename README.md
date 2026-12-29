# Faceted Rally Light

Eigenbau-Scheinwerfer mit **facettiertem Reflektor** (Prinzip wie Supernova M99) für eine **200-W-COB-LED**, mit Abblend- und Fernlicht aus **einer** LED: Für das Fernlicht fährt ein Facettenblock im Reflektor 6 mm zurück und verändert so das Lichtbild (Bi-Funktion ohne zweite LED, ohne Blende).

Dazu gehören ein eigener Raytracer mit Optimierer, CAD-Daten für den Druck und vier Browser-Werkzeuge, mit denen sich die gerechneten Lichtverteilungen ansehen, vergleichen und im Fahrbetrieb erleben lassen, bis hin zu einem Nacht-Rallye-Spiel.

![Lichtbild Abblend-/Fernlicht](docs/images/lichtbild.png)

## Stand auf einen Blick

| Bereich | Stand |
|---|---|
| Optik | **v15b** (gewählt): Öffnung 130 × 80 mm, Facettenblock 8 × 5 fährt für das Fernlicht 6 mm zurück. Größere Öffnungen (W1s 200 × 90, M1 170 × 85) gerechnet: kaum mehr Reichweite, deutlich größer → verworfen |
| CAD | **v15b als STEP** in `cad/v15b/step/`: Reflektor mit flacher Tasche, Facettenblock, Kühlkörper (Rippen 25 mm), Spacer 10/20/35 mm, Deckel (Hubmagnet ab Spacer 35 oder Zugstange M3), Block als Schlitten auf zwei eingeklebten Stangen, Einbau von vorn, Baugruppen je Höhe, Stückliste, Schraubenlängen. Kollisionen, Hub und Dichtnuten geprüft |
| Werkzeuge | Lichttest-Strecke, Reflektor-Simulation, Nachtrally (Spiel), Sound-Generator: alle lauffähig |
| Vergleich | Benchmark gegen Lazer Sentinel 7" Elite bei gleicher Leistung: `docs/benchmark_lazer.md` |
| Nächste Schritte | `docs/backlog.md`, Übergabe: `docs/handover.md`, Verlauf: `docs/history.md` |

## Optik (Simulation)

Raytracer mit 85 % Spiegelreflexion, Lambert-Strahler 8,2 × 8,2 mm (6 × 6 Chips), Brennweite 26 mm.

Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten (spiegelsymmetrische Paare).

| v15b | je 1000 lm LED | bei 3000 lm | bei 6000 lm |
|---|---|---|---|
| Fernlicht Spitze | 18,5 kcd | 55,6 kcd | 111 kcd |
| Abblendlicht Spitze (unter der Hell-Dunkel-Grenze) | 13,4 kcd | 40,3 kcd | 81 kcd |
| 1 lx Reichweite Fernlicht (Paar, senkrecht) | | 333 m | 471 m |

Größere Öffnung M1 (170 × 85 mm) gerechnet: Fernlicht 21,1 kcd je 1000 lm, also nur 3–7 % mehr Reichweite bei 40 mm mehr Breite → verworfen.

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
  v15b/                aktueller Satz: STEP (Teile + Baugruppen), DXF, Prüfprotokoll, Stückliste
  v15b_fest/           Optik-Teststück ohne Block (STEP)
  archive_v15b_tiefe_tasche/  bisheriger v15b-Satz mit tiefer Tasche (STL)
  archive_m1/          verworfene Variante 170 × 85 mm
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
- Stückliste, Prüfungen und Druckanleitung: `cad/v15b/` (ältere Stände: `cad/checks/`, `cad/archive_m1/`)

### v15b (aktuell, Testdruck)

![v15b Ansichten](docs/images/v15b_ansichten.png)

Stückliste, Hubmagnet, Montage, Druckanleitung: [`cad/v15b/README.md`](cad/v15b/README.md). Reflektor-Simulation (Fernlicht, Schnitt):

![Reflektor-Simulation v15b](docs/images/tool_reflektor_sim_v15b.png)

Älterer Stand v13:

![Baugruppe](docs/images/baugruppe.png)

## Quellen und Lizenzen

Die beiden 3D-Fahrzeuge in Nachtrally stehen unter [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/):

- **Trabant:** This work is based on ["Trabant"](https://sketchfab.com/3d-models/trabant-b2506c44e3004c998ce656cd07527124) by [Declan McCulloch](https://sketchfab.com/DeclanMcCulloch) licensed under [CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/).
  Änderungen: Texturen in `tools/rally-game/models/cars_bundle.js` auf 1024 px verkleinert, Geometrie unverändert.
- **Subaru:** This work is based on ["Subaru Impreza 22B Super Drift Style"](https://sketchfab.com/3d-models/subaru-impreza-22b-super-drift-style-dd8db5a1d29848fdb60a3b252a27d74d) by [Goss_Bross](https://sketchfab.com/Adam_Bross) licensed under [CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/).
  Änderungen: Flächen gerundet, Radläufe rund, Textur ohne Logos neu gezeichnet; das unveränderte Modell liegt in `tools/rally-game/models/subaru/`.
- **Hände:** Handmodell „generic-hand“ aus [webxr-input-profiles](https://github.com/immersive-web/webxr-input-profiles), MIT, Copyright 2019 Amazon
- **Oberflächen und Abendhimmel der feinen Darstellung** (`tools/rally-game/fein_bundle.js`): alle CC0 von [Poly Haven](https://polyhaven.com), verkleinert übernommen aus [rainline](https://github.com/marginsystems/rainline). Fels „Cliff Side“ (James Ray Cock, Jenelle van Heerden, Dario Barresi), Boden „Coast Sand 01“ (Rob Tuytel), „Asphalt 04“, „Leafy Grass“, Himmel „Kloppenheim 06 (Pure Sky)“ (Greg Zaal, Jarod Guest)

Lizenztexte: `tools/rally-game/models/trabant/license.txt`, `tools/rally-game/models/subaru_fein/license.txt`.

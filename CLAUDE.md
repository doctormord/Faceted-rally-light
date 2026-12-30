# CLAUDE.md – Arbeitsanweisungen für dieses Repo

Lies zuerst `docs/handover.md` (aktueller Stand, offene Punkte) und `docs/backlog.md`. `docs/history.md` ist **append-only**: neue Einträge unten anhängen, nichts umschreiben.

## Zusammenarbeit
- Sprache: Deutsch. Der Nutzer ist Ingenieur, will Zahlen und ehrliche Einschätzungen.
- **Vor dem Abliefern funktional prüfen**, nicht nur Screenshots: Spiele mit echten Fahrmanövern (Beschleunigen, Bremsen, Kurve, Handbremse, Sprünge), CAD auf Dichtheit/Kollision, Optik mit dem Raytracer. Wurde mehrfach zu Recht kritisiert.
- Mechanik: einfache, robuste, bewährte Lösungen mit Normteilen; vorher durchdenken. Maße ganzzahlig, sinnvoll auf 5 mm gerundet.
- Commits: **keine** Attribution („Co-Authored-By“, „Generated with …“, Session-Links).
- Geschätzte oder modellierte Werte immer als solche kennzeichnen (z. B. Lazer-Modell aus Herstellerdaten, Raytrace mit 85 % Reflexion).

## Projektstruktur
- `tools/*/index.html`: einzelne HTML-Dateien, Daten relativ (`lamps.json`, `beams.*`). Start mit `python3 -m http.server` im Repo-Root.
- `tools/rally-game/index.html` enthält den 9-Layer-Motor-DSP und die Menü-Simulation **eingebettet** (klassisches `<script>` vor dem Modul). Die Quellen stehen zusätzlich in `tools/rally-game/src/` (`rally_dsp.js` = Klasse aus dem Soundgenerator, `engine_sim.js` = Demo-Fahrlogik). Bei Änderungen beides synchron halten.
- `tools/blechspiegel/`: Animation (`index.html`, `film.js`) und 3D-Ansicht (`ansicht.html`) zur geteilten Lampe. Die `*.json` sind aus dem CAD erzeugt: nach Änderungen an `cad/variante_geteilt/` die Skripte in `erzeugen/` neu laufen lassen.
- `optics/`: Skripte erwarten Dateien im Arbeitsordner (flach lassen). `design.json` = v13 (CAD-Basis). Große Bild-Caches `*.npz` sind nicht im Repo und werden beim ersten Optimierer-Lauf erzeugt (je Geometrie 0,3–1 GB).
- Lichtverteilungen fürs Spiel/die Lichttest-Strecke: `lamps.json`, Tabellen als Base64-Uint16 (normiert, × `cdPerKlm`·lm/1000 oder × `Imax`), Raster h −59,75…59,75° (0,5°), v −29,875…20° (0,25°).

## CAD (aktuell M1)
- `optics/build_m1.py` baut den kompletten Satz und prüft Kollisionen (beide Stellungen), Spalte, Wandstärken (Ring wird verbreitert, bis er das Bauteil verlässt) und Dichtheit (`check_seal.seal_check`). Ausgabe muss ohne „ZU DÜNN“/„UNDICHT“ sein. Danach `check_insert_m1.py` (Montageweg des Moduls).
- Koordinaten: x rechts, y vorn, z oben, Brennpunkt im Ursprung; ZP = 2,6 (Unterseite Kühlkörper).
- Dichtungen eigens prüfen: `check_seal` wertet berührende Flächen als dicht. Für jede Schnur/Flachdichtung prüfen, dass Nut geschlossen ist, Auflage vollständig und keine Öffnung außerhalb liegt (siehe Dichtring-Prüfung in `build_m1.py`).
- Montierbarkeit immer mitdenken: Teile müssen auf einem echten Weg einbaubar sein, nicht nur in der Endlage kollisionsfrei (v14 war es nicht).
- Konstanten für Mechanik oben in `build_m1.py`; Magnet-Hüllmaß `SOL`, Bohrbild `msx`.

## Prüfen im Headless-Browser (Playwright)
- three.js vom CDN ist in manchen Umgebungen gesperrt: Testkopie mit `sed 's#https://cdn.jsdelivr.net/npm/three@0.170.0/#/three/#g'` und lokalem three.js anlegen.
- Mit Software-GL (SwiftShader) rendert das Spiel nur 1–2 Bilder/s: für Standbilder die Zeichenschleife stoppen (`window.requestAnimationFrame = () => 0`) und gezielt `__game.renderAll()` aufrufen; für Physik `__game.stepCar(1/240, inp)` + `__game.vertical(1/60)` direkt aufrufen (ohne `vertical()` sind Physiktests ungültig).
- `window.__game` exportiert u. a. `V, GS, OPT, ENG, CAR, camera, scene, renderer, renderAll, stepCar, vertical, settleCar, WORLD()`.
- Zeichenaufrufe/Dreiecke: `renderer.info.autoReset = false; renderer.info.reset(); renderAll();`.

## Bekannte Fallen
- Lange Einzeiler: ein `//`-Kommentar mitten in der Zeile verschluckt den Rest (ist zweimal passiert, u. a. fehlte dadurch der ganze Waldboden). Kommentar ans Zeilenende oder eigene Zeile.
- Python-Patches mit exaktem Textersatz: vorher `count == 1` prüfen.
- Himmelskugel liegt knapp vor der Fernebene (`p.w*0.999995`), sonst wird sie bei 4,2 km Sichtweite (Steppe) abgeschnitten.
- Straßentextur: Albedo wurde auf den alten Stand kalibriert (`WORLD.roadK`), damit Lampenvergleiche gleich hell bleiben. Bei neuer Straßentextur nachmessen.
- Fahrzeugprofil (Rallye/Trabant) skaliert Federn, Dämpfer, Stabis und Trägheiten mit der Masse; Motorwahl setzt Drehzahlband, Leistung und Antrieb.

## Optik-Parameter (optimize_bi2.py)
`RF` Brennweite, `YMAX` Gier-Bereich, `BLOCKZ`/`BLOCKX` Blockzellen, `HSIG`/`HV0`/`HVS` Fernlicht-Ziel (Breite σ, Lage, vertikale Breite), `GLW` Blendgewicht, `SPF`/`SPW` Seitenlicht, `LAMB` Stufenstrafe, `RR`/`RRZ`/`RNX`/`RNZ` Öffnung und Raster.

- CAD ab v15b: STEP über `optics/step_build_v15b_step.py` (CadQuery). Prüfen mit `optics/step_check_v15b_step.py`; Dichtnut, Spalte, Öffnung und Rückseite mit `optics/step_check_dicht.py` (gültiger Körper heißt nicht richtige Form; Reflektor **und** Einteiler ansehen). Die Dichtnut zum Kühlkörper gehört in den Reflektor, der Kühlkörper bleibt unten plan. STEP-Export immer wieder einlesen und Körperzahl/Volumen vergleichen (Versatzkurven vorher als B-Spline, sonst kommen Schalen statt Körper zurück).

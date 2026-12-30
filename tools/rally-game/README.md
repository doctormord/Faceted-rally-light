# Nachtrally

Rallye-Spiel bei Nacht mit den im Raytracer gerechneten Lichtverteilungen (`lamps.json`). Eine Datei (`index.html`), three.js 0.170 vom CDN.

- Fahrzeuge: Rallyeauto (Allrad, 1420 kg) / Trabant 800 RS (Frontantrieb, 720 kg, bei Motorwahl „Trabant“), Downhill-Bike
- Prüfungen: WP1 Schwarzwald, WP2 Kammweg, WP3 Kehren, WP4 Steppe, WP5 Bergrennen, WP6 Seeserpentinen, WP7 Weinküste, WP8 Gipfelstraße, WP9 Felsenpass, zwei Bike-Trails; Tageszeiten von Abendrot bis Nacht und wechselndes Wetter mit Regen, Schnee und Gewitter
- Tasten: ←→ lenken, ↑ Gas, ↓ Bremse/rückwärts, Leer Handbremse, H Fernlicht, L Lampe, C Kamera (Fahrersicht mit Lenkrad), T Tageszeit, N Wetter (unten eingeblendet, mit Umschalt jeweils rückwärts), G Handschaltung (E hoch, Q runter), F freie Kamera, B Lichttest (das Auto steht fest, die Leiste zeigt nur Tasten, die dort wirken), V Meterskala, P Foto, O Mondlicht und Kameraabstand, R zurücksetzen, M Musik, Esc Menü
- Motorsound (Menü, Prüfung): 4 Motoren, Turbo Surge/BOV, Hörposition, Leistung, ALS, 9-Kanal-Mixer, Simulationstaster
- Grafik „Niedrig“, „Mittel“ (auf Touch-Geräten voreingestellt), „Hoch“ (am Rechner mit Umgebungsschatten und Dunst in halber Auflösung, Objekt `VOR`)
- Autopilot (Menü, Bild): fährt gewählte Prüfungen allein, macht Fotos und führt ein Bildraten-Protokoll
- `verdeckt_bundle.js`: welche Baumgruppen vom Fahrbild aus nie zu sehen sind (`src/verdeckt_backen.cjs`, `src/verdeckt_packen.py`); nach Änderungen an Strecke oder Bäumen neu erzeugen
- `szene_bundle.js` (Strecken, Bauten; gebaut mit `src/szene_bauen.py`) und `klang_bundle.js` (Geräusche, Besatzung; `src/klang_bauen.py`). Die Quelldaten stammen aus der Unreal-Fassung und liegen nicht im Repo.
- `pflanzen_bundle.js`, `pflanzen_pass_bundle.js`: Pflanzen von WP 7 und WP 9 (gebaut mit `src/pflanzen_bauen.py <Ordner> kueste|pass` aus den Zweigkarten der Unreal-Fassung, selbst erzeugt)
- `fein_bundle.js`: Oberflächen und Abendhimmel für alle Autoprüfungen (gebaut mit `src/fein_bauen.py` aus CC0-Vorlagen, 2,2 MB)
- `musik_dsp.js`: Spannungswert aus Tempo und Risiko für die mitgehende Musik, reines Rechnen ohne Browser
- `musik/`: nicht im Repo. Musik ist „Argent“ von thodd (https://thodd.itch.io/argent). Reihenfolge: Warm Waves, Poolside, Powder, It's 5 PM, Come Sit With Me, als `argent_1.mp3` bis `argent_5.mp3`. Bei Doppelklick (`file://`) zählen stattdessen die Originaldateien unter ihrem Originalnamen (`MUS.TITEL`), dort ohne Tiefpass, weil der Browser den Weg durch Web Audio sperrt. Ohne die Dateien läuft das Spiel ohne Musik

`src/rally_dsp.js` (Motor-DSP aus dem Soundgenerator) und `src/engine_sim.js` (Demo-Fahrlogik fürs Sound-Menü) sind in `index.html` eingebettet; bei Änderungen beide Stellen pflegen.

## Starten

`index.html` per Doppelklick öffnen startet das Spiel, aber ohne Stimmen: Der Browser sperrt bei `file://` das Nachladen von `ansage/*.json`. Mit `python3 -m http.server` im Ordner geht alles. Internet wird für three.js vom CDN gebraucht.

## ZIP zum Spielen

`html/bau.sh` baut eine ZIP, die entpackt per Doppelklick vollständig läuft, ohne Internet und ohne Server: three.js steckt als gewöhnliches Skript darin, die Stimmen liegen als Skripte bereit (`html/start.js` lädt sie nach). Rund 30 MB, ohne Musik: Die fünf Titel von [Argent](https://thodd.itch.io/argent) lädt man selbst und legt sie unverändert in `musik/`. Das Spiel erkennt sie am Namen und zeigt im Menü unter „Ton“, welche fehlen (`html/MUSIK.txt`).

## Android-App

`android/bau.sh` packt das Spiel samt three.js in eine APK (mit Musik rund 51 MB, ab Android 8, Vollbild, ohne Internet-Recht). Kein Android Studio nötig, die Aufrufzeile steht im Skript. Der Signaturschlüssel liegt nicht im Repo; Updates brauchen immer denselben.

## 3D-Fahrzeugmodelle
- `models/cars_bundle.js`: Beide 3D-Modelle (Subaru Impreza 22B & Trabant) als GLB-Bundle, damit das Spiel weiterhin direkt per Doppelklick auf `index.html` (ohne lokalen Webserver) funktioniert.
- `models/subaru_fein/` & `models/trabant/`: Die Modelle als Einzeldateien (werden automatisch als Fallback geladen, falls `cars_bundle.js` entfernt wird).
- `models/subaru/`: Der Subaru im ursprünglichen Zustand. Daraus macht `models/werkzeug/subaru_fein.py` das feinere Modell, `models/werkzeug/buendel.py` packt es ins Bundle.

## Änderungen v7/v8
- Rücklichter: Die Lampengläser der Modelle leuchten selbst (Maske aus der roten Modelltextur), dadurch passt die Form aus jedem Blickwinkel; Rückfahrlicht ebenso auf dem weißen Glas (Subaru). Die Glow-Sprites sitzen jetzt auf der gemessenen Glasmitte.
- Dunst: Der Lichtkegel im Dunst wird über die Schattenkarte des Scheinwerfers verdeckt (Bäume, Böschungen, Zuschauer werfen Schatten in den Dunst; nur bei Grafik „Hoch“).
- Subaru ohne Logos: Bogen, Sterne, Schriftzug und Grill-Emblem in der Textur übermalt (blau), Geometrie unverändert.
- Modelltexturen laden auch dort, wo `fetch` auf `blob:` gesperrt ist (z. B. als Claude-Artifact).

## Quellen und Lizenzen

Die beiden 3D-Fahrzeuge in Nachtrally stehen unter [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/):

- **Trabant:** This work is based on ["Trabant"](https://sketchfab.com/3d-models/trabant-b2506c44e3004c998ce656cd07527124) by [Declan McCulloch](https://sketchfab.com/DeclanMcCulloch) licensed under [CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/).
  Änderungen: Texturen in `models/cars_bundle.js` auf 1024 px verkleinert, eigene Räder, Scheinwerfereinsätze und Scheiben im Spiel, übrige Geometrie unverändert.
- **Subaru:** This work is based on ["Subaru Impreza 22B Super Drift Style"](https://sketchfab.com/3d-models/subaru-impreza-22b-super-drift-style-dd8db5a1d29848fdb60a3b252a27d74d) by [Goss_Bross](https://sketchfab.com/Adam_Bross) licensed under [CC-BY-4.0](http://creativecommons.org/licenses/by/4.0/).
  Änderungen: Flächen gerundet, Radläufe rund, Textur ohne Logos neu gezeichnet, eigene Räder, Lampen und Anbauteile.
- **Hände:** Handmodell „generic-hand“ aus [webxr-input-profiles](https://github.com/immersive-web/webxr-input-profiles), MIT, Copyright 2019 Amazon
- **Oberflächen und Abendhimmel der feinen Darstellung** (`fein_bundle.js`): alle CC0 von [Poly Haven](https://polyhaven.com), verkleinert übernommen aus [rainline](https://github.com/marginsystems/rainline). Fels „Cliff Side“ (James Ray Cock, Jenelle van Heerden, Dario Barresi), Boden „Coast Sand 01“ (Rob Tuytel), „Asphalt 04“, „Leafy Grass“, Himmel „Kloppenheim 06 (Pure Sky)“ (Greg Zaal, Jarod Guest)

Lizenztexte: `models/trabant/license.txt`, `models/subaru/license.txt`.

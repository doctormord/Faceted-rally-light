# Nachtrally

Rallye-Spiel bei Nacht mit den im Raytracer gerechneten Lichtverteilungen (`lamps.json`). Eine Datei (`index.html`), three.js 0.170 vom CDN.

- Fahrzeuge: Rallyeauto (Allrad, 1420 kg) / Trabant 800 RS (Frontantrieb, 720 kg, bei Motorwahl „Trabant“), Downhill-Bike
- Prüfungen: WP1–3 Wald, WP4 Steppe, zwei Bike-Trails; Nacht/Dämmerung, Klar/Regen/Schnee
- Tasten: ←→ lenken, ↑ Gas, ↓ Bremse/rückwärts, Leer Handbremse, H Fernlicht, L Lampe wechseln, C Kamera, R zurücksetzen, M Musik, Esc Menü
- Menü „Motor & Sound“: 4 Motoren, Turbo Surge/BOV, Hörposition, Leistung, ALS, 9-Kanal-Mixer, Simulationstaster
- Grafik „Hoch“/„Mobil“ (Mobil ist auf Touch-Geräten voreingestellt)

`src/rally_dsp.js` (Motor-DSP aus dem Soundgenerator) und `src/engine_sim.js` (Demo-Fahrlogik fürs Sound-Menü) sind in `index.html` eingebettet; bei Änderungen beide Stellen pflegen.

## Starten

`index.html` per Doppelklick öffnen genügt (Lichtverteilungen und Trabant liegen als `lamps.js` bzw. `models/trabant.js` daneben). Internet wird für three.js vom CDN gebraucht.

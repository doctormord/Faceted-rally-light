# Backlog

Priorität von oben nach unten. Erledigtes in `history.md` eintragen und hier streichen.

## Optik
- [ ] Zwei Leistungsstufen (wie Lazer E-Boost) mit der Blockumschaltung kombinieren; Leistung je Stellung festlegen.
- [ ] Reflexionsgrad und Formfehler realistisch ansetzen (60–75 %, Facettenunschärfe) und die Tabellen fürs Spiel entsprechend als „real“ zusätzlich ablegen.

## CAD
- [ ] Hubmagnet konkret auswählen (Anforderungen `cad/v15b/README.md`), Bohrbild im Deckel ggf. anpassen (`msx`).
- [ ] Ansteuerung bistabiler Magnet: Impuls-Schaltung (H-Brücke oder Relais-Umpolung) am Fernlicht-Schalter.
- [ ] **Testdruck v15b** auswerten (`cad/v15b/README.md`): Passung Block/Öffnung (0,2 mm), Einschieben des Moduls, Presssitz der Stäbe, Bund-Anschlag (Überhang in der Tasche), Dichtheit, Facettenoberfläche vor dem Füllern.
- [ ] Nach dem Testdruck: Spalt/Presssitz ggf. an Drucker anpassen (`CL`, Pressbohrung in `build_m1.py`).
- [ ] **Blechspiegel** (`cad/variante_geteilt/`): Blechdicke festlegen, Werkzeug drucken, Probepressung auf Falten, Rückfederung und Glanz ansehen, Schnitt an der Schablone testen, Dichtheit mit Wasser prüfen.
- [ ] Reflektorwerkstoff nach Zielleistung (Wärmebilanz `optics/thermal.py`).

## Messen
- [ ] Prototyp vermessen: Luxmeter in 25 m, Raster ±20° h / −3…+3° v, Lichtstärke = E · d²; Bodenpunkte 10/25/50 m Mitte und ±4 m; Leistungsaufnahme messen. Gleiches für Lazer, falls verfügbar.
- [ ] Messwerte als Tabelle in `lamps.json` (Spiel, Lichttest-Strecke) übernehmen.
- [ ] Lichtausbeute der COB bei 23 W, 60 W, 116 W messen (Annahme bisher ~105–120 lm/W).

## Werkzeuge
- [ ] Nachtrally auf dem Handy testen (Grafik „Mobil“): Bildrate; bei Bedarf weiter reduzieren.
- [ ] Lazer Sentinel 7" Elite (Boost/Low) als Lampe in Spiel und Lichttest-Strecke (Modell, gekennzeichnet).
- [ ] Spiel: Fichtenzweige ganz nah an der Kamera wirken grob; Zuschauer einfache Figuren.
- [ ] Spiel: Trabant eigene, kleinere Karosserie.
- [ ] Spiel: Lenkbalken-Empfindlichkeit/Kennlinie nach Fahrgefühl am Handy anpassen (`TS` in index.html).
- [ ] Spiel: Schaltknall-Lautstärke/-Häufigkeit nach Nutzer-Höreindruck feinjustieren (`ENG.bang.gain`, `renderBang`).

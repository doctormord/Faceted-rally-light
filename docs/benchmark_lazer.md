# Benchmark: Eigenbau v15 gegen Lazer Sentinel 7" Elite

Skripte: `benchmark/bench.py`, `benchmark/bench2.py`, `benchmark/cmp_w.py`.

## Herstellerdaten Lazer Sentinel 7" Elite (5000 K)

| | Boost | Low / E-Mark |
|---|---|---|
| Lichtstrom roh | 10 248 lm | 2 049 lm |
| davon im Sichtfeld (Herstellerangabe) | 6 380 lm | 1 276 lm |
| Leistung | 116 W | 23 W |
| Isolux 0,25 / 0,5 / 1 / 3 lx | 1233 / 872 / 616 / 356 m | 551 / 390 / 276 / 159 m |
| Streuung | 65° horizontal × 18° vertikal | |
| Zulassung | nicht zugelassen | ECE R149 Ref. 12,5 |

24 LEDs, bedampfte Spot- und Breitreflektoren: mittlere LED-Reihen für die Weite, obere und untere für die 65°-Breite. Quellen: lazerlamps.com (Produktseite Sentinel 7" Elite), valostore.de.

Aus der 1-lx-Weite: Spitze ≈ 616² ≈ **380 kcd je Lampe** (Boost), ≈ 76 kcd (Low). Ref. 12,5 entspräche höchstens ~54 kcd; die Isolux-Angaben im Low-Modus passen dazu nicht ganz.

**Modell.** Keine Lichtstärketabelle veröffentlicht. Kombi-Modell aus zwei Gauß-Keulen: Spot + Breit, so gelöst, dass Spitze und Lichtstrom im Sichtfeld exakt stimmen; Breitkeule 65° × 18° volle Breite bei 10 %. Die Spotbreite ist eine Annahme (σ = 2/3/4°); bei σ = 3°: Spot 361 kcd + Breit 18 kcd.

## Fairer Vergleich bei gleicher elektrischer Leistung (je Lampe, Einbauhöhe 0,62 m)

Eigenbau: Lichtausbeute der COB nicht gemessen, angesetzt 95–120 lm/W (Annahme 35 % el. → Licht). Raytrace mit 85 % Reflexion.

**116 W**

| | v15b Fernlicht (11–14 klm) | Lazer Boost |
|---|---|---|
| Spitze | 204–258 kcd | 378 kcd |
| 1 lx bis | 452–508 m | 615 m |
| Straße ±4 m, Fläche ≥ 3 lx | 204–234 m² | 182–186 m² |
| Korridor ±12 m, Fläche ≥ 10 lx | 70–94 m² | 60–68 m² |
| Lichtstrom auf Straße und Rand (±12 m) | 3800–4800 lm | 3200–3300 lm |
| Anteil über dem Horizont | 33 % | 37 % |

**23 W**

| | v15b Fernlicht | v15b Abblendlicht | Lazer Low |
|---|---|---|---|
| Spitze | 45–55 kcd | 37 kcd | 76 kcd |
| 1 lx bis | 211–235 m | 193 m | 275 m |
| Korridor ±12 m, Fläche ≥ 10 lx | 13–16 m² | 32 m² | 4–5 m² |
| Lichtstrom auf Straße und Rand | 830–1030 lm | 1790 lm | 640–660 lm |
| Anteil über dem Horizont | 33 % | 0 % | 37 % |

**Lichtstärke je Paar in kcd bei −0,5° (v15b mit 2 × 6000 lm)**

| Seitenwinkel | 0° | 5° | 10° | 15° | 20° | 30° |
|---|---|---|---|---|---|---|
| v15b Fernlicht | 215 | 139 | 33 | 8 | 11 | 1,3 |
| H7 Fernlicht | 139 | 89 | 37 | 21 | 10 | 2,4 |
| Lazer Boost (σ 3°) | 751 | 215 | 32 | 23 | 15 | 5,2 |

## Bewertung

- **Lazer vorn**: pro Watt 1,5–1,8× Spitze, 20–35 % mehr Reichweite; mehr Seitenlicht bei 15–30° (eigene Breitreflektoren). Ursache Spitze: viele kleine Chips (~1–2 mm) mit hoher Leuchtdichte in kleinen Einzelreflektoren → kleines Quellbild, Spot ~6–8°. Unser 8,2-mm-Feld erzeugt je Facette ein 6–18° großes Bild; mit diesem Chip liegt die Fernlicht-Breite bei 12° (50 %).
- **Eigenbau vorn**: 15–45 % mehr Licht auf der Fahrbahnfläche, bei 23 W dreimal so große Fläche ≥ 10 lx; echtes Abblendlicht mit Grenze (Lazer Low ist gedimmtes Fernlicht). Umschaltbares Lichtbild statt nur Leistungsstufe.
- **Realistisch**: gedruckt und verchromt etwa 55–75 % der simulierten Spitze. Wärme begrenzt verchromtes ASA auf ~20–35 W → im Bereich des Lazer-Low-Modus, wo der Eigenbau auf der Fläche klar besser ist.
- Engerer Fernlicht-Hotspot im bestehenden Reflektor (v15c, σ 4° statt 7°): Fernlicht am Horizont +24 %, bei −1° +12 %, aber Abblend-Seitenlicht bei ±30° halbiert (0,87 → 0,38 kcd bei 3000 lm) → nicht übernommen.

## Varianten breite, flache Öffnung (W1, W2)

Ergebnis folgt (siehe unten, angehängt nach Abschluss der Rechnung).

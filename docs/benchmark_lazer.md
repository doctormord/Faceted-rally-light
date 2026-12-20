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

## Varianten breite, flache Öffnung (W1, W2, W1s, W2s)

Gerechnet nach den Vorschlägen aus dem Lazer-Vergleich, Bi-Funktion (Block 6 mm zurück) bleibt. Alle: Brennweite 26 mm, Öffnung Halbellipse **200 × 90 mm** (statt 130 × 80), 18 × 8 Facetten, Raytrace 3 Mio. Strahlen je Stellung, 85 % Reflexion.

| Variante | Block | Fernlicht-Ziel | Seitenlicht-Gewicht |
|---|---|---|---|
| v15b | 8 × 5 Zellen mittig (74 % Lichtstrom) | σ 7° | SPF 0,05 / SPW 20 |
| W1 | 10 × 5 mittig nahe LED (72 %), ~111 × 56 mm | σ 7° | SPF 0,05 / SPW 20 |
| W2 | untere, LED-ferne Reihen über die volle Breite (41 %) | σ 5° | SPF 0,05 / SPW 20 |
| **W1s** | wie W1 | σ 7° | SPF 0,12 / SPW 60 |
| W2s | wie W2 | σ 5° | SPF 0,12 / SPW 60 |

**Je Lampe bei 116 W (12 180 lm, 105 lm/W angesetzt)**

| | v15b | W1 | W2 | **W1s** | W2s | Lazer Boost |
|---|---|---|---|---|---|---|
| Fernlicht Spitze | 245 kcd | 327 | 309 | **286** | 273 | 378 |
| Fernlicht 1 lx bis | 495 m | 572 | 556 | **534** | 523 | 615 |
| Abblendlicht Spitze | 187 kcd | 262 | 288 | **240** | 227 | – |
| Fernlicht Korridor ±12 m ≥ 3 lx | 220 m² | 233 | 224 | **250** | 225 | 185 |
| Abblend Korridor ±12 m ≥ 3 lx | 203 m² | 212 | 208 | **234** | 220 | – |
| Fernlicht Licht auf Straße und Rand | 4230 lm | 4830 | 6550 | **4640** | 6430 | 3250 |
| Fernlicht Anteil über dem Horizont | 33 % | 32 % | 18 % | **31 %** | 19 % | 37 % |

**Seitenlicht und Blendung (kcd bei 3000 lm, wie `evbi2.py`)**

| | v15b | W1 | W2 | **W1s** | W2s |
|---|---|---|---|---|---|
| Abblend Seite ±30° (−5°) | 0,88 | 0,09 | 0,12 | **1,36** | 0,92 |
| Abblend Seite ±20° (−3°) | 3,57 | 0,93 | 1,52 | **3,28** | 3,29 |
| Fern Seite ±30° (−2°) | 0,64 | 0,10 | 0,05 | **1,18** | 0,43 |
| Abblend nutzbar | 56,5 % | 68,0 % | 65,2 % | **64,0 %** | 57,2 % |
| Blendpunkt (0,68° / −4,4°) | 0,10 | 0,07 | 0,04 | **0,06** | 0,05 |
| Max. über +3,4° | 0,29 | 0,15 | 0,12 | **0,38** | 0,21 |

**Fernlicht je Lampe bei 116 W, kcd bei −0,5°**

| Seitenwinkel | 0° | 5° | 10° | 15° | 20° | 30° |
|---|---|---|---|---|---|---|
| v15b | 234 | 145 | 31 | 7,7 | 11 | 1,2 |
| **W1s** | 230 | 162 | 39 | 7,6 | 15 | 4,0 |
| Lazer Boost (Modell σ 3°) | 376 | 107 | 16 | 11 | 7,7 | 2,6 |

### Ergebnis

- **W1s ist die beste Variante**: gegenüber v15b Abblend nutzbar 56,5 → 64 %, Fernlicht-Spitze +17 %, Abblend-Spitze +28 %, Fläche ≥ 3 lx +14–15 %, Seitenlicht ±30° +55 % (Abblend) bzw. +84 % (Fern), weniger Blendung am Blendpunkt. Nur Abblend ±20° −8 %, Maximum über +3,4° etwas höher (0,38 kcd bei 3000 lm; gegen Regelwerk prüfen, falls relevant).
- Gegenüber Lazer Boost bei gleicher Leistung: Spitze 76 %, Reichweite 87 %, aber 35 % mehr Fläche ≥ 3 lx, 43 % mehr Licht auf Straße und Rand, mehr Lichtstärke bei 5/10/20/30°.
- Ohne höhere Seitenlicht-Gewichtung (W1, W2) bündelt die breite Öffnung zu stark: Seitenlicht fast weg. Die Gewichtung ist bei größerer Öffnung zwingend.
- **„Spot aus LED-fernen Facetten“ als feste Vorgabe (W2) bestätigt sich nicht**: weniger Spitze und weniger Seitenlicht als bei freier Zuordnung (W1s). W2 legt im Fernlicht mehr Licht auf die Straße (53 %) und weniger in die Bäume (19 % über dem Horizont); der Nutzer will mit dem Fernlicht aber auch Bäume oben ausleuchten.
- Preis der breiten Öffnung: Lampe 200 mm statt 130 mm breit, Reflektor bis 70 mm tief statt 36 mm (Paraboloid f 26 bis zur Öffnungskante); Block ~111 × 56 mm. Zum Vergleich Lazer: 178 × 166 × 81 mm.

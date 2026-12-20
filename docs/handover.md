# Handover

Stand: 2026-12-20. Zum Weitermachen: dieses Dokument, dann `backlog.md`. Arbeitsregeln in `../CLAUDE.md`.

## Wo das Projekt steht

**Optik.** Aktueller Stand ist **v15b** (`optics/design_v15b.json`): Bi-Funktion, Brennweite 26 mm, Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten. Block 8 × 5 Zellen (iz 2–6, ix 2–9), fährt für das Fernlicht 6 mm zurück. Raytrace: Fernlicht 18,5 kcd je 1000 lm, Abblendlicht 13,4 kcd je 1000 lm mit scharfer Grenze. Tabellen in `optics/tables/cd_v15b*.npy` und in den `lamps.json` der Werkzeuge (`own15`, `own15_hb`).

**CAD.** Der druckfertige Satz in `cad/stl/` gehört zu **v13** (`optics/design.json`), Fernlicht dort noch über den verschiebbaren LED-Kupferschlitten mit Schubstange. Für Bi-Funktion mit Block gibt es nur die erste Konstruktion v14 mit Hubmagnet (`cad/alternative_blockverschiebung_v14/`). **Ein CAD-Satz für v15b fehlt.** Der Block wäre 87 mm breit; neu prüfen auf Dichtheit und Kollisionen (`optics/build_parts.py` enthält Kollisions- und Spaltprüfung).

**Wärme.** Begrenzender Punkt ist der Reflektor-Hotspot unter der LED: verchromtes ASA ~20 W (Stand) / ~35 W (25 km/h), alu-bedampftes ASA ~45 / ~80 W. Darüber Aluminium-Reflektor. Kühlkörper allein trägt ~54 W im Stand bis ~240 W bei 100 km/h. Annahme 35 % der el. Leistung als Licht (~105 lm/W, nicht gemessen).

**Werkzeuge.** Alle vier laufen (`python3 -m http.server`, dann `tools/<name>/`):
- `rally-game`: Nachtrally, zuletzt Grafik-Überarbeitung, 9-Layer-Motorsound, Trabant-Profil. Leistung nur in Dreiecken/Zeichenaufrufen gemessen, **nicht auf einem echten Handy** – Rückmeldung des Nutzers steht aus.
- `light-test-track`, `reflector-sim`: Stand v14 in der Auswahl bzw. Simulation; v15 ist nur im Spiel eingepflegt.
- `sound-generator`: Original des Nutzers, unverändert.

**Benchmark.** Lazer Sentinel 7" Elite: `docs/benchmark_lazer.md`, Skripte in `benchmark/`. Lazer-Werte sind ein Modell aus Herstellerdaten (Spitze, Lichtstrom, Streuwinkel sicher; Feinverteilung angenommen).

## Neueste Ergebnisse: breite, flache Öffnung

**W1s** (`optics/design_w1s.json`) ist der beste gerechnete Stand: Öffnung 200 × 90 mm (`RR=100 RRZ=90 RNX=18 RNZ=8`), Block 10 × 5 mittig (`BLOCKZ=3-7 BLOCKX=4-13`, 72 % Lichtstrom), `HSIG=7`, Seitenlicht `SPF=0.12 SPW=60`. Gegenüber v15b mehr Spitze, mehr Seitenlicht, mehr Fläche. Tabellen `optics/tables/cd_w1s_lo/hi.npy`, Vergleich in `benchmark_lazer.md`. Aufruf: `optics/run_ws.sh`. Noch **nicht** im Spiel und in den Werkzeugen eingepflegt, noch kein CAD.

Bild-Caches für die neue Geometrie (`base_v5_100_90_f26_y45_n18x8.npz` ~1 GB und Block-Caches) sind nicht im Repo; der erste Lauf erzeugt sie (~10 min).

## Offene Entscheidungen beim Nutzer
- Wird W1s (200 × 90 mm, tiefer) statt v15b (130 × 80 mm) konstruiert? Baugröße gegen Lichtgewinn abwägen.
- Reflektormaterial für die Zielleistung (ASA verchromt / alu-bedampft / Aluminium).
- Lazer als Lampe ins Spiel und in die Lichttest-Strecke aufnehmen (angeboten).

## Wie prüfen
- Optik: `BLOCKZ=… BLOCKX=… python3 evbi2.py design.json` (Abblend nutzbar %, Blendpunkt, Seitenlicht, Profil Abblend/Fern); faire Kennzahlen mit `benchmark/bench2.py` bzw. `benchmark/cmp_w.py`.
- Spiel: siehe `CLAUDE.md`, Abschnitt Playwright. Physik-Regression: Beschleunigung, Bremsen, Kurven, Handbremse, Lastwechsel für Rallyeauto und Trabant.

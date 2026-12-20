# Handover

Stand: 2026-12-20. Zum Weitermachen: dieses Dokument, dann `backlog.md`. Arbeitsregeln in `../CLAUDE.md`.

## Wo das Projekt steht

**Optik.** Aktueller Stand ist **v15b** (`optics/design_v15b.json`): Bi-Funktion, Brennweite 26 mm, Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten. Block 8 × 5 Zellen (iz 2–6, ix 2–9), fährt für das Fernlicht 6 mm zurück. Raytrace: Fernlicht 18,5 kcd je 1000 lm, Abblendlicht 13,4 kcd je 1000 lm mit scharfer Grenze. Tabellen in `optics/tables/cd_v15b*.npy` und in den `lamps.json` der Werkzeuge (`own15`, `own15_hb`).

**Gewählte Variante M1.** Öffnung 170 × 85 mm (`optics/design_m1.json`, Aufruf `optics/run_m.sh`), 16 × 8 Facetten, Block 10 × 5 mittig (`BLOCKZ=3-7 BLOCKX=3-12`), Reflektortiefe 110 mm. Tabellen `optics/tables/cd_m1_lo/hi.npy`, in Spiel und Lichttest-Strecke als `own_m1`/`own_m1_hb`.

**CAD.** **Kompletter Satz für M1 in `cad/m1/`** (Stückliste, Magnet-Anforderungen, Montage/Justage, alle Prüfungen bestanden). Erzeugt mit `optics/build_m1.py`, Ansichten `make_views_m1.py`, Montageprüfung `check_insert_m1.py`. Kern: Tasche hinten mit verschraubtem Deckel, auf dem die Mechanik (Stäbe, Hubmagnet, Block) als Modul sitzt. `cad/stl/` ist der alte v13-Stand (LED-Schlitten), `cad/alternative_blockverschiebung_v14/` ist nicht montierbar (Bund > Öffnung) und nur noch Archiv.

**Wärme.** Begrenzender Punkt ist der Reflektor-Hotspot unter der LED: verchromtes ASA ~20 W (Stand) / ~35 W (25 km/h), alu-bedampftes ASA ~45 / ~80 W. Darüber Aluminium-Reflektor. Kühlkörper allein trägt ~54 W im Stand bis ~240 W bei 100 km/h. Annahme 35 % der el. Leistung als Licht (~105 lm/W, nicht gemessen).

**Werkzeuge.** Alle vier laufen (`python3 -m http.server`, dann `tools/<name>/`):
- `rally-game`: Nachtrally, zuletzt Grafik-Überarbeitung, 9-Layer-Motorsound, Trabant-Profil. Leistung nur in Dreiecken/Zeichenaufrufen gemessen, **nicht auf einem echten Handy** – Rückmeldung des Nutzers steht aus.
- `light-test-track`: M1 ist Standard (Lampe A), v14 auswählbar. `reflector-sim`: noch Stand v14.
- `sound-generator`: Original des Nutzers, unverändert.

**Benchmark.** Lazer Sentinel 7" Elite: `docs/benchmark_lazer.md`, Skripte in `benchmark/`. Lazer-Werte sind ein Modell aus Herstellerdaten (Spitze, Lichtstrom, Streuwinkel sicher; Feinverteilung angenommen).

## Neueste Ergebnisse: breite, flache Öffnung

**W1s** (`optics/design_w1s.json`) ist der beste gerechnete Stand: Öffnung 200 × 90 mm (`RR=100 RRZ=90 RNX=18 RNZ=8`), Block 10 × 5 mittig (`BLOCKZ=3-7 BLOCKX=4-13`, 72 % Lichtstrom), `HSIG=7`, Seitenlicht `SPF=0.12 SPW=60`. Gegenüber v15b mehr Spitze, mehr Seitenlicht, mehr Fläche. Tabellen `optics/tables/cd_w1s_lo/hi.npy`, Vergleich in `benchmark_lazer.md`. Aufruf: `optics/run_ws.sh`. Noch **nicht** im Spiel und in den Werkzeugen eingepflegt, noch kein CAD.

Bild-Caches für die neue Geometrie (`base_v5_100_90_f26_y45_n18x8.npz` ~1 GB und Block-Caches) sind nicht im Repo; der erste Lauf erzeugt sie (~10 min).

## Offene Entscheidungen beim Nutzer
- Konkreter Hubmagnet (bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm, Haltekraft ≥ 10–15 N).
- Reflektor-/Blockmaterial für die Zielleistung: verchromtes ASA nur ~20–35 W Dauer; darüber Block aus Alu bzw. Alu-Reflektor.
- M1 behalten oder M3 (mehr Reichweite, weniger Seitenlicht) – Mechanik identisch.
- Lazer als Lampe ins Spiel und in die Lichttest-Strecke aufnehmen (angeboten).

## Wie prüfen
- CAD M1: `cd optics; DESIGN=design_m1.json REFL_H=110 TAB_X=72.5 SCREW_KEEPOUT="-57,-88,57,32" OUT=m1 python3 build_m1.py export` (Kollisionen, Spalte, Wandstärken, Dichtheit; muss ohne „ZU DÜNN“/„UNDICHT“ durchlaufen, ~5 min), danach `OUT=m1 python3 check_insert_m1.py`.
- Optik: `BLOCKZ=… BLOCKX=… python3 evbi2.py design.json` (Abblend nutzbar %, Blendpunkt, Seitenlicht, Profil Abblend/Fern); faire Kennzahlen mit `benchmark/bench2.py` bzw. `benchmark/cmp_w.py`.
- Spiel: siehe `CLAUDE.md`, Abschnitt Playwright. Physik-Regression: Beschleunigung, Bremsen, Kurven, Handbremse, Lastwechsel für Rallyeauto und Trabant.

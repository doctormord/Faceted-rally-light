# Handover

Stand: 2026-12-23 (Spiel), 2026-12-20 (Optik, CAD: neuere Einträge in `history.md`). Zum Weitermachen: dieses Dokument, dann `backlog.md`. Arbeitsregeln in `../CLAUDE.md`.

## Wo das Projekt steht

**Optik.** Aktueller Stand ist **v15b** (`optics/design_v15b.json`): Bi-Funktion, Brennweite 26 mm, Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten. Block 8 × 5 Zellen (iz 2–6, ix 2–9), fährt für das Fernlicht 6 mm zurück. Raytrace: Fernlicht 18,5 kcd je 1000 lm, Abblendlicht 13,4 kcd je 1000 lm mit scharfer Grenze. Tabellen in `optics/tables/cd_v15b*.npy` und in den `lamps.json` der Werkzeuge (`own15`, `own15_hb`).

**Gewählte Variante v15b** (`optics/design_v15b.json`, 130 × 80 mm). M1 (170 × 85) gerechnet und verworfen: +3–7 % Reichweite bei deutlich größerer Lampe (Archiv `cad/archive_m1/`).

**CAD.** Testdruck-Satz **`cad/v15b/`** (Stückliste, Druckanleitung, alle Prüfungen bestanden). Erzeugt mit `optics/build_m1.py` (Name historisch, gilt für alle Block-Varianten), Aufruf im README. Kern: Tasche hinten offen, Taschendeckel trägt Mechanik-Modul (Stäbe, Hubmagnet, Block). Kühlkörper-Rippen 25 mm. `cad/stl/` = alter v13-Stand, `cad/alternative_blockverschiebung_v14/` nicht montierbar (Archiv). Nutzer druckt am 2026-12-21 den ersten Test – Ergebnis abfragen.

**Blechspiegel (Variante, ungetestet).** Spiegel aus einem gepressten 0,1-mm-Alublech statt Chrom, nur Abblendlicht: `cad/variante_geteilt/` (Schale ist selbst die Matrize, neuester Stand) und `cad/variante_blecheinleger/` (Einteiler mit eigener Matrize). Bau mit `optics/step_build_schale.py`, Prüfung `optics/step_check_schale.py`, Animation `tools/blechspiegel/`. **Offen:** Blechsorte und -dicke (danach `T_BLECH` in `optics/blech_feld.py` anpassen, erst dann Werkzeug drucken), erste Probepressung, Kleber.

**Wärme.** Begrenzender Punkt ist der Reflektor-Hotspot unter der LED: verchromtes ASA ~20 W (Stand) / ~35 W (25 km/h), alu-bedampftes ASA ~45 / ~80 W. Darüber Aluminium-Reflektor. Kühlkörper allein trägt ~54 W im Stand bis ~240 W bei 100 km/h. Annahme 35 % der el. Leistung als Licht (~105 lm/W, nicht gemessen).

**Werkzeuge.** Alle vier laufen (`python3 -m http.server`, dann `tools/<name>/`):
- `rally-game`: Nachtrally mit lebendiger Welt (Stand 2026-12-23): sieben Autoprüfungen aus den Daten der Unreal-Fassung, Wetter und Tageszeit, Schäden, Besatzung, Geräusche mit Ort, Leuchtentest, freie Kamera, Selbstfahrt als Testpaket. Grafikstufen Mobil, Mittel (Handy), Hoch. Alle Tricks und Lehren: letzter Abschnitt in `history.md`. **Offen:** Bildrate nach den letzten Änderungen auf dem S26, Klang nach Gehör.
- `light-test-track`: v15b Standard (`own15`), v14 auswählbar. `reflector-sim`: v15b (Tabellen + 3D-Modell mit Deckel), Erzeugung `optics/beams_v15b.py`, `optics/export_glb_v15b.py`. Alle drei Werkzeuge nutzen dieselbe Weichzeichnung (σ 0,3° v / 1,2° h).
- `sound-generator`: Original des Nutzers. Klangerzeugung unverändert, Bedienung fürs Handy ergänzt (2026-12-25).
- `android/`: kleine Apps aus den drei Werkzeugen (Reflektor, Lichttest, Motorsound), ohne Netz. Bau mit `bau.sh`, bei jeder neuen Fassung die Versionsnummer erhöhen. **Offen:** Test auf dem S26 (Bildrate, Klang, Vibration).

**Benchmark.** Lazer Sentinel 7" Elite: `docs/benchmark_lazer.md`, Skripte in `benchmark/`. Lazer-Werte sind ein Modell aus Herstellerdaten (Spitze, Lichtstrom, Streuwinkel sicher; Feinverteilung angenommen).

## Neueste Ergebnisse: breite, flache Öffnung

**W1s** (`optics/design_w1s.json`) ist der beste gerechnete Stand: Öffnung 200 × 90 mm (`RR=100 RRZ=90 RNX=18 RNZ=8`), Block 10 × 5 mittig (`BLOCKZ=3-7 BLOCKX=4-13`, 72 % Lichtstrom), `HSIG=7`, Seitenlicht `SPF=0.12 SPW=60`. Gegenüber v15b mehr Spitze, mehr Seitenlicht, mehr Fläche. Tabellen `optics/tables/cd_w1s_lo/hi.npy`, Vergleich in `benchmark_lazer.md`. Aufruf: `optics/run_ws.sh`. Noch **nicht** im Spiel und in den Werkzeugen eingepflegt, noch kein CAD.

Bild-Caches für die neue Geometrie (`base_v5_100_90_f26_y45_n18x8.npz` ~1 GB und Block-Caches) sind nicht im Repo; der erste Lauf erzeugt sie (~10 min).

## Offene Entscheidungen beim Nutzer
- Konkreter Hubmagnet (bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm, Haltekraft ≥ 10–15 N).
- Reflektor-/Blockmaterial für die Zielleistung: verchromtes ASA nur ~20–35 W Dauer; darüber Block aus Alu bzw. Alu-Reflektor.
- Ergebnis Testdruck v15b (Passungen, Oberfläche).
- Lazer als Lampe ins Spiel und in die Lichttest-Strecke aufnehmen (angeboten).

## Wie prüfen
- CAD v15b: Befehl in `cad/v15b/README.md` (Kollisionen, Spalte, Wandstärken, Dichtheit; muss ohne „ZU DÜNN“/„UNDICHT“ durchlaufen, ~5 min), danach `OUT=m1 python3 check_insert_m1.py`.
- Optik: `BLOCKZ=… BLOCKX=… python3 evbi2.py design.json` (Abblend nutzbar %, Blendpunkt, Seitenlicht, Profil Abblend/Fern); faire Kennzahlen mit `benchmark/bench2.py` bzw. `benchmark/cmp_w.py`.
- Spiel: siehe `CLAUDE.md`, Abschnitt Playwright. Physik-Regression: Beschleunigung, Bremsen, Kurven, Handbremse, Lastwechsel für Rallyeauto und Trabant.

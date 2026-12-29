# Variante: geteilte Lampe, Schale ist selbst die Matrize (ungetestet)

Einteiler ohne Umschaltung wie `cad/variante_blecheinleger/`, aber der Frontrahmen mit Balken und Scheibensitz ist ein eigenes Teil. Dadurch liegt die Spiegelschale beim Pressen offen, eine eigene Matrize entfällt. `cad/v15b/` und `cad/variante_blecheinleger/` bleiben unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `schale` | Lampe: Reflektorschale mit Klemmflansch, zugleich Matrize. 6 × M3-Einschmelzmutter vorn, 2 seitlich hinten für den Kühlkörper |
| `frontrahmen` | Lampe: Rahmen mit Balken, Scheibensitz und Dichtnut. 4 × M3-Einschmelzmutter oben, 2 für den Kühlkörper |
| `scheibe`, `klemmrahmen` | wie v15b, sitzen 5 mm weiter vorn |
| `auflage` | Werkzeug: stützt das Blech oben, sitzt beim Pressen anstelle des Kühlkörpers auf der Schale (2 × M3) |
| `niederhalter` | Werkzeug: klemmt den Blechrand (6 × M3 in die Schale, 2 × M3 in die Auflage) |
| `../variante_blecheinleger/step/stempel` | Werkzeug: Stempel und Andrückform, unverändert |

`dxf/zuschnitt_alu_0.1mm.dxf`: Blechzuschnitt 179 × 124 mm, 1:1. Kühlkörper und LED aus `cad/v15b/`.

## Ablauf
1. Flächen von Schale und Stempel füllern und schleifen. Auflage auf die Schale schrauben, Schale mit der planen Rückseite auf den Tisch stellen.
2. Blech mit Schutzfolie auflegen, Niederhalter leicht anziehen (das Blech muss nachrutschen), Stempel zudrücken. **Ohne Kleber.**
3. Blech abnehmen. Oben entlang der Stempelkante schneiden, samt Aussparung 27 × 8 mm für LED-Anschluss und Kabel (Kurzschlussgefahr). Rundherum etwa 4 mm Rand stehen lassen, die Genauigkeit ist dort unkritisch. Die Schraubenlöcher müssen frei bleiben.
4. Auflage und Niederhalter ab, Kleber dünn auf den Sitz, Blech mit dem Stempel andrücken.
5. Neutral vernetzendes Silikon auf den Flansch (essigvernetzendes greift Alu an), Frontrahmen aufsetzen. Die Fuge ist 0,25 mm. Auch dort durchgehend dichten, wo sie oben die Dichtnut zum Kühlkörper kreuzt. Nach dem Aushärten bündig schneiden, dann Rundschnur und Kühlkörper.
6. Scheibe und Klemmrahmen: Schrauben gehen durch den Rahmen in die Schale, unten 2 × M3 × 20, schräg 2 × M3 × 30, seitlich 2 × M3 × 35; oben 4 kurze M3 in den Rahmen.

## Prüfung und Grenzen
`pruefung.txt`, Skripte `optics/step_build_schale.py`, `optics/step_check_schale.py`, `optics/blech_zuschnitt.py geteilt`.
Die Front ist 5 mm länger. Raytrace mit Wand an der Öffnung (85 % Reflexion): Nutzlicht 51,2 → 50,6 %, Spitze 11,9 → 11,8 kcd/klm.
Nicht gerechnet oder getestet: Falten, Rückfederung, Dichtheit der Silikonfuge, Festigkeit der Schale beim Pressen.

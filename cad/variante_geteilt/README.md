# Variante: geteilte Lampe, Schale ist selbst die Matrize (ungetestet)

Einteiler ohne Umschaltung wie `cad/variante_blecheinleger/`, aber der Frontrahmen mit Balken und Scheibensitz ist ein eigenes Teil. Dadurch liegt die Spiegelschale beim Pressen offen, eine eigene Matrize entfällt. `cad/v15b/` und `cad/variante_blecheinleger/` bleiben unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `schale` | Lampe: Reflektorschale mit Klemmflansch, zugleich Matrize. 6 × M3-Einschmelzmutter vorn, 2 seitlich hinten für den Kühlkörper |
| `frontrahmen` | Lampe: Rahmen mit Balken, Scheibensitz und zwei Dichtnuten (Scheibe, Schale). 4 × M3-Einschmelzmutter oben, 2 für den Kühlkörper |
| `scheibe`, `klemmrahmen` | wie v15b, sitzen 2,5 mm weiter vorn |
| `auflage` | Werkzeug: stützt das Blech oben, sitzt beim Pressen anstelle des Kühlkörpers auf der Schale (2 × M3) |
| `niederhalter` | Werkzeug: klemmt den Blechrand (6 × M3 in die Schale, 2 × M3 in die Auflage) |
| `stempel` | Werkzeug: Stempel und Andrückform, voll ohne Aussparung (die sitzt nur in der Schablone), oben bis z = 0 |
| `schneidschablone` | Werkzeug: Ring in Form der Pressung, die Außenwand (10 mm hoch) ist die Schnittkante samt Aussparung 27 × 8 mm |

`dxf/zuschnitt_alu_0.1mm.dxf`: Blechzuschnitt 179 × 124 mm, 1:1. Kühlkörper und LED aus `cad/v15b/`.

## Ablauf
1. Flächen von Schale und Stempel füllern und schleifen. Auflage auf die Schale schrauben, Schale mit der planen Rückseite auf den Tisch stellen.
2. Blech mit Schutzfolie auflegen, Niederhalter leicht anziehen (das Blech muss nachrutschen), Stempel zudrücken. **Ohne Kleber.**
3. Stempel und Niederhalter abnehmen, **Blech in der Schale lassen**. Schneidschablone einlegen, andrücken und **nach unten schieben, weg von der LED-Öffnung, bis sie anliegt**. Seitlich und gegen Verdrehen hält die Wölbung, nach oben führt sie nur schwach (gerechnet: 1 mm Versatz hebt die Schablone nur um 0,12 mm). Mit zwei Streifen Doppelklebeband auf der Schutzfolie sichern, am Steg festhalten und mit dem Skalpell außen an der Wand entlang schneiden, lieber mehrmals leicht als einmal fest. Unten und seitlich läuft die Spitze in einer Rille der Schale (0,6 mm breit, etwa 0,5 mm tief). Oben gerade durchschneiden, samt Aussparung für LED-Anschluss und Kabel (Kurzschlussgefahr). Der Rand steht dann 4 mm über, oben links und rechts auf 1,1 mm auslaufend, und bleibt neben der Dichtschnur.
4. Rand, Schablone und Blech herausnehmen, Auflage ab. Kleber dünn auf den Sitz, die Rille frei lassen, Blech mit dem Stempel andrücken.
5. Rundschnur Silikon Ø2,5 mm (rund 260 mm) in die Nut hinten am Frontrahmen legen. Beide Enden oben etwa 0,5 mm über den Grund der Kühlkörpernut stehen lassen: Die Schnur unter dem Kühlkörper drückt dann von oben darauf. Rahmen aufsetzen, er liegt außen hart auf dem Flansch auf. Kein Silikon aus der Tube nötig.
6. Scheibe und Klemmrahmen: Schrauben gehen durch den Rahmen in die Schale, unten 2 × M3 × 16, schräg 2 × M3 × 25, seitlich 2 × M3 × 35; oben 4 kurze M3 in den Rahmen. Danach Rundschnur und Kühlkörper.
7. Dichtheit vor dem Einbau der LED mit Wasser prüfen, vor allem an den zwei Punkten oben, wo sich die Schnüre treffen.

## Prüfung und Grenzen
`pruefung.txt`, Skripte `optics/step_build_schale.py`, `optics/step_check_schale.py`, `optics/blech_zuschnitt.py geteilt`.
Die Front ist 2,5 mm länger (Gesamttiefe 87,5 statt 85 mm). Weniger geht mit diesem Spiegel nicht: Unten liegen Klemmflansch, Dichtnut und Scheibe übereinander, unter der Scheibennut bleiben 1,7 mm. Für 85 mm müsste der Spiegel unten 2,5 mm kürzer werden (gerechnet 0,9 % des Spiegellichts). Lichtverlust durch die längere Front unter 1 %.
Nicht gerechnet oder getestet: Falten, Rückfederung, Dichtheit an den Schnurstößen, Festigkeit der Schale beim Pressen.

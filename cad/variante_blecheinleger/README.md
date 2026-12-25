# Variante: Spiegel als gepresster Blecheinleger (Stand 1, ungetestet)

Ersetzt nur den Facettenblock von v15b. Reflektor, Stangen, Kühlkörper, LED, Deckel und Zugstange bleiben wie in `cad/v15b/`. Der Block bekommt laut Raytrace 85 % des reflektierten Lichts.

| Datei (`step/`) | Teil |
|---|---|
| `schlitten_blech.step` | Schlitten, Sitzfläche 0,15 mm zurückgesetzt (0,1 mm Blech + 0,05 mm Kleber). Dient beim Pressen als Matrizenkern |
| `matrizenrahmen.step` | Rahmen mit Ziehrand, der Schlitten steht darin |
| `niederhalter.step` | klemmt das Blech am Rand und führt den Stempel, 8 × M5 durchgehend |
| `stempel.step` | Gegenform, 0,05 mm Luft für Schutzfolie, 2 × M3-Einschmelzmutter als Abziehgriff |
| `schlitten_lack.step` | gleicher Schlitten zum Beschichten (Lack oder PVD), 0,10 mm zurückgesetzt |
| `../dxf/zuschnitt_alu_0.1mm.dxf` | Blechzuschnitt 1:1, 132 × 104 mm |

## Änderungen an den Facetten
- Facetten längs y verschoben, Brennpunkt und Achse bleiben: größte Stufe 2,09 → 1,31 mm (`optics/design_v15b_blech.json`).
- Stufen als Rampen (65°) statt senkrechter Wände, Kanten verrundet.
- Zwei Federtaschen Ø8,5 × 12 hinten (x ±20, z −50): Druckfedern Ø8 zum Deckel nehmen das Kippspiel. Federlänge eingebaut 31 mm (Abblend) / 25 mm (Fern) bei Deckel H 0. Bei einem Hubmagneten muss dessen Haltekraft die Federkraft übersteigen.

## Ablauf
1. Facettenflächen von Schlitten und Stempel glätten (Füller, schleifen). Rillen im Stempel drücken sich in die Spiegelseite.
2. Schlitten in den Rahmen stellen, beide auf eine ebene Platte.
3. Blech (EN AW-1050A weich, 0,1 mm) mit Schutzfolie auf der Spiegelseite von Hand vorbiegen, auflegen. Niederhalter nur leicht anziehen, das Blech muss nachrutschen.
4. Stempel langsam zudrücken, öffnen, Blech ansehen.
5. Dünn Epoxid auf den Schlitten, Blech auflegen, mit demselben Stempel schließen und aushärten lassen. Ohne Verklebung federt das dünne Blech aus der Form zurück. Rahmen und Schlitten vorher trennen (Trennwachs oder Folie im Spalt).
6. Rand mit dem Messer an der Schlittenkante abtrennen, Kabelnut und Aussparungen an der LED freischneiden, dann polieren.

Beim Schlitten zum Beschichten die Seitenflächen und Rillen abkleben: zum Schacht sind nur 0,25 mm Luft.

## Prüfung
`pruefung.txt`. Erzeugen: `optics/step_build_pressblech.py`, prüfen: `optics/step_check_pressblech.py`, Dehnung und Zuschnitt: `optics/blech_zuschnitt.py`, Lichtbild: `optics/blech_feld.py licht`.

Grenzen: Die Dehnung ist idealisiert (reibungsfreies Nachfließen, keine Falten gerechnet). Der Raytrace setzt 85 % Reflexion an und nimmt die Sollfläche an, nicht das real gepresste Blech.

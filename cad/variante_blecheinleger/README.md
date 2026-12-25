# Variante: Spiegel als gepresste Blecheinleger (Stand 2, ungetestet)

Zwei Bleche aus 0,1 mm Alu weich: eins für den Schlitten, eins für das Außenteil. Jedes hat ein eigenes Presswerkzeug, das formt und danach trennt (Idee von Christian). v15b in `cad/v15b/` bleibt unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `a_rahmen`, `a_kern`, `a_niederhalter`, `a_stempel` | Werkzeug A, Schlittenblech |
| `b_matrize`, `b_niederhalter`, `b_stempel`, `b_schneidstempel` | Werkzeug B, Außenteil mit ausgestanztem Slot |
| `a_messer`, `b_messer` | Messer als Körper, nur zur Ansicht. Fertigen nach DXF |
| `schlitten_blech`, `reflektor_blech` | Lampenteile mit 0,15 mm tieferem Sitz (0,1 Blech + 0,05 Kleber) |
| `reflektor_fest_blech` | Einteiler ohne Umschaltung mit demselben Sitz. Dafür gibt es noch kein eigenes Werkzeug: B ohne Schneidstempel lässt die Mitte ungeformt |
| `schlitten_lack` | Schlitten zum Beschichten (Lack, PVD), 0,10 mm zurückgesetzt |

`dxf/`: `messer_A`, `messer_B` (je 4 flache Teile, 0,5 mm Edel- oder Federstahl) und Blechzuschnitte `zuschnitt_A` (126 × 100 mm), `zuschnitt_B` (190 × 131 mm). Alles 1:1.

Reflektor, Kühlkörper, LED, Deckel, Stangen, Front: Schnittstellen wie v15b. Zwei Taschen im Schlitten (Ø8,5 × 12) nehmen Druckfedern Ø8 zum Deckel auf, gegen Kippspiel.

## Ablauf A (Schlitten)
1. Messer in die Rahmentasche kleben, Schneide bündig mit der Ziehfläche. Schneide vorher anschleifen.
2. Rahmen auf eine ebene Platte, Kern auf 3-mm-Unterlagen hineinstellen: Kern und Rahmen sind dann bündig.
3. Blech mit Schutzfolie auf der Spiegelseite vorbiegen und auflegen, Niederhalter mit 8 × M5 leicht anziehen (das Blech muss nachrutschen), Stempel zudrücken.
4. Schrauben fest anziehen, Unterlagen unter dem Kern herausnehmen, Stempel weitere 3 mm drücken: das Teil wird an den Messern abgetrennt.

## Ablauf B (Außenteil)
1. Messer an den Schneidstempel kleben (Sägezähne nach unten).
2. Blech auflegen, Niederhalter leicht anziehen, großen Stempel zudrücken und gedrückt halten.
3. Schneidstempel durch den großen Stempel schieben und 4 bis 5 mm durchstanzen.
4. Äußeren Rand mit dem Messer abtrennen. Der 1 mm schmale Streifen über dem Slot fällt dabei weg, der Slot ist oben offen.

## Einkleben
Dünn Epoxid auf den Sitz, Blech auflegen, mit dem zugehörigen Stempel (Schutzfolie dazwischen) andrücken und aushärten lassen. Ohne Verklebung federt das Blech aus der Form zurück (Abschätzung). Aussparungen an LED und Kabelnut freischneiden.

Facettenflächen aller Werkzeuge vorher füllern und schleifen: Rillen im Stempel drücken sich in die Spiegelseite.

## Schnittlinien
Schlittenblech 0,05 mm innerhalb der Schlittenkontur, Slot 0,25 mm außerhalb (= Schacht). So berühren sich die Blechkanten beim Umschalten nicht.

## Facetten
`optics/design_v15b_blech.json`: Außenfacetten auf 60 % ihrer Neigung, alle Facetten längs y verschoben (Brennpunkt bleibt). Größte Stufe 4,84 → 1,67 mm, Stufen als 65°-Rampen.

## Prüfung und Grenzen
Protokoll `pruefung.txt`. Skripte: `optics/step_build_pressblech.py`, `step_check_pressblech.py`, `blech_zuschnitt.py`, `blech_feld.py`; Dichtnuten mit `step_check_dicht.py`.
Nicht gerechnet oder getestet: Falten, Reibung, Schnittqualität der Messer, Glanz nach dem Pressen.

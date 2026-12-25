# Variante: Spiegel als gepresster Blecheinleger (Stand 4, ungetestet)

Ein Blech aus 0,1 mm Alu weich für die ganze Schale: erst alle Facetten in einem Hub formen, dann über Schlitten und Reflektor kleben, zuletzt in der Fuge schneiden (Ablauf von Christian). Vorher getrennte Teile scheiden aus: Neben den unteren Slot-Ecken bleiben im Außenteil nur 1,3 mm Steg. v15b in `cad/v15b/` bleibt unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `matrize`, `niederhalter`, `stempel` | Presswerkzeug, alles gedruckt. Der Stempel dient auch zum Andrücken beim Kleben |
| `schlitten_blech`, `reflektor_blech` | Lampenteile mit 0,15 mm tieferem Sitz (0,1 Blech + 0,05 Kleber) |
| `reflektor_fest_blech` | Einteiler ohne Umschaltung mit demselben Sitz, gleiches Blech ohne Schnitt |
| `schlitten_lack` | Schlitten zum Beschichten (Lack, PVD), 0,10 mm zurückgesetzt |

`dxf/zuschnitt_alu_0.1mm.dxf`: Blechzuschnitt 190 × 131 mm, 1:1. Mit der Schere schneiden.

Reflektor, Kühlkörper, LED, Deckel, Stangen, Front: Schnittstellen wie v15b. Zwei Taschen im Schlitten (Ø8,5 × 12) nehmen Druckfedern Ø8 zum Deckel auf, gegen Kippspiel.

## 1. Formen
1. Facettenflächen von Matrize und Stempel füllern und schleifen: Rillen im Stempel drücken sich in die Spiegelseite.
2. Blech mit Schutzfolie auf der Spiegelseite vorbiegen und auflegen. Niederhalter mit 8 × M5 nur leicht anziehen, das Blech muss nachrutschen.
3. Stempel zudrücken, öffnen, Blech herausnehmen, Ziehrand mit der Schere abschneiden.

## 2. Kleben
1. Schlitten in Abblendstellung in den Reflektor setzen und von hinten fest abstützen, sonst drückt ihn der Stempel nach hinten.
2. Trockenprobe mit Blech und Stempel.
3. Klebstoff: Der Sitz lässt 0,05 mm Platz. Vorschlag ist ein trägerloser Klebefilm mit 0,05 mm, weil er nicht in die Fuge laufen kann. Epoxid nur hauchdünn und mit gewachster Fuge, sonst klebt der Schlitten fest. Temperaturgrenze im Datenblatt prüfen.
4. Blech auflegen, Stempel mit Schutzfolie von vorn andrücken (Scheibe und Klemmrahmen sind noch ab).

## 3. Schneiden
1. Mit Skalpell oder Rasierklinge am Schlitten entlang schneiden, links, rechts und unten. Die Fuge ist 0,25 mm breit und führt die Klinge.
2. Schlitten 6 mm nach hinten ziehen und den Überstand an der Schachtkante des Reflektors bündig nachschneiden. Danach darf beim Umschalten nichts streifen.
3. Aussparungen an LED und Kabelnut freischneiden.

## Facetten
`optics/design_v15b_blech.json`: Außenfacetten auf 60 % ihrer Neigung, alle Facetten längs y verschoben (Brennpunkt bleibt). Größte Stufe 4,84 → 1,67 mm, Stufen als 65°-Rampen.

## Prüfung und Grenzen
Protokoll `pruefung.txt`. Skripte: `optics/step_build_pressblech.py`, `step_check_pressblech.py`, `blech_zuschnitt.py`, `blech_feld.py`; Dichtnuten mit `step_check_dicht.py`.
Nicht gerechnet oder getestet: Falten, Reibung, Rückfederung, Halt des Klebers am 1,3-mm-Steg, Schnitt in der Fuge, Glanz nach dem Pressen.

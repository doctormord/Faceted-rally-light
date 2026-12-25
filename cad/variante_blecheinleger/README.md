# Variante: Spiegel als gepresster Blecheinleger, Einteiler (Stand 5, ungetestet)

Einteiler ohne Umschaltung, nur Abblendlicht. Ein Blech aus 0,1 mm Alu weich für die ganze Schale, in einem Hub geformt, am Stück eingeklebt. Kein Schnitt im Spiegel, kein Schlitten (Entscheidung von Christian). v15b in `cad/v15b/` bleibt unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `matrize`, `niederhalter`, `stempel` | Presswerkzeug, alles gedruckt. Der Stempel ist auch Schneidschablone und Andrückform |
| `reflektor_fest_blech` | Einteiler mit 0,15 mm tieferem Sitz (0,1 Blech + 0,05 Kleber), sonst wie `cad/v15b_fest/` |

Aus `cad/v15b/` dazu: `kuehlkoerper_alu`, LED, `frontscheibe_pc`, `klemmrahmen_alu`. Hinten eine Kabelverschraubung M8 × 1. `dxf/zuschnitt_alu_0.1mm.dxf`: Blechzuschnitt 190 × 131 mm, 1:1.

## 1. Formen
1. Facettenflächen von Matrize und Stempel füllern und schleifen: Rillen im Stempel drücken sich in die Spiegelseite.
2. Blech mit Schutzfolie auf der Spiegelseite vorbiegen und auflegen. Niederhalter mit 8 × M5 nur leicht anziehen, das Blech muss nachrutschen.
3. Stempel zudrücken, öffnen, Blech herausnehmen.

## 2. Beschneiden
Blech auf den Stempel legen und mit der Schere entlang seiner Kante beschneiden. Oben gehört die Aussparung 27 × 8 mm dazu (x −18…9): Dort sitzen LED-Anschluss und Kabel. **Nicht weglassen:** Ohne sie liegt das leitende Blech nur 0,2 mm neben dem LED-Anschluss, mit ihr mindestens 1,5 mm neben der LED. Sie kostet rund 2,5 % des LED-Lichts (gerechnet).

## 3. Einkleben
1. Trockenprobe: Blech mit dem Stempel in den Einteiler drücken, prüfen, ob es überall anliegt.
2. Dünn kleben, der Sitz lässt 0,05 mm Platz (Klebefilm 0,05 mm oder hauchdünn Epoxid, Temperaturgrenze im Datenblatt prüfen). Stempel mit Schutzfolie von vorn andrücken, bis der Kleber hält. Scheibe und Klemmrahmen sind noch ab.

## Später: verschiebbare Gesamtoptik
Blech und Werkzeug passen unverändert, weil die ganze Schale samt Blech fährt. Raytrace (85 % Reflexion): ganze Schale 6 mm zurück gibt Fernlicht-Spitze 17,6 kcd/klm, Schlitten 16,4. Gehäuse dafür noch nicht konstruiert.

## Zurückgestellt
`reflektor_blech`, `schlitten_blech` (Schlitten mit Blech): Das Blech müsste von Hand in der 0,25-mm-Fuge geschnitten werden, vorher getrennte Teile haben nur 1,3 mm Steg. `schlitten_lack`: Schlitten zum Beschichten (Lack, PVD), 0,10 mm zurückgesetzt.

## Facetten
`optics/design_v15b_blech.json`: Außenfacetten auf 60 % ihrer Neigung, alle Facetten längs y verschoben (Brennpunkt bleibt). Größte Stufe 4,84 → 1,67 mm, Stufen als 65°-Rampen.

## Prüfung und Grenzen
Protokoll `pruefung.txt`. Skripte: `optics/step_build_pressblech.py`, `step_check_pressblech.py`, `blech_zuschnitt.py`, `blech_feld.py`; Dichtnuten mit `step_check_dicht.py`.
Nicht gerechnet oder getestet: Falten, Reibung, Rückfederung, Halt des Klebers, Glanz nach dem Pressen.

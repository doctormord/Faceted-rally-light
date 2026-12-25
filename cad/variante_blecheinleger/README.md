# Variante: Spiegel als gepresste Blecheinleger (Stand 3, ungetestet)

Zwei Bleche aus 0,1 mm Alu weich: eins für den Schlitten, eins für das Außenteil. Jedes hat ein eigenes Presswerkzeug, das formt und danach trennt (Idee von Christian). v15b in `cad/v15b/` bleibt unverändert.

| Datei (`step/`) | Teil |
|---|---|
| `a_rahmen`, `a_kern`, `a_niederhalter`, `a_stempel` | Werkzeug A, Schlittenblech |
| `b_matrize`, `b_kern`, `b_niederhalter`, `b_stempel`, `b_innenstempel` | Werkzeug B, Außenteil mit ausgedrücktem Slot |
| `ab_unterlage` | 5 mm dick, liegt beim Formen unter dem Kern (A und B) |
| `p_rahmen`, `p_kern`, `p_niederhalter`, `p_stempel`, `p_unterlage` | kleine ebene Trennprobe, 80 × 80 mm, gleicher Spalt und Hub |
| `schlitten_blech`, `reflektor_blech` | Lampenteile mit 0,15 mm tieferem Sitz (0,1 Blech + 0,05 Kleber) |
| `reflektor_fest_blech` | Einteiler ohne Umschaltung mit demselben Sitz. Werkzeug B ohne den Trennhub liefert dafür das Blech am Stück |
| `schlitten_lack` | Schlitten zum Beschichten (Lack, PVD), 0,10 mm zurückgesetzt |

`dxf/`: Blechzuschnitte `zuschnitt_A` (126 × 100 mm), `zuschnitt_B` (190 × 131 mm), 1:1. Mit der Schere schneiden.

Reflektor, Kühlkörper, LED, Deckel, Stangen, Front: Schnittstellen wie v15b. Zwei Taschen im Schlitten (Ø8,5 × 12) nehmen Druckfedern Ø8 zum Deckel auf, gegen Kippspiel.

## Trennen ohne Messer
Alle Teile sind gedruckt. Das Blech ist beidseits der Kante geklemmt. Kern und Stempel fahren 5 mm weiter als der Rahmen, der Spalt ist 0,15 mm: Schon bei 0,5 mm Versatz müsste sich das Blech dort um etwa 250 % längen, weiches Alu reißt weit vorher. Überschlag für Werkzeug A (Rm 65 bis 95 MPa): 1,9 bis 2,7 kN Reißkraft, 26 bis 38 MPa auf eine Kante mit 0,25 mm Radius. Die Kante wird gratig und nutzt sich ab. Reißt es nicht überall, liegt das Blech scharf geknickt an der Kante und lässt sich dort mit dem Cutter nachschneiden.

**Zuerst die Trennprobe `p_*` drucken** und mit 0,1 mm Alu testen. Kanten nicht verrunden, Fase im Slicer aus, 100 % Füllung an der Kante. Kein ASA nötig, PLA ist härter.

## Ablauf A (Schlitten), Trennprobe genauso
1. Rahmen auf eine ebene Platte, Unterlage in die Öffnung, Kern darauf: Kern und Rahmen sind bündig.
2. Blech mit Schutzfolie auf der Spiegelseite vorbiegen und auflegen, Niederhalter mit 8 × M5 (Probe 4 × M5) leicht anziehen, das Blech muss nachrutschen. Stempel zudrücken.
3. Schrauben fest anziehen. Werkzeug auf zwei gleich hohe Leisten unter dem Rahmen umsetzen (mindestens 10 mm), der Kern hängt frei. Kern beim Umsetzen festhalten.
4. Stempel weitere 5 mm drücken, das Teil reißt am Rahmen ab.

## Ablauf B (Außenteil)
1. Wie A, mit beiden Stempeln zusammen formen: Stempel außen, Innenstempel in der Mitte.
2. Großen Stempel mit Zwingen festhalten, Werkzeug auf Leisten umsetzen.
3. Innenstempel 5 mm weiterdrücken, die Mitte reißt heraus.
4. Äußeren Rand mit der Schere abschneiden. Der 1 mm schmale Streifen über dem Slot fällt dabei weg, der Slot ist oben offen.

## Einkleben
Dünn Epoxid auf den Sitz, Blech auflegen, mit dem zugehörigen Stempel (Schutzfolie dazwischen) andrücken und aushärten lassen. Ohne Verklebung federt das Blech aus der Form zurück (Abschätzung). Aussparungen an LED und Kabelnut freischneiden.

Facettenflächen aller Werkzeuge vorher füllern und schleifen: Rillen im Stempel drücken sich in die Spiegelseite.

## Schnittlinien
Schlittenblech 0,05 mm innerhalb der Schlittenkontur, Slot 0,25 mm außerhalb (= Schacht). So berühren sich die Blechkanten beim Umschalten nicht.

## Facetten
`optics/design_v15b_blech.json`: Außenfacetten auf 60 % ihrer Neigung, alle Facetten längs y verschoben (Brennpunkt bleibt). Größte Stufe 4,84 → 1,67 mm, Stufen als 65°-Rampen.

## Prüfung und Grenzen
Protokoll `pruefung.txt`. Skripte: `optics/step_build_pressblech.py`, `step_check_pressblech.py`, `blech_zuschnitt.py`, `blech_feld.py`; Dichtnuten mit `step_check_dicht.py`.
Nicht gerechnet oder getestet: Falten, Reibung, Reißkante, Glanz nach dem Pressen.

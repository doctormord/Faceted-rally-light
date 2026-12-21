# v15b – Facettenreflektor 130 × 80 mm mit Bi-Funktion (Testdruck-Stand)

Stand: 2026-12-20. Optik `optics/design_v15b.json`, Mechanik wie bei M1 (Taschendeckel trägt das Mechanik-Modul), für den kleineren Block angepasst. Kühlkörper mit kürzeren Rippen (25 statt 40 mm). Druckoptimiert (Stand 20.12. abends): Schalenrippen enden innerhalb des Flanschs und unter der Tasche mit 45°-Schnitt, 45°-Fase unter dem Frontflansch, Stege unter der Lasche, Block ohne flache Tasche.

![Ansichten](../../docs/images/v15b_ansichten.png)

## Kennwerte

| | |
|---|---|
| Öffnung | 130 × 80 mm (Halbellipse, Brennpunkt 26 mm), 12 × 7 Facetten |
| Reflektorkörper | 165 × 117,4 × 115 mm (B × T × H), mit Deckel 126,4 mm tief |
| Kühlkörper Alu | 165 × 75 × 40 mm (Grundplatte 15 mm, Rippen 25 mm) |
| Facettenblock | 8 × 5 Zellen, 93 × 56 × 60 mm, 120 g ASA (massiv) |
| Bi-Funktion | Block fährt für Fernlicht 6 mm zurück (Hubmagnet) |
| Innenvolumen (dicht) | 568 cm³ |
| Licht (Raytrace, 85 % Reflexion) | Fernlicht 18,5 kcd, Abblendlicht 13,4 kcd je 1000 lm |

## Kühlkörper: Rippen 25 statt 40 mm

Gleiches Modell wie bisher (Kanalkonvektion nach Bar-Cohen/Rohsenow, Rippenwirkungsgrad, Strahlung, Fahrtwind; ΔT 50 K, Kühlkörper 165 mm breit, 20 Rippen):

| Rippenhöhe | Stand | 25 km/h | 50 km/h | Kühlkörperhöhe |
|---|---|---|---|---|
| 40 mm | 68 W | 159 W | 216 W | 55 mm |
| **25 mm** | **54 W** | **113 W** | **154 W** | **40 mm** |

Die Rippen auf der ASA-Schale sind vor allem Optik: ASA leitet Wärme schlecht (Rippenwirkungsgrad grob 0,4), im Reflektor fallen nur wenige Watt an. Sie drucken ohne Stützen mit.

Die kürzeren Kanäle kühlen pro Fläche etwa 17 % besser, die kleinere Fläche überwiegt aber. Der Rippenwirkungsgrad liegt bei Alu schon bei 40 mm über 0,98, oben kommt also durchaus noch Wärme an. Trotzdem reichen 25 mm deutlich: Die Grenze setzt der verchromte ASA-Reflektor bei etwa 20–35 W.

## Aufbau

Wie M1, siehe Stückliste unten:
- Tasche hinten offen, Rand mit 10 M3-Einschmelzmuttern und Dichtnut (Silikonschnur Ø2,5)
- Taschendeckel (ASA, 9 mm) trägt Führungsstäbe Ø5 (Abstand ±32 mm, 6 mm eingepresst), Hubmagnet (2 × M3) und den Block auf 2 Gleitlagern. Das Modul wird von hinten eingesetzt.
- Abblend-Endlage: Bund liegt an der Schale an. Fernlicht-Endlage: Hubende des Magneten. Stellringe als Überhubschutz (0,5 mm).
- **Dichtung Kühlkörper/Reflektor:** Silikonschnur Ø2,5 in einer geschlossen umlaufenden Nut in der **Kühlkörper-Unterseite** (CNC, mitfräsen), Länge ca. 0,45 m. Der Reflektor hat dort eine glatte Auflagefläche. Hinten liegt die Dichtlinie über der 2,4 mm starken Taschendecke, direkt hinter der Taschen-Vorderwand, eine Nut im ASA hätte dort nur 0,5 mm Boden gelassen. Bild: `docs/images/v15b_dichtring.png`.
- Kühlkörper mit 4 × M3 auf dem Reflektor. Das reicht: Die 15 mm dicke Grundplatte biegt sich nicht durch, die Schnur braucht grob 0,4–1,2 kN, 4 Einschmelzmuttern halten etwa 2 kN.

## Stückliste (je Lampe)

| Anz. | Teil | Wofür |
|---|---|---|
| 1 | Reflektorkörper ASA (`reflektor_koerper_druck.stl`) | |
| 1 | Facettenblock ASA (`facettenblock_druck.stl`) | |
| 1 | Taschendeckel ASA (`taschendeckel_druck.stl`) | |
| 1 | Kühlkörper Alu CNC (`kuehlkoerper_alu_design.stl`) | |
| 1 | Frontscheibe PC 3 mm (`frontscheibe_pc_3mm.dxf`), Klemmrahmen Alu 2 mm (`klemmrahmen_alu_2mm.dxf`) | |
| 1 | COB-LED 2833-6C6B-200, Wärmeleitpaste, 2 × M3 | LED |
| 4 | Einschmelzmutter M3 + Zylinderschraube M3 DIN 912 A2 | Kühlkörper ↔ Reflektor |
| 10 | Einschmelzmutter M3 + Zylinderschraube M3 DIN 912 A2 | Klemmrahmen ↔ Frontring |
| 10 | Einschmelzmutter M3 + **M3 × 14 DIN 912 A2** | Deckel ↔ Taschenrand |
| 2 | Einschmelzmutter M3 + M3 (Länge nach Magnetflansch + 5 mm) | Magnet ↔ Deckel (Abstand 22 mm) |
| 2 | Präzisionswelle Ø5 h6/h8 × 60 mm, Edelstahl | Führung (Presssitz im Deckel) |
| 2 | Gleitlager Ø5 × 7 × 10 (z. B. igus JSM-0507-10) | im Block |
| 2 | Stellring DIN 705 A 5 | Überhubschutz |
| 1 | Einschmelzmutter M4 (Ø5,6 × 8) + Gewindestift M4 + Kontermutter | Kupplung Stößel ↔ Block |
| 1 | Hubmagnet bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm, Haltekraft ≥ 10–15 N | Antrieb |
| ca. 1,5 m | Silikon-Rundschnur Ø2,5 | alle Dichtnuten |
| 1 + 1 | Kabelverschraubung M8 × 1, Druckausgleich M6 × 0,75 | |

Einschmelzmuttern M3: Ø4,5 × 6,5 mm (z. B. Ruthex M3 × 5,7).

## Testdruck

Alle Druck-STLs (`stl/*_druck.stl`) liegen schon richtig orientiert auf z = 0. Alle drei Teile passen auf das Bett des Kobra S1 (250 × 250 mm).

| Teil | Lage | Stützen | Bemerkung |
|---|---|---|---|
| Reflektor | Rückseite (Taschenrand) aufs Bett, Facetten zeigen nach oben | **nur unter der Frontlippe** (Stützen erzwingen/Malen, oder Baumstützen nur vom Druckbett) | Einzige ungestützte Stelle: Rückseite der Frontlippe über der Deckelebene (22 cm², 15 mm Auskragung in 109 mm Höhe, keine Funktionsfläche). Flansch über 45°-Fase, Lasche über Stege abgestützt. Bund-Anschlag in der Tasche: 3,8 mm Auskragung, druckt ohne Stützen. Brim 5–8 mm, Höhe 117 mm. |
| Facettenblock | Rücken aufs Bett, Facetten nach oben | keine | massiv, keine Brücken |
| Taschendeckel | Außenseite aufs Bett | keine | |

Einstellungen (Vorschlag):
- Schichthöhe 0,12 mm oder variabel, damit die Facetten feine Stufen bekommen.
- 4 Wände, 30 % Füllung, ASA mit geschlossener Haube.
- Passung prüfen, bevor gefüllert wird: Block in der Öffnung hat 0,2 mm Spalt je Seite. Bei Elefantenfuß oder Schrumpf vorher einen Kalibrierwürfel drucken.

Druckbarkeit nachrechnen: `python3 optics/printcheck.py cad/v15b/stl/*_druck.stl` (Überhänge > 45° ohne Material darunter im Umkreis von 4 mm).

Prüfen am Testdruck:
1. Block lässt sich von hinten bis zum Anschlag einschieben und leicht verfahren.
2. Stäbe sitzen fest im Deckel.
3. Deckel liegt mit Schnur plan auf.
4. Facettenlage gegen Reflektor in Abblendstellung bündig.

## Prüfungen (alle bestanden)

- Kollisionen in beiden Stellungen 0. Spalt Block ↔ Öffnung 0,2 mm, ↔ LED-Teile ≥ 0,5 mm, Restwand zu den Facetten 4,7 mm.
- Montageweg des Moduls kollisionsfrei (`optics/check_insert_m1.py`).
- Wandstärken an allen Einschmelzmuttern und Bohrungen in Ordnung (min. 3,2 mm).
- Dichtring Kühlkörper/Reflektor eigens geprüft: geschlossener Ring, Nut frei mit Stegen beidseits, 100 % Auflage (≥ 1,5 mm ASA) unter der Schnur, keine Öffnung außerhalb des Rings unter dem Kühlkörper. (Die Luftraum-Prüfung allein wertet Berührflächen als dicht und hätte eine fehlende Dichtung nicht bemerkt.)
- Dicht in beiden Stellungen, alle STL-Dateien geschlossen.

Protokoll: `pruefung.json`, `v15b_pruefung.txt`.

## Neu erzeugen

```bash
cd optics
NOSLED=1 FIN_CUT="-53.2,53.2,-24.4,-64" GUSSET=1 DESIGN=design_v15b.json REFL_H=100 HS_FIN_H=25 COV_PITCH=45 ROD_X=32 TAB_X=62.5 SCREW_KEEPOUT="-57,-88,57,32" OUT=v15b python3 build_m1.py export
OUT=v15b python3 check_insert_m1.py
OUT=v15b NAME=v15b NCOV=10 python3 make_views_m1.py
```

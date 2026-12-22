# v15b – Facettenreflektor 130 × 80 mm mit Bi-Funktion, modular hinten (STEP)

Stand: 2026-12-22. Facetten unverändert (`optics/design_v15b.json`, 12 × 7 Facetten, Block 8 × 5 Zellen fährt für Fernlicht 6 mm zurück).
Alle Teile liegen als **echte STEP-Dateien** vor (B-Rep: Facetten als glatte Flächen, Bohrungen als Zylinder), gebaut mit `optics/step_build_v15b_step.py` (CadQuery/OpenCascade).
Der alte Satz mit tiefer Tasche (STL) liegt in `cad/archive_v15b_tiefe_tasche/`.

![Schlittenführung: Reflektor mit Stangen, Block von vorn eingesetzt, Block mit Schubrillen, Deckel](../../docs/images/v15b_schlitten.png)

## Schlittenführung

Zwei Stangen Ø5 × 40 mm sind links und rechts in die Taschenwand des Reflektors **eingeklebt** und ragen wie ein Geländer zu 45 % (2,25 mm) in den Schacht. Der Facettenblock gleitet darauf mit zwei Schubrillen.

- **Einbau von vorn**, vor der Frontscheibe. Die Rillen sind hinten offen und enden vorn blind, 7,5 mm hinter der Facettenfläche: von vorn ist keine Rille zu sehen.
- **Anschlag Fernlicht:** Das Rillenende stößt nach 6 mm Hub an die Stangenspitze. Der Block kann nicht nach hinten durchrutschen. Dafür die Stangen beim Kleben bis zum Bettgrund schieben, hinten schließen sie dann bündig mit der Anschlussfläche ab.
- **Anschlag Abblendlicht:** Kontermuttern auf der Zugstange außen am Deckel. Einstellen, bis der Block bündig mit den festen Nachbarfacetten steht. Nach vorn gibt es sonst keinen Anschlag, die Zugstange hält den Block.
- **M3-Einpressmutter** in der Mitte des Blockrückens (Montageloch 4,5 mm, 6,5 tief), darin die Zugstange M3 mit Kontermutter.
- Spiel: Rille Ø5,2 (0,1 mm radial), Stangenbett Ø5,1 (Klebespalt), Block zum Schacht 0,25 mm. Führungslänge 21 mm (Abblend) / 27 mm (Fern). Bei vollem Spiel kann der Block rechnerisch um gut 0,5° nicken, das Lichtbild wandert dann um etwa 1°. Deshalb nach dem Druck an der Rille nacharbeiten, bis er saugend läuft; Maße oben in `step_build_v15b_step.py` (`RAIL_*`).

## Änderungen 2026-12-22

![Reflektor mit Tasche, Block, Einteiler](../../docs/images/v15b_dichtrille.png)

- **Dichtnut Kühlkörper/Reflektor sitzt in allen Reflektoren** (3,2 × 1,9 mm, Schnur Ø2,5). Der Kühlkörper ist unten plan, dort wird keine Nut gefräst. **Nicht mit älteren Teilen mischen:** alter Reflektor + neuer Kühlkörper hat keine Nut, neuer Reflektor + alter Kühlkörper hat zwei, und die Schnur wird nicht gepresst.
- Unter der Nut stehen überall 1,5 mm ASA. Dafür liegen Schachtdecke und Blockoberkante 1 mm tiefer (dieser Streifen bekommt 0,1 % des Lichtstroms und bleibt als feste Facette im Reflektor), und der vordere Deckelsteg ist unten 0,8 mm dicker (0,03 % Lichtverlust).
- **Spalt in der Frontlippe geschlossen:** 1 mm hoch, 130 mm breit, führte von der Deckelebene in die Scheibennut (undicht). Er steckt auch in allen älteren STL-Ständen.
- **Kabelweg:** Nut 8 × 4 mm oben im Block, vorher war dem LED-Kabel der Weg in die Tasche versperrt. Kostet rechnerisch 0,4 % Lichtstrom.

## Kühlkörper „Hahnenkamm“

![Kühlkörper](../../docs/images/v15b_kuehlkoerper.png)

Rippen in der Seitenansicht vorn mit R 24, hinten mit R 5 abgerundet (`FIN_RF`, `FIN_RB` in `step_build_v15b_step.py`). An den beiden Schrauben mitten im Rippenfeld sind die Rippen ganz unterbrochen, dort standen vorher dünne Stege. Rechnerisch 845 → 790 cm² benetzte Fläche, rund 6 % weniger Kühlleistung.

## Was neu ist: Raum hinter dem Block per Spacer

Der Reflektor hat hinten nur noch eine flache Tasche (Block + 6 mm Hub + Luft). Der Taschenrand liegt direkt hinter der Kühlkörper-Rückseite und ist die feste Anschlussfläche (10 × M3-Einschmelzmutter, Dichtnut für Ø2,5-Schnur). Dahinter wird gestapelt:

```
Reflektor ─┤ Spacer H (0 / 10 / 20 / 35 mm) ├─ Deckel (Zugstange oder Magnet, Verschraubungen)
```

- Reflektor, Block, Stangen, Kühlkörper, Front bleiben für jede Höhe gleich. Für eine andere Höhe nur `build_spacer(H)` neu erzeugen.
- Der **Deckel** ist für alle Höhen dasselbe Teil (`deckel_H*.step` unterscheiden sich nur in der Einbaulage). Er trägt 2 × M3-Einschmelzmutter für den Hubmagneten, M8 × 1 in der Mitte (Zugstange), M8 × 1 für das Kabel, M6 × 0,75 für den Druckausgleich.
- **Montage:** Der Spacer wird nur geklemmt. 10 lange M3-Schrauben gehen von hinten durch Deckel und Spacer in die Einschmelzmuttern im Taschenrand. Je eine Schnur Ø2,5 liegt in der Nut am Taschenrand und in der Nut des Spacers.
- Der **Spacer** hat die Dichtnut auf der Deckelseite; die Nut im Taschenrand dichtet zum Spacer.

| Variante | Spacer | Deckelschrauben DIN 912 | Antrieb |
|---|---|---|---|
| Zugstange | – (H 0) | M3 × 14 | M3-Gewindestange in der Einpressmutter des Blocks, durch eine Kabelverschraubung M8 in der Deckelmitte (Klemmbereich muss 3 mm einschließen): lösen, schieben, festziehen = Stellung gehalten und dicht |
| Zugstange, mehr Platz | 10 mm | M3 × 25 | wie oben, Stange entsprechend länger |
| Zugstange, mehr Platz | 20 mm | M3 × 35 | wie oben |
| **Hubmagnet** | **35 mm** | **M3 × 50** | Hubmagnet bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm auf dem Deckel; Kupplung M3-Gewindestift zum Block (Länge nachstellen); Mittelloch M8 mit Blindstopfen |

Der Hubmagnet braucht mindestens 24 mm Spacer (bei 35 mm: 13 mm Luft zwischen Magnet und Block in Fernlichtstellung).

## Dateien (`step/`)

| Datei | Teil |
|---|---|
| `reflektor_koerper.step` | Reflektorkörper ASA mit flacher Tasche, Dichtnut zum Kühlkörper |
| `facettenblock.step` | Facettenblock ASA (Schubrillen, M3-Einpressmutter, Kabelnut) |
| `kuehlkoerper_alu.step` | Kühlkörper Alu (CNC), Unterseite plan, 2 × Kernloch 2,5 für M3 (LED), Rippen vorn R 24, hinten R 5 |
| `deckel_H0/10/20/35.step` | Deckel ASA (ein Teil, vier Einbaulagen) |
| `spacer_10mm / 20mm / 35mm.step` | Spacer-Rahmen ASA |
| `schlittenstangen.step` | 2 × Welle Ø5 h6 × 40 mm, eingeklebt |
| `hubmagnet_huelle_H35.step`, `zugstange_M3.step`, `led_2833_200W.step` | Normteile / Hüllkörper |
| `frontscheibe_pc.step`, `klemmrahmen_alu.step` | Front (Zuschnitt auch als DXF in `dxf/`) |
| `baugruppen/v15b_H0_zugstange.step` … `v15b_H35_hubmagnet.step` | komplette Baugruppen mit Namen und Farben |
| `../v15b_fest/reflektor_fest_ohne_block.step` | Optik-Teststück: Facetten durchgehend, ohne Block und Tasche |

Slicer (PrusaSlicer, OrcaSlicer, Bambu Studio) lesen STEP direkt. Drucklage wie bisher: Reflektor mit dem Taschenrand aufs Bett (jetzt 92,5 statt 117 mm hoch), Block mit dem Rücken, Deckel und Spacer mit der Außenseite.

## Prüfung

`python3 optics/step_check_v15b_step.py` (Protokoll: `pruefung_step.txt`):
- alle STEP-Dateien gültig, je ein Volumenkörper (LED: Einzelkörper), nach dem Wiedereinlesen volumengleich
- Frontscheibe, Klemmrahmen gleich dem bisherigen Stand (±0,01 cm³); Kühlkörper ohne Nut und mit gerundeten Rippen (−2,8 cm³); Reflektor und Block weichen nur an den Änderungen vom 2026-12-22 ab
- Zusammenbau H 0/10/20/35: keine Überschneidungen (Block in Abblend- und Fernlichtstellung, Stangen, Deckel, Spacer, Magnet, Zugstange)
- Block: Einbauweg von vorn über 100 mm frei (Reflektor und Stangen), 6 mm Hub frei, bei 6,2 mm schlägt das Rillenende an; Wand um die Stangenbetten ≥ 2 mm
- Dichtnuten im Taschenrand und in allen Spacern geschlossen umlaufend
- `python3 optics/step_check_dicht.py`: Dichtnut zum Kühlkörper frei, Wände ≥ 1,2 mm und Nutgrund ≥ 1,45 mm rundum, Kühlkörper darüber plan, Frontlippe ohne Spalt, Lichtöffnung frei, Kabelweg in beiden Blockstellungen frei

## Stückliste (je Lampe, Hubmagnet-Variante; Zugstange siehe Tabelle oben)

| Anz. | Teil |
|---|---|
| 1 | Reflektorkörper, Facettenblock, Deckel, Spacer 35 mm (ASA) |
| 1 | Kühlkörper Alu CNC; Frontscheibe PC 3 mm; Klemmrahmen Alu 2 mm |
| 1 | COB-LED 2833-6C6B-200, Wärmeleitpaste, 2 × M3 |
| 4 | Einschmelzmutter M3 + DIN 912 M3 (Kühlkörper ↔ Reflektor) |
| 10 | Einschmelzmutter M3 + DIN 912 M3 (Klemmrahmen ↔ Frontring) |
| 10 | Einschmelzmutter M3 (Taschenrand) + DIN 912 M3 × 50 (bei 35 mm Spacer) |
| 2 | Einschmelzmutter M3 + M3 (Magnet ↔ Deckel) |
| 2 | Welle Ø5 h6 × 40 mm Edelstahl, eingeklebt (z. B. 2K-Epoxid) |
| 1 | Einpressmutter M3 (Montageloch 4,5 mm) + Gewindestift/Gewindestange M3 + Kontermuttern (Zugstange) |
| 1 | Hubmagnet bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm |
| 1 + 1 + 1 | Kabelverschraubung M8 × 1, Blindstopfen M8 × 1 (Mitte), Druckausgleich M6 × 0,75 |
| ca. 2 m | Silikon-Rundschnur Ø2,5 (Kühlkörper, Front, Taschenrand, Spacer) |

Einschmelzmuttern M3: Ø4,5 × 6,5 mm (z. B. Ruthex M3 × 5,7).

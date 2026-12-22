# v15b – Facettenreflektor 130 × 80 mm mit Bi-Funktion, modular hinten (STEP)

Stand: 2026-12-22. Facetten unverändert (`optics/design_v15b.json`, 12 × 7 Facetten, Block 8 × 5 Zellen fährt für Fernlicht 6 mm zurück).
Alle Teile liegen als **echte STEP-Dateien** vor (B-Rep: Facetten als glatte Flächen, Bohrungen als Zylinder), gebaut mit `optics/step_build_v15b_step.py` (CadQuery/OpenCascade).
Der alte Satz mit tiefer Tasche (STL) liegt in `cad/archive_v15b_tiefe_tasche/`.

![Ansichten](../../docs/images/v15b_spacer_ansichten.png)

## Änderungen 2026-12-22

![Reflektor mit Tasche, Block, Einteiler](../../docs/images/v15b_dichtrille.png)

- **Dichtnut Kühlkörper/Reflektor sitzt in allen Reflektoren** (3,2 × 1,9 mm, Schnur Ø2,5). Der Kühlkörper ist unten plan, dort wird keine Nut gefräst. **Nicht mit älteren Teilen mischen:** alter Reflektor + neuer Kühlkörper hat keine Nut, neuer Reflektor + alter Kühlkörper hat zwei, und die Schnur wird nicht gepresst.
- Unter der Nut stehen überall 1,5 mm ASA. Dafür liegen Taschendecke und Blockoberkante 1 mm tiefer (dieser Streifen bekommt 0,1 % des Lichtstroms und bleibt als feste Facette im Reflektor), und der vordere Deckelsteg ist unten 0,8 mm dicker (0,03 % Lichtverlust).
- **Spalt in der Frontlippe geschlossen:** 1 mm hoch, 130 mm breit, führte von der Deckelebene in die Scheibennut (undicht). Er steckt auch in allen älteren STL-Ständen.
- **Kabelweg:** Nut 8 × 4 mm oben im Block, vorher war dem LED-Kabel der Weg in die Tasche versperrt. Kostet rechnerisch 0,4 % Lichtstrom.

## Was neu ist: Raum hinter dem Block per Spacer

Der Reflektor hat hinten nur noch eine flache Tasche (Block + 6 mm Hub + Luft). Der Taschenrand liegt direkt hinter der Kühlkörper-Rückseite und ist die feste Anschlussfläche (10 × M3-Einschmelzmutter, Dichtnut für Ø2,5-Schnur). Dahinter wird gestapelt:

```
Reflektor ─┤ Spacer H (0 / 10 / 20 / 35 mm) ├─ Deckel (trägt Stäbe, Magnet, Verschraubungen)
```

- Reflektor, Block, Kühlkörper, Front bleiben für jede Höhe gleich. Für eine andere Höhe nur `build_spacer(H)` / `build_rods(H)` neu erzeugen.
- Der **Deckel** ist für alle Höhen dasselbe Teil (`deckel_H*.step` unterscheiden sich nur in der Einbaulage). Er trägt die Führungsstäbe Ø5 (6 mm eingepresst), 2 × M3-Einschmelzmutter für den Hubmagneten, M8 × 1 in der Mitte (Schubstange), M8 × 1 für das Kabel, M6 × 0,75 für den Druckausgleich.
- Der **Spacer** hat die Dichtnut auf der Deckelseite; die Nut im Taschenrand dichtet zum Spacer.

| Variante | Spacer | Stablänge Ø5 | Deckelschrauben DIN 912 | Antrieb |
|---|---|---|---|---|
| Schubstange / fest | – (H 0) | 35 mm | M3 × 14 | M4-Gewindestange in der Block-Einschmelzmutter, durch eine Kabelverschraubung M8 (Klemmbereich ≥ 4 mm) in der Deckelmitte: Mutter lösen, schieben, festziehen = Stellung gehalten und dicht |
| Schubstange, mehr Platz | 10 mm | 45 mm | M3 × 25 | wie oben, Stange entsprechend länger |
| Schubstange, mehr Platz | 20 mm | 55 mm | M3 × 35 | wie oben |
| **Hubmagnet** | **35 mm** | **70 mm** | **M3 × 50** | Hubmagnet bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm auf dem Deckel; Kupplung M4-Gewindestift zum Block (Länge nachstellen); Mittelloch M8 mit Blindstopfen |

Der Hubmagnet braucht mindestens 24 mm Spacer (bei 35 mm: 13 mm Luft zwischen Magnet und Block in Fernlichtstellung). Stellringe DIN 705 (Überhubschutz 0,5 mm) passen in allen Höhen, sind bei der Schubstange aber nicht nötig.
Stabende = Lagerende in Abblendstellung (10 mm Lagerüberdeckung in beiden Stellungen, 1 mm Rest-Freigang im Block).

## Dateien (`step/`)

| Datei | Teil |
|---|---|
| `reflektor_koerper.step` | Reflektorkörper ASA mit flacher Tasche, Dichtnut zum Kühlkörper |
| `facettenblock.step` | Facettenblock ASA (Gleitlager Ø7, M4-Einschmelzmutter) |
| `kuehlkoerper_alu.step` | Kühlkörper Alu (CNC), Unterseite plan |
| `deckel_H0/10/20/35.step` | Deckel ASA (ein Teil, vier Einbaulagen) |
| `spacer_10mm / 20mm / 35mm.step` | Spacer-Rahmen ASA |
| `fuehrungsstaebe_H*.step` | 2 × Welle Ø5 h6, Länge 35/45/55/70 mm |
| `gleitlager.step`, `stellringe.step`, `hubmagnet_huelle_H35.step`, `schubstange_M4.step`, `led_2833_200W.step` | Normteile / Hüllkörper |
| `frontscheibe_pc.step`, `klemmrahmen_alu.step` | Front (Zuschnitt auch als DXF in `dxf/`) |
| `baugruppen/v15b_H0_schubstange.step` … `v15b_H35_hubmagnet.step` | komplette Baugruppen mit Namen und Farben |
| `../v15b_fest/reflektor_fest_ohne_block.step` | Optik-Teststück: Facetten durchgehend, ohne Block und Tasche |

Slicer (PrusaSlicer, OrcaSlicer, Bambu Studio) lesen STEP direkt. Drucklage wie bisher: Reflektor mit dem Taschenrand aufs Bett (jetzt 92,5 statt 117 mm hoch), Block mit dem Rücken, Deckel und Spacer mit der Außenseite.

## Prüfung

`python3 optics/step_check_v15b_step.py` (Protokoll: `pruefung_step.txt`):
- alle STEP-Dateien gültig, je ein Volumenkörper (LED: Einzelkörper), nach dem Wiedereinlesen volumengleich
- Frontscheibe, Klemmrahmen gleich dem bisherigen Stand (±0,01 cm³); Kühlkörper +2,1 cm³ (Nut entfallen); Reflektor und Block weichen nur an den Änderungen vom 2026-12-22 ab
- Zusammenbau H 0/10/20/35: keine Überschneidungen (Block in Abblend- und Fernlichtstellung, Stäbe, Lager, Stellringe, Deckel, Spacer, Magnet, Schubstange)
- Block: Bund liegt in Abblendstellung an, 0,2 mm Seitenspiel, 6 mm Hub frei; Stellring 0,5 mm Überhub
- Dichtnuten im Taschenrand und in allen Spacern geschlossen umlaufend
- `python3 optics/step_check_dicht.py`: Dichtnut zum Kühlkörper frei, Wände ≥ 1,2 mm und Nutgrund ≥ 1,45 mm rundum, Kühlkörper darüber plan, Frontlippe ohne Spalt, Lichtöffnung frei, Kabelweg in beiden Blockstellungen frei

## Stückliste (je Lampe, Hubmagnet-Variante; Schubstange siehe Tabelle oben)

| Anz. | Teil |
|---|---|
| 1 | Reflektorkörper, Facettenblock, Deckel, Spacer 35 mm (ASA) |
| 1 | Kühlkörper Alu CNC; Frontscheibe PC 3 mm; Klemmrahmen Alu 2 mm |
| 1 | COB-LED 2833-6C6B-200, Wärmeleitpaste, 2 × M3 |
| 4 | Einschmelzmutter M3 + DIN 912 M3 (Kühlkörper ↔ Reflektor) |
| 10 | Einschmelzmutter M3 + DIN 912 M3 (Klemmrahmen ↔ Frontring) |
| 10 | Einschmelzmutter M3 (Taschenrand) + DIN 912 M3 × 50 (bei 35 mm Spacer) |
| 2 | Einschmelzmutter M3 + M3 (Magnet ↔ Deckel) |
| 2 | Welle Ø5 h6 × 70 mm Edelstahl; 2 Gleitlager Ø5 × 7 × 10; 2 Stellringe DIN 705 A 5 |
| 1 | Einschmelzmutter M4 (Ø5,6 × 8) + Gewindestift M4 + Kontermutter (Kupplung) |
| 1 | Hubmagnet bistabil 12 V, Hub 6 mm, ≤ 26 × 26 × 35 mm |
| 1 + 1 + 1 | Kabelverschraubung M8 × 1, Blindstopfen M8 × 1 (Mitte), Druckausgleich M6 × 0,75 |
| ca. 2 m | Silikon-Rundschnur Ø2,5 (Kühlkörper, Front, Taschenrand, Spacer) |

Einschmelzmuttern M3: Ø4,5 × 6,5 mm (z. B. Ruthex M3 × 5,7).

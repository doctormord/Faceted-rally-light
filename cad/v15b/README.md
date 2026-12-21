# v15b – Facettenreflektor 130 × 80 mm mit Bi-Funktion, modular hinten (STEP)

Stand: 2026-12-21. Optik unverändert (`optics/design_v15b.json`, 12 × 7 Facetten, Block 8 × 5 Zellen fährt für Fernlicht 6 mm zurück).
Alle Teile liegen als **echte STEP-Dateien** vor (B-Rep: Facetten als glatte Flächen, Bohrungen als Zylinder), gebaut mit `optics/step_build_v15b_step.py` (CadQuery/OpenCascade).
Der alte Satz mit tiefer Tasche (STL) liegt in `cad/archive_v15b_tiefe_tasche/`.

![Ansichten](../../docs/images/v15b_spacer_ansichten.png)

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
| `reflektor_koerper.step` | Reflektorkörper ASA mit flacher Tasche |
| `facettenblock.step` | Facettenblock ASA (Gleitlager Ø7, M4-Einschmelzmutter) |
| `kuehlkoerper_alu.step` | Kühlkörper Alu (CNC), Dichtnut in der Unterseite |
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
- Kühlkörper, Frontscheibe, Klemmrahmen gleich dem bisherigen Stand (±0,01 cm³); Reflektor und Block außerhalb der Tasche ±0,1–0,3 cm³ (dünne Haut aus der genaueren Facettenfläche)
- Zusammenbau H 0/10/20/35: keine Überschneidungen (Block in Abblend- und Fernlichtstellung, Stäbe, Lager, Stellringe, Deckel, Spacer, Magnet, Schubstange)
- Block: Bund liegt in Abblendstellung an, 0,2 mm Seitenspiel, 6 mm Hub frei; Stellring 0,5 mm Überhub
- Dichtnuten im Taschenrand und in allen Spacern geschlossen umlaufend; Kühlkörper-Dichtnut unverändert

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

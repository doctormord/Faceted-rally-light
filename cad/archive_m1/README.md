> **Verworfen (2026-12-20):** M1 bringt in der Simulation nur 3–7 % mehr Reichweite bei deutlich größerer Lampe. Weiter mit v15b (`cad/v15b/`). Mechanik-Konzept wurde übernommen.

# M1 – Facettenreflektor 170 × 85 mm mit Bi-Funktion (Hubmagnet)

Stand: 2026-12-20. Konstruktionsstand für Variante **M1** (`optics/design_m1.json`).

![Ansichten](../../docs/images/m1_ansichten.png)

## Kennwerte

| | |
|---|---|
| Öffnung | 170 × 85 mm (Halbellipse, Brennpunkt 26 mm), Reflektortiefe 110 mm |
| Außenmaß Reflektorkörper | 205 × 123,5 × 120 mm (B × T × H), mit Tasche und Deckel 205 × 132,5 × 120 mm |
| Kühlkörper Alu | 205 × 75 × 55 mm |
| LED | 2833-6C6B-200 (COB 200 W), fest auf dem Kühlkörper |
| Bi-Funktion | Facettenblock fährt für Fernlicht 6 mm zurück |
| Facettenblock | 112 × 61 × 56 mm, 140 g ASA (353 g Alu) |
| Innenvolumen (dicht) | 696 cm³ |
| Lichtwerte bei 116 W | Fernlicht 257 kcd, Abblendlicht 216 kcd, Fernlicht auf der Fläche 4801 lm (siehe `docs/benchmark_lazer.md`) |

## Aufbau

- **Reflektorkörper (ASA, gefüllert, verchromt)** mit hinten angeformter Tasche. Die Tasche hat hinten einen 15,5 mm breiten Rand mit 12 M3-Einschmelzmuttern und eine Dichtnut für Silikon-Rundschnur Ø2,5.
- **Taschendeckel (ASA, 144 × 88 × 9 mm)** trägt die komplette Mechanik als **Modul**:
  - 2 Führungsstäbe Ø5 × 60, 6 mm tief eingepresst (x = ±36 mm)
  - Hubmagnet, mit 2 × M3 in Einschmelzmuttern im Deckel verschraubt (x = ±11 mm)
  - Facettenblock auf 2 Gleitlagern, über M4 an den Magnet-Stößel gekuppelt
  - 2 Stellringe als Überhubschutz
- Das Modul wird **von hinten** in die Tasche geschoben, bis der Bund des Blocks an der Schale anliegt. Der Weg ist geprüft und kollisionsfrei. Danach wird der Deckel mit 12 × M3 verschraubt.
- **Anschläge:** Abblendlicht = Bund an der Schale (hart, definiert die Facettenlage). Fernlicht = Hubende des Magneten. Der Stellring greift erst 0,5 mm danach, als Überhubschutz.
- Kabel durch M8 × 1-Kabelverschraubung, Druckausgleich M6 × 0,75 unten in der Tasche.

## Stückliste (je Lampe)

**3D-Druck (ASA)**

| Teil | Datei | Bemerkung |
|---|---|---|
| Reflektorkörper | `stl/reflektor_koerper_druck.stl` | Facetten füllern, schleifen, verchromen |
| Facettenblock | `stl/facettenblock_druck.stl` | wie Reflektor; alternativ Alu gefräst |
| Taschendeckel | `stl/taschendeckel_design.stl` | flach drucken, Innenseite nach oben |

**Zuschnitt / Fertigung**

| Teil | Datei |
|---|---|
| Kühlkörper Alu (CNC) | `stl/kuehlkoerper_alu_design.stl` |
| Frontscheibe PC 3 mm, hartbeschichtet | `dxf/frontscheibe_pc_3mm.dxf` |
| Klemmrahmen Alu 2 mm | `dxf/klemmrahmen_alu_2mm.dxf` |

**Normteile**

| Anz. | Teil | Wofür |
|---|---|---|
| 1 | COB-LED 2833-6C6B-200 + Wärmeleitpaste | Lichtquelle |
| 2 | Zylinderschraube M3 (Länge nach LED-Platine) | LED auf Kühlkörper |
| 6 | Einschmelzmutter M3 (Ø4,5 × 6,5, z. B. Ruthex) + Zylinderschraube M3 DIN 912 A2 | Kühlkörper ↔ Reflektor |
| 12 | Einschmelzmutter M3 + Zylinderschraube M3 DIN 912 A2 | Klemmrahmen ↔ Frontring |
| 12 | Einschmelzmutter M3 + **Zylinderschraube M3 × 14 DIN 912 A2** | Taschendeckel ↔ Rand (9 mm Deckel + 5 mm Einschraubtiefe) |
| 2 | Einschmelzmutter M3 + Zylinderschraube M3 (Länge nach Magnetflansch + 5 mm) | Hubmagnet ↔ Deckel |
| 2 | Präzisionswelle Ø5 h6/h8 × 60 mm, Edelstahl | Führungsstäbe (Presssitz im Deckel) |
| 2 | Gleitlager Ø5 × 7 × 10 (z. B. igus iglidur J, JSM-0507-10) | im Block eingepresst |
| 2 | Stellring DIN 705 A 5 (Ø10 × 6) mit Gewindestift | Überhubschutz |
| 1 | Einschmelzmutter M4 (Ø5,6 × 8) | Kupplung im Block |
| 1 | Gewindestange/-stift M4 + Mutter M4 (Kontermutter) | Kupplung Magnet-Stößel ↔ Block |
| 1 | Hubmagnet, bistabil 12 V, Hub 6 mm (siehe unten) | Antrieb |
| ca. 2 m | Silikon-Rundschnur Ø2,5 | alle Dichtnuten, beim Einlegen ablängen (Deckel ca. 36 cm) |
| 1 | Kabelverschraubung M8 × 1 | Kabeldurchführung |
| 1 | Druckausgleichselement M6 × 0,75 (z. B. Gore PolyVent XS) | Druckausgleich |

## Anforderungen an den Hubmagneten

Den genauen Typ habe ich noch nicht festgelegt. Die Konstruktion setzt voraus:

- **Bauart:** bistabil (Permanentmagnet hält beide Endlagen stromlos), Push-Pull, 12 V, Umschalten per Impuls (Polwechsel)
- **Hub:** 6 mm
- **Hüllmaß:** höchstens 26 × 26 × 35 mm (ohne Stößel), Befestigung mit 2 × M3 im Abstand 22 mm (sonst Bohrbild im Deckel anpassen: `msx` in `build_m1.py`)
- **Stößel:** mit M4-Gewinde oder Gewindebohrung, alternativ ein M4-Gewindestift
- **Haltekraft in beiden Endlagen:** mindestens 10–15 N. Der Block wiegt 140 g, das entspricht etwa 10 g Beschleunigung bei Rallye-Erschütterung.
- Optional: Kugeldruckstück als zusätzliche Rastung

Falls ein Magnet nur monostabil verfügbar ist: Feder für die Abblendlicht-Lage und Dauerstrom für Fernlicht. Dann die Wärme im geschlossenen Gehäuse beachten.

## Montage und Justage

1. Einschmelzmuttern setzen: 6 (Kühlkörper) und 12 (Frontring) im Reflektor, 12 im Taschenrand, 2 im Deckel, 1 M4 im Block.
2. Gleitlager in den Block pressen. Führungsstäbe in den Deckel pressen (6 mm, rechtwinklig mit Lehre).
3. Magnet auf den Deckel schrauben. M4-Kupplung in den Stößel drehen, Block auf die Stäbe schieben, Stellringe aufsetzen (noch lose).
4. **Kupplung einstellen:** Den Magnet in die Abblend-Endlage (vorn) schalten. Das Modul ohne Rundschnur provisorisch einsetzen und die M4-Kupplung so verstellen, dass der Bund gerade an der Schale anliegt, mit etwa 0,1 mm Vorspannung (Block lässt sich nicht mehr nach vorn drücken). Kontern.
5. Magnet in die Fernlicht-Endlage schalten. Stellringe 0,5 mm hinter dem Gleitlager festziehen.
6. Rundschnur in die Deckelnut einlegen, Modul einsetzen, Deckel mit 12 × M3 × 14 über Kreuz anziehen (handfest, ASA).
7. LED mit Wärmeleitpaste auf den Kühlkörper, Kühlkörper mit Rundschnur auf den Reflektor, Frontscheibe mit Rundschnur und Klemmrahmen montieren.
8. Funktionsprüfung: mehrfach schalten, auf Rütteln prüfen, ob der Block in beiden Lagen hält.

## Wärme

Der Facettenblock liegt direkt unter der LED. Verchromtes ASA (Wärmeformbeständigkeit ca. 95 °C) begrenzt den Dauerbetrieb im geschlossenen Gehäuse grob auf **20–35 W elektrisch**, je nach Fahrtwind. Das ist eine Abschätzung, keine Messung. Vor dem Betrieb mit voller Leistung: Temperatur am Block messen (Thermoelement an den Facetten nahe der LED), oder den Block aus Alu fräsen.

## Prüfungen (alle bestanden)

Erzeugt mit `optics/build_m1.py`, Protokoll in `m1_pruefung.txt` und `pruefung.json`:

- Kollisionen aller Teile in beiden Stellungen: 0 mm³
- Spalt Block ↔ Öffnung 0,2 mm, Block ↔ LED-Teile mindestens 0,5 mm
- Magnet-Luft in Fernlicht 2 mm, Stellring 0,5 mm Überhub, Lagerüberdeckung 10 mm
- Einschiebeweg des Moduls (Deckel + Mechanik + Block) von hinten bis in Einbaulage: kollisionsfrei
- Wandstärken an allen Einschmelzmuttern, Bohrungen und Verschraubungen: in Ordnung (min. 3,2 mm am Deckelrand)
- Dichtheit in beiden Stellungen: dicht. Alle STL-Dateien sind geschlossen (wasserdicht).

## Neu erzeugen

```bash
cd optics
DESIGN=design_m1.json REFL_H=110 TAB_X=72.5 SCREW_KEEPOUT="-57,-88,57,32" OUT=m1 python3 build_m1.py export
OUT=m1 python3 make_views_m1.py
```

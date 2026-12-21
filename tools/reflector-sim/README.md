# Reflektor-Simulation

Reflektor mit Facettenblock interaktiv: Blockstellung (Abblend-/Fernlicht), 3D-Ansicht, Schnitt, Strahl seitlich, Fahrersicht; echte Farben oder Falschfarben, Lux im Luftraum, Lichtstrom, Dunst, Montagehöhe. Daten: `beams.bin`/`beams.json` (vorab gerechnete Strahlen, Design v15b; erzeugt mit `optics/beams_v15b.py` und `optics/export_glb_v15b.py`), Modell `lampe_block.glb` (v15b mit flacher Tasche, Spacer 35 mm und Deckel mit Hubmagnet; aus den STEP-Teilen in `cad/v15b/step/` über `optics/step_assemble.py` + `optics/export_glb_v15b.py`).

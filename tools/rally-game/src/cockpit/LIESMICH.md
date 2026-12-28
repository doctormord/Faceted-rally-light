# Cockpits als GLB
Export der Innenräume aus `index.html`, Objekt `INNEN`, Funktion `bau(trabi)`. Selbst erzeugt bis auf das Handmodell (MIT, siehe unten). Das Spiel lädt die Dateien nicht.

- Autoraum: +x links (Fahrerseite), +y oben, +z vorn, Meter, Ursprung wie das Automodell.
- `cockpit_trabant.glb`: 139 000 Dreiecke, Auge (0.31, 1.185, -0.06), Lenkrad (0.31, 0.865, 0.385), Neigung 0.46 rad. Passt zum Trabant in `models/`.
- `cockpit_subaru.glb`: 178 000 Dreiecke, Auge (0.36, 1.180, -0.09), Lenkrad (0.36, 0.835, 0.375), Neigung 0.36 rad. Passt zum Subaru in `models/`.
- Drehteile: `Lenkrad` und `Hand_links`/`Hand_rechts` drehen um die örtliche z-Achse von `Lenksaeule_Achse`. Die Hände folgen bis 0.40 rad nach oben und 0.36 rad nach unten, danach rutscht der Kranz durch. `Aermel_*` zeigen vom Handgelenk zum Ellbogen, siehe `INNEN.greifen`.
- Farben sind linear in den Materialien, Hände und Ärmel tragen Eckenfarben mit eingerechneten Rillen. Feine Körnung und Innenlicht stehen in `INNEN.stoff`.
- Bildwinkel innen: 52° in der Höhe, hochkant 72°.
- Haltung der Hände: Griff 0,06 rad über der Waagerechten (`GR` in `INNEN.haende`). Finger hinter dem Kranz, Daumen vorn am Kranz entlang, Handrücken zum Fahrer. Der Unterarm zeigt vom Handgelenk zum Ellbogen: vom Lenkrad aus seitlich 0,205 m (Subaru) oder 0,195 m (Trabant), 0,20 m tiefer, 0,40 m zum Fahrer. Beim Lenken geht der Ellbogen um 45 % der Höhe des Handgelenks mit (`INNEN.greifen`).
- Handmodell: „generic-hand“ aus `@webxr-input-profiles/assets`, MIT, Copyright 2019 Amazon (`HANDMODELL_LIZENZ.md`). `griff.py` schließt die Finger Glied für Glied, bis sie den Kranz berühren, und schreibt das Ergebnis als `GRIFF` in `index.html`. Handschuh, Stulpe und Ärmel sind selbst gemacht.
- Im GLB tragen die Hände Eckenfarben (Leder, Wildleder, Eigenschatten). Nähte, Falten und Relief rechnet im Spiel `INNEN.handschuh` aus der Lage an der flachen Hand. Dieselbe Lage steht im GLB: UV0 = (b, c)·5 + 0,5, UV1.x = a·5 + 0,5; a Handrücken, b Daumenseite, c Fingerrichtung, in Metern.

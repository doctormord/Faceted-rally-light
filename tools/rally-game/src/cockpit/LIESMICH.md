# Cockpits als GLB
Export der Innenräume aus `index.html`, Objekt `INNEN`, Funktion `bau(trabi)`. Selbst erzeugt, keine fremden Modelle. Das Spiel lädt die Dateien nicht.

- Autoraum: +x links (Fahrerseite), +y oben, +z vorn, Meter, Ursprung wie das Automodell.
- `cockpit_trabant.glb`: 139 000 Dreiecke, Auge (0.31, 1.185, -0.06), Lenkrad (0.31, 0.865, 0.385), Neigung 0.46 rad. Passt zum Trabant in `models/`.
- `cockpit_subaru.glb`: 178 000 Dreiecke, Auge (0.36, 1.180, -0.09), Lenkrad (0.36, 0.835, 0.375), Neigung 0.36 rad. Passt zum Subaru in `models/`.
- Drehteile: `Lenkrad` und `Hand_links`/`Hand_rechts` drehen um die örtliche z-Achse von `Lenksaeule_Achse`. Die Hände folgen bis 0.36 rad nach oben und 0.8 rad nach unten, danach rutscht der Kranz durch. `Aermel_*` zeigen vom Handgelenk zum Ellbogen, siehe `INNEN.greifen`.
- Farben sind linear in den Materialien, Hände und Ärmel tragen Eckenfarben mit eingerechneten Rillen. Feine Körnung und Innenlicht stehen in `INNEN.stoff`.
- Bildwinkel innen: 52° in der Höhe, hochkant 72°.
- Haltung der Hände: Griff 0,30 rad über der Waagerechten (kurz über 9 und 3 Uhr). Die Mittelhand läuft 0,56 rad schräg nach unten zum Handgelenk (`INNEN.NEIG`), der Unterarm zeigt von dort zum Ellbogen: vom Lenkrad aus seitlich 0,300 m (Subaru) oder 0,205 m (Trabant, schmale Kabine), 0,13 m tiefer, 0,42 m zum Fahrer. Beim Lenken geht der Ellbogen um 45 % der Höhe des Handgelenks mit (`INNEN.greifen`).

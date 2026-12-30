# Blechspiegel: Animation und 3D-Ansicht

Zeigt, wie aus einem flachen Alublech der Spiegel der geteilten Lampe wird (`cad/variante_geteilt/`, ungetestet).

- `index.html`: Animation in 12 Schritten, rund 2 Minuten, vom Einlegen des Blechs bis zum Lichtbild auf einer Wand in 10 m. Anhalten, springen, Tempo ändern, Ansicht drehen.
- `ansicht.html`: drehbare Ansicht mit den Reitern Formen, Schneiden, Einkleben und Lampe.

Start über einen lokalen Webserver im Repo-Root (`python3 -m http.server 8000`), three.js kommt vom CDN.

## Was gerechnet ist
- Form des Blechs beim Biegen und Pressen: vereinfachte Plattenrechnung zwischen Schale, Niederhalter und Stempel. Falten, Reibung, Rückfederung und Risse sind **nicht** enthalten.
- Strahlen und Lichtbild: Raytracer mit 85 % Reflexion.

## Daten neu erzeugen
Nach Änderungen am CAD in `erzeugen/` nacheinander:

```bash
python3 netze.py     # STEP-Teile und Blech als Netze, einzelne Teile per Name möglich
python3 umform.py    # Umformung des Blechs
python3 daten.py     # Schlüsselbilder, Schnittlinie, Dichtschnüre, Strahlen
python3 licht.py     # Lichtverteilung
```

Braucht numpy, scipy, shapely 2.1 oder neuer, cadquery und gcc (für den Raytracer).

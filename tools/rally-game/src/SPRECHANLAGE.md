# Beifahrer: was in den Aufnahmen steckt und was das Spiel rechnet

Zum Nachbauen in einer anderen Engine. Code: `sprechanlage()` und `VO` in `index.html`.

**Kurz:** Die Aufnahmen sind saubere Studiostimmen. Funkklang, Zittern, Fahrgeräusch, Rauschen und Pfeifen entstehen erst im Spiel. Wer nur die Aufnahmen austauscht, bekommt also eine wachere Stimme, aber kein Zittern und keine Rückkopplung.

## In den Aufnahmen (`ansage/<sprache>_<stimme>.json`)

- `{Schlüssel: [[ruhig], [angespannt], [dringend]]}`, je Lage mehrere Fassungen, Ogg Opus mono 24 kbit/s in Base64. Vorsätze der Schlüssel: `> ` „in“, `~ ` „folgt“, `! ` Zuruf (`wild`, `schnell`, `baum`, `wdh` „Ich wiederhole“, `knapp` „Das war knapp“).
- Auswahl: je Schlüssel und Lage alle Fassungen in zufälliger Folge durchspielen, erst dann neu mischen, nie zweimal hintereinander dieselbe. Bei weniger als drei Fassungen die Nachbarlage dazunehmen. Abspieltempo zufällig ±1,5 %.
- Stimmen: Chatterbox Multilingual V3 (MIT, resemble-ai), „Berta“ und „Emil“, für alle Ansagen in beiden Sprachen. Je fünf Ansagen in einem Satz gesprochen und an der Textausrichtung getrennt, jede von einer Spracherkennung geprüft; einzeln gesprochen fängt das Modell bei so kurzen Texten an zu plappern. Lage 2 und Zurufe sind wirklich gerufen, nichts ist nachträglich in Tonhöhe oder Tempo verändert.
- Schon enthalten: Betonung und Sprechtempo je Lage, Hochpass 130 Hz, +4 dB bei 3 kHz, −2 dB bei 300 Hz, Verdichtung 2,5:1 ab −24 dB, gleiche Lautheit (−15 dBFS der gesprochenen Teile), Stille abgeschnitten.
- Nicht enthalten: alles aus dem nächsten Abschnitt.

## Live im Spiel

Reihenfolge der Kette:

1. **Stimme verdichten** (`vorn`): Schwelle −36 dB, Knie 8 dB, 6:1, Ansprechen 3 ms, Rücklauf 90 ms.
2. **Zittern Tonhöhe** (`hals`): Verzögerung 12 ms, von der Zitterschwingung um effektiv 0,7 ms × w verstellt (interpolierend lesen).
3. **Zittern Lautstärke** (`mund`): Verstärkung 1 + 0,28 × w × Schwingung. Dieselbe Schwingung wie bei der Tonhöhe.
4. **Fahrgeräusch dazu** (`wg`): Motor, Reifen, Wind und Effekte mit Faktor 0,09, ohne Musik. Abgriff hinter dem Effektregler (0,62, während einer Ansage 0,40). Der direkte Weg des Fahrgeräuschs bleibt daneben unverändert.
5. **Filter:** Hochpass 330 Hz (Q 0,8 dB) und 300 Hz (0,6 dB), Glocke 1500 Hz, Q 1,1, +7 dB.
6. **Gemeinsam verdichten** (`komp`): Schwelle −22 dB, Knie 6 dB, 6:1, Ansprechen 4 ms, Rücklauf 180 ms. Hier drückt die Stimme das Fahrgeräusch weg, in den Pausen kommt es zurück.
7. **Übersteuern:** Faktor 0,62, dann `tanh(2,2·x + 0,12) − tanh(0,12)`, zweifach überabgetastet.
8. **Tiefpass** 4600 Hz (0,8 dB) und 5000 Hz (0,6 dB). Bei 3300 und 3500 Hz verschwand das „s“ in „links“.
9. **Leitung dazu:** Rauschen (Bandpass 1700 Hz, Q 0,7, Faktor 0,02) und Lichtmaschine (Dreieck, Grundton Drehzahl/60 × 2,7 × 6 Hz mit 0,7 und doppelter Ton mit 0,3, Tiefpass 3 kHz, Faktor 0,02). Beides liegt ohne Stimme bei 0,4 und schwillt mit ihr auf 1 (Zeitkonstante 0,25 s hin, 0,7 s zurück).
10. **Mischung** nach Regler „Funkklang“ f (ab Werk 0,8): Funkweg × 0,88 × (1 − (1 − f)²), klare Stimme nach Schritt 3 × (1 − f)².

Achtung: Der `DynamicsCompressorNode` im Browser hebt den Pegel selbst wieder an, nach der Web-Audio-Spezifikation um (Absenkung bei Vollpegel)^0,6. Das sind gerechnet rund 18 dB bei `vorn` und rund 10 dB bei `komp`. Andere Verdichter brauchen das als feste Verstärkung. Bei Filtern vom Typ Hoch- und Tiefpass ist Q im Browser in dB angegeben.

**Zitterschwingung:** Summe aus 24 Sinustönen mit zufälliger Phase von 3 bis 10,7 Hz (Abstand 1/3 Hz, auf 1/8 Hz gerundet, damit eine Schleife von 8 s nahtlos ist), auf Effektivwert 1 gebracht.

**Stärke w** (`VO.ruetteln`, 0 bis 1, alle 50 ms, geglättet mit 80 ms):

- `min(1, Tempo / 30 m/s) × (Asphalt 0,22, sonst 0,5) + min(0,6, (Rütteln − 0,8) / 9)`
- Rütteln ist die senkrechte Beschleunigung der Karosserie in m/s² (Betrag, mit 40 1/s geglättet, klingt mit 4 1/s ab).
- In der Luft und im Stand 0.

**Einzelne Schläge** (`stoss(h)`, h 0 bis 1, bei Schlagloch und Landung ab 3 m/s, dort h = Einfedertempo / 7): Verzögerung um 1,2 ms × h kürzer (Zeitkonstante 18 ms) und nach 50 ms zurück (40 ms), Lautstärke der Stimme kurz auf 1 + 0,45 × h (12 ms) und zurück (50 ms).

**Leitung offen**, solange gefahren wird und keine Pause ist: Rauschen, Pfeifen und Fahrgeräusch werden zusammen mit 0,6 s ein- und mit 0,4 s ausgeblendet. Es gibt keine Sprechtaste.

## Wann angesagt wird

Nicht nach Entfernung, sondern nach dem Bremspunkt (`VO.tempo`, `VO.voraus`, `VO.hinweis`):

1. Tempoprofil des Selbstfahrers für Strecke, Belag, Wetter und Auto nehmen, daraus rückwärts das höchste Tempo je Meter mit halber Haftung als Bremsleistung (0,5 × µ × g).
2. Zehnmal je Sekunde oder öfter vom jetzigen Tempo aus 16 s vorausrechnen (Vollgas bis zum Profil, dann bremsen). Der Bremspunkt einer Kurve ist der letzte Höchststand des Tempos davor. Ohne Bremsen gilt 0,8 s vor dem Hinweis, hinter Sprung, Kuppe und Senke spätestens deren Stelle.
3. Ansagen, sobald die Restzeit bis zum Bremspunkt nur noch für das Sprechen und 1,2 s Reaktion reicht.
4. Käme die nächste Ansage nach dieser zu spät, wird sie angehängt („Rechts 3, in Links 1“), höchstens vier zusammen.

## Gemessen

Dauerton 1 kHz, Funkklang 80 %, Schwankung am Ausgang (Effektivwert): w 0,25 Tonhöhe 0,8 %, Pegel 3 %; w 0,5 Tonhöhe 1,6 %, Pegel 11 %; w 1 Tonhöhe 2,6 %, Pegel 33 %.

## Schnitt und Prüfung (seit 29.12.2026)
- Fünf Ansagen werden als ein Satz aufgenommen. Geschnitten wird nur in echten Pausen ab 0,08 s. Folgt nach einer Pause nur ein kurzer Rest oder ein Zischlaut, der nicht zur nächsten Ansage passt, gehört er noch zur vorigen. Der erste Schnitt lag oft in der stummen Stelle vor dem „s“ von „links“, das „s“ fehlte dann.
- Jede Aufnahme wird einzeln abgehört, nicht im Satz. Richtung, Zahl und „lang“ müssen wörtlich stimmen.
- Bertas Aussprache im Deutschen folgt einer Muttersprachlerin (kein gerolltes R), die Klangfarbe bleibt gleich: Der Sprachteil von Chatterbox bekommt eine andere Vorlage als der Klangteil.

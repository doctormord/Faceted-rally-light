# History

Append-only. Neue Einträge unten anhängen. Frühere Phasen sind aus dem Chatverlauf und den Arbeitsnotizen rekonstruiert; exakte Daten liegen dafür nicht vor, die Reihenfolge stimmt.

---

## Phase 1 – Konzept und erste Reflektoren (Design v1 … v7)

- Ziel des Nutzers: facettierter Reflektor wie Supernova M99 für eine vorhandene 200-W-LED (Platine mit 18 mm Lochabstand). LED oben, strahlt nach unten auf den Reflektor.
- Gewünschtes Lichtbild wie Fahrrad/Kfz: scharfe obere Hell-Dunkel-Grenze, gute Seitenausleuchtung, Vorfeld nicht zu hell. Effizienz wichtiger als eine sehr breite Keule.
- Einsatz: mit wenig Watt im Straßenverkehr, sonst Wald- und Wiesenwege, eventuell am Rennwagen. Größe ~100 mm ok, Leistung bis 200 W mit Kühlkörper und Fahrtwind.
- Fertigung: Test in ASA drucken, füllern, verchromen; bei Erfolg Epoxy/Resin. Keine Nacharbeit (z. B. Lackstift an Facettenstufen), glatte Außenflächen.
- Eigener Raytracer (`trace.c`, Lambert-Quelle 6 × 6 Chips, 85 % Spiegelreflexion) und Facetten-Optimierer (Gier/Nick je spiegelsymmetrischem Facettenpaar).
- Parameterstudien: Brennweite (f 20/26/32), Seitenlicht (`design_s*`, `sf`, `sp`, `spw`), Vorfeld, Schilderlicht. Ergebnis: f = 26 mm, Öffnung Halbellipse 130 × 80 mm, 12 × 7 Facetten.

## Phase 2 – CAD v12/v13 mit verschiebbarer LED

- v13: wie v7, sechs Facettenpaare mit horizontaler Wölbung für Seitenlicht. README-Werte: Spitze 9,1 kcd je 1000 lm bei −1,6° unter der Grenze, Breite 50 % bei ±6°, 10 % bei ±32°, Grenze 50 → 1 % innerhalb 1°.
- Fernlicht nur mit einer LED und einem Reflektor: LED-Mount auf Kupferschlitten, per Schubstange/Bowdenzug nach vorn verschiebbar, zwei Rastpositionen. Nutzerwunsch: kein bloßes Hochkippen, Fernlicht soll auch Bäume weiter oben ausleuchten.
- Konstruktion: Reflektorkörper ASA, Alu-Kühlkörper (CNC), Frontscheibe PC 3 mm hartbeschichtet mit Alu-Klemmrahmen, Silikon-Rundschnur, Druckausgleich M6 × 0,75, Kabelverschraubung M8. Schraubenprüfung (Einschraubtiefen, Wandstärken) und Stückliste erstellt.
- Wärmebilanz: Kühlkörper ~54 W im Stand, ~135 W bei 25 km/h, ~240 W bei 100 km/h; ASA-Reflektor-Hotspot begrenzt (Chromspray ~20/35 W, Alu bedampft ~45/80 W). Für 200 W muss der Reflektor aus Aluminium sein.

## Phase 3 – Bi-Funktion mit verschiebbarem Facettenblock (v14)

- Nutzer bevorzugt einen verschiebbaren Facettenblock statt verschobener LED: einfacher und besser.
- `optimize_bi2.py`: gemeinsame Optimierung Abblend-/Fernlicht; Facetten außerhalb des Blocks wirken in beiden Stellungen, Blockfacetten haben im Fernlicht eigene Bilder (Block 6 mm zurück).
- v14: Block 6 × 4 Zellen. Erste Konstruktion mit Hubmagnet und Führungsstäben (`cad/alternative_blockverschiebung_v14/`).
- Werkzeuge entstanden: **Reflektor-Simulation** (Facettenblock interaktiv, Blockstellung, 3D-Lichtkegel, Falschfarben, Lux im Luftraum) und **Lichttest-Strecke** (Lampen A/B, Szenen Landstraße/Stadt/Waldtrail, Wetter, Montage Fahrrad/Pkw/SUV-Dach).

## Phase 4 – Nachtrally (Spiel)

- Rallye-Spiel mit den echten Lichtverteilungen („Gamification ist wichtig“). three.js 0.170, Dunst-Pass mit Lampen-Streulicht, Bloom, AgX.
- Viele Runden Fahrphysik nach Nutzerkritik („warum so schlecht und nicht geprüft?“): Einspurmodell 240 Hz, vier Federbeine mit Stabis, Radlasten fürs Reifenmodell, Traktion/Durchdrehen, ABS, ESP, Handbremse blockiert hinten, sequenzielles Getriebe mit Zündunterbrechung, Kupplung, Abwürgen, Rückwärtsgang, Sprünge. Seitdem werden Änderungen mit Fahrmanövern geprüft (Querbeschleunigung 0,7–0,87 g, 100–0 in ~54 m, 0–100 ~4,5 s).
- Inhalte: Rallyeauto, Downhill-Bike, Prüfungen WP1–3 (Wald), WP4 Steppe, zwei Bike-Trails; Nacht/Dämmerung, Regen/Schnee; Dunst, Grundlicht, Bloom, Lichtstrom, Neigung einstellbar; Lampenwechsel während der Fahrt; Haubenkamera; Touch- und Neigungssteuerung; Punkte, Rehe, Zwischenzeiten, Geisterauto, Synthwave.
- Standardwerte auf Nutzerwunsch: Dunst 2 %, Grundlicht 1,3 lx, Bloom 4 % (Regler-Maximum = 30 % der früheren Stärke).
- Eigene LED zweifach am Auto (90 cm Abstand wie normale Scheinwerfer), Regler für Lichtstrom und Neigung.

## Phase 5 – v15: größerer Block

- Nutzer: „Einfacher und besser ist ein größerer Block in der Verschiebung, weil 200 W in kleiner bekommen wir aktuell eher nicht.“ (Modul sitzt auf massivem Kupfer-Heatspreader.)
- v15a/v15b: Block 8 × 5 Zellen (74 % des Lichtstroms), Fernlicht auf den Horizont gebündelt (`HSIG=7 HV0=0.8 HVS=1.8`).
- Fernlicht je Auto (Paar): v14 2 × 3000 lm 87 kcd → v15b 111 kcd; 2 × 6000 lm 222 kcd. H7-Tabelle 150 kcd. Abblend-Seitenlicht bei ±30° 1,7 → 0,9 kcd.
- Nutzer: „Über 6000 Lumen sind wir die Kings.“

---

## 2026-12-20

### Motorsound
- Spezifikation des Nutzers für 9 DSP-Schichten umgesetzt (`engine_dsp.js`, offline geprüft).
- Danach auf Wunsch ersetzt durch die Engine aus dem **Rallye 9-Layer DSP Soundgenerator** des Nutzers (`tools/sound-generator/`), mit dessen Mixer-Werten, im AudioWorklet (Fallback ScriptProcessor), über den Hall der Strecke.
- Vier Motoren (4-Zyl WRC, 5-Zyl Gruppe B, Boxer, Trabant 800 RS 2T), Turbo-Umschaltung Surge/BOV, Menü „Motor & Sound“ mit 9-Kanal-Mixer (Solo/Mute/Pegel), Tastern „Motor-Simulation“, „Flat-Shift-Test“ (Trabant: Gasstöße), „Gas halten“.
- Motorwahl setzt Begrenzer, Schaltpunkte, Leerlauf und Leistung. Demo-Fahrlogik des Generators blieb immer im 1. Gang (Drehmassen-Zuschlag 0,016·i²); in der Simulation auf 0,0035 gesetzt.
- Geprüft: offline alle Motoren × Hörpositionen ohne NaN; im Spiel Begrenzer, Zündunterbrechung, Schub/ALS, Kamerawechsel, Stumm in der Pause.

### Trabant-Fahrzeugprofil
- Nutzer: „Ja“ zu eigenem Fahrverhalten. 720 kg mit Fahrer, 60 % vorn, Frontantrieb; Federn, Dämpfer, Stabis, Trägheiten mit der Masse skaliert.
- Gemessen: Trabant 0–100 10,2 s, Bremsen 100–0 47 m, untersteuert unter Last, Lastwechsel bis 27° Schräglauf, fängt sich. Rallyeauto unverändert (0–100 4,7 s).

### Grafik-Überarbeitung (Ziel: DiRT-3-Anmutung)
- Nutzerentscheidungen: alle vier Bereiche (Auto, Straße/Boden, Bäume, Atmosphäre/Streckenrand), nur Nacht und Dämmerung, zwei Qualitätsstufen.
- Auto: WRC-Schrägheck (flache Haube, steile Scheibe, Heckscheibe, breite C-Säule), eigene Lackierung (keine echten Marken), Staub wächst über die Prüfung, Heckleuchten, Flügel, Schmutzfänger.
- Wald aus Zweig- und Laubkarten mit Wind, Waldboden mit Nadelstreu/Moos, staubiges Bankett, Gras, runde Felsen, feinerer Schotter mit Fahrspuren.
- Streckenrand: Absperrband, Banner (erfundene Partner: Facetten-LED, Kupfer-Heatspreader, 200 W COB, ASA + Chrom), Strohballen, Zuschauer mit Warnwesten und Stirnlampen. Staubfahne (nachts vom Rücklicht rot angestrahlt), Bewegungsunschärfe, leichte Farbabstimmung.
- Leistung: Vegetation in 100-m-Kacheln mit drei Detailstufen, Auto-Teile zusammengefasst. Dreiecke Hoch 11,5 → 1,75 Mio., Mobil 2,2 → 0,52 Mio.; Zeichenaufrufe 531 → 407 bzw. 286 → 229.
- Straßen-Albedo auf den alten Stand kalibriert (Lampenvergleich unverändert). Behoben: abgeschnittener Himmel auf der Steppe.

### Benchmark Lazer Sentinel 7" Elite
- Herstellerdaten: Boost 10 248 lm / 116 W, 1 lx bei 616 m (→ ~380 kcd), 65° × 18°; Low/E-Mark 2049 lm / 23 W, 1 lx bei 276 m, Ref. 12,5.
- Kombi-Modell (Spot + Breit) aus den Herstellerdaten. Fairer Vergleich bei gleicher elektrischer Leistung: Lazer ~1,5–1,8× Spitze und 20–35 % mehr Reichweite; Eigenbau 15–45 % mehr Licht auf Straße und Rand, bei 23 W dreimal so große Fläche ≥ 10 lx; Eigenbau-Abblendlicht ohne Licht über dem Horizont (Lazer Low 37 %). Details `docs/benchmark_lazer.md`.
- Test engerer Hotspot (v15c, HSIG 4): Fernlicht +12–24 %, Abblend-Seitenlicht halbiert → nicht übernommen.
- Nutzer: „Unsere Fernlichtumschaltung ist schon geiler, weil wir das Lichtbild variieren.“ Auftrag: die vorgeschlagenen Änderungen (breite, flache Öffnung; Spot aus LED-fernen, Breite aus LED-nahen Facetten) als Variante rechnen.
- `optimize2.py`/`optimize_bi2.py` um einstellbare Öffnung und Raster erweitert (`RR`, `RRZ`, `RNX`, `RNZ`). Varianten W1 (200 × 90 mm, Block mittig) und W2 (200 × 90 mm, Block = LED-ferne Reihen über die volle Breite, HSIG 5) gestartet.

### Repository
- Repo `doctormord/Faceted-rally-light` angelegt: Werkzeuge, Optik, CAD, Benchmark, Doku (README, CLAUDE.md, history, handover, backlog). Alle Werkzeuge aus der neuen Struktur geladen und geprüft.

### Varianten breite, flache Öffnung – Ergebnis
- W1/W2 (200 × 90 mm, 18 × 8 Facetten) mit den Seitenlicht-Gewichten von v15b: +26–33 % Fernlicht-Spitze, aber Seitenlicht bei ±30° fast weg (0,88 → 0,09 kcd bei 3000 lm). Breite Öffnung bündelt ohne stärkere Gewichtung zu stark.
- W1s/W2s mit SPF 0,12 / SPW 60: **W1s** (Block 10 × 5 mittig, 72 % Lichtstrom) gegenüber v15b: Fernlicht-Spitze +17 %, Abblend-Spitze +28 %, Abblend nutzbar 56,5 → 64 %, Fläche ≥ 3 lx +14–15 %, Seitenlicht ±30° +55 % (Abblend) / +84 % (Fern), Blendpunkt niedriger; Abblend ±20° −8 %.
- Feste Vorgabe „Spot aus LED-fernen Facetten“ (W2/W2s, Block = untere Reihen über die volle Breite, 41 % Lichtstrom) schlechter als freie Zuordnung → verworfen.
- Gegen Lazer Boost bei 116 W: W1s Spitze 76 %, Reichweite 87 %, aber 35 % mehr Fläche ≥ 3 lx und 43 % mehr Licht auf Straße und Rand.
- Kosten: Lampe 200 statt 130 mm breit, Reflektor bis 70 statt 36 mm tief.

### M1 – Öffnung 170 × 85 mm, kompletter CAD-Satz
- Nutzer: „ganz schöner öcken. 170x85 klingt gut, mache dafür das komplette design fertig, auch mit unserer verstellung, das alles passt.“
- Zwischengrößen gerechnet (Öffnung 170 × 85 mm, 16 × 8 Facetten, Block 10 × 5 mittig): **M1** (SPF 0,12 / SPW 60, HSIG 7), M2 (SPF 0,08 / SPW 40), M3 (wie M2, HSIG 6). Bei 116 W: M1 Fernlicht 257 kcd, Abblend 216 kcd, nutzbar 56,3 %, Fernlicht auf der Fläche 4801 lm (v15b 4231 lm); M3 290/245 kcd, aber Seitenlicht ±20° −31 %. **M1 für die Konstruktion gewählt** (ausgewogen). Mechanik ist für M1–M3 gleich.
- `optics/build_m1.py`: Reflektor 110 mm tief, Facettenblock mit Bund als Abblend-Anschlag, 2 Führungsstäbe Ø5 mit Gleitlagern, bistabiler Hubmagnet (Hüllmaß 26 × 26 × 35, Hub 6), M4-Kupplung, Stellringe als Überhubschutz, Kühlkörperschrauben aus Tasche und Durchbruch herausgelegt.
- Gefunden: Der Block war nicht montierbar (Bund größer als die Öffnung, Tasche hinten geschlossen – Fehler auch schon in v14). Lösung: Tasche hinten offen, **verschraubter Taschendeckel** (ASA, 12 × M3 in Einschmelzmuttern, Silikonschnur Ø2,5) trägt die ganze Mechanik als Modul, das von hinten eingesetzt wird.
- Prüfungen alle bestanden: keine Kollisionen in beiden Stellungen, Einschiebeweg des Moduls kollisionsfrei (`optics/check_insert_m1.py`), Wandstärken (Deckelrand nach Korrektur 3,2 mm), dicht in beiden Stellungen (696 cm³), alle STLs geschlossen. Daten, Stückliste, Magnet-Anforderungen, Montage/Justage: `cad/m1/`.
- M1 als Lampe in Nachtrally (Standard-Bausatz „Eigenbau M1 · 170 × 85“) und Lichttest-Strecke (Standard Lampe A, Abblend/Fernlicht-Umschalter jetzt für jede Eigenbau-Lampe) eingepflegt und im Browser geprüft.

### Schaltknall beim Hochschalten
- Nutzer: „das auto knallt beim schalten gar nciht bei den 4 zylindern, das muss das als eigentlich voll reinhauen.“
- Ursache: Nach dem Umbau auf die 9-Layer-Engine wurde der alte Schaltknall (`gearBang`) nicht mehr aufgerufen; die Engine knallt beim Schalten nur zufällig (ALS im 19-Hz-Zündunterbrechungstakt, Schaltfenster 70–130 ms → meist nichts). Außerdem läuft der Mix bei Vollgas schon am Limiter (10-ms-Effektivwert ~0,67), ein zusätzlicher Knall über den Auspuff-Bus ging in Sättigung und Tiefton-Kompressor unter. Beim Hochschalten direkt aus dem Begrenzer wurde der Schaltbeginn gar nicht erkannt.
- Lösung in der Engine (nur Spiel, Original-Generator unverändert): eigenes Signal `shiftCut` (Hochschaltungen werden gezählt, gehen auch bei großen Physikschritten nicht verloren); beim Schaltbeginn bricht Motor-/Auspuffton für 50–80 ms um 82 % ein, ~8 ms später harter Knall plus 2–4 Nachknaller in 25–70 ms Abstand, eigener Weg vor dem Mikrofon-Limiter (Riss + fallender Sub-Wumms, jedes Mal anders). Zweitakter (Trabant) ausgenommen.
- Geprüft: offline gerendert (Loch 0,17 → Knall am Limiter für ~20 ms, danach Nachknaller), im Spiel 5 von 5 Hochschaltungen an die Engine gemeldet, keine Fehler. Vergleich als Audio erzeugt.

### M1 verworfen, v15b mit Deckel-Mechanik für den Testdruck
- Nutzer: „okay der M1 bringt gar nichts an licht in der simulation … M1 bringt m.e. nicht das lassen wir“ – bestätigt: +5–15 % Lichtstärke = +3–7 % Reichweite bei 40 mm mehr Breite; Spot durch Quellgröße (8,2 mm) zu Brennweite (26 mm) begrenzt. M1 aus Spiel und Lichttest entfernt, CAD nach `cad/archive_m1/`.
- Nutzer: „Deckel-Mechanik auf v15b … minimal und einfach … den KK oben … kürzere Finnen … light sim nachziehen … morgen will ich einen ersten test drucken“.
- v15b mit `build_m1.py` gebaut (jetzt per Umgebung: `ROD_X`, `COV_PITCH`, `HS_FIN_H`; Seitentaschen im Block nur, wenn Platz). Stäbe ±32 mm, 10 Deckelschrauben, 4 Kühlkörperschrauben (Sperrzone um die Tasche, Lasche ±62,5 mm). Alle Prüfungen bestanden, Montageweg frei, dicht (568 cm³).
- Kühlkörper-Rippen 25 statt 40 mm: Stand 68 → 54 W, 25 km/h 159 → 113 W (165 mm breit). Kürzere Kanäle kühlen pro Fläche ~17 % besser, Fläche überwiegt; reicht weit über die Reflektorgrenze (verchromtes ASA ~20–35 W).
- Testdruck: Druck-STLs für Reflektor (Rückseite aufs Bett, Baumstützen nur vom Bett), Block, Deckel; Überhänge analysiert. Anleitung in `cad/v15b/README.md`.
- Reflektor-Simulation auf v15b: 5 Blockstellungen neu gerechnet (3 M Strahlen), gleiche Weichzeichnung wie `lamps.json` (Abweichung zu Spiel/Lichttest ~1 %), neues 3D-Modell mit Deckel. Lichttest: v15b Standard (own15).

### Schaltknall, ALS, Mixer (Nachtrally)
- Nutzer: „echtes peng peng … nicht dieses brrt“, „blechern trötig“, „schaltknall wird iwo vom limiter verschluckt“, „ALS backfire scheint nicht richtig gemischt … anzeigen bewegen sich auch wenn die karre gar nicht fährt … single kommt nichts raus“.
- Knall neu: 1–2 (selten 3) Schüsse im Abstand 90–220 ms, Druckstoß + breitbandiger Riss + kurzer Schlag ohne Tonhöhenverlauf + Bodenreflexion; kein Begrenzerstottern beim Schalten. Eigener Worklet-Ausgang direkt zum Lautsprecher (am Master-Kompressor vorbei). Im Browser aufgenommen: Knall 0,81–0,87 gegen Motor 0,25 und Musik 0,74 (Spitzen).
- ALS-Schiebeknaller zusätzlich über den Knall-Weg. Mixer-Anzeigen nach dem Master (Stand = keine Ausschläge). Solo mit Abhörverstärkung (bis 30×), weil Ebenen wie Ventiltrieb allein ~0,3 % Pegel haben.

### Druckoptimierung v15b, Handy-Steuerung
- Nutzer (Bild der Unterseite): „im Detail ist das Modell nicht optimiert … ist denn auch alles druckbar?“, „unten ist auch unfixed“.
- Druckbarkeits-Prüfung `optics/printcheck.py` (Überhänge > 45° ohne Material im Umkreis 4 mm in der Schicht darunter). Vorher: Reflektor 35 cm², Block 14 cm² (2 mm flache Tasche = 37-mm-Brücke).
- Bereinigt: Schalenrippen entfernt (`NOFINS=1`; waren Sägezahn unter der Tasche, Noppen über dem Flansch), 45°-Konus unter dem Frontflansch (`GUSSET=1`), Stege Taschenrand↔Lasche, Block-Tasche nur wenn ≥ 8 mm tief, Kühlkörper ohne kurze Stummel-Rippen. Ergebnis: Block und Deckel stützenfrei, Reflektor nur noch Frontlippe (22 cm²; Fase unmöglich, weil Kühlkörper/Dichtfläche dahinter und Lippe die oberen Klemmrahmen-Muttern trägt). Alle Prüfungen grün, Montageweg frei.
- Nutzer: „layout aufm s26 noch nicht. Als lenkradersatz … Balken mit schieberegler der sich allein zurück auf Mitte ziehen kann … touch zone, also weiter nach oben mit dem Daumen ist mehr gas.“
- Menü: Karte inkl. Innenabstand ≤ Bildschirm, Panel scrollbar statt Grid-zentriert (schnitt links/oben ab), Knöpfe umbrechend, Regler unter der Beschriftung. Touch: Lenkbalken (stufenlos, federt in ~0,15 s zur Mitte), Gas-Zone (Höhe = Gas, 10–100 %). Geprüft in 412 × 915 und 915 × 412.
- Nutzer: „Die kühlrippen waren aber eigentlich ganz hübsch, nur eben über den Rand ragend … Wenn die sich mitdrucken lassen wäre es doch nice.“ → Rippen wieder an (innerhalb des Frontflanschs begrenzt), unter der Tasche mit 45°-Schnitt beendet (`FIN_CUT=x0,x1,y,z`). Druckbarkeit unverändert: nur Frontlippe braucht Stützen. Prüfungen grün.
- Nutzer: „Handy hat keinen Rückwärtsgang. Im Querformat verdeckten die Streckenhinweise die Sicht.“ → Rückwärts war vorhanden (Bremse im Stand halten), aber nicht erkennbar. Bremsknopf zeigt jetzt „halten = R“ und wird im Rückwärtsgang zum blauen „R“; Tastaturhilfe ergänzt. Getestet: Touch-Bremse gehalten → nach 4 s 28 km/h rückwärts. Hinweisbox im Querformat oben links unter der Zeit, kleiner und durchsichtiger.
- Nutzer: „nervt, dass die Karre an diesen kleinen Büschen hängenbleibt und wie wild herumspringt“. Ursache: unsichtbare Waldrand-Wand bei W/2 + 2,9 m (mitten in den Büschen ab 0,9 m, Bäume erst ab 3,2 m); bei jedem Kontakt Tempo × 0,35, Querbewegung umgedreht, Position hart zurückgesetzt → bei schräger Schnauze jedes Bild erneut (Festkleben, Zittern). Neu: Wand an der ersten Baumreihe (W/2 + 2,3 m Fahrzeugmitte), Leitplanken-Verhalten (nur Normalanteil abbauen, 15 % Rückprall, Reibung je nach Aufprall, Auto dreht Richtung Wand-Tangente), Strafe erst ab 6 m/s Aufprall. Getestet über die Hauptschleife: 15° streift ohne Strafe weiter, 40° Treffer mit Strafe und Weiterfahrt, 80° frontal steht und fährt wieder an.
- Nutzer: „Bei der Grafik-Engine haben wir jetzt alles rausgeholt? Kommt ja immer noch keine Augenfreude auf.“ Befund: Handy lief mit Pixelverhältnis 1 (Display ~3) → ein Neuntel der Pixel. Neu: adaptive Auflösung (Start 1,5, im 2-s-Takt nach Bildrate 0,85–2,0, „Hoch“ bis 2,25). MSAA 4× war schon aktiv.
- Nutzer (Bild Deckelebene/Tasche): „was da eigentlich kaputt? wegen den löchern da.“ → Zwei durchgehende Löcher = M8-Kabelverschraubung und M6-Druckausgleich im Taschenboden (gewollt, durch die Blocköffnung sichtbar). Halbrunde Kerben = Altlast vom v13-LED-Schlitten: 6 Schraubenkopf-Freischnitte Ø7, dazu Halteleisten-Schlitz und Schlittenhub-Verlängerung von LED-Tasche, Freischnitten und Kabelkanal im Reflektor. Im Zusammenbau dicht (innerhalb der Dichtung), aber unsauber. `NOSLED=1` (Standard in build_m1.py) lässt sie weg; Kabelkanal LED→Tasche bleibt. Prüfungen grün.
- Nutzer: „was ist im Block eigentlich mit der umlaufenden Dichtung oben? ich sehe hier nur je einen Kanal links/rechts. checkst du deine Modelle nicht mal korrekt?“ → Berechtigt. Die Nut Kühlkörper/Reflektor war kein geschlossener Ring: vorn fehlte der Deckelsteg (build_m1 zog den Reflektorraum nach den Anbauten erneut ab), hinten füllte der Taschenkasten die Nut zu, und dort lagen unter der Nut nur 0,5 mm über der Tasche. Die Dichtheitsprüfung (Luftteile) hat das nicht erkannt, weil sie Berührflächen als dicht wertet. Neu: Nut in der Alu-Unterseite des Kühlkörpers (`GROOVE_HS=1`), glatte ASA-Auflage, Deckelsteg erhalten, eigene Dichtring-Prüfung (geschlossen, Nut frei, Stege, 100 % Auflage, keine Öffnung außerhalb). Alles grün.

## v15b fest, Kuppen, Arcade, Trabant

- `cad/v15b_fest/`: v15b-Reflektor als ein Stück zum Optik-Testdruck (Block in Abblendstellung angeformt, ohne Tasche und Hubmagnet). Strahltest vom Brennpunkt: Spiegelfläche lückenlos; Dichtnut zum Kühlkörper geschlossener Ring.
- Spiel: Gelände wird an der Fahrbahn unter Straßenniveau geklemmt (vorher stieß es an Kuppen bis 0,21 m durch). Nachgemessen auf allen sechs Strecken: keine Durchstöße auf der Fahrbahn mehr, in der Steppe nur noch ≤ 6 cm am äußersten Bankett.
- Spiel: Fahrverhalten „Arcade“ (Standard, abschaltbar): mehr Grip, steifere Hinterachse, schnellere Lenkung, stärkerer Driftassistent, kürzere Sprünge mit Selbstausrichtung in der Luft. Autopilot auf „Kamm“ mit zügigem Tempo: neben der Straße 7,6 % → 3,5 %, max. Schwimmwinkel 27° → 7°. Handbremsdrift bleibt möglich.
- Spiel: Trabant 601 als 3D-Modell („Trabant“ von haricsiko, CC BY 4.0, siehe `tools/rally-game/models/LICENSE-trabant.txt`).
- Spiel: neue Low-Poly-Karosserie für den Rallye-Vierzylinder (kompaktes Coupé, breite Radläufe, Haubenhutze, Flügel), 21 Stationen, rund 1300 Dreiecke, flach schattiert, ohne Modelldatei. Proportionen (Dachlinie, Schulter-, Dach- und Gürtelbreiten) aus einem 22B-Referenzmodell gemessen („Subaru Impreza 22B Super Drift Style“ von Goss_Bross, CC BY 4.0); Geometrie und Lackierung sind eigen, keine Markenzeichen. Bild: `docs/images/rallyauto_lowpoly.png`.
- Spiel: Trabant ebenfalls aus Querschnitten erzeugt (Proportionen am Trabant-Modell von haricsiko gemessen, Geometrie, Lack und Anbauteile eigen); die 6-MB-Modelldatei entfällt. Beide Karosserien jetzt geschlossen und einheitlich nach außen ausgerichtet (vorher Durchsicht am Heck und Falten über den Radläufen), gerundet zwischen den Stationen, Normalen geglättet mit scharfen Kanten ab 32°, Scheiben je Viereck. Rallye rund 3300, Trabant rund 2800 Dreiecke. Bild: `docs/images/autos_lowpoly.png`.
- Spiel (Stand v8, Fahrzeuge vom Nutzer eingebaut): echte 3D-Modelle Subaru Impreza 22B (Goss_Bross, CC BY 4.0, Logos in der Textur übermalt, Geometrie unverändert) und Trabant (haricsiko, CC BY 4.0) als `models/cars_bundle.js`, HUD im Broadcast-Stil, Tacho, Minimap, Fackeln, Backfire. Dazu: Rücklichter als leuchtende Lampengläser (Maske aus der Modelltextur), Dunst wird von der Scheinwerfer-Schattenkarte verdeckt, Texturen laden auch ohne fetch auf blob:. Bild: `docs/images/ruecklichter.png`.

## v15b als STEP, modularer Spacer hinten

- Nutzer: Modelle sollen STEP sein (STL taugt nicht), mit und ohne Aktor-Box; Raum hinter dem Reflektor per Spacer beliebig, ohne jedes Mal das Modell anzufassen; testweise eine Schubstange hinten reinstecken. Entscheidungen: Stäbe im Deckel wie bisher, Spacer 0/10/20/35 mm, alle Teile echt als STEP.
- Neue CAD-Kette `optics/step_*.py` (CadQuery/OpenCascade): gleiche Formeln wie `build_parts.py`/`build_m1.py`, Facetten als B-Spline-Flächen je Zelle (Fitfehler < 0,0001 mm), Außenschale exakt, Versatzkurven als B-Spline (sonst kaputter STEP-Export).
- Tasche flach: Taschenrand direkt hinter der Kühlkörper-Rückseite (y −51,0 statt −75,9), Reflektor 92,5 statt 117 mm hoch. Spacer-Rahmen mit Dichtnut, Deckel für alle Höhen gleich (Stäbe 35/45/55/70 mm, Schrauben M3 × 14/25/35/50). Schubstange M4 durch eine M8-Kabelverschraubung in der Deckelmitte (klemmt und dichtet). Hubmagnet ab 24 mm Spacer, vorgesehen 35 mm. Kabel und Druckausgleich jetzt im Deckel.
- Geprüft: alle STEP gültig; Kühlkörper/Front volumengleich mit dem alten Stand, Reflektor/Block außerhalb der Tasche ±0,1–0,3 cm³; Zusammenbau aller vier Höhen ohne Überschneidung, Hub frei, Dichtnuten geschlossen. Alter STL-Satz in `cad/archive_v15b_tiefe_tasche/`.
- Werkzeuge: Lampe heißt jetzt „Eigenbau v15b“ (Spiel, Lichttest-Strecke), v14 als „(alt)“; Reflektor-Simulation mit dem neuen Modell (Spacer 35 + Deckel).

### Quellenangaben der 3D-Fahrzeuge
- Korrektur: Das seit v8 eingebaute Trabant-Modell stammt von Declan McCulloch, nicht von haricsiko (dessen Modell war nur in einer früheren Version eingebaut und diente als Maßvorlage der Low-Poly-Karosserie). Spielmenü entsprechend berichtigt.
- Credits beider Modelle (CC BY 4.0, mit Links und Änderungshinweis) in `README.md`, `tools/rally-game/README.md`, im Spielmenü, im Spielcode und im Kopf von `models/cars_bundle.js`.

### v15b-STEP korrigiert (2026-12-22)
- Nutzer (Bilder): „warum ist hier oben für den KK keine Dichtrille mehr drin? wofür ist der durchgehende spalt oben? warum ist bei dem modell ohne hintere kammer oben das modell kaputt? … muss plan sein an dem einteiler“; danach: „ist fürs bearbeiten aber einfacher, die rille ist im reflektor, dann muss ich nicht in den KK fräsen.“
- Dichtnut Kühlkörper/Reflektor zurück in den Reflektor (alle Varianten), Kühlkörper unten plan. Sie war am 2026-12-21 ins Alu gewandert, weil die Taschendecke nur 2,4 mm dick war. Jetzt Decke und Blockoberkante 1 mm tiefer, 1,5 mm ASA unter der Nut.
- Spalt in der Frontlippe (1 × 130 mm, Deckelebene → Scheibennut): Der Abzug für den Lichtraum lief 1 mm über die Deckelebene hinaus durch die Lippe. Steckt auch in allen älteren STL-Ständen. Geschlossen.
- Einteiler: Fläche ohne Dicke in der Lichtöffnung (Fehler beim Verschmelzen zweier Abzugskörper bei z = 0), der Körper galt trotzdem als „gültig“. Abzüge jetzt nacheinander. Rückseite plan bündig mit dem Kühlkörper, M8-Kabelverschraubung ergänzt.
- Block: Kabelnut 8 × 4 mm, vorher kein Weg für das LED-Kabel in die Tasche.
- Neue Prüfung `optics/step_check_dicht.py`: findet am alten Stand 15 Fehler, am neuen keinen. Reflektor-Simulation (3D-Modell) und Lichttabellen nicht nachgezogen, Änderung rechnerisch rund 0,5 % Lichtstrom.

### Schlittenführung mit eingeklebten Stangen (2026-12-22)
- Nutzer: „man setzt zwei stangen jeweils eine links und rechts in den reflektor, quasi eingeklebt so dass sie 40-50% in den raum reinragen auf länge wie ein geländer. der schlitten hat dann schubrillen … so setzt man den block von vorne ein und er kann nicht nach hinten durchrutschen. in den block kommt in der mitte dann eine m3 einpressmutter (4.5mm montageloch) worin dann die zugstange sitzt.“
- Umgesetzt: Stangen Ø5 × 40 bei z −35, 45 % frei; Schubrillen vorn blind = Anschlag Fernlicht; Schacht durchgehend, Block ohne Bund, Einbau von vorn frei. Entfallen: Führungsstäbe im Deckel, Gleitlager, Stellringe, M4-Kupplung. Spacerwechsel braucht keine anderen Stäbe mehr.
- Abblendstellung wird jetzt über Kontermuttern auf der Zugstange eingestellt (vorher Bund am Reflektor). Offen: Spiel der gedruckten Rille am Testdruck prüfen, Winkelfehler des Blocks geht doppelt ins Lichtbild.
- `optics/step_views.py` entfernt (lief nicht mehr und zeigte die alte Mechanik).

### Kühlkörper „Hahnenkamm“ (2026-12-22)
- Nutzer: „mache die kühlfinnen vorne angerundet und auch hinten minimal mit abrundung. quasi optisch wie ein hahnenkamm“. Rippen vorn R 24, hinten R 5; dünne Stege an zwei Schraubenköpfen entfernt. Rechnerisch rund 6 % weniger Kühlleistung (`thermal.py`-Modell).

## Nachtrally: lebendige Welt im Browser (2026-12-23)

Dieser Abschnitt ist zugleich **Orientierung für neue Projekte**: erst die Vorgaben des Nutzers, dann alle Tricks in der Reihenfolge, in der sie dazukamen, dann die Fehlgriffe und die Regeln, die daraus folgen. Zahlen sind gemessen, wenn nicht anders vermerkt. „S26“ ist das Handy des Nutzers (Galaxy S26, Chrome).

### Was der Nutzer vorgegeben hat (der Reihe nach)
1. **Zielbild:** nasse Waldstraße, Schlamm, Publikum mit Fackeln, detaillierte Autos. Daraus entstand eine Unreal-Fassung für den PC. Die Browser-Fassung bekommt dieselben Ideen und ist das schnelle Anschauungsmodell dafür. Maßstab fürs Bild ist der PC, „aber das s26 hat schon bumms“.
2. **Griffigkeit:** Die erste Unreal-Fassung war viel zu rutschig. Gewünscht: nass, trocken, Regen, Schnee.
3. **Licht und Bedienung:** Lampen, Rück- und Bremslicht genau in den Gläsern, beim Subaru nicht rund. Lampenwahl mit Umschalt auch rückwärts. Handschaltung. Freie Kamera mit Höhe, Winkel, Abstand, Helligkeit. Foto. Leuchtentest aus Fahrersicht oder Hubschrauber. Meterskala. Tiere abschaltbar. Fahrwerk überarbeiten.
4. **Strecken:** Steppe mit Felsdurchfahrt, Häusern, Tankstelle. Kein abruptes Streckenende. Neue Prüfungen: klassisches Bergrennen, Serpentinen bergab zum Dorf am See mit halboffener Galerie, Küste. Dämmerung und Nacht. Stimmung wie Ridge Racer, Forza, Alpen, San Marino.
5. **Leben:** Flugzeug, Zeppelin, Schornstein, Merch, kleine Tiere, Leute im Alltag, abgesperrte Kreuzungen mit Ampel, Mittelinsel, Maut, Wasserfall, Steppenläufer, Lagerfeuer, Party mit Lichtern, Musik, leise Naturgeräusche, „alles macht Geräusche“, Nebelbank, dynamisches Wetter, Gewitter, halber Baum, Furten mit Gischt, Besatzung mit Ragdoll, Schadensmodell, Auspuffqualm. Dazu: „Nicht nur was raus picken, alles kommt auf die Liste.“
6. **Schaden und Belag:** krumme Räder, weniger Leistung, kaputtes Licht, hörbarer Motorschaden. Belag darf überall und mehrfach wechseln, mit verschmiertem Dreck auf dem Asphalt.
7. **Glaubwürdigkeit:** Felsen müssen in die Natur passen. Kulisse braucht einen Zusammenhang (Festival statt einzelner Bühne), Bohrinsel raus, Schlaglöcher am Rand und kaputter Asphalt. Immer an der Wirklichkeit prüfen.
8. **Test auf dem S26:** Vorderräder drehen sich nicht, kein Reset-Knopf, Layout passt nicht, Rückwärtsgang tut nicht, „Auto kippt auch sehr leicht … Zug druckstufe?“. Idee des Nutzers: Bildrate gegen den Streckenfortschritt protokollieren, „um zu sehen wo es hakt“.
9. **Schnee im Wald** („der endgegner“): stellenweise ganz dunkel, und unterwegs sprang die Auflösung.
10. **Selbstfahrt:** Der Rechner fährt, der Nutzer schaut zu, unterwegs entstehen Bilder. Nur auf Wunsch (Haken), daraus kann ein Testpaket werden, auch für Unreal.
11. **Alte Arcade-Tricks:** weniger Flocken bei Tempo, Nebel in der Ferne zum Verdecken, Streckenführung begrenzt die Polygone (Daytona USA, Sega Rally).

### Tricks der Reihe nach

**A. Welt und Daten**
1. **Eine Datenquelle für zwei Engines.** `src/szene_bauen.py` wandelt die Unreal-Daten (Strecken, Gelände, Bauten, Netze, Himmel) in `szene_bundle.js`. So sehen beide Fassungen gleich aus, und eine Änderung an der Strecke wirkt in beiden.
2. **Klein verpacken:** Höhenraster als Differenzen, Ganzzahlen statt Kommazahlen, gzip, dann Base64 als Skriptdatei. Sieben Strecken samt Netzen sind 6,3 MB und starten auch per Doppelklick ohne Webserver.
3. **Netze beim Umwandeln vereinfachen:** Figuren und Felsen über ein Punktraster zusammenlegen; beim Laub nur einen Teil der Blätter behalten und diese vergrößern.
4. **Gelände in drei Stufen:** fein an der Straße, Raster bis 95 m, grob bis zum Rand. Die gröberen Ränder liegen etwas tiefer, dann gibt es keine Spalten.
5. **Belag, Dreck und Wassertiefe als Werte je Meter.** Ein Material zeichnet Schotter, Staub und Asphalt, die Reibung liest dieselben Werte. Belagwechsel kosten deshalb keine neuen Materialien.
6. **Instanzgruppen in 300-m-Kacheln**, Sichtweite nach Größe des Gegenstands. Bei Bewuchs werden wenige Gruppen laufend mit dem gefüllt, was die Kamera sieht; fern reicht eine Kugel mit Stamm.

**B. Bild**
7. **Nässe, Schnee und Zeit als gemeinsame Werte aller Oberflächen.** Wetter wechselt stufenlos in 14 s, ohne Shader neu zu bauen.
8. **Spiegelanteil im Alphakanal** des Hauptbilds: nur nasse Flächen lösen die Spiegelung im Bildraum aus. Findet der Strahl nichts, bleibt die Himmelsspiegelung.
9. **Lichtkegel im Dunst** mit der Schattenkarte der Scheinwerfer verdecken, sonst leuchtet der Dunst durch Bäume.
10. **Feste Zahl echter Lichtquellen.** Die nächsten Lampen werden reihum aus einem Vorrat belegt. Eine wechselnde Anzahl würde neue Shader und damit Ruckler erzeugen.
11. **Ein Teilchenvorrat für alles** (Rauch, Dampf, Gischt, Flammen, Funken), vom Scheinwerfer angestrahlt.
12. **Schneenacht aufhellen:** Schnee und tiefe Wolken werfen Licht zurück. Grundlicht × 2,6, dazu Aufhellung vom Boden und hellerer Dunst. Vorher waren Stellen im Wald schwarz.

**C. Auto**
13. **Räder aus dem fertigen Modell lösen:** zusammenhängende Teile in Radgröße suchen, je Rad eine eigene Gruppe. Jetzt drehen und lenken sie, ohne das Modell in einem Programm zu bearbeiten.
14. **Leuchtende Gläser in echter Form:** die Dreiecke der Gläser direkt aus Modell und Textur nehmen, je Seite ein Material. So kann auch nur eine Seite kaputtgehen.
15. **Aufgemalte Scheiben ausschneiden:** Dreiecke im Scheibenbereich entfernen, dünnes Glas davor, dunkle Innenseite, einfacher Innenraum mit Käfig.
16. **Besatzung an gedämpften Federn:** Oberkörper und Kopf folgen Kurven, Bremsen und Landungen, nach harten Treffern hängen sie kurz schlaff im Gurt. Sieht fast wie eine Ragdoll aus und kostet nichts.
17. **Beulen:** Punkte um den Treffer nach innen drücken. Netz vorher kopieren, sonst haben alle Autos die Beule.
18. **Schadensmodell mit wenigen Werten von 0 bis 1** (Rad, Lenkung, Motor, Kühler, Getriebe, Dämpfer, Reifen, Licht), die auf Fahrphysik, Bild und Ton wirken. Ein Licht bleibt immer.

**D. Fahrwerk**
19. **Zugstufe rund doppelt so hart wie Druckstufe**, beide bei hoher Geschwindigkeit nachgiebiger.
20. **Reifen und Achse folgen dem Boden verzögert** (40 rad/s). Vorher war die 14-cm-Bankettkante ein Sprung in einem Rechenschritt und erzeugte Radlasten bis 431 kN. Wanken bei 90 km/h über die Kante: 40° → 6,3°.
21. **Anschlagpuffer, der Energie schluckt** und nur 8 % zurückgibt (siehe Fehlgriffe).

**E. Bedienung auf dem Handy**
22. **Finger an den Knopf binden** (`setPointerCapture`). Der Rückwärtsgang ging nicht, weil beim Wechsel der Beschriftung auf „R“ das berührte Element verschwand und der Browser „losgelassen“ meldete.
23. **Eigene Kamera im Hochformat** (höher, weiter hinten), kompakte Anzeigen, Reset-Knopf.

**F. Messen**
24. **Bildrate gegen den Weg protokollieren:** je 10 m Mittel, längstes Bild, Rechenzeit, Dreiecke, Auflösung. Damit ließ sich jeder Ruckler einer Stelle und einer Ursache zuordnen. Das war die nützlichste Einzelidee des Tages und kam vom Nutzer.
25. **Leuchtentest** mit Lux-Tafeln auf dem geradesten Streckenstück, Meterskala, Hubschrauberblick.
26. **Selbstfahrt:** fährt gewählte Strecken, wechselt die Kamera, macht alle 400 m, an besonderen Orten und bei niedriger Bildrate ein Foto, misst die Helligkeit je Foto, erkennt Festhängen, speichert Bilder und Protokoll. Zählt nicht als Bestzeit. Die Feldnamen sind mit der Unreal-Fassung abgestimmt.

**G. Tempo**
27. **Vorwärmen im Countdown:** einmal alles zeichnen, auch was hinter der Kamera liegt. Danach entstehen unterwegs keine neuen Shader, Texturen oder Netze mehr. Vorher bis 108 ms je Ruckler auf dem S26.
28. **Auflösung unterwegs nur senken, nie erhöhen.** Jede Änderung legt alle Bildpuffer neu an und kostet auf dem S26 selbst rund 70 ms. Gesenkt wird erst nach zwei schwachen Messfenstern, erhöht erst beim nächsten Start.
29. **Gleichmäßige 60 statt schwankender 70 bis 110 Bilder** auf 120-Hz-Displays, 120 als Schalter.
30. **Schatten im Takt:** Lampenschatten jedes zweite Bild, Sonnenschatten nur alle 7 m Weg, unter dem Auto ein weicher Ersatzschatten. Reichweite der Lampenschatten auf dem Handy 110 m.
31. **Kürzere Detailstufen auf dem Handy**, auch bei „Hoch“. Größter Einzelgewinn: WP 3 im Schnee von rund 3,5 auf 1,6 Mio. Dreiecke im Mittel (zusammen mit 30; der alte Wert stammt aus dem Handy-Protokoll, der neue aus dem Prüflauf am Rechner).
32. **Sichtkarte (Daytona-Trick, gerechnet statt gebaut):** Für alle 50 m Strecke steht fest, welche 64-m-Felder hinter Kuppen und Hängen verschwinden. Rechnet beim Laden in 23 bis 137 ms.
33. **Nebelgrenze:** Hinter der Sichtweite des Dunstes wird nichts gezeichnet (Schnee rund 230 m, nie unter 170 m).
34. **Weniger Flocken bei Tempo:** auf dem Handy die Hälfte, mit der Geschwindigkeit bis 65 % weniger. Bei Fahrt fallen sie als Striche ohnehin mehr auf. Gewinn nicht einzeln gemessen.

Wirkung von 32 und 33 zusammen, mittlere Dreiecke in Mio. (Handy-Einstellungen):

| Strecke | Zustand | ohne | mit | Ersparnis |
|---|---|---|---|---|
| WP 3 Kehrenhatz | Schnee, Hoch | 1,77 | 1,60 | 10 % |
| WP 1 Schwarzwald | Schnee, Hoch | 1,45 | 1,40 | 3 % (Spitze 22 %) |
| WP 5 Bergrennen | Schnee, Hoch | 0,73 | 0,51 | 30 % (Spitze 43 %) |
| WP 5 Bergrennen | klar, Hoch | 0,89 | 0,79 | 11 % |
| WP 6 Seeserpentinen | nass, Mittel | 1,04 | 0,89 | 14 % |
| WP 4 Steppe | Mittel | 0,30 | 0,28 | 7 % |
| WP 7 Küste, WP 3 klar | | 0,68 / 1,21 | 0,69 / 1,21 | keine |

Lehre: Der Arcade-Trick lohnt erst richtig, wenn die Strecke dafür gebaut ist (Kurve und Kuppe vor jedem teuren Abschnitt). Bei fertigen Strecken bringen Detailstufen und Schatten mehr.

**H. Ton**
35. **Geräusche mit Ort:** Die neun lautesten Quellen laufen, Pegel nach Entfernung, Richtung über Stereo, Dopplereffekt bei Flugzeug und Zeppelin, Donner verzögert nach Entfernung. Eigene Datei, die nach dem Menü lädt.

### Fehlgriffe, aus denen man lernt
- **Trampolin:** Nur die Radlast zu begrenzen machte aus Landungen 6 m hohe Hüpfer. Begrenzen heißt, Energie irgendwo zu vernichten.
- **Auflösung automatisch hochdrehen** erzeugte die Ruckler, die sie verhindern sollte.
- **Einzelner Fehler, viele Symptome:** Sichtbarkeit der Räder hing an der Kameranummer; mit neuen Kameras fehlten sie. Auf „nicht Fahrersicht“ prüfen, nicht auf „Kamera 0“.
- **Links und rechts:** Räder, Lampen und Schaden zählten verschieden. Achsen und Reihenfolge einmal festlegen und aufschreiben.
- **Kulisse ohne Grund** (Bohrinsel, einzelne Bühne, freie Felswand) fällt sofort als falsch auf.

### Regeln für das nächste Projekt
1. Messanzeige und Protokoll gegen den Fortschritt am ersten Tag einbauen.
2. Früh auf dem echten Gerät testen. Alles hier Gemessene am Rechner war dort nur die halbe Wahrheit.
3. Selbstfahrt früh bauen: sie prüft jede Strecke, jedes Wetter und liefert Bilder.
4. Strecken gleich mit Sichtbegrenzung entwerfen.
5. Erst Ruckler (einzelne lange Bilder) beseitigen, dann die mittlere Bildrate. Ruckler stören mehr.
6. Wünsche vollständig als Liste führen, nicht auswählen.

### Geprüft und offen
- Geprüft im Browser ohne Grafikkarte: Selbstfahrt auf allen sieben Strecken, davon Wald, Kehren und Berg im Schnee. Immer im Ziel, nie festgehangen, keine Einschläge, alle Fotos hell genug. Vorher S26-Protokolle: WP 2 „Mittel“ 60 fps im Mittel mit 12 Rucklern; WP 3 „Hoch“ im Schnee 50 bis 55 fps, nach Absenken der Auflösung etwa 70.
- Offen: Bildrate nach den Änderungen auf dem S26 und auf dem PC, Klang nach Gehör, Gegner, eigene Spuren im Schnee.

### Nachtrag: Mondlicht, Kameraabstand, Schneewolken (2026-12-23)
- Nutzer: „Bei Schnee ist aber wirklich sehr hell jetzt. Ist das real bei 0.3lx mond? Kamera ist auch sehr weit weg. Mach lieber nen regler“ und „Schnee und Sternen… ist auch nice, dann schneit aber eher wenig oder du musst einzelne Wolkenbänder haben.“
- Berechtigt: Die Schneenacht lief mit 1,3 lx, dem Standard der übrigen Strecken. Vollmond hat rund 0,3 lx. Schnee hat jetzt einen eigenen Wert mit Standard 0,3 lx; die Aufhellung durch den Schnee bleibt, damit nichts wieder schwarz wird.
- Regler „Mondlicht“ und „Kameraabstand“ während der Fahrt (Taste O, auf dem Handy eigener Knopf) und im Menü. In der Dämmerung wirkt derselbe Regler auf das Restlicht am Himmel. Kamera im Hochformat wieder näher.
- Schneewetter wechselt: Sternenhimmel mit einzelnen Flocken, dazwischen Schneewolken mit kräftigem Schneefall (Übergang 14 s, zeitgesteuert, nicht ortsfest).
- Lehre: Bei einer Beschwerde „zu dunkel“ nicht einfach aufhellen, sondern erst mit echten Lux-Werten vergleichen und dem Nutzer einen Regler geben.

### Nachtrag: messen, wie man fährt; schwarzes Bild auf WP 6 (2026-12-23)
- Nutzer: „Ich bin mir nicht sicher, wie hilfreich dann das für die Aussage der FPS ist, wenn man normalerweise ja nicht aus der Perspektive fährt.“ Berechtigt. Protokoll vom S26 (WP 3, Schnee, „Hoch“) nach Kamera getrennt: hinter dem Auto 76 fps (schlechteste 10 m: 54), Fahrersicht 81 (46), Streckenrand 85 (51), Hubschrauber 50 (37). Die Zuordnung der Kameras stammt aus einer nachgerechneten Fahrt.
- Die Selbstfahrt läuft jetzt fest aus der Fahrsicht. „Wechselt selbst“ ist nur noch zum Zuschauen, Zuschauerkameras zählen nicht. Die Randkamera sucht eine Stelle außerhalb der Baumkronen mit freiem Blick, sonst bleibt die Fahrsicht.
- **325 ms Ruckler beim Umschalten in die Fahrersicht:** Das ganze Auto auszublenden nahm auch seine Lampen aus der Szene, und eine andere Lampenzahl lässt alle Shader neu bauen. Jetzt liegt die Karosserie auf einer Ebene, die die Kamera nicht zeigt.
- Nutzer: „Wp 6 sieht man gar nichts.“ Himmel normal, alles andere schwarz, nur auf dem Handy. Ursache: `pow()` mit einer Zahl, die genau gegenüber der Sonne durch Rundung knapp negativ wird. Handy-Grafikchips liefern dort „keine Zahl“, die Umgebungsreflexion verteilt sie auf jede beleuchtete Fläche. Ob es passiert, hängt vom Sonnenstand der Strecke ab, darum nur WP 6. Mit künstlich eingesetztem Fehler ließ sich dasselbe Bild am Rechner erzeugen. Jetzt begrenzt.
- Starttor steht vor dem Auto statt über der Kamera, Schnee im Lichtkegel behält Zeichnung, Auspuffwolken lösen sich bei Fahrt auf.
- Lehre: Basis von `pow()` und Argument von `sqrt()` in Shadern immer begrenzen. Am Rechner fällt der Fehler nicht auf.

### Nachtrag: kein Aufploppen, ruhiges Licht, zügige Selbstfahrt (2026-12-23)
- Nutzer: „Was ganz schlimm ist, ist das Level of Detail Pop-up. … dauernd poppen irgendwelche Bäume auf oder Gräser kommen ins Bild oder die Struktur der Bäume ändert sich.“ Und später: „Das Aufploppen ist ja ein generelles Problem der Game Engine.“ Stimmt: Bisher gab es je Pflanze zwei bis drei verschiedene Netze, die an festen Entfernungen hart getauscht wurden.
- **Ein Netz statt mehrerer:** Jede Zweigkarte und jedes Blatt hat eine Rangnummer. Der Shader lässt Teile mit der Entfernung einzeln auf null schrumpfen und die übrigen etwas wachsen. Fernere Netze lassen nur Teile weg, die dort schon null groß sind, der Wechsel ist darum unsichtbar. Gras, Blumen und Felsen wachsen am Rand ihrer Reichweite aus dem Boden, jede Pflanze an einer etwas anderen Stelle.
- Nachgemessen: gleiche Kamera, Detailstufen einmal für den Standort und einmal für 3 m weiter, dann verglichen. WP 7 alt 120 sprunghaft geänderte Bildblöcke, neu 1. WP 1 und WP 6 alt 5 und 16, neu 0. Dreiecke auf WP 3 im Schnee unverändert rund 1,7 Millionen. Bildrate auf dem Handy damit noch nicht gemessen.
- Die ferne Ersatzform (Kugel mit dünnem Stamm) sah aus wie ein schwebender grüner Ball und ist weg.
- **Flackernde Laternen, pumpendes Tunnellicht:** Sechs echte Lichtquellen sprangen laufend zu den nächsten von bis zu 77 Lampen. Jetzt leuchten alle Lampen immer: Eine Karte mit 8-m-Feldern sagt jedem Bildpunkt, welche höchstens 8 Lampen ihn erreichen.
- Unter Galerie und Felsentor fällt weder Schnee noch Regen, dort liegt auch kein Schnee.
- Schnee in der Dämmerung um rund 40 % dunkler. Halme und Büsche sind im Schnee bereift statt sattgrün.
- Nutzer: „Ich habe es jetzt runtergedreht von 16.000 Lumen auf 3.000 Lumen pro LED. Ich weiß auch nicht, was da jetzt genau los war.“ Standard war immer 3.000, der Regler merkt sich seinen Stand auf dem Gerät. Vermutlich beim Blättern verstellt: Ein senkrechtes Wischen setzt ihn jetzt zurück, Abweichungen vom Standard stehen daneben. Bei stärkeren Lampen passt sich die Belichtung an.
- Nutzer: „So fährt ja kein Mensch.“ Die Selbstfahrt folgte der Fahrbahnmitte mit 0,3 g im Schnee. Jetzt rechnet sie eine Ideallinie (gespannter Biegestab zwischen den Rändern) und nutzt 0,52 g im Schnee, 0,69 g nass, 0,75 g trocken. WP 3 im Schnee 106 statt 145 s, WP 6 im Schnee 148 statt 203 s. 12 gerechnete Fahrten ohne Einschlag. Mit 0,62 g flog sie mehrfach ab, das ist die Grenze.
- Lehre: Detailstufen nie als getrennte Netze bauen, wenn die Kamera schnell fährt. Untermengen eines Netzes lassen sich stufenlos überblenden.

### Nachtrag: Bäume, Drift am Limit, helle Striche, Gehwege (2026-12-23)
- Nutzer: „Die verändern dann halt einfach ihre Geometrie total schlagartig oder wechseln die Farbe.“ Der erste Umbau war zu knapp gemessen: Die Netzwechsel waren zwar unsichtbar, aber ferne Fichten bestanden nur aus einem glatten Kern in anderer Farbe, und alle Zweige wuchsen erst auf den letzten 100 m, bei 30 m/s also in drei Sekunden. Jetzt tragen Fichten auf „Hoch“ (Handy) bis 168 m alle Zweige und danach stufenlos weniger, Kern und Zweige haben dieselbe mittlere Farbe und dieselbe Schneeformel. Geprüft an derselben Baumgruppe aus 30 bis 500 m bei gleicher Bildgröße. Dreiecke dabei kaum verändert (WP 6: 1,4 Millionen im Mittel).
- Schatten von Mond und Sonne laufen am Rand der Schattenkarte weich aus. Vorher konnte eine Baumreihe die Helligkeit wechseln, wenn die Karte alle 7 m nachrückte.
- **Helle Striche beim Bremsen.** Nutzer: „Die entstehen immer, wenn man bremst und das Fahrzeug nach vorne nickt. Also es muss irgendwie von dem Beleuchtungsmodell kommen.“ Richtig: Liegt ein Punkt im Lichtkegel, aber neben dem Lichtbild der Lampe, nimmt three.js die volle, ungeformte Lichtstärke. Jetzt ist es dort dunkel. Mit einer Bremsung nachgestellt, vorher und nachher verglichen.
- **Selbstfahrt mit Vorausschau.** Nutzer: Center of Gravity, Drehachse und Gierwinkel seien bekannt, der Fahrer könne perfekt abschätzen, wo er die Handbremse zieht. Umgesetzt: 20-mal je Sekunde rechnet er mit den Formeln des Fahrmodells rund 30 Pläne 1,8 s voraus (Lenkung, Gas, Bremse, Handbremse, Scandinavian Flick) und nimmt den besten. Bewertet werden Spur, Tempo, Schräglauf in Kurven, Fahrbahnrand und Wild. Rechenzeit 1,4 ms je Planung am Testrechner.
- Feste Driftregeln („Handbremse vor enger Kurve, dann gegenlenken“) flogen vorher auf jeder zweiten Fahrt ab. Ein Suchabbruch bei negativen Kosten verdeckte lange, dass die Driftpläne gar nicht zu Ende gerechnet wurden.
- Nutzer: „Mach doch Bisektion beim Abtasten.“ Haftungsfaktor: 1,2 hielt, 1,35 und 1,27 nicht. Einzelne Fahrten schwanken aber (Rehe stehen jedes Mal anders), auch mit 1,18 gab es Abflüge. Eingestellt ist 1,08.
- Das Tempo rechnet jetzt mit der Haftung je Meter Belag, mit Kuppen (dort wird das Auto leicht) und dem Kammschen Kreis beim Bremsen. Vor Kuppen stellt er das Auto nicht quer.
- Wild: Der Fahrer rechnet voraus, wo das Tier steht, und bleibt bei seiner Entscheidung für eine Seite. Letzte sechs Fahrten: 39 Rehe, kein Treffer, kein Einschlag.
- Fernlicht: Die Selbstfahrt setzte es in jedem Bild neu, H blieb dadurch wirkungslos.
- WP 6 hat im Ort Gehwege, Treppen, Hauszugänge, Stützmauern und Geländer. Leitplanken enden abgesenkt und stehen nicht mehr vor Haustüren. Die Daten kommen aus demselben Satz wie für die Unreal-Fassung.
- Lehre: Bei „es ploppt“ nicht nur den Umschaltpunkt messen, sondern die ganze Annäherung ansehen.

### Nachtrag: Kein Haus wie das andere (2026-12-23)
- Nutzer: „Wäre aber schon schön, wenn jedes Haus ein bisschen anders aussieht, zumindest Anordnung der Fenster oder Größe oder Dachfarbe oder Holzfarbe. Also muss ja nicht alles super unique sein, aber doch eine gewisse echte Varianz wäre schon schön.“
- Statt acht Grundtypen gibt es 73 Hausnetze mit anderen Fenstern, Dächern, Anbauten, Holz-, Putz-, Laden- und Türfarben, dieselben für Unreal und Browser. Gleiche Häuser stehen auf WP 6 mindestens 74 m auseinander, auf WP 7 38 m und auf WP 5 702 m. Türen, Wege und Stoßkreise bleiben unverändert.
- Technik: Alle Häuser einer 300-m-Kachel werden beim Start zu einem Netz zusammengefasst. Mehr Bauformen kosten dadurch keine zusätzlichen Zeichenaufrufe. Das Szenenpaket wächst von 6,9 auf 8,5 MB.

### Nachtrag: Selbstfahrt wie ein Rallyefahrer, dünnerer Nebel (2026-12-23)
- Nutzer: „Du fährst immer noch wirklich wie eine Oma. Du bremst die Kurve an, rutschst fast von der Strecke und beim Rausbeschleunigen bricht dir quasi die Karre weg. Man fährt ja von außen eine Kurve an, über den Innenpunkt und dann wieder raus, auch beim Driften.“ Dazu: „Dass das Heck ausbricht, ist ja völlig normal im Drift.“ Und: „Macht doch eine kurze Recherche im Internet.“
- Befund aus der Draufsicht einer aufgezeichneten Fahrt: Der alte Planer belohnte jeden Schräglauf. Er fuhr zu früh nach innen, kam in der Kurvenmitte nach außen und zog die Handbremse erst am Ausgang.
- Recherche: hart geradeaus bremsen, die Bremse mit wachsendem Lenkeinschlag lösen (Rallye- und Rennfahrschulen), später Scheitelpunkt mit Gegenlenken und Gas am Ausgang als zeitoptimale Lösung auf Schotter (Velenis und Tsiotras, SAE 2008), Handbremse nur in engen Kehren (Universität Southampton).
- Umsetzung: feste Sollverläufe je Meter für Linie (volle Breite, in engen Kurven 5 m nach hinten versetzt), Tempo (rückwärts Bremsweg, vorwärts Motorleistung) und Driftwinkel (rund eine halbe Sekunde vor der Krümmung, je loser der Belag, desto größer). Der Planer sucht 20-mal je Sekunde stetige Verläufe für Haubenwinkel und Pedale über 2 s, schreibt den letzten Plan fort und mittelt die besten Versuche. Das beseitigt das Zittern von Gas und Bremse.
- Gang: Vor der Kurve wird für die langsamste Stelle heruntergeschaltet, im Drift nicht hochgeschaltet.
- Der Selbstfahrer fährt mit Drift-Abstimmung (`V.frei`): keine Gierbremse, 38/62 Antrieb, mehr Bremse hinten, Hinterreifen ohne Zusatzhaftung. Mit den Hilfen für Spieler war kein Drift zu halten, der Winkel lag bei 2 bis 5 Grad.
- Fehler unterwegs: Ein Solltempo, das schneller stieg, als das Auto beschleunigen kann, machte Stehenbleiben „billiger“ als Fahren. Der Wagen blieb auf freier Strecke fast stehen. Seitdem begrenzt die Vorwärtsrechnung das Solltempo.
- Ergebnis: 12 Fahrten über alle WPs ohne Einschlag, 1 von 70 Rehen getroffen. WP 6 im Schnee 139,7 statt 147,0 s, WP 3 im Schnee 95,8 statt 103,8 s, WP 3 im Regen 86,8 statt 94,5 s.
- Nutzer: „Diese eine Nebelbank, die ist so fett, da sieht man die Mittelinsel überhaupt nicht.“ Die Bank lag genau auf der Insel von WP 6. Nebelbänke sind jetzt begrenzt, auch wenn es zugleich schneit.

### Nachtrag: Lernender Selbstfahrer, Ortslicht im Nebel, ruhige Flocken (2026-12-23)
- Nutzer: „Nach der Nebelbank wird es schlagartig hell im Ort. […] als würde jemand den Lichtschalter anknipsen.“ Ursache: Die Sichtgrenze gegen zu dichten Nebel hielt ihn bis kurz vor dem Rand voll dicht, dann riss er auf 16 m auf, mitten zwischen den Laternen. Jetzt mischt der Übergang in gleichen Verhältnissen (geometrisch) über 120 m.
- Laternenreihen beginnen fünf Masten vor dem Ort und enden drei dahinter, außen schwächer. Lampen über 200 cd haben einen Lichthof, dessen Stärke aus der Nebeldichte folgt. So schimmert der Ort schon aus dem Nebel.
- Nutzer: „Das macht so Knips und dann sind ganz viele.“ Zwei Stellen setzten die Flockenzahl, die eine ohne Kürzung für Tempo und Handy. Während eines Wetterwechsels gewann die eine, danach die andere: Sprung um 24.749 Flocken in einem Bild. Jetzt setzt nur eine Stelle die Zahl und sie folgt träge, größter Sprung 47.
- **Lernen.** Nutzer: „Kann der Selbstfahrer nicht irgendwie quasi so wie er gefahren ist, das behalten, […] sodass das ein iteratives Selbstverbessern ist?“ Je Kurve werden Tempofaktor, Bremsfaktor und Lage des Innenpunkts gespeichert, getrennt nach Strecke, Wetter und Auto. Je Fahrt probiert jede zweite Kurve einen Wert aus. Schneller und sauber: behalten und weiter in diese Richtung. Sonst halber Schritt zurück (die Bisektion aus einer früheren Idee des Nutzers). Die übrigen Kurven messen den besten Stand nach. Kurven mit Wild zählen nicht.
- Erster Versuch probierte in allen Kurven gleichzeitig: Der Gewinn ging im Rauschen unter. Halb probieren, halb nachmessen, und feste Zufallsfolge je Fahrt haben geholfen.
- Nachweis mit abgeschaltetem Probieren, je 6 Fahrten: WP 6 Schnee 133,0 statt 140,5 s, WP 2 trocken 104,7 statt 107,5 s, WP 3 Schnee 95,7 statt 97,1 s. WP 7 trocken fiel über 8 Lernfahrten von 82,4 auf 78,4 s.
- Der Stand aus rund 130 Rechenfahrten ist als Startwert eingebaut (`LERN.VOR`), das Gerät lernt von dort weiter.
- Wild: Mit höherem Tempo traf er etwa jede dritte Fahrt ein Reh, weil die Ausweichspur zu spät erreicht war. Er prüft jetzt ausdrücklich auch starkes Bremsen und beide Seiten. Abschluss: 32 Fahrten auf allen WPs, 5 Rehe getroffen, 2 Fahrten mit Einschlag beim Ausweichen, beide auf WP 4.

### Nachtrag: Leichte Tonnenwölbung im Bild (2026-12-23)
- Nutzer: „Was eigentlich mit leichter tonnenwölbung?“ Gelesen als Verzeichnung eines Kameraobjektivs.
- Das Bild wölbt sich in der Vorgabe um 6 %, einstellbar von 0 bis 20 % („Bildwölbung“, Taste O und Optionen). Die Ecken bleiben in den Ecken, dafür rückt die Bildmitte etwas näher. So entsteht kein schwarzer Rand.
- Gerechnet wird im vorhandenen Dunst-Durchgang, nur die Lesestelle verschiebt sich. Ein eigener Durchgang war nicht nötig. Anzeigen und Tasten bleiben gerade.

### Nachtrag: Dachprofil der Straße und Kamerabild (2026-12-23)
- Nutzer: „eigentlich meine ich so die Straße, die ja immer links und rechts ein bisschen abschüssig ist.“ Die Fahrbahn war in der Browserfassung bis dahin quer völlig eben. Jetzt liegt die Mitte auf Asphalt 7,5 cm und auf Schotter 9,5 cm höher (rund 2,4 und 3 % Gefälle), der Scheitel ist ausgerundet, Furten bleiben flach (`dachY`).
- Räder, Reifenspuren, Schlaglöcher, Verkehrsinseln und Tiere folgen derselben Höhe. Nebenbei behoben: Rehe liefen 14 cm tief in der Fahrbahn.
- Nutzer wünscht einen dezenten Videofilter wie in den „Backrooms“-Spielen, „so ein bisschen, dass es ein bisschen realitätischer aussieht“. Regler „Kamerabild“, Vorgabe 50 %: Farbsaum am Rand, weichere Kanten, rötlicher Lichthof, blassere Farben, angehobenes Schwarz, Korn 24-mal je Sekunde. Alles im letzten vorhandenen Durchgang.
- Im Leuchtentest sind Kamerabild und Bildwölbung aus, damit das Lichtbild unverfälscht bleibt.
- Selbstfahrer mit zufälliger Bildrate geprüft (30 bis 120 Bilder je Sekunde, mit Aussetzern): 44 Fahrten auf der neuen Straße, 4 mit Anstoß. 18 Fahrten ohne Wild auf zwei der betroffenen Strecken: kein Anstoß. Die gelernten Werte halten also, der Schwachpunkt bleibt das Ausweichen vor Wild.

### Nachtrag: Kamerabild lebendiger, Licht bleibt messbar (2026-12-23)
- Nutzer schickt Bilder von Spielen im Bodycam-Stil: „Sowas meine ich“. Dazu: „Natürlich soll es bei uns nicht wie ne schlechte bodycam aussehen sondern so dass man auch den Scheinwerfer klar benchmarking kann“.
- Neu: Bewegungsunschärfe zum Bildrand, wächst mit dem Tempo und nimmt mit der Entfernung ab (Tiefenbild), damit Sterne und Berge stehen bleiben; das Auto und der Lichtkegel davor bleiben scharf. Feines Kamerazittern aus Tempo und Belag. Bildwölbung 12 % mit passend erweitertem Blickwinkel, die Bildmitte bleibt gleich groß.
- Gebaut und wieder verworfen: nachregelnde Belichtung, Aufhellung, Farbstich und angehobenes Schwarz. Sie hätten den Vergleich von Scheinwerfern verfälscht, allein das angehobene Schwarz machte dunkle nasse Fahrbahn 5 bis 8 % heller.
- Gemessen an acht Stellen der Fahrbahn (WP 6 trocken, WP 1 nass) bei Reglerstellung 50 %: höchstens 0,6 % Abweichung, bei 100 % höchstens 2 %.

### Nachtrag: Blaue Wand am See, Ziel 60 Bilder je Sekunde (2026-12-23)
- Nutzer: „im letzten Drittel eine blaue Wand links hinter den Bäumen die clippt mit Bäumen und Hintergrund“. Stelle: WP 6 bei 3030 bis 3100 m, Blick über den See.
- Ursache: Die Spiegelung im Bildraum rechnete auch auf weit entferntem Wasser und legte das gespiegelte Ufer zusätzlich über den Dunst. Wo der Suchstrahl endete, brach die Fläche mit harter Kante ab. Jetzt blendet die Spiegelung zwischen 70 und 200 m, am Strahlende und mit der Nebeldichte aus.
- Nutzer: „solange das Spiel immer mindestens 60fps macht ist alles gut“. Letzte Fahrt auf dem S26 mit Kamerabild (WP 6, Hoch): im Mittel 110, langsamster 10-m-Abschnitt 72,5. Die Auflösung wird jetzt schon unter 55 statt unter 42 Bildern je Sekunde gesenkt, das Protokoll zeigt den Anteil unter 60.
- Nutzer: „In der Fahrerperspektive blitzt beim Autopilot manchmal die Kamera von hinten durch für 1–2 Frames.“ Ursache: Für seine Protokollfotos schaltete der Selbstfahrer kurz auf die Sicht von hinten, und dieses Bild blieb auf dem Schirm stehen. Er fotografiert jetzt das Bild, das ohnehin gerade zu sehen ist. Geprüft mit 1.535 Bildern in der Fahrersicht und vier Fotos: kein Kamerawechsel.

### Nachtrag: Wald schneller, kranke Fichten, Bannerflugzeug, Feuerwerk (2026-12-23)
- Nutzer: „Was wird hier bei Schnee eigentlich so langsam? Wollten wir nicht clever zeichnen, also Dinge, die man nicht sieht, einfach nicht mehr so weit in den Raum zeichnen … Oder funktioniert das nicht, weil wenn man jetzt die Hubschrauberkamera nimmt, dann sieht man es nicht?“ Die Sichtkarte kannte bisher nur Hügel als Verdeckung. Gezählt mit einem Kennfarbenbild: Im dichten Wald von WP 3 standen je nach Stelle bis zu drei Viertel der gezeichneten Baumdreiecke komplett hinter anderen Bäumen.
- Lösung: `src/verdeckt_backen.cjs` fährt die Strecke in 12-m-Schritten ab und fragt die Grafikkarte (Verdeckungsabfrage) für jede Baum- und Häusergruppe, ob sie in drei Augenhöhen und voller Runde auch nur einen Bildpunkt erreicht. `src/verdeckt_packen.py` packt das zu `verdeckt_bundle.js` (wenige KB je Strecke). Im Spiel gilt es nur für das Fahrbild; Hubschrauber, freie Kamera, Sprünge und Ausflüge ins Gelände zeichnen weiter alles. Nach jeder Änderung an Verlauf oder Bäumen neu backen. Fehlen die Daten, wird alles gezeichnet.
- Stämme und Kerne liegen im dichten Wald jetzt in 50-m- statt 100-m-Feldern, der Kern ferner Fichten hat halb so viele Dreiecke (stufenlos verformt, kein Aufploppen). Ergebnis auf WP 3: an den meisten Stellen 30 bis 40 % weniger Dreiecke und Zeichenaufrufe bei punktgenau gleichem Bild, an Stellen mit weitem Blick deutlich weniger.
- Messfalle: Zwei Fahrten hintereinander auf dem S26 lassen sich nicht vergleichen. Die zweite (ohne Schnee) lief an denselben Stellen bei gleicher Dreieckszahl bis zu 30 % langsamer, auch die Rechenzeit der CPU stieg. Vermutlich drosselt das warme Gerät.
- Nutzer: „vielleicht 1-2 Bäume weniger und manche Bäume bissi krank? Dann haben sie weniger Nadeln“. Jede zehnte Fichte entfällt, etwa jede achte (am Weg jede vierte) ist bräunlich und licht, ohne dunklen Kern.
- Schlaglöcher sind im Schnee zugefahren: 30 % der Tiefe, weiche Ränder.
- Nutzer: „Manchmal drücken die Rücken und der Po von Fahrer und Beifahrer durch die Sitze“ und die Scheibe wirke wie nicht vorhanden. Der Rücken steckte schon in Ruhe 11 cm in der Lehne. Lehne und Sitzfläche sitzen jetzt hinter und unter den Figuren, nach hinten gibt der Rumpf kaum noch nach. Das Glas spiegelt den Himmel, flach gesehen stärker.
- Nutzer: kleines Flugzeug mit Banner und nachts ein Feuerwerk bei der Party. Banner 24 x 3 m auf WP 4, 5 und 7, solange es hell ist; Feuerwerk 45 s über den Festivals auf WP 2 und 4, ein einziger Zeichenaufruf. Es beleuchtet die Straße bewusst nicht, damit das Lichtbild der Scheinwerfer vergleichbar bleibt.

### Nachtrag: Neue WP 7, Verdeckung für alle Strecken (2026-12-23)
- Nutzer: „Wp7 nice, ich hab leider gar nicht soviel von Meer gesehen, vielleicht wegen der Mauer? … doppel spitzkeere wäre iwo nice und doppel Serpentine und bißchen Weinbau und mediterrane finka“. WP 7 ist jetzt 3.886 m lang: Küstenstraße, zwei Serpentinen durch Weinberge auf Schotter zur Finca, Olivenhain, doppelte Spitzkehre zurück ans Meer. Die Mauer ist niedriger und wechselt mit Leitplanke. Aus der Fahrkamera sind im Schnitt 7,8 % Meer im Bild, vorher 0,2 %.
- Reben: 2.315 Stücke zu 8 m. Pfosten und dichter Kern (152 Dreiecke) stehen in Kacheln, das lose Laub kommt nur in der Nähe dazu und schrumpft mit der Entfernung stufenlos weg.
- `szene_bauen.py` baut auf Wunsch nur einzelne Strecken, `szene_tausch.py` setzt sie in das vorhandene Bundle ein. Geprüft: Die übrigen sechs Strecken blieben byteweise gleich.
- Verdeckungsdaten liegen jetzt für alle sieben Strecken vor (139 KB). WP 6 spart an einer geprüften Stelle 45 % der Zeichenaufrufe, die offene Steppe fast nichts.
- Der Selbstfahrer hat die neue WP 7 je achtmal trocken und im Schnee gelernt: 120 s und 150 s. Vier Kontrollfahrten mit schwankender Bildrate ohne Anstoß. Bestzeit und Geist von WP 7 beginnen neu, weil die Strecke eine andere ist.

### Nachtrag: Feuerwerk sichtbar, gleichmäßiger Takt auf dem Handy (2026-12-23)
- Nutzer: „Wp3 Feuerwerk gehört aber nie gesehen.“ Auf WP 3 gibt es kein Feuerwerk und keinen Klang davon; als Knall kommen dort nach dem Code nur Schaltknall, ALS-Schüsse und Fehlzündungen des Motors infrage. Die Prüfung deckte aber einen echten Fehler auf WP 2 auf: Aus der Fahrsicht war das Feuerwerk an vier Stellen vor dem Festival nur in 2 von 48 Momenten zu sehen, weil der Wald den Himmel verdeckt.
- Lösung: Jede Rakete prüft beim Start die Sichtlinie vom Auge (Bildrand, Gelände, Bäume). Ist sie verdeckt, steigt die Rakete 130 bis 210 m voraus über der Schneise auf, so tief wie möglich. Jetzt sind es 46 von 48 Momenten. Findet sich keine freie Stelle, klingt der Knall nur fern. Die Suche kostet höchstens rund 2 ms je Rakete (gemessen auf dem Testrechner).
- WP 3 nachts ohne Schnee auf dem S26 mit Verdeckungsdaten: deutlich weniger Dreiecke, aber mit 75 Bildern im Mittel nicht schneller, 10 % der Abschnitte unter 60. Dreiecke waren dort also nicht die Grenze. Vermutet werden Rechenzeit der CPU und Drosselung des warmen Geräts.
- Schafft das Handy im 120-Hz-Betrieb über 6 s keine 80 Bilder, läuft der Rest der Fahrt mit gleichmäßigen 60 statt schwankenden 60 bis 75. Das soll das Gerät auch abkühlen; auf dem S26 noch nicht gemessen.

### Nachtrag: Ferne Bäume in Blöcken, Format für lange Strecken (2026-12-23)
- Nutzer: „Vielleicht als wp8, Hill climb wie Pikes Peak … Das ist eine lange wp mit vielen specials.“ und danach eine enge Bergpassage im Stil von Initial D. Vorab gemessen, was bei langen Strecken zuerst an die Grenze kommt: nicht Speicher oder Dreiecke, sondern die Rechenzeit der CPU für viele kleine Baumfelder. Auf WP 5 kosteten sie über die Hälfte der Zeit je Bild.
- Lösung: Jenseits von 135 m haben alle Bäume dieselbe grobe Form. Dort zeichnet ein Aufruf einen ganzen 200-m-Block, sobald mindestens drei Felder und 60 % der Bäume darin sichtbar sind. Das Bild bleibt praktisch gleich (an neun Stellen verglichen, höchstens 0,05 % der Bildpunkte anders). Rund 20 % weniger Zeichenaufrufe an Stellen mit weitem Blick (WP 3 am Start, WP 5), im dichten Wald fast nichts. Die gemessenen Zeiten schwanken auf dem Testrechner zu stark für eine feste Zahl; auf dem S26 noch nicht gemessen.
- `szene_bauen.py` speichert Pflanzen auf Strecken über ±1 km in 1/8 m statt 1/32 m. Bestehende Strecken bleiben byteweise gleich. Mit einer wirklich großen Strecke noch nicht erprobt.

### Nachtrag: Feuerwerk an festem Ort, weniger Rechenzeit (2026-12-24)
- Nutzer: „Feuerwerk ist zu lange und kommt gefühlt überall her … Feuerwerk nur kurz, vielleicht 5-6s. Am besten dort wo man gerade am meisten Sicht hat und man dann aus der sichtachse raus fährt“. Die erste Lösung (Raketen immer dort, wo Himmel zu sehen ist) war falsch, weil das Feuerwerk mit dem Auto mitwanderte. Jetzt gibt es einen festen Ort nahe am Festival. Beim Start der Prüfung sucht das Spiel unter 183 Punkten den, auf den man etwa sechs Sekunden zufährt und der danach aus dem Bild dreht. Gezündet wird einmal, fünf bis sieben Raketen in 2,4 Sekunden.
- Nutzer: „Warum wp3 langsamer ist als wp2, verstehe ich ich nicht so“. Gemessen: Beide Wälder sind gleich dicht (rund 500 Bäume im Umkreis von 60 m) und kosten auf dem Testrechner je Bild gleich viel. WP 3 hat doppelt so viele Kurven. Auf dem S26 brauchte die CPU nur 5 bis 7 von 13 ms, dort bremst also eher die Grafik; für WP 2 fehlt ein Protokoll auf Stufe Hoch zum Vergleich.
- Rechenzeit gesenkt: Feste Netze berechnen ihre Lage nicht mehr in jedem Bild, und je Bauart (einzeln, vielfach, mit Farbe) gibt es einen Materialableger, damit three.js das Programm nicht dauernd neu sucht. Im direkten Vergleich 11 % weniger auf WP 3 und 24 % weniger auf WP 5, das Bild bleibt gleich.
- Das Protokoll hat eine neue Spalte `gpu_ms`, falls der Browser die Zeit der Grafikkarte verrät. Auf dem Testrechner gibt es die Funktion nicht, sie ist also noch unerprobt.
- Vorbereitet für WP 8: beliebig viele Zwischenzeiten, Bodenfarben mit Baumgrenze, neue Strecken im Bundle.

### Nachtrag: WP 8 Gipfelsturm, Selbstfahrer pendelt nicht mehr (2026-12-24)
- Nutzer: „Hill climb wie Pikes Peak … eine lange wp mit vielen specials“ und zum Festival „mittig dann iwie so offen wie ein Bob Ross bild“. WP 8 ist da: 9,0 km vom Stausee durch den Wald auf die Festwiese, weiter über Kehren und Baumgrenze zum Gipfel. Das Feuerwerk steht geradeaus über der Wiese, dauert rund 6 s, danach schwenkt die Straße weg. Oberhalb von 5,6 km flackert nachts fernes Wetterleuchten ohne Regen.
- Trotz dreifacher Länge kostet ein Bild nicht mehr als auf den anderen Strecken: Kacheln, Baumblöcke und Verdeckungsdaten (im Mittel 4 % der Gruppen sichtbar) hängen nur von der Umgebung ab. An sechs Stellen verglichen, höchstens 0,2 % der Bildpunkte anders. Auf dem S26 noch nicht gemessen.
- Der Fels am Wasserfall stand anfangs als freie Platte vor dem Hang. Regel dafür: Eckpunkte abseits des Wassers in den Hang absenken, die Wasserlinie an das gröbere Geländeraster anpassen. Neue Felswände haben Schichten, Risse und Moos aus der Formel.
- Selbstfahrer: Auf WP 2 blieb er auf dem S26 bei 2.383 m hängen, am Testrechner flog er in 2 von 14 Fahrten bei 930 m ab. Ursache war Pendeln: Bei 140 km/h schaukelte sich ein Lastwechsel bis 50 Grad Querstellung auf, oft nach dem Ausweichen vor Wild. Höhere Strafkosten im Planer halfen nicht. Es half mehr Haftung hinten mit dem Tempo, wie Abtrieb durch den Heckflügel (ab 72 km/h, bis 20 % bei 122 km/h). Enge Kurven werden weiter quer gefahren. Danach 19 Fahrten auf allen acht Strecken ohne Anstoß, WP 8 in 263 s statt 276 s.
- Nach einem Dreher irrte er manchmal anderthalb Minuten rückwärts umher. Kommt er 8 s lang keinen neuen Meter voran, setzt er sich jetzt selbst zurück.
- `verdeckt_packen.py` behält Strecken im Bundle, die nicht neu berechnet wurden.

### Nachtrag: WP 9 Felsenpass (2026-12-24)
- Nutzer: „Wp9 kann so ne enge Berg passage werden wie in initial D … eher enger mit felsmassiv und Mauer am Abhang“. WP 9 ist da: 6,2 km bergab auf 5,8 m Breite, Start am Schrein mit Torii, Felswand auf der einen, Mauer oder Leitplanke auf der anderen Seite, 110 m Tunnel, vier Kehren am Stück, Baustelle auf Schotter, Ziel im Dorf. Durchgezogene orange Mittellinie und rote Bremsfelder vor den Kehren entstehen im Material der Fahrbahn und kosten keine eigenen Netze.
- Felswände sind Gelände, kein eigenes Netz: 2-m-Raster statt 4 m, und die Regel „Gelände nie über der Straße“ endet hier schon 0,9 m neben der Fahrbahn. Steile Flächen bekommen Schichten, Risse und Moos aus der Formel. Mauern und Leitplanken behalten ihre Höhe von der Straße, sonst wellen sie sich am gröberen Raster.
- 15.700 Buchen aus Blattkarten waren zu teuer (bis 3,6 Mio. Dreiecke im Bild). Sie vereinfachen jetzt auf halber Entfernung, das sind an zwei geprüften Stellen rund 30 bis 35 % weniger. Mit bis zu 2,7 Mio. bleibt WP 9 die dichteste Strecke, auf dem S26 noch nicht gemessen.
- Fehler gefunden: Der Selbstfahrer wich Hindernissen nur nach rechts aus. Auf WP 9 liegen alle drei rechts, er fuhr in jeder Fahrt hinein. Nach der Korrektur trocken 235 s, im Schnee 302 s.
- Gelernte Werte brauchen eine Gegenprobe mit schwankender Bildrate: In einer Kehre im Schnee war der gelernte Tempofaktor (1,18) zu knapp, 3 von 15 Fahrten endeten an der Mauer. Mit 1,06 keine mehr in 15.

### Nachtrag: Duell am Pass (2026-12-24)
- Nutzer nach der ersten Fahrt: „Wp9 bin ich gefahren, ziemlich langweilig“. Das Protokoll vom S26 (Selbstfahrt, trocken, Nacht, Hoch) zeigte 110 Bilder im Mittel und 79 im langsamsten Hundertstel, also viel Luft. Gefehlt hat nicht Bildqualität, sondern Handlung: 1 % Driftanteil, gleichmäßiges Gefälle, niemand sonst auf der Straße.
- Neu ist ein Gegner im selbst gebauten Coupé. Er fährt die Ideallinie des Selbstfahrers, stellt sich in Kehren quer und hält sich über das Tempo in Sichtweite. Überholt wird nur auf Geraden ab 80 m: Vorn verbremst er sich ab und zu und macht eine Seite frei, hinten setzt er selbst an. Auf den letzten 900 m richtet er sich nur noch nach dem mittleren Tempo des Spielers. Im Menü: nur WP 9, überall oder aus.
- Der Selbstfahrer macht mit: Er hält beim Überholen seine Seite und wechselte sich in den Probefahrten 3- bis 8-mal in der Führung ab. Ergebnisse aus dem Zweikampf zählen nicht fürs Lernen.
- Auf trockenem Asphalt driftete der Selbstfahrer nie, weil es Zeit kostet. Am Pass bekommt er in engen Kehren jetzt einen Winkel vorgegeben: 15 bis 18 % der Fahrzeit quer, die Gesamtzeit bleibt fast gleich (rund 2 s länger).
- Das Licht des Gegners von hinten ist stark gedämpft, sonst überstrahlt es den eigenen Scheinwerfer.
- Kontrollfahrten mit dem Selbstfahrer nach der letzten Änderung (2 trocken, 2 im Schnee): kein Einschlag, 0 bis 1 leichte Berührung je Fahrt, 5 bis 7 Führungswechsel. Mit nachgestelltem langsamerem Fahrer (75 %) 0 bis 4 Berührungen. Entscheidend war die Regel: An Hindernissen fährt man hintereinander durch. Der Gegner kostet höchstens rund 40 Zeichenaufrufe je Bild; auf dem S26 ist das Duell noch nicht gemessen.
- Nutzer: „Ein schwarzes Auto bei Nacht finde ich keine gute Wahl“. Der Gegner ist jetzt sattgelb mit schwarzen Streifen, das Heck bleibt frei davon. Helles Gelb wurde im Fernlicht weiß, deshalb der dunklere Ton; ein Hauch Eigenhelligkeit hält ihn außerhalb des Lichtkegels sichtbar.

### Nachtrag: Asphalt (2026-12-24)
- Nutzer nach WP 8: „Die Anzahl der Schlaglöcher auf Asphalt ist definitiv zu hoch“, gehäuft in Gruppen großer Stücke, „So kaputt ist ja wirklich keine Straße“. Gezählt: 155 bis 300 Löcher je Kilometer, fast alle weniger als 8 m vom nächsten entfernt. Sie stammten aus dem Höhenprofil und waren dort nie gezählt worden.
- `lochListe` setzt auf Asphalt jetzt einzelne Löcher, im Mittel eines alle 100 bis 170 m: rund 70 % klein, gut 20 % mittel, wenige groß und dann allein am Rand. Schotter bleibt, wie er war.
- Idee des Nutzers: Die Straße soll ohne vorbereitete Bilder variieren, mit viereckigen Flicken in leicht anderer Helligkeit. `ASPHALT_GLSL` rechnet das je Bildpunkt aus dem Ort auf der Strecke: Bauabschnitte verschiedenen Alters mit Quernaht, manchmal nur eine Spur erneuert, lange Leitungsgräben, vergossene Risse, Körnung und Fahrspuren je Abschnitt, Flicken mit eigenem Ton. Jede Strecke bekommt einen anderen Ausschnitt.
- Kosten im Software-Renderer: 0 bis 3 % längere Bildzeit. Im Leuchtentest ist die Variation aus (`uAsph` 0), damit Lampen vergleichbar bleiben.

### Nachtrag: Schotter und Matsch (2026-12-24)
- Nutzer zum neuen Asphalt: „Schön, wirklich. Können wir sowas auch für den Schotter haben? … Genauso für diese matschigen Stellen und so.“
- `SCHOTTER_GLSL` rechnet je Bildpunkt aus dem Ort auf der Strecke: Abschnitte von 75 m mit eigener Farbe (grau bis lehmig) und Körnung, festgefahrene Spuren, loser Mittelstreifen (im Wald mit Gras), Waschbrett und Matschstellen mit sich kreuzenden Reifenspuren, in denen Wasser steht. Die Furchen sind nur Oberflächenneigung im Licht, keine echte Höhe, und ändern Grip und Federung nicht.
- Gelernt: Regelmäßige Rillen (Sinus) sahen im Matsch wie Cord aus und flimmerten in der Ferne. Einzelne wandernde Spuren mit gedrehtem Rauschen wirken echt; feine Stollen blenden über `fwidth` aus.
- Mulden im Schotter hatten graue, stark gewölbte Flächen und sahen wie Steine aus: jetzt erdfarben, flacher und mit 8 bis 38 m Abstand.
- Kosten im Software-Renderer auf WP 1: 1 bis 5 % längere Bildzeit. Kontrollfahrten auf WP 1 bis 4 und 8 ohne Einschlag, außer auf WP 2 nach Ausweichen vor Rehen; das kam mit der alten Fassung gleich oft vor (je 1 von 8).

### Nachtrag: Gegner ruhig, Publikum, Mauern (2026-12-24)
- Nutzer: „Das gegnerische Auto, das zittert total beim Lenken … Wahrscheinlich ein sehr instabiler Regelkreis.“ Gemessen: Der Kurs sprang im Mittel um 8,7° je Bild. Ursache war kein Regler, sondern ein Indexfehler: Der ganze Meter kam vom alten, der Bruchteil vom neuen Weg, also ein Sägezahn bei jedem Meter. Dazu lief der Gegner mit der Bildzeit statt mit der Zeit der eigenen Physik (Teilschritte von 1/240 s). Behoben, Linie und Kurs geglättet, Querlage und Driftwinkel als gedämpfte Federn: jetzt 0,003° im Median, 0,09° im 95. Perzentil. Lehre: Zittern zuerst messen, dann erst dämpfen.
- „Unser Licht überbelichtet dieses Auto so massiv“: Der Lack des Gegners fängt die Helligkeit am Ende des Shaders ab (Farbton bleibt), die Straße ist nicht betroffen.
- Publikum (`PUB`): auf den letzten 200 m Absperrgitter und immer dichter stehende Leute, etwa ein Viertel Kinder; in Ortschaften Gruppen hinter kurzen Gittern. Erkannt werden Orte an Häusern und Laternen, Plätze an Abhängen, in Bäumen oder Häusern bleiben frei. Je 24 m ein Netz, Hüpfen und Schwanken im Vertexshader, stärker in Autonähe.
- Mauern, Beton und Tunnel (`BM.mauer`): Flecken, Wasserläufe, Kalk, Moos und Risse aus räumlichem Rauschen in Weltkoordinaten, eigener Ton je Betonteil. Die alle 4 m wiederholte Zeichnung im Netz ist abgeschwächt.
- Kosten im Software-Renderer: WP 9 auf der Strecke 0 bis 3 %, am Ziel mit rund 500 Leuten 21 bis 24 %. S26 noch nicht gemessen.
- Tunnel, zweiter Anlauf. Nutzer: „diese Betonflecken, die du da gemacht hast, sowas gibt es im Tunnel in der Form ja gar nicht“. Rauschen allein macht keinen Beton: Die Spuren müssen dem Bau folgen. `BM.tunnel` rechnet jetzt in Tunnelkoordinaten (Weg, Abstand zur Mitte, Höhe): Blöcke von 10 m mit geraden Ringfugen, Ruß zur Decke hin, Spritzschmutz unten, Wasserfahnen mit Sinter nur unter einzelnen Fugen, senkrechte Schwindrisse und ein feiner Längsriss am Scheitel. Dazu geglättete Normalen, die Röhre zeigte vorher Dreiecke. An den Mauern draußen laufen Risse jetzt senkrecht statt in Schlangenlinien.
- Nutzer danach: „ein bisschen mehr Körnigkeit … etwas mehr quasi wie so Steinrauschen“. `KORN_GLSL`: drei Körnungen (etwa 12, 4 und 1,5 cm) und wenige Poren, die auch die Normale kippen. Jede Körnung blendet aus, sobald sie feiner als ein Bildpunkt wird, sonst flimmert sie in der Ferne. Gilt für Tunnel, Galerie und Mauern; im Software-Renderer kein messbarer Mehraufwand.

### Nachtrag: Häuser und Gehwege (2026-12-24)
- Nutzer: „dieses System der quasi Mikrotexturen der generierten auch für den Holzanteil der Häuschen und auch das Wandverputz dafür nehmen und für die Gehwege, also ohne dass es jetzt zu viel Rechenaufwand ist, weil an den Sachen fährt man ja relativ schnell vorbei“.
- `BM.haus` zeichnet Holz (Bretter von 17 cm mit Stößen, Ton je Brett und Maserung; schmale Balken nur mit Maserung), Putz (feines Korn, keine Flecken) und Gehwege (Platten 50 x 40 cm im Verband entlang der Straße, Bordsteine mit Fuge je Meter). Was Holz oder Putz ist, ergibt sich aus der Eckpunktfarbe; `kornArt` sucht beim Laden zusammenhängende Bauteile und legt die Maserung an deren längste Seite.
- Gerechnet wird nur bis 45 m, ab 28 m blendet es aus. Im Software-Renderer im Dorf auf WP 6 höchstens 1 % längere Bildzeit; auf dem S26 noch nicht gemessen.
- Gelernt: Fugen nur auf waagerechte Bordsteinflächen setzen. An Treppenwangen mit derselben Farbe sahen sie wie Bretter aus.
- Nutzer danach: „Ist immer noch sehr steril auf deinen Bildern.“ Feines Korn allein genügt nicht, es fehlten Alter und Gebrauch. Die Spuren folgen wieder dem Bau: Spritzschmutz und Feuchte vom Boden, Regenfahnen von der Dachkante, Wasserläufe unter jeder Fensterbank (eigene Fläche mit derselben Wandfarbe, daher ohne Naht), rechteckig ausgebesserter Putz, unten vergrautes Holz, Sockel und Straßenmauern aus Naturstein mit Moos in den Fugen, Dachziegel, Fensterläden mit Lamellen, einzelne getauschte oder gesprungene Gehwegplatten. Dazu Fallrohre und Brennholzstapel an den Hauswänden.
- Nutzer: „Könnten ja auch ein paar Leute auf dem Balkon sitzen oder stehen, oder?“ `kornArt` findet Balkone selbst (Boden an der Wand, Geländer darüber), `PUB.balkone` setzt auf einen Teil der straßenseitigen Balkone Leute ans Geländer, bei trockenem Wetter auch zu zweit an einen Tisch.
- Kosten im Software-Renderer im Dorf auf WP 6 gegenüber dem Stand davor: 3 bis 5 % längere Bildzeit. S26 noch nicht gemessen.
- Gelernt: Bei großen Koordinaten (Strecke in Metern mal 55 je Meter) verliert das Rauschen Genauigkeit und zieht Streifen; `mod 64` vor dem Rauschen behebt das. Vordächer sehen für die Suche wie Balkonböden aus, deshalb zählen nur waagerechte Flächen.

### Nachtrag: Schatten, Asphaltmuster, schwarze Möbel (2026-12-24)
- Nutzer nach WP 6 in der Dämmerung: „relativ am Anfang macht es auf einmal Bäm und dann sind ganz viele Schatten da“. Nachgemessen wurde, welche Punkte der Straße zwischen zwei Schritten von hell auf dunkel wechseln: Bei 354 m und 582 m sprangen über 20 Punkte auf einmal um, 24 bis 60 m vor dem Auto. Laubbäume warfen nur in ihrer feinsten Stufe Schatten, bei 6° Sonnenhöhe reichen diese aber weit über 100 m. Jetzt wirft ein eigenes einfaches Netz je Pflanzenart die Schatten aller Bäume bis 260 m, im normalen Bild steht seine Anzahl auf 0. Dazu reicht die Schattenkarte 390 m statt 190 m zur Sonne hin und rückt nur um ganze Bildpunkte nach. Beide Sprünge sind weg.
- „die Texturen vom Asphalt wiederholen sich doch sehr krass“: Im Asphaltbild lagen große dunkle Flecken, das Bild wiederholt sich alle 3,7 m. Es enthält jetzt nur noch Körnung, die Flecken rechnet `fleck` aus dem Ort. Die Helligkeit im Lichtkegel blieb gleich (189,3 zu 189,8 von 255 im Mittel über zwölf Stellen).
- „schwarze Streifen, dann auf den Häusern“: Tische und Stühle auf den Balkonen hatten Normalen der Länge 1 statt 127 in einem Feld mit ganzen Zahlen, nach dem Drehen blieb fast nichts übrig und sie wurden tiefschwarz. Schatten des Scheinwerfers waren an den geprüften Stellen nicht die Ursache.
- Gelernt: Das Ersetzen einer Textur verschiebt den Mittelwert. Er gehört vorher gemessen, sonst wird die Straße unbemerkt heller (hier zunächst etwa doppelt so hell).

### Nachtrag: Lampen am Gegner (2026-12-24)
- Nutzer: „Hat der Gegner nur eine Lampe vorne am Auto?“ Er hatte zwei, aber die Leuchtflächen lagen 2 mm im Gehäuse und blieben schwarz, und das Licht kam aus einem Punkt in der Mitte als runder Fleck. Jetzt leuchten beide Lampen mit einem schwachen Hof, den man nur von vorne sieht. Die eine Lichtquelle bekommt ein gerechnetes Lichtbild mit zwei Kegeln, die nach vorne zusammenlaufen; eine zweite Lichtquelle hätte jedes Material verteuert.

### Nachtrag: Lichtkegel ohne harte Kante und Ringe, Schotter ohne Wiederholung (2026-12-24)
- Nutzer: Von der Motorhaube aus endeten alle Kegel als harter Halbkreis, Halogen und LED hatten Ringmuster, und Schotter und Matsch wiederholten sich noch.
- Halbkreis: Alle Lichttabellen enden 30° unter der Lampe, das ist gut 1 m vor dem Auto. Ab 20° unter der Lampe (näher als 1,8 m) läuft das Licht jetzt weich aus, dazu am äußersten Rand des Kegels. Alles davor bleibt bei den gerechneten Lampen unverändert (Fahrbahn im Fahrbild: 189,8 zu 189,8 von 255).
- Ringe, zwei Ursachen: Die Näherungen für die Serienlampen hatten Knicke, und der Lichtdunst tastete den Sehstrahl zu grob ab, sodass jede Stützstelle einen Ring zeichnete. H7, LED und H7-Fernlicht sind jetzt Summen glatter Felder mit gleicher größter Lichtstärke und gleicher Lage der Hell-Dunkel-Grenze. Weiterhin eine Näherung, keine Messdaten; `lamps.json` selbst ist unverändert. Lichtstrom je Lampe: H7 etwa 610 lm (vorher 460), LED 1660 lm (vorher 1100). Der Dunst tastet nur noch das Stück ab, in dem Licht sein kann, und liest das Lichtbild gemittelt über jede Schrittlänge. So reichen auf dem Handy 14 statt 24 Schritte.
- Schotter: Das Steinbild kehrte alle 7,2 m wieder (Ähnlichkeit 0,81). Der Ausschnitt springt jetzt nach einer Zufallskarte, am Übergang entscheidet feines Rauschen je Steingruppe (Ähnlichkeit 0,14). Ränder der Matschstellen, Furchen und Grasstreifen folgen keinem Gitter mehr.
- Gelernt: Zwei Ausschnitte zu überblenden kostete 40 % mehr Rechenzeit; hart mit Rauschen umzuschalten sieht im Schotter gleich aus und braucht nur eine Abfrage.

### Nachtrag: Zieleinlauf WP 9 und Auflösung nach heißer Fahrt (2026-12-24)
- Messung auf dem S26 (WP 9, Hoch, Abendrot): Auf den letzten 250 m fiel die Bildrate im Mittel auf 59, Tiefpunkt 48, auch bei kleiner Auflösung. Also bremst dort die Menge der Dreiecke, nicht die Bildpunktzahl. Die Leute am Ziel hatten bis zu 870 000 Dreiecke im Bild.
- Ferne Leute bekommen kürzere Dreieckslisten aus denselben Eckendaten (ab 22, 45 und 80 m). Punkte, die auf etwa denselben Bildpunkt fallen, werden zusammengelegt; Absperrgitter bleiben ausgenommen, weil ihre dünnen Stäbe sonst verschwinden. Am Handy stehen 15 % weniger Leute. Ergebnis bei 6100 m: rund 35 % weniger Dreiecke für das Publikum. Auf dem S26 noch nicht nachgemessen.
- Auflösung: Sie sinkt während der Fahrt und stieg bisher nur um 0,15 je Fahrt. Jetzt zählt, wie viel Luft gemessen wurde (120 Bilder: von 1,3 auf 1,7 zur nächsten Fahrt), und nach 10 min Pause beginnt das abgekühlte Handy eine Stufe schärfer.

### Nachtrag: einzelne verspätete Bilder auf WP 9 (2026-12-24)
- S26-Lauf nach der Vereinfachung: letzte 250 m im Mittel 59, Tiefpunkt 55 (vorher 48). Der Rest waren einzelne Bilder mit 25 statt 17 ms, keine dauerhaft langsame Stelle.
- Alle 7 m wird der Mondschatten neu gezeichnet, und etwa jedes zweite Mal fiel das auf dasselbe Bild wie der Scheinwerferschatten. Jetzt wechseln sie sich ab, und die Pflanzen warten in diesem Bild mit. Schwerstes Bild am Ziel: 3,5 statt 3,8 Millionen Dreiecke. Auf dem S26 noch nicht nachgemessen.
- Die Auflösung steigt absichtlich nur zwischen den Fahrten: Jede Änderung kostet unterwegs einen Ruckler von etwa 70 ms.

### Nachtrag: später auf 60 Bilder umschalten (2026-12-24)
- Nutzer: Nach rund 80 s schaltete das Spiel auf 60 Bilder und blieb dabei, obwohl es davor gut lief. S26-Lauf mit Auflösung 1,8: ab 1560 m im Schnitt 77 Bilder, ab 1740 m Takt 60 bis ins Ziel.
- Schafft das Handy über 6 s keine 80 Bilder, sinkt jetzt zuerst die Auflösung, passend zur gemessenen Zeit. Der Takt 60 kommt erst, wenn auch die kleinste Auflösung nicht reicht, und wird nach 30, 60, 120 s ohne Aussetzer wieder versuchsweise aufgehoben. Die gemerkte Auflösung steigt vorsichtiger, damit die nächste Fahrt nicht gleich wieder zu hoch beginnt.
- Geprüft mit einem einfachen Rechenmodell des Handys (Hitze ab 60 s): statt Takt 60 einmal Auflösung 1,8 auf 1,6. Auf dem S26 noch nicht gemessen.

### Nachtrag: Bodenschatten, Zufahrten der Tankstelle, Protokolle sofort sichern (2026-12-24)
- Nutzer: Beim Anfahren steht hinter dem Auto ein heller Halbkreis statt Schatten. Ursache: Der weiche Bodenschatten war eine ebene Fläche, die mit dem Auto kippte. Bei 3 bis 4 Grad Nicken tauchte ihr Ende in die gewölbte Straße. Jetzt liegt er Punkt für Punkt auf der Fahrbahn (`bodenLegen`). Nachgestellt auf WP 4 bei 11 m/s: vorher fehlte die Mitte, jetzt ist er geschlossen.
- Nutzer: Die Tankstelle auf WP 4 hat keine Anbindung an die Straße. Jetzt führen zwei trichterförmige Zufahrten aus altem Asphalt vom Fahrbahnrand auf den Hof, mit Sand an den Rändern und dunkleren Fahrspuren (`zufahrten`, `baueZufahrten`). Pflanzen bleiben dort weg, Schnee deckt sie mit zu.
- Selbstfahrt: Die Protokolle wurden erst ganz am Ende gespeichert, nach allen Bildern. Jetzt geht jedes sofort nach seiner Strecke in die Ablage, die Bilder folgen am Schluss. Was nicht ankommt, bleibt auf dem Gerät und wird beim nächsten Öffnen nachgereicht; dazu gibt es auf der Ergebnisseite den Knopf "Noch mal speichern". Geprüft mit nachgebauter Ablage: Ausfall, Knopf, Nachreichen.

### Nachtrag: Tankstelle, Dorf, Rückstrahler, Ausrollen nach dem Ziel (2026-12-24)
- Nutzer: schwarze Streifen an den Häusern auf WP 6. Ursache: Wände, die man genau von der Kante sieht. Dort wird die Fläche für die Kornberechnung 0, die Normale wird "keine Zahl", und das Handy zeichnet schwarze Klötzchen. Zum Beweis wurden die betroffenen Bildpunkte rot eingefärbt: genau die Hauskanten und Balkonränder aus den Bildern des Nutzers. Die Rechnung ist jetzt abgesichert, zusätzlich ersetzt der letzte Durchgang ungültige Bildpunkte.
- Nutzer: Nach dem Ziel zählt ein Einschlag noch als Strafzeit, und das Auto fährt immer in den nächsten Baum. Nach dem Ziel zählt nichts mehr, und `auslauf` lenkt und bremst bis zum Stand auf der Straße. Die Lenkung stand dort bisher fest auf geradeaus. Auf allen neun Strecken ohne Berührung.
- Nutzer: Die Zufahrten der Tankstelle passen nicht zum Modell; mehr Zapfsäulen, ein paar Autos, ein großes Neonschild wie in den 60ern. Jetzt ein durchgehender Hof bis an die Fahrbahn: vorne alter Asphalt, dahinter Betonplatten mit Fugen, Öl und Sand; dazu eine Insel mit Bordstein, acht statt vier Zapfsäulen, Preistafel und Neonschild (`baueHof`, `baueInsel`, `baueNeon`).
- Nebenbei gefunden: Autos und Jacken hatten keine Eckenfarbe und waren deshalb überall schwarz. Jetzt sind sie bunt.
- Nutzer: Bürgersteige halb so hoch, Gullideckel, abgesenkter Bordstein vor Einfahrten. Der Gehweg stand durch einen Versatzfehler 26 cm zu hoch, also 38 statt 12 cm. Das ist behoben, der Querschnitt entsteht neu (`baueGehweg`), mit abgesenkten Einfahrten neben den Häusern und Gullideckeln alle 50 m (`baueGullis`).
- Nutzer: Leitpfosten sollen links und rechts verschiedene Rückstrahler haben und zurückleuchten. Rechts ein hochkantes Rechteck, links zwei runde Punkte. Sie leuchten auch im Streulicht über der Hell-Dunkel-Grenze; die Beleuchtung der Straße ist unverändert. Schilder und Baken strahlen ebenfalls zurück.

### Nachtrag: Selbstfahrer über Kuppen, Gangwahl, Querformat am Handy (2026-12-24)
- Nutzer: Der Selbstfahrer verliert Zeit an Sprungkuppen, obwohl es dahinter geradeaus geht. Jetzt springt er dort mit vollem Tempo, wenn rund 3 s danach keine enge Kurve kommt (`AFD.flug`, `gerade`, `sprung`), und hält die Räder in der Luft in Flugrichtung. WP 4 wird 4 bis 6 s schneller. Versuch verworfen: auch auf WP 2 mehr springen, kostete dort 2 s und Einschläge.
- Nutzer: Gänge vor der Kurve nicht aggressiv genug. Er schaltet jetzt früher und tiefer zurück; der Anteil im Drehzahlkeller fällt auf WP 3 von 21 auf 0 %. Ehrlich dazu: Der Schub hängt bei Automatik nicht von der Drehzahl ab, das ändert also vor allem den Klang, kaum die Zeit.
- Nutzer (Bild): Querformat ist schwierig, Ansage und Tempo verdeckten die Straße, die Lenkung das Auto. Bei niedrigem Fenster steht jetzt alles in einer Zeile oben, die Lenkung endet links neben dem Auto, die Tasten sind kleiner und durchsichtiger.

### Nachtrag: Bildrate auf WP 6, Vergleich WP 1 bis 3 (2026-12-24)
- Fahrt am S26 (WP 1 bis 6 nacheinander, Hoch, Abendrot, trocken): im Mittel 110, 92, 90, 117, 94 und 84 Bilder. WP 6 lief ab 1,5 km im 60er-Takt, im Dorf vor dem Ziel im Mittel 57 bis 60, kleinster Wert 48.
- Nutzer: Warum sind WP 2 und 3 so viel langsamer als WP 1? In Software nachgemessen (je vier Stellen, 2026-12-24) kostet ein Bild auf allen drei praktisch gleich viel: 726, 723 und 731 ms. Auch Dreiecke und Aufrufe sind ähnlich. Auf dem Handy dauert dagegen auch die reine Rechenzeit auf WP 2 und 3 rund 10 % länger. Das passt zu einem warmen Handy, das den Takt senkt; WP 1 lief als Erstes. Bewiesen ist es erst, wenn WP 2 oder 3 einmal kalt als Erste läuft. WP 4 hat nur halb so viel Inhalt und bleibt deshalb auch warm schnell.
- Straße, ferne Berge und große Häuserkacheln sind jetzt in Stücke geteilt (`zerteilt`). Vorher wurde immer die ganze Straße gezeichnet, auch hinter der Kamera. Zuschauer und Laubbäume werden am Handy etwas früher vereinfacht. Zusammen auf WP 6 im Dorf 16 bis 17 % weniger Dreiecke, sonst 11 %; WP 2 5 %, WP 3 2 %. Die Bilder sehen gleich aus.
- Letzte Reserve (`DYN.not`): Hält ein heißes Handy selbst im 60er-Takt die 60 nicht, sinkt die Auflösung bis zum Ende der Fahrt von 1,3 auf 1,1. Auf dem S26 noch nicht gemessen.
- Nachgemessen am S26 (WP 3 als Erste, Handy kühl): im Mittel 104 statt 91 Bilder, bei Auflösung 1,6 statt 1,3 und rund 25 % kürzerer Rechenzeit. Der Unterschied zu WP 1 kam also vor allem von der Wärme. Offen: Ab 1,3 km fällt die Bildrate in beiden Fahrten von 114 (kühl) beziehungsweise 94 (warm) auf rund 83.
- WP 6 am S26 nachgemessen (direkt nach WP 3, Hoch, Abendrot, trocken): im Mittel 100 statt 85 Bilder, schwächster Abschnitt 69 statt 48, Dorf 85 statt 62, bei Auflösung 1,8 statt 1,3. Weder 60er-Takt noch letzte Reserve waren nötig. Anteil von Wärme und geringerer Last nicht getrennt; sechs Prüfungen am Stück sind noch offen.

### Nachtrag: Lampen am Auto verständlich (2026-12-24)
- Nutzer (Bild): Man sieht drei Lichter, montiert scheint aber nur eine Lampe in der Mitte. Ursache: Die Straße wurde schon immer von zwei Lampen beleuchtet, der Dunstkegel aber von einer gedachten Lampe in der Mitte gerechnet, dazu kamen zwei reine Schmuckkegel und vier Attrappen am Bügel.
- Jetzt sitzen zwei sichtbare Eigenbau-Lampen (Gehäuse, Kühlrippen, Facetten) genau dort, wo das Licht herkommt, und jede wirft ihren eigenen Kegel im Dunst (`LU.lh`). Attrappen und Schmuckkegel sind weg. Bei H7 und LED leuchten nur die Serienscheinwerfer. Die Ausleuchtung der Straße ist unverändert.

### Nachtrag: WP 7 neu als Weinküste, niemand mehr am Abhang (2026-12-24)
- Nutzer: Die alte WP 7 ist langweilig, die Streckenführung enttäuscht. Gewünscht: mehr Aktion, eine schöne mediterrane Straße als Vorbild, gern Mosel mit Mittelmeer oder etwas aus Palästina.
- Neue Strecke, 5,8 km und 245 m bergab: Bergdorf, vier Sprungkuppen durch Olivenhaine mit Trockenmauern und Wachtürmen (Vorbild Battir), Weinterrassen mit vier Kehrenpaaren (Vorbild Mosel), eine Schleife, die unter der eigenen Brücke durchführt (Vorbild Sa Calobra), Klippenstraße mit Felstunnel (Vorbild Amalfi), enge Gassen im Fischerdorf und Ziel auf der Hafenmole.
- Zwei Straßen übereinander: Das Geländeraster kennt je Ort nur eine Höhe. Unter der Brücke gehört es zur unteren Straße (`kreuz`, `unterBruecke`), die obere trägt ein eigenes Netz mit Bogen, Widerlagern und Brüstung.
- Nutzer: Die Mauer darf aus Blöcken bestehen, damit man durchschauen kann. Am Meer stehen jetzt einzelne Steinblöcke mit Lücken.
- Nutzer: Keine Menschen am Abhang, das ist gefährlich. Auf allen neun Strecken bleibt ein Platz leer, wenn der Boden im Umkreis von 8 m steil abfällt (`abhang`); auch das unsichtbare Hindernis der Person entfällt.
- Duell jetzt auch auf WP 7. Vor engen Kehren ordnen sich beide hintereinander ein (`kehre`), vorher berührten sie sich dort und das eigene Auto flog in zwei von 17 Fahrten ab. Danach auf WP 7 sechs Fahrten ohne Berührung, im Ziel 0,3 bis 0,4 s Abstand. Auf WP 9 gibt es weiter einzelne Berührungen, aber keinen Einschlag.
- Last in Software an sechs Stellen gezählt: 1,1 bis 2,4 Millionen Dreiecke je Bild (WP 9 bis 2,7). Am S26 noch nicht gemessen. Bestzeiten auf WP 7 beginnen neu.

### Nachtrag: Lichter spiegeln sich schon von weitem (2026-12-24)
- Messung am S26 auf der neuen WP 7 (Regen, Hoch): im Mittel 113,5 Bilder je Sekunde, das langsamste Hundertstel 91, schwächster 40-m-Abschnitt 65 (am Tunnel), kein Einschlag.
- Nutzer: Die Spiegelungen der Lichter im Wasser ploppen in der Stadt erst spät auf, auch auf anderen Strecken. Zwei Ursachen: Auf dem Handy endete der Spiegelstrahl nach etwa 50 m, und Lampen glänzten nur innerhalb ihrer eigenen Reichweite von 14 bis 78 m.
- Der Strahl reicht mit gleich vielen Schritten jetzt über 200 m (`SSR_G`, größere Schritte, zwei Halbierungen mehr am Treffer).
- Neuer Durchgang `FERNLICHT`: ein schmaler Lichtstreifen je Lampe auf nasser Straße und Wasser, gerechnet aus Tiefe, Rauheit und Blickwinkel. In der Nähe blendet er sich um genau den Anteil aus, den die Lampenkarte schon liefert. Neun Tiefenproben entscheiden, ob die Lampe verdeckt ist. Auf dem Meer brechen Wellen den Streifen auf.
- Kosten in Software 0 bis 3 % je Bild. Am S26 noch nicht gemessen.

### Nachtrag: Android-App (2026-12-25)
- Nutzer: Das Spiel soll im Vollbild auf dem Handy laufen und sich per WhatsApp weitergeben lassen. Eine einzelne HTML-Datei taugt dafür nicht: Das Spiel besteht aus mehreren Dateien und lädt three.js aus dem Netz, und viele Handys öffnen HTML-Anhänge nur in einer Vorschau.
- `tools/rally-game/android/`: kleine Hülle um die WebView des Systems, alle Dateien in der App, kein Internet-Recht. Höchste Bildrate des Displays, Bildschirm bleibt an, Zurück-Taste führt ins Menü, beim Wegwischen pausiert die Fahrt, Fotos landen in der Galerie.
- Gebaut ohne Android Studio mit aapt, dx und apksigner aus den Ubuntu-Paketen; als `android.jar` dient android-all von Robolectric (Maven Central).
- Geprüft: Signatur, Inhalt und Spielstart ohne Netz im Browser am Rechner. Auf einem echten Handy noch nicht gestartet.

### Nachtrag: Menü und Texte neu, Deutsch und Englisch (2026-12-25)
- Nutzer: Layout überarbeiten, alle Texte wie in einem normalen Spiel schreiben, keine erklärenden Sätze („Er ist vorbei“), Sprache umschaltbar.
- Menü mit vier Reitern (Prüfung, Wetter, Licht, Optionen) und fester Startleiste. Hochformat untereinander, sonst Leiste links und Inhalt rechts. Bestzeiten stehen an den Prüfungen, Schalter statt Häkchen, dreigeteilte Auswahl in einer Reihe.
- Meldungen kurz: „Überholt“, „Position verloren“, „Leitplanke“, „Drehzahl zu hoch“. Im Duell steht oben P1 oder P2 mit Abstand. Tasten C, L und H auf dem Handy als Symbole, Fernlicht leuchtet blau.
- Sprache: Deutsch steht im Code, Englisch in der Tabelle `EN`, `tx()` übersetzt, `ansage()` die Beifahrer-Ansagen samt englischer Stimme. Voreinstellung nach Browsersprache, Umschalter DE/EN im Menü. `FEHLT` sammelt Texte ohne Übersetzung. Schilder in der Landschaft bleiben deutsch.
- Regel für neue Texte: höchstens ein paar Wörter, keine Sätze, immer mit Eintrag in `EN`.

### Nachtrag: Falsche Richtung und zerbrechliche Hindernisse (2026-12-25)
- Nutzer: Anzeigen, wenn man verkehrt herum fährt. Durch manche Mauern, Barken und Absperrungen fuhr man einfach durch; sie sollen einfache Kollisionsmodelle haben und kaputtgehen.
- Prüfung aller Bauten nahe der Straße: Ohne Wirkung waren die 40 Baken auf WP 9, Leitpfosten, Kilometerschilder, Banner, Flatterband, die Pfosten der Tore, Enden von Leitplanken, einzelne Mauerstücke und Rebzeilen. Die Zapfsäulen auf WP 4 hatten Kreise, aber die Zeile stand versehentlich hinter einem Kommentarzeichen.
- `BR` (Bruch): Schilder, Baken, Pfosten, Banner, Zäune, Ballen und Reifen brechen ab, fliegen weg, prallen auf und bleiben liegen. Bewegt wird die vorhandene Instanz, es kommt kein Zeichenaufruf dazu. Die Masse bestimmt, wie viel Tempo und Blech der Treffer kostet; Zeitstrafe gibt es dafür keine.
- Gitter, hinter denen Leute stehen, halten stand. Mauern, Felsen, Häuser, Laternen und Bäume bleiben fest, Lücken sind mit Kreisen geschlossen.
- Selbstfahrer und Gegner fahren auf WP 9 langsamer und mittig durch die Baken.
- `richtung()`: rotes Schild „Falsche Richtung“ nach 0,7 s Fahrt gegen den Streckenverlauf oder nach 25 m rückwärts.

### Nachtrag: Glänzender Lack und Arcade-Schaden (2026-12-25)
- Nutzer: Der Lack soll etwas mehr glänzen. Der Schaden soll mehr nach Arcade gehen, bisher war ein Unfall ein Totalschaden für das ganze Rennen.
- `LACK`: Klarlack im Shader der Karosserie. Glattere Oberfläche für Lampen, dazu eine Spiegelung von Himmel, Horizont und dunklen Umrissen, die fest in der Welt stehen und beim Fahren über das Blech ziehen. Im Tunnel ist sie aus. Kein zusätzlicher Zeichenaufruf.
- Schaden „Leicht“ (Voreinstellung): Ein Einschlag frontal mit 90 km/h kostet rund 8 % Leistung, nach etwa 5 s ist alles wieder da. Keine Reifenpanne, das Licht wird nie dunkel, Beulen bleiben.
- Schaden „Voll“: Schäden bleiben, sind aber gedeckelt. Eine Reifenpanne behebt das Zurücksetzen auf die Strecke.

### Nachtrag: Reifen steckten in der Straße (2026-12-25)
- Nutzer: „Steckt die Karre irgendwie in der Straße?“ Ja. Die gezeichnete Decke liegt 2,5 cm über der gerechneten Straße, das eigene Auto stand auf der gerechneten. Dazu lag der weiche Bodenschatten 5,5 cm hoch und verdeckte den unteren Reifenrand.
- Das Auto steht jetzt auf der gezeichneten Decke. Der Schatten wird nach der Straße und vor dem Auto gezeichnet, er kann die Reifen nicht mehr verdecken. Unter jedem Reifen ist er dunkler, auch in der Stufe „Hoch“ (dort schwächer, weil echte Schatten dazukommen).

### Nachtrag: Feinere Autos, Fahrzeugwahl und Wiederholung (2026-12-25)
- Nutzer: Autos optisch aufwerten, auch den Trabant, dazu eine Wiederholung nach dem Ziel.
- Subaru: `models/werkzeug/subaru_fein.py` rundet die Karosserie und die Radläufe, zeichnet die Textur mit 2048 Punkten neu und legt eine Maske für Glas, Glanzteile und Gitter an. Form und Farbe bleiben, das alte Modell liegt weiter in `models/subaru/`.
- `FEIN`: modellierte Räder statt ausgeschnittener, Scheinwerfer mit Reflektor hinter Glas, Kennzeichen, Anbauteile. Der Trabant bekam Scheiben, geriffelte Rückleuchten, gewölbte Scheinwerfer mit Chromring und einen schlanken Lampenbügel.
- Nutzer: Der Trabant ließ sich nicht mehr wählen. Die Fahrzeugwahl war hinter der Motorwahl versteckt, und durch einen Fehler wurde das Auto nicht getauscht. Sie steht jetzt oben im Reiter „Prüfung“, der Motorsound direkt darunter.
- Nutzer: Der Motor muss immer mit umgeschaltet werden. Klang, Leistung und Modell wechseln gemeinsam, auch in der Pause; der letzte Motor des Rallyeautos bleibt gemerkt, ein neuer Motor ist heil. Vom Auto aufs Rad geht es nur über einen Neustart.
- `WH` (Wiederholung): zeichnet die Fahrt mit 30 Bildern je Sekunde auf und zeigt sie aus Streckenkameras am Rand, tief am Boden, am Rad, von vorn und aus dem Hubschrauber. Zeitlupe bei Sprüngen, umgefahrene Hindernisse fallen im richtigen Moment, der Motor klingt nach Abstand und Tempo. Tippen oder C wechselt die Kamera.

### Nachtrag: Schneewehen und Reifenspuren (2026-12-25)
- Nutzer: Im Schnee soll statt des umgestürzten Baums, der halb auf der Straße liegt, eine Schneewehe liegen. Dazu Spuren in Schnee und Matsch.
- `WEHE`: Bei Schnee verschwinden die umgestürzten Bäume auf WP 1, 2, 6, 8 und 9 samt Hindernis, dort liegt eine Wehe bis etwa 1,4 m Höhe. Das Auto wird weich gebremst (mitten hindurch aus 92 auf rund 72 km/h), ohne Schaden und Strafzeit, und zieht eine Schneise. Die Ansage heißt dann „Schneewehe“.
- `SPUR`: Reifenspuren mit Rinne, Wulst und Profil in einem Zeichenaufruf, rund 5.200 Stücke, danach verschwinden die ältesten. Stark in Schnee und Matsch, schwach auf trockenem Schotter. Aus Matsch und Gelände zieht das Auto Dreck auf den Asphalt. Im Leuchtentest gibt es keine Spuren.
- WebGPU geprüft: vorerst kein Umstieg, alle eigenen Shader müssten neu geschrieben werden.

### Nachtrag: Tasten, Ladeanzeige und App Version 2 (2026-12-25)
- Nutzer: Neue APK, Layout auf dem S26 hoch und quer prüfen, Tastenbeschriftung soll immer passen. Tasten gaben keine Rückmeldung, nach „Start“ war nicht zu sehen, dass etwas passiert.
- `PASST` verkleinert die Schrift einer Taste, bis der Text hineinpasst, bei jeder Änderung von Text oder Größe. Gemessen in 360 × 780, 780 × 360 und 746 × 251, Deutsch und Englisch.
- Jede Taste drückt sich sofort sichtbar ein und vibriert kurz. `LADE` zeigt vor dem Bau einer Prüfung ein Rad mit dem Namen der Prüfung; das Rad dreht auf der Grafikkarte weiter, auch wenn das Skript rechnet.
- Autopilot, Motorsound und Bildrate: Die untere Tastenreihe bleibt beim Blättern sichtbar. In der App beendet „Zurück“ auch die Wiederholung und schließt den Autopiloten.

### Nachtrag: Werkzeuge als Handy-Apps (2026-12-25)
- Nutzer: Die Werkzeuge sollen kleine APKs werden, das Layout muss auf dem S26 hochkant und quer passen, Beschriftungen immer in die Tasten passen, und jede Taste soll spürbar reagieren.
- `tools/android/`: eine gemeinsame Hülle, drei Apps. Seite, Daten, three.js und Schriften liegen in der App, sie hat kein Internet-Recht.
- Handy-Layout in den Seiten selbst: Reflektor-Simulation und Lichttest-Strecke teilen den Schirm zwischen Bild und Bedienfeld (hochkant unten, quer rechts, ausblendbar), der Soundgenerator hält Starttasten und Fahrpult immer in Reichweite. Lichttest-Strecke: Zoom mit zwei Fingern und A/B-Taste im Bild, beides ging bisher nur mit Maus und Tastatur.
- Tasten: gleicher Block in allen drei Seiten (`tipp`, `tastenNeu`). Sofort sichtbare Reaktion, Vibration, Schrift wird bei Platzmangel kleiner. Der Soundgenerator zeigt „STARTET …“, bis der Ton läuft; Doppeltippen startet ihn nicht mehr zweimal.
- Geprüft im Browser mit 360 × 780, 780 × 360 und vier weiteren Größen samt Kamera-Aussparung, nicht auf einem echten Gerät.

### Nachtrag: Lichttest, eigene Lampenauswahl und Reiter (2026-12-25)
- Nutzer (Screenshots vom S26): Die Lampenauswahl öffnet Androids eigene Liste, bildschirmfüllend mit umbrochenen Namen („schwieriges Layout“). `<select>` deshalb in den Apps vermeiden, am PC sieht man das Problem nicht.
- Auf dem Handy wählt man jetzt über zwei Karten A und B den Platz und tippt darunter auf die Lampe, gruppiert und mit kurzen Namen (`KURZ`, neue Lampen dort eintragen). Das Lichtbild bleibt dabei sichtbar.
- Einstellungen auf dem Handy in fünf Reitern (Lampe, Szene, Montage, Ansicht, Licht) statt einer langen Liste. Die Anbauart (Fahrrad, Pkw, SUV) steht jetzt überall unter „Montage“. Am PC bleibt sonst alles wie bisher.

### Nachtrag: Pflanzen aus Zweigkarten auf WP 7, Pedal und Menü (2026-12-27)
- Nutzer: Aus der Unreal-Fassung übernehmen, was besser aussieht oder schneller ist. Zuerst nur WP 7, die anderen Prüfungen nach seinem Urteil. Dazu Gaspedal und Menü der Unreal-Fassung ansehen, danach App Version 3.
- `PF` und `pflanzen_bundle.js` (gebaut mit `src/pflanzen_bauen.py`, alles selbst erzeugt): Pinie, Zypresse, Olive, Macchia, Oleander und Weinreben aus Zweigkarten, eine Zeichnung je Art. Die Karten schrumpfen mit dem Abstand einzeln, dahinter blendet ein Fernbild aus 32 Ansichten ein, bevor das Netz ausblendet. So springt keine Form.
- Weitere Formen (a, b, c) nimmt das Bauskript von selbst mit, sobald sie in den Quelldaten liegen.
- Bäume stehen in Hainen statt gleichmäßig verteilt, trockenes Gestrüpp in mehreren Farben an den Hängen.
- Falle: Glanz auf Blattkarten, deren Normale vom Betrachter weg zeigt, ergibt helle Flecken in der Krone. Deshalb `specularF90 = 0` und fast kein Glanz.
- Gemessen mit Handyeinstellungen ohne Grafikkarte, alt gegen neu an drei Stellen: 13 bis 36 % weniger Dreiecke, Zeichenzeit 6 bis 15 % kürzer. Auf dem Handy nicht gemessen.
- Gas und Bremse wahlweise auf einem Feld (Mitte = 0, oben Gas, unten Bremse), Kurven für Lenkung und Pedal. Voreinstellung bleibt wie bisher.
- Menü in sechs Reitern mit Streckenumriss, Bilder je Sekunde 30/60/120, vier Kamerastile.

### Nachtrag: Autos bei Nacht, Schärfe am Rechner, App Version 4 (2026-12-27)
- Nutzer: Der Subaru ist nachts sehr dunkel. Steht der Mond vor dem Auto, liegt das Heck fast ohne Licht.
- `NL` (Restlicht): Nur die Autos (Subaru, Trabant, Gegner) bekommen nachts etwas weiches Himmelslicht, je dunkler die Umgebung, desto mehr. Straße und Landschaft gemessen gleich (Bildmittel außerhalb des Autos auf 0,01 % gleich).
- Nutzer: Am Mac ist das Bild in der höchsten Stufe unscharf, bei rund 46 Bildern je Sekunde (WP 9 am Tag). Ursache: Die automatische Auflösung ging am Rechner bis auf 0,75 herunter. Untergrenze jetzt je Stufe 0,75 / 1 / 1,5. Am Handy unverändert.

### Nachtrag: Nachbearbeitung am Rechner, Boden und Spiegelung (2026-12-27)
- Nutzer: Prüfen, ob die HTML-Fassung über die Nachbearbeitung noch schöner wird.
- `VOR` (nur „Hoch“ am Rechner): Vordurchgang in halber Auflösung mit Dunst im Lichtkegel und Umgebungsschatten in zwei Größen (0,6 m für Fugen und Halme, 2,6 m für Mauern, Büsche und Auto), geglättet und kantengenau hochgerechnet. Grell beleuchtete Flächen bekommen kaum Schatten.
- Falle: In halber Auflösung liegt die Mitte eines Bildpunkts genau zwischen vier vollen. Ohne Versatz um einen halben Bildpunkt rundet die Tiefe unterschiedlich, die Normale kippt, und es entstehen dunkle Streifen.
- Spiegelung auf nasser Straße: Strahlen, die hinter einem Baum vorbeilaufen, gelten jetzt als verdeckt statt als Himmel. Vorher standen dort helle Fetzen. Gilt auch auf dem Handy in „Mittel“ und „Hoch“.
- Bodenrelief: Es liegt von oben auf dem Gelände und zog sich am Hang zu Strichen, am stärksten bei Schnee. An steilen Stellen und unter Schnee jetzt schwächer, ebenso auf Felsbrocken.
- Halbe Farbstufe Streuung am Ende gegen Streifen im Nachthimmel.
- Gemessen ohne Grafikkarte, alt gegen neu an sechs Stellen: Bildzeit 10 bis 25 % kürzer. Beleuchtete Straße an zwei Stellen: höchstens 1,7 % Abweichung. Auf Mac und Handy nicht gemessen.

### Nachtrag: WP 7 schneller, Hauswände im Küstenort, neue Pflanzen auf WP 9 (2026-12-27)
- Nutzer: Am Start von WP 7 nur noch 27 Bilder je Sekunde (Mac). Einzeln gemessen (ohne Grafikkarte): Die neuen Pflanzen waren mit 2,1 von 4,1 Millionen Dreiecken der größte Posten, mehr als die Hälfte davon für ihre Schatten.
- Sonnen- und Mondschatten: gezeichnet werden nur Pflanzen, die quer zum Licht im Feld der Schattenkarte stehen. Gezeichnet wird von nah nach fern, damit vordere Kronen die hinteren verdecken. Das Fernbild übernimmt in „Hoch“ zwischen 100 und 138 m statt 150 und 200 m. Bei Tageslicht wird der Scheinwerferschatten nur jedes zweite Bild erneuert.
- Pflanzen am Start danach 0,9 Millionen Dreiecke, Zeichenzeit insgesamt rund 11 % kürzer. Bilder alt gegen neu ohne sichtbaren Unterschied, auf 800 m kein zusätzliches Aufploppen. Auf Mac und Handy nicht gemessen.
- Auflösung in „Hoch“ am Rechner: Unter 42 Bildern je Sekunde geht es bis zum Ende der Fahrt von 1,5 auf 1,25 herunter, tiefer nie.
- Fehler gefunden: Im Küstenort fehlten die Hauswände, sobald man etwas weiter weg war, nur Fenster und Balkone schwebten. Das Vorabrechnen der Verdeckung kann zerteilte Netze nicht zählen und hielt sie für nie sichtbar. Sie werden jetzt immer gezeichnet.
- WP 9: drei Buchen, Ahorn in gebrochenem Weinrot und Gelb, Kirsche und Sträucher aus Zweigkarten statt der eckigen Papierblätter (`pflanzen_pass_bundle.js`). Buchen halten 4,2 m Abstand, weil die Kronen breiter sind. An zwei Stellen 26 und 31 % weniger Dreiecke als vorher.
- Jede Landschaft lädt nur ihr eigenes Pflanzenbündel, beim Wechsel wird das alte freigegeben.

### Nachtrag: Kamerastil „Kino“ und Staub auf dem Lack (2026-12-27)
- Nutzer: Der künstliche Plastiklook soll über die Nachbearbeitung noch weiter weg, etwa mit chromatischer Aberration, starkem Bloom, Überbelichtung oder Glänzen.
- Fünfter Kamerastil „Kino“ (`KINO`): Lichter und Glanzstellen strahlen weit und außen rötlich über, etwas mehr Belichtung (Tag 27 %, Nacht 10 %, fest, ohne Sprünge), Farbsaum nur zum Bildrand, Filmkurve, gröberes Korn, leicht dunklerer Rand. Grün und Blau sind weniger satt, denn die reinen Rechnerfarben tragen viel zum Plastikeindruck bei.
- Der Stil verändert bewusst Helligkeit und Farbe der Straße. Die anderen vier Stile bleiben, wie sie waren (geprüft an zwei Stellen: Fahrbahn auf 0,2 % gleich), und im Lichttest ist er immer aus.
- Er nutzt den vorhandenen Bloom-Durchgang mit eigener Schwelle. Zeichenzeit ohne Grafikkarte an vier Stellen gleich. Auf Mac und Handy nicht gemessen.
- Lack in allen Stilen: Die neuen Autos glänzten überall gleich. Jetzt liegt unten und an den Rädern Staub, der über die Prüfung zunimmt, und der Glanz ist wolkig ungleichmäßig. Heller Staub auf blauem Lack wirkte erst fliederfarben, darum ist er dunkel und braun.

### Nachtrag: Autos am Tag, Steuerung, Bewegung, Musik (2026-12-27)
- Nutzer: Das Auto ist am Tag unnatürlich hell und hat in „Kino“ einen weißen Schein. Ursache: Die Himmelskugel beleuchtet von allen Seiten, auch von unten, dazu heller Lack, Himmelsspiegelung und heller Staub. Jetzt sehen Seitenflächen am Tag zur Hälfte die dunkle Straße (`NL.tag`, `NL.boden`, mit Schnee mehr Rücklicht), der Lack ist dunkler, der Bodenschatten satter. Nachts etwas weniger Zusatzlicht (0,62 statt 1), damit das Auto nicht leuchtet. „Kino“ hebt den Tag nur noch um 6 % an, und nur wirklich helle Stellen strahlen über. Lehre: Vergleichsbilder immer auch auf das Auto ansehen, nicht nur auf Straße und Himmel.
- Steuerung am Handy: Der kombinierte Gas-Brems-Regler ist Standard, der alte Aufbau bleibt wählbar. Der Reiter heißt „Steuerung“ und öffnet sich in der Pause zuerst. Vier Kurven für das Pedal, fünf für die Lenkung, neu „Logarithmisch“ (`kennlinie`: Exponentialkurve, 50 % Weg ergeben 12 %). Die Kurve ist gezeichnet, mit dem Finger darauf lässt sie sich ausprobieren. Pedal voreingestellt quadratisch.
- Bewegung aus einem Guss: Reiter gleiten, Startampel mit drei Lampen, Ansagen kommen von der Seite der Kurve und zeigen den Restweg als Balken, Zwischenzeiten und Meldungen mit kurzem Stoß, im Ziel läuft die Zeit hoch und die Medaille schlägt ein, Ladebild mit Streckenverlauf. Nur Verschieben, Vergrößern und Deckkraft, keine Eingabe wartet darauf. Wer im System weniger Bewegung einstellt, bekommt keine.
- Musik neu (`musik_dsp.js`): reines Rechnen ohne Browser, läuft im eigenen Audio-Thread, auch als Vorlage für andere Fassungen. `Spannung` macht aus Tempo, Querbeschleunigung, Drift, Straßenrand, Bremsen, Sprung und Gegner einen Wert von 0 bis 1. `Musik` blendet danach fünf Stufen ein, immer auf der Eins: Flächen und Glocken, Bass, Schlagzeug, Arpeggio, Melodie. Nach einem Aufprall kurz dumpf, im Ziel ein Schlussakkord, während der Ansagen halb so laut. Lautstärke im Reiter „Ton“.
- Rechenzeit der Musik rund 3 % eines Rechnerkerns, Pegel im Spiel gemessen (Vollgas: Musik −18 dB, Motor −20 dB). Klang nicht am Handy gehört, Bilder ohne Grafikkarte geprüft.

### Nachtrag: Musik wärmer und breiter, Autodach (2026-12-27)
- Nutzer: Aufbau der Musik und Bildrate gut, der Synthesizer klingt aber noch billig.
- Klangerzeugung in `musik_dsp.js` neu, Komposition und Eingangswerte unverändert. Flächen mit vier verstimmten Sägen je Ton und Ensemble-Chor, runde Filter statt der einfachen (`Filt`), Hall aus acht verkoppelten Verzögerungen (`Hall`), Melodie mit fünf Stimmen über das Stereobild und spätem Vibrato, Bassdrum und kleine Trommel mit Körper und Sättigung, Becken aus krummen Rechtecken statt Rauschen, Anschlag je Note leicht verschieden. Alles weicht kurz der Bassdrum aus.
- Gemessen gegen vorher: gleiche Lautstärke auf rund 1 dB, im Fahren 1 bis 2 dB breiter, Rechenzeit 5 statt 3,4 % eines Rechnerkerns. Auf dem Handy nicht gemessen.
- Dach und Spoiler des blauen Autos waren am Tag heller und türkis gegenüber dem Heck, angeglichen.

### Nachtrag: Fahrersicht mit Cockpit, ferne Bäume behalten ihre Form (2026-12-27)
- Nutzer: Blick vom Fahrersitz ohne Tacho, mit rundem, mattem Lenkrad, damit man das eigene Licht am besten beurteilen kann. Außerdem darf man bei Schnee nicht sehen, in welcher Entfernung die Bäume die Stufe wechseln.
- `INNEN`: Lenkrad (Kranz 128 × 28 Teile, geschüsselte Speichen, gerundete Nabe), Armaturenbrett, A-Säulen, Dachrahmen, Käfig. Alles matt, keine Anzeigen, keine Scheibe, kein eigenes Licht. Trabant mit dünnem Zweispeichenrad und schmalerem Innenraum. Die Dachkante verdeckt die Sonne rechnerisch, Licht von hinten kommt nicht an.
- Kopf: Blick leicht in die Kurve, Nicken beim Bremsen, Schalter „Cockpit in der Fahrersicht“ und Regler „Kopfbewegung“ (0 = starr). Die Kamerawahl bleibt gespeichert. Tempounschärfe lässt den Innenraum aus. Die Belichtung ist innen und außen gleich, die frühere Absenkung bei Schnee ist weg.
- Gemessen: Straße mit und ohne Cockpit bei gleicher Kamera an drei Stellen und am Himmel, Nacht klar, Nacht mit Schnee, Tag nass: höchstens 0,04 % Unterschied. Der Lichttest läuft mit Cockpit.
- Bäume: Die Fichten verloren am Handy ab etwa 40 m einzelne Zweige und wurden schief, der Umriss änderte sich je Schritt um bis zu 20 %. `BB` rechnet beim Laden aus den nahen Netzen Fernbilder (32 Ansichten, Farbe und Normale), der Schnee kommt mit derselben Formel dazu. Jeder Baum wechselt an seiner eigenen Entfernung (±22 %) über einige Meter. Ebenso die Laubbäume auf WP 5, 6 und 8.
- Gemessen an sechs Fichten und drei Laubbäumen von 20 bis 220 m: Helligkeit je Baum auf rund 10 % gleich (vorher bis 55 % dunkler), kein Ausdünnen mehr. Dreiecke auf WP 1 und WP 3 bei „Mittel“ rund 18 % weniger. Auf dem Handy nicht gemessen.
- Kranke Fichten hatten einen zu kurzen Stamm, darüber schwebten Zweige. Der Stamm reicht jetzt bis in die Spitze.

### Nachtrag: Cockpit nach echtem Vorbild (2026-12-27)
- Nutzer: „sieht so ein auto von innen aus?“ Nein. Der erste Stand war eine Wanne mit Lenkrad, ohne Tür, Scheibenrahmen, Haube und Spiegel. Die Fahrersicht der Unreal-Fassung geht in die richtige Richtung, ist aber noch zu grob, vor allem beim Trabant.
- Die Karosserie bleibt jetzt in der Fahrersicht stehen: Haube, Lufthutze, Kotflügel und Türspiegel sind die echten Teile des Modells. Fensterränder am Modell gemessen (`INNEN.FORM`), darauf glatte Dichtungen, gepolsterte Säulen und Dachhimmel, damit die groben Ecken des Modells verschwinden.
- Subaru: Armaturenbrett mit Hutze über dunklen Instrumenten, vier Düsen, Schaltertafel mit Kippschaltern, Wegmesser, Schalthebel, lange Handbremse, Käfig entlang der Säulen, Türkreuz.
- Trabant: Blechtafel mit gepolsterter Kante, offene Ablage, Rundinstrument ohne Anzeige, Radio, Ascher, Krückstockschaltung, Fensterkurbel. Tafel, Lenkrad und Innenhaut des Modells werden innen ausgeblendet.
- Innenlicht gerechnet: kein Sonnenlicht unter dem Dach, wenig Himmelslicht, eigenes Auto nachts nicht mehr aufgehellt. Straße mit und ohne Cockpit: nachts höchstens 0,1 %, am Tag höchstens 0,8 % Unterschied. Auf dem Handy nicht gemessen.

### Nachtrag: engerer Blick und Hände am Lenkrad (2026-12-27)
- Nutzer: „bischen viel weitwinkel im auto“, dazu die Perspektive und die Hände der Unreal-Fassung als Vorlage. Bildwinkel innen von 66° auf 52° in der Höhe (auf sehr breiten Handys höchstens 88° in der Breite, hochkant 72°), Kopf 3,5 bis 6,5 cm weiter vorn. Scheibe und Straße füllen jetzt den größten Teil des Bildes.
- Hände (`INNEN.hand`): Kapseln für Mittelhand, Ballen und Fingerglieder, weich vereinigt, beim Laden mit Surface Nets vernetzt, Rillen und Eigenschatten eingerechnet. Rennhandschuhe im Subaru, Lederhandschuhe im Trabant, Ärmel mit Falten. Sie lenken mit; bei viel Einschlag rutscht der Kranz durch, damit kein Arm vor der Straße steht.
- Fuge am Fuß der A-Säule geschlossen, durch die nachts heller Schnee zu sehen war.
- Straße mit und ohne Cockpit: höchstens 0,15 % Unterschied. Auf dem Handy nicht gemessen.

### Nachtrag: Haubenkamera, Cockpit vor der Außenwelt (2026-12-27)
- Nutzer: Die Motorhaubenkamera fehlte, Cockpit soll zusätzlich sein. Die Kamerataste schaltet jetzt: hinter dem Auto, Cockpit, Motorhaube, danach die übrigen. Der Schalter „Cockpit in der Fahrersicht“ entfällt, die Wahl wird gemerkt. Auf der Motorhaube klingt der Motor auch nach Motorhaube.
- Nutzer: Im Cockpit sah man Teile von draußen, etwa Bäume. Cockpit und eigene Karosserie liegen im Tiefenpuffer jetzt immer vor der Welt (`INNEN.VORN`), Äste und Bänder im Wagen sieht man nur noch durch die Fenster. Der genaue Fall ließ sich nicht nachstellen. Fugen: beide Autos, sieben Kopfhaltungen, quer und hochkant, kein Bildpunkt außerhalb der Fenster.
- Helle Punktreihen an Käfig, Spiegel und Instrumenten kamen von besonnten Rückseiten. Es werden nur noch Vorderseiten gezeichnet (`INNEN.richte`), Sonnenlicht läuft auf Kanten unter Bildpunktgröße aus.

### Nachtrag: Sonnenuntergang ausgeblendet (2026-12-27)
- Nutzer: Die hellste Tageszeit soll weg, je heller, desto künstlicher wirkt das Bild. „Sonnenuntergang“ steht nicht mehr in der Auswahl. WP 4 war die einzige Strecke mit dieser Vorgabe und startet jetzt im Abendrot, eine gespeicherte Wahl wird ebenso umgestellt.
- Mittlere Bildhelligkeit auf WP 4 (0 bis 255): Sonnenuntergang 162, Abendrot 137, Blaue Stunde 119, Nacht 46. Das direkte Sonnenlicht ist im Abendrot gut fünfmal schwächer.
- Die Werte bleiben im Code. Zurück geht es mit `localStorage['nachtrally:sonne'] = 'true'`.

### Nachtrag: Schotter geht nahtlos in den Boden über (2026-12-28)
- Nutzer: Nachts sieht man auf WP 4, wo die Schotterstraße aufhört. Ursache: Das Straßennetz endete 40 cm neben der Fahrbahn mit gerader Kante gut 10 cm über dem Gelände, mit anderer Farbe, anderem Korn und stärkerem Umgebungslicht.
- Das Netz reicht jetzt 1,5 m neben die Straße (Felsenpass 1,1 m) und taucht dort ins Gelände ein. Im letzten Meter wechseln Farbe, Textur, Relief, Glanz und Schnee mit unregelmäßigem Verlauf zum Boden, beide Seiten rechnen dafür mit derselben Formel (`bodenGlsl`, `eckFarbe`). Der Schotter nimmt bei gleicher Helligkeit einen Teil der Bodenfarbe an.
- Gilt auf allen neun Prüfungen, auf Asphalt nur für den Seitenstreifen. Beleuchtete Straßenmitte vorher und nachher: höchstens 1,1 % Unterschied. Fahrphysik unverändert.

### Nachtrag: Musik bei hoher Spannung (2026-12-28)
- Nutzer: Der Synth klingt in spannenden Momenten wie ein schlechtes Kinderinstrument. Dort lagen eine helle Melodie, ein hohes Arpeggio, Glocken und eine Folge mit Durakkorden übereinander.
- Ab der vierten Schicht gilt jetzt eine dunklere Akkordfolge (`DUNKEL`). Statt der Melodie kommen lange, tiefe Bläsertöne mit langsam öffnendem Filter (`HORN`), statt des hohen Arpeggios eine tiefe, angezerrte Figur (`TRIEB`), keine Glocken mehr. Flächen und Arpeggio sind auch darunter weniger hell, die Zielfanfare liegt tiefer.
- Anteil zwischen 500 und 8000 Hz in der höchsten Schicht 4 bis 6 dB geringer, Lautheit und Rechenlast fast gleich. Eingänge der Klassen unverändert. Von keinem Menschen gehört.

### Nachtrag: Straße und Gelände auf demselben Untergrund (2026-12-28)
- Nutzer: Die Verblendung passt nicht, Relief und Farbe der Straße unterscheiden sich zu hart vom Boden daneben, das wirkt künstlich.
- Neu (`KORN`, `korn`, `grund`): ein gerechnetes Bild mit gut 10 000 einzelnen Steinen und eines mit Sand. Straße und Gelände lesen beide in Weltlage, das Relief läuft ohne Bruch durch. Die Straße unterscheidet sich nur durch mehr Steine, feste Fahrspuren und losen Schotter am Rand; ins Gelände werden die Steine über 3 bis 11 m lockerer. Der Ausschnitt springt und dreht sich nach einer Zufallskarte, damit nichts wiederkehrt.
- Das alte Schuppenrelief im Gelände und die gleichmäßigen Kiesel auf der Straße sind weg. Im Leuchtentest gilt weiter der alte, gleichmäßige Belag.

### Nachtrag: Drum and Bass statt Synthwave (2026-12-28)
- Nutzer: Statt der Synth-Musik lieber Drum and Bass mit Dubstep. `musik_dsp.js` neu komponiert: f-Moll, 174 Schläge je Minute, Eingänge der Klassen unverändert.
- Fünf Stufen nach Spannung: Flächen mit Tiefbass, Schlagzeug im halben Tempo, Zweischritt, gebrochener Beat mit Reese-Bass, zuletzt Knurrbass im Wechsel mit Dubstep-Takten im halben Tempo. Übergänge mit Trommelwirbel, Rauschanstieg und fallendem Tiefton. Rechenlast wie vorher.

### Nachtrag: Musik ohne Flächen, für kleine Lautsprecher (2026-12-28)
- Nutzer: Der dauernde Flächensynth klingt billig und muss weg. Tiefbass hört man auf Handy und Laptop nicht.
- Flächen, Chor und Akkordschläge sind ganz entfernt, auch in Menü und Ziel. Stattdessen Zupfbass, einzelne Schläge aus Holz, Blech und Fell mit kurzem Echo, Pausen; Reese nur noch in Stößen, kürzerer Hall. Zwischen den Tönen wird es jetzt wirklich still (leisestes Zehntel in der ruhigen Stufe rund 50 dB unter dem Mittel, vorher 2 dB).
- Der Bass trägt über angezerrte Obertöne zwischen etwa 180 und 900 Hz, der tiefe Sinus ist nur noch Zugabe. Große Trommel mit hörbarem Schlag bei 330 Hz. Geprüft mit nachgebildetem Handylautsprecher (Hochpass 320 Hz, 24 dB je Oktave): 3 bis 6 LU Verlust.

### Nachtrag: atmosphärischer, jazziger Drum and Bass (2026-12-28)
- Nutzer: Die harte Fassung war „drüber und disharmonisch“, gewünscht ist der Stil von LTJ Bukem. Flächen sind erlaubt, sie müssen nur gut klingen.
- Nachgelesen, was den Stil ausmacht: geschichtete Streicher- und Chorklänge aus Geräten wie M1, D-50, JD-800 und Solina, Chorus, langer Hall, verzögerte Rhodes-Akkorde, tiefer runder Bass, feine geschnittene Breaks, lange Abschnitte mit Zwischenspielen (Interview xlr8r, Plattenübersicht The Vinyl Factory, Klangartikel von Roland).
- `musik_dsp.js` neu, eigene Komposition ohne Aufnahmen: c-Moll, 170 Schläge je Minute, Sept- und Nonenakkorde mit Stimmführung. `Flaeche`: fünf Töne zu drei Sägen mit eigener Drift, Chor aus Sinustönen und Atem, Ensemble aus drei Abgriffen, zwei überblendende Bänke statt gleitender Töne, fünf Sekunden Hall. Dazu E-Piano, Bass mit weichen Obertönen, rollende Breaks mit leisen Zwischenschlägen, Congas, leichter Swing.
- Knurrbass, Reese und Zerre sind weg. Mehr Spannung heißt dichterer Break, mehr Anschläge und Melodie. Flächen kommen und gehen je Abschnitt. Eingänge der Klassen unverändert.

### Nachtrag: Glockenklang entfernt, Einsätze geordnet (2026-12-28)
- Nutzer: Eine „Bing-Bing-Glocke“ schlägt neben dem Takt, sonst gefällt die Musik.
- Gefunden in `musik_dsp.js`: Der Randschlag war ein reiner Ton bei 1175 Hz mit Echo auf drei Sechzehnteln, also immer neben dem Schlag. Dazu kamen der Metallanteil im Anschlag des E-Pianos und hohe Einzeltöne der Melodie auf ungeraden Sechzehnteln.
- Randschlag jetzt dumpf (440 Hz, sehr kurz) und ohne Echo, E-Piano ohne Metallanteil, Einzeltöne gestrichen, Ride weniger tonal, Echo auf Vierteln.
- Ordnung für alle Stimmen: große Trommel 0 und 10, kleine Trommel immer 4 und 12, Akkorde nur 0, 8 und 10, Bass nur auf Achteln. Stufen wechseln nur am Anfang eines Doppeltakts. Swing 0,04 statt 0,07.
- Auch die hohen Flächentöne schwebten durch ihre Verstimmung etwa fünfmal je Sekunde, unabhängig vom Takt. Hohe Töne sind jetzt weniger verstimmt und schweben nur noch etwa zweimal je Sekunde, der oberste Ton ist leiser.

### Nachtrag: E-Piano und Melodie gestrichen (2026-12-28)
- Nutzer: E-Piano und Melodieführung nerven, der Beat ist okay.
- `musik_dsp.js`: E-Piano, Melodie, Akkordfolge und Echo entfernt. Der Bass spielt nur noch zwei Grundtöne auf den Schlägen der großen Trommel. Die ruhigste Stufe hat jetzt ebenfalls einen leisen Beat.
- Drei Fassungen über `klang`: A nur Schlagzeug und Bass (Vorgabe), B dazu selten eine leise, dunkle Fläche mit immer demselben Klang, C dazu Wind und Hallfahnen ohne Tonhöhe.

### Nachtrag: Musik ist jetzt „Argent“ von thodd (2026-12-28)
- Nutzer: Die eigenen Kompositionen überzeugen nicht. Gewählt: „Argent“ von thodd (https://thodd.itch.io/argent), fünf Stücke Ambient Jungle, laut Seite frei für Spiele nutzbar, Nennung erwünscht. Die Dateien liegen nicht im Repo, `src/musik_bauen.py` bereitet sie vor.
- `MUS` in `index.html` spielt die Dateien, der Klang wird nicht mehr gerechnet. Tempo und Risiko öffnen einen Tiefpass (750 Hz bis 18 kHz) und heben die Lautstärke. Beim Aufprall taucht die Musik kurz ab, beim Ansagen wird sie leiser. Jede Prüfung beginnt mit dem nächsten Stück, am Ende eines Stücks blendet das nächste ein.
- `musik_dsp.js` enthält nur noch den Spannungswert. thodd steht im Menü bei den Quellen.
- Zum Start wird im Stück so vorgespult, dass der volle Beat mit dem Ende des Countdowns einsetzt (`MUS.voll`). Die fünf Stücke haben zusammen 24,5 Minuten und bei 112 kbit/s 20,6 MB.

### Nachtrag: Kürzerer Pedalregler, Handbremse daneben, weitere Fahrersicht (2026-12-28)
- Nutzer: Der gemeinsame Regler für Gas und Bremse ist zu lang, zwei Drittel reichen. Die Handbremse soll genauso hoch danebenstehen, damit der Daumen aus jeder Lage nur kurz nach links muss. Die Fahrersicht darf etwas weiter sein.
- Regler `min(44vh, 200px)` statt `min(66vh, 300px)`, Handbremse gleich hoch. Der Daumen kann ohne Absetzen hinüberrutschen: Die Handbremse zieht, Gas oder Bremse halten den letzten Wert, zurück löst sie. Auch umgekehrt ansetzen geht, und ein zweiter Finger ebenso.
- Fahrersicht: am Rechner 58 statt 52 Grad, am Handy quer rund 56 statt 48, hochkant 80 statt 72.

### 2026-12-28, Beifahrer mit eigener Stimme

- Die Ansagen kamen bisher aus der Sprachausgabe des Browsers. In der App gibt es die nicht zuverlässig, im Browser war sie nicht gegen Motor und Musik abzumischen. Jetzt liegen fertige Aufnahmen bei: Deutsch und Englisch, je eine Frauen- und eine Männerstimme, 80 Ansagen pro Stimme, rund 0,6 MB je Datei (`tools/rally-game/ansage/`). Geladen wird nur die gewählte.
- Die Stimmen sind mit Supertonic 3 erzeugt (Modell unter OpenRAIL-M). `src/ansage_bauen.py` schneidet, verdichtet und bringt alle auf dieselbe Lautheit. Objekt `VO` in `index.html` spielt sie ab; eine zweite Kurve kurz dahinter wird mit „dann“ angehängt.
- Während einer Ansage gehen Musik (auf 35 %) und Motor (auf 65 %) zurück. Gemessen bei voller Fahrt: Stimme −13,6 dB, Motor −25,2 dB, Musik −34,2 dB.
- Menü „Ton“: eigener Regler für die Ansagelautstärke, Auswahl Frau oder Mann mit Hörprobe, alles wird gemerkt.
- Zur Kontrolle hat eine Spracherkennung mitgeschrieben. „Vier“ klang wie „wir“, „Kuppe“ und „Senke“ allein waren kaum zu verstehen; gesprochen wird deshalb „über Kuppe“ und „durch Senke“.

### Nachtrag: App in zwei Dateien (2026-12-28)

- Mit Musik war die App 45,6 MB groß und ließ sich auf dem Handy nicht mehr herunterladen. Jetzt sind es zwei Dateien: das Spiel mit den Ansagen (21,5 MB) und „Nachtrally Musik“ (20,6 MB, `android/musik.sh`). Das Musikpaket hat kein eigenes Programm, das Spiel liest es, wenn beide denselben Schlüssel tragen. Bei Updates genügt die Spieldatei.
- `android/packen.py` packt die Szene für die App verlustfrei dichter: 64-KB-Stücke, nach Stellen sortiert, als Differenz abgelegt. 12,8 MB werden 8,8 MB, das Zurückrechnen (`entfiltern`) dauert am Rechner rund 50 ms.

### Nachtrag: Beifahrer mit Abwechslung, Musik im Menü, wieder eine Datei (2026-12-28)

- Nutzer: Gleiche Ansagen klingen wie eine Wiederholung, er wünscht Zurufe („Achtung“, „Vorsicht, langsam“, „Achtung Baum“) und die Wahl zwischen „Links 6“ und „6 links“. Im Startmenü fehlte Musik. Große APKs lassen sich über die Bibliothek laden, die Aufteilung in zwei Dateien ist deshalb wieder zurückgenommen.
- Je Stimme und Sprache gibt es jetzt knapp 400 Fassungen statt 80 Aufnahmen. Jede Ansage kommt reihum in zufälliger Folge, nie zweimal hintereinander dieselbe Aufnahme, jedes Mal minimal höher oder tiefer. Kommt dieselbe Ansage innerhalb von 14 s noch einmal, heißt es „Noch ein Sprung!“ oder „Noch mal links drei!“.
- Fehler dabei behoben: Eine Kurve, die schon mit „dann“ angehängt war, wurde kurz danach ein zweites Mal angesagt.
- Zurufe (`VO.zuruf`): bei deutlich zu hohem Tempo vor einer Kurve (Tempo über dem 1,16-Fachen dessen, was sich noch herunterbremsen lässt) und neben der Straße mit einem Baum genau vor dem Auto. Höchstens alle 11 bis 20 s, nie während oder kurz vor einer Kurvenansage.
- Dateien: `ansage/<sprache>_<stimme>.json`, jede Fassung als kleines Ogg Opus, entpackt wird nur, was gerade gesprochen wird. Eine Spracherkennung hat alle Fassungen gegengehört, schlecht verstandene fallen weg.
- Musik im Menü: Die ersten 20 bis 30 s aller fünf Stücke liegen bei −30 dB, dazu kam der Tiefpass. Im Menü läuft jetzt „Poolside“ ab dem Beat. Die App startet den Ton sofort, der Browser erst nach dem ersten Tippen.

### Nachtrag: Beifahrer trocken und knapp (2026-12-28)

- Nutzer: nichts Aufgesetztes, keine Erklärungen, ernst bleiben. Alle Ansagen sind deshalb auf den nackten Hinweis gekürzt („Links drei“, „dann rechts vier“, „über Kuppe“, „Achtung, Baum links“, „Langsam“). „Noch ein Sprung“, „Festhalten“, „Nicht so schnell“, „Und los“ und Ähnliches sind weg. Abwechslung kommt nur noch aus mehreren ruhig gesprochenen Aufnahmen desselben Wortlauts. Die ganze Liste steht in `src/ansage_texte.py`.
- Spieltexte: „Kehrenhatz“ heißt „Kehren“, „Gipfelsturm“ heißt „Gipfelstraße“, dazu keine Emojis im Motorsound und kürzere Hinweise.

### Nachtrag: Hinweise verketten, Wild ansagen, Fehler bei der Aussprache (2026-12-28)

- Nutzer: Die deutschen Ansagen klingen, als läse sie ein Engländer. Ursache: `GenerationConfig.extra` gibt in Python eine Kopie zurück, `extra['lang'] = 'de'` ging deshalb verloren und alles lief mit der Voreinstellung Englisch. Richtig ist `extra = {'lang': 'de'}`. Die deutschen Aufnahmen werden mit neuer Stimme ersetzt.
- Nutzer: Nach einem Sprung muss man wissen, was folgt; auf WP 4 fliegt er nach dem zweiten Sprung immer ab. Ursache: Eine Ansage kam erst, wenn der vorige Hinweis vorbei war, die Linkskurve 72 m hinter der Kuppe also beim Abheben. Jetzt läuft das Vorlesen der Anzeige voraus (`VO.hinweis`, `VO.kette`): „Sprung, folgt Sprung, folgt links sechs“ kommt vor dem ersten Sprung. „in“ schließt direkt an (bis 35 m), „folgt“ steht bei etwas Abstand (bis 70 m, nach Sprung, Kuppe und Senke bis 150 m), englisch beides „into“.
- Nachgerechnet mit schneller Fahrt auf allen neun Strecken: Kein Hinweis fehlt. Jede Kurve bis 160 m hinter einem Sprung oder einer Kuppe ist 1,3 bis 3,5 s vor dem Absprung fertig angesagt (fünf Stellen auf WP 2, 4 und 7).
- „Achtung, Wild“ kommt gut drei Sekunden vor einem Reh, das gleich die Straße kreuzt. Kurvenansagen haben Vorrang.

### Nachtrag: Neue Stimmen, drei Tonlagen, Bordsprechanlage (2026-12-28)

- Nutzer: Die Wahl fiel nach Hörproben auf „Berta“ (Supertonic 3, Stimme 4) und „Emil“ (Stimme 6), für Deutsch und Englisch. Betonung soll zur Lage passen, ohne hysterisch zu werden, dazu ein Intercom-Klang mit leichtem Lichtmaschinenpfeifen.
- Jede Ansage gibt es ruhig, angespannt und dringend, direkt so gesprochen (Punkt, Ausrufezeichen, Tempo 1,0 bis 1,22), nicht nachträglich verstellt. Welche Aufnahme dringend ist, entscheidet die gemessene Tonhöhe und Kürze. `VO.lage` wählt nach Tempo, nötiger Bremsung (über 2 und 5 m/s²) und Art des Hinweises; unter 47 km/h bleibt alles ruhig.
- `sprechanlage()` in `index.html` macht den Klang live: 300 bis 3400 Hz, Betonung bei 1,5 kHz, Verdichtung, leichte Übersteuerung, Knacken beim Öffnen und Schließen, leises Rauschen und ein Pfeifen, das der Drehzahl folgt. Regler „Funkklang“ im Menü „Ton“, ab Werk 80 %.

### Nachtrag: Sprechanlage immer offen (2026-12-28)

- Nutzer: Das Ein- und Ausschalten vor und nach jeder Ansage soll viel weicher sein, eine Sprechtaste gibt es im Rallyeauto nicht. Das Knacken ist weg. Die Leitung bleibt während der Fahrt offen: Rauschen und Pfeifen laufen sehr leise durch (rund 35 dB unter der Stimme), schwellen mit der Stimme über etwa eine Viertelsekunde an und klingen langsamer ab. Auch Musik und Motor weichen sanfter aus (0,12 s hin, 0,4 bis 0,5 s zurück).

### Nachtrag: Beifahrer wird durchgeschüttelt, Fahrgeräusch im Funk (2026-12-28)

- Nutzer: Der Stimme soll man die Bewegung im Auto anhören, das Fahrgeräusch soll in die Sprechanlage zurückkoppeln, dazu mehr Kompression. Berta klang zu schläfrig.
- Zittern: Eine Zufallsschwingung von 3 bis 11 Hz verstellt Tonhöhe und Lautstärke der Stimme. Die Stärke folgt Tempo, Belag und den Stößen der Federung, Schlaglöcher und Landungen geben einen einzelnen Schlag, in der Luft ist es still. Gemessen am Dauerton: auf Schotter bei hohem Tempo rund 1,6 % Tonhöhe und 11 % Pegel, höchstens 2,6 % und 33 %.
- Das Mikrofon hört das Auto mit. In den Pausen liegt es im Funk je nach Fahrt rund 10 bis 20 dB unter der Stimme, während einer Ansage drückt der gemeinsame Verdichter es weiter weg.
- Kompression in zwei Stufen, je 6:1: erst die Stimme allein, dann mit dem Fahrgeräusch zusammen. Das Zittern sitzt dazwischen, sonst würde es glattgebügelt.
- Berta neu gesprochen, Deutsch und Englisch: je Aufnahme zwei Versuche, die lebendigere Satzmelodie bleibt. Deutsch, ruhige Lage: mittlere Tonhöhe 156 auf 177 Hz, Tonumfang 48 auf 77 Hz. Spracherkennung versteht Deutsch zu 97 % wie vorher; auf Englisch fielen mehr Aufnahmen weg, drei Ansagen behalten die alten.
- Alle Werte und die Trennung zwischen Aufnahme und Spiel: `tools/rally-game/src/SPRECHANLAGE.md`.

### Nachtrag: Hörbar verschiedene Ansagen, Rufe in knappen Lagen (2026-12-28)

- Nutzer: „Achtung, Wild“ klingt immer gleich, alles wie ein Roboter. Ursache: Je Schlüssel und Lage gab es oft nur eine einzige Aufnahme, bei Wild in der normalen Lage genau eine. Die zufällige Reihenfolge half dann nichts.
- Jetzt gut 1200 statt rund 500 Fassungen je deutscher Stimme, bei häufigen Ansagen drei bis fünf je Lage. Satzzeichen und Tempo wechseln je Aufnahme (`WEISE` in `src/ansage_texte.py`), das ändert die Satzmelodie. Aus allen verständlichen Aufnahmen wird die Auswahl genommen, die sich in Melodie, Länge und Betonung am stärksten unterscheidet. Gibt es in einer Lage weniger als drei, hilft die Nachbarlage aus.
- Nutzer: Wenn es knapp ist, darf gerufen werden, natürlich und mit Adrenalin. Lage 2 heißt jetzt „gerufen“: Die Aufnahme wird nachträglich auf mehr Stimmkraft umgerechnet (`src/ansage_rufen.py`: höhere und weiter gespannte Stimme, hellere Obertöne, offenerer erster Formant, längere Vokale). Das betrifft Kurven, für die hart gebremst werden muss, und Zurufe kurz vor dem Hindernis.
- Neue Zurufe: „Wild voraus“, „Vorsicht, Reh“, „Bremsen, Wild“, „Achtung, Achtung“, „Zu schnell“, „Pass auf, Baum“. „Ich wiederhole“ mit der letzten Kurve kommt bei jedem zweiten Mal, wenn sie noch vor dem Auto liegt und das Tempo viel zu hoch ist. „Das war knapp“ kommt nach einem knapp verfehlten Reh, einem gefangenen Quersteher oder der Rückkehr von einem Baum, nie nach einem Einschlag und höchstens alle 25 s (`VO.knapp`).

### Nachtrag: Bearbeitete Stimmen wieder raus, Ansagen nach Bremspunkt, Cockpit einstellbar (2026-12-28)

- Nutzer: Die Sprachqualität ist schlechter als vorher und klingt synthetisch. Das nachträglich berechnete Rufen, die weniger gründlich erzeugten Aufnahmen und die Auswahl nach größtem Unterschied sind deshalb wieder raus. Kurven und Hinweise nutzen die Aufnahmen von davor. Neu und unbearbeitet sind nur die Zurufe (Wild, zu schnell, Baum, „Ich wiederhole“, „Das war knapp“), je Stimme rund 70 Aufnahmen.
- Nutzer: 30 m vor einer Links 1 ist die Ansage zu spät; sie muss sich nach Bremsweg, Wetter und Auto richten und kann schon in der Kurve davor kommen. Jetzt entscheidet der Bremspunkt, berechnet aus dem Tempoprofil des Selbstfahrers (siehe `src/SPRECHANLAGE.md`). Nachgerechnet auf allen neun Strecken trocken, nass und mit Schnee: kein Hinweis fehlt, jede Ansage ist mindestens 1,1 s vor dem Bremspunkt fertig. Auch die Anzeige erscheint, sobald ein Hinweis gesprochen ist. „Langsam“ richtet sich nach demselben Profil und stimmt damit auch auf Schnee.
- Menü „Bild“: „Blickwinkel innen“ (−16° bis +16° um die Voreinstellung) und „Sitzposition“ (20 cm zurück bis 8 cm vor). Weiter vorn wird im Subaru die Dachsäule angeschnitten.

### Nachtrag: Straßenlaternen mit Natriumlicht, Ort dunkler (2026-12-28)

- Nutzer: Der Ort auf WP 7 ist viel zu hell, vor allem bei Schnee; die Laternen sollen schwächer sein und wie Natriumdampflampen wirken (um 2200 K, kontrastreich, aber fast ohne Farben). Gemessen auf WP 7: Im Ort sank die mittlere Bildhelligkeit direkt neben einer Laterne trocken von 0,34 auf 0,14 und bei Schnee von 0,39 auf 0,17.
- `NATRIUM`: Alle Lampen an `SM_Laterne` und `SM_Lichtmast` (WP 6 bis 9) leuchten orange mit 55 % der Stärke und nur nach unten. Ihr Licht rechnet nicht mit der Farbe der Oberfläche, sondern fast nur mit deren Helligkeit im Gelben: Blau wird fast schwarz, Rot und Grün werden zu Brauntönen. `ORT_NA` nimmt neben der Lampe auch dem Streulicht die Farbe, Scheinwerfer und Mond bleiben unverändert.
- Haustürleuchten haben noch 14 % ihrer Stärke. Fenster sind gedämpft und verschieden hell. Bei Schnee sind alle festen Lampen um weitere 60 % schwächer, weil Schnee viel mehr Licht zurückwirft.
- Die vom Scheinwerfer beleuchtete Straße außerhalb des Ortes ist gleich geblieben (WP 3, trocken und Schnee, Mittelwert auf 0,02 % genau).

### Nachtrag: Himmelsstrahler bewegen sich, Feuerwerk auch in der Dämmerung (2026-12-28)

- Nutzer: Die Himmelsstrahler der Festivals sollen sich im Muster bewegen und die Farbe wechseln. Bisher standen sie senkrecht und sprangen zwischen Blau und Pink. Alles rechnet jetzt der Vertexshader von `BM.strahl` aus der Spielzeit `t` (Sekunden) und dem Platz `n` des Strahlers im Kreis um die Bühne (0, 0,25, 0,5, 0,75; Winkel `w = 2πn`).
  - Drei Muster von je 16 s, die letzten 4 s blenden weich ins nächste über. Jedes liefert eine waagerechte Neigung (x, z), die Strahlrichtung ist `normalize(x, 1, z)`.
  - Kreis: `0,34·(cos(w + 0,42t), sin(w + 0,42t))`, die Strahlen stehen wie eine Krone und drehen in 15 s einmal herum.
  - Fächer: `(cos 0,05t, sin 0,05t)·((n − 0,375)·0,9 + 0,30·sin 0,55t)`, alle nebeneinander, gemeinsam hin und her.
  - Schere: `0,42·sin(0,5t)·(cos 2w, 0,4·sin 2w + 0,3·cos w)`, Nachbarn schwenken gegeneinander.
  - Dazu ein leichtes Schweben von 0,02.
  - Farbe: weißliches Licht mit Farbstich, keine satten Farben (Nutzer: satte Farben gibt es bei echten Himmelsstrahlern eher nicht). Farbton `h = fract(0,035t + 0,45n)`, ein Umlauf in 29 s. RGB = `0,88·(0,62·(0,78; 0,86; 1,0) + 0,38·(0,5 + 0,5·cos(2π(h + (0; 0,34; 0,67)))))`. Die Helligkeit atmet um 12 %, nach oben nimmt sie mit `exp(−0,028·Höhe)` ab.
- Nutzer: „was ist mit dem feuerwerk geworden?“ Es lief, aber nur bei der Tageszeit Nacht. WP 4 startet im Abendrot, dort war es deshalb nie zu sehen. Es zündet jetzt auch in der Blauen Stunde und am Spätabend, auf WP 2, 4 und 8, weiter 5 bis 6 s an einem festen Ort und ohne die Straße zu beleuchten. Geprüft mit Bildern aus der Fahrsicht auf allen drei Strecken.
- Fackeln werfen in der Browserversion keine Schatten (`flareLights` sind Punktlichter ohne Schattenkarte).

### Nachtrag: Hände halten das Lenkrad richtig (2026-12-28)

- Nutzer: So hält man sein Lenkrad nur mit gebrochenen Händen. Die Mittelhand stand parallel zur Lenkachse, das Handgelenk lag über dem Kranz, und der Unterarm knickte dort um rund 60° nach unten ab.
- Neue Haltung für beide Autos: Griff kurz über 9 und 3 Uhr (0,30 rad), die Mittelhand läuft 0,56 rad schräg nach unten, der Unterarm liegt fast in ihrer Verlängerung und zeigt zum Ellbogen unten außen. Die Finger gehen vorn um den Kranz, ihre Glieder sind auf dem Umfang gleich lang (40, 29 und 23 mm), beim dünnen Kranz des Trabants reichen sie also weiter herum. Der Daumen liegt innen am Kranz entlang.
- Im schmalen Trabant liegen Handgelenk und Ellbogen enger am Körper, sonst ragte die linke Hand durch die Tür. Beim Einlenken geht der Ellbogen zum Teil mit, damit das Handgelenk gerade bleibt. Geprüft in beiden Autos geradeaus und mit Einschlag nach links und rechts.
- `src/cockpit/*.glb` neu exportiert, Maße der Haltung stehen dort in `LIESMICH.md`.

### Nachtrag: Hände aus einem echten Handmodell (2026-12-28)

- Nutzer: Die Hände aus Kapseln sehen auch in der neuen Haltung nicht nach Händen aus. Sie sind ersetzt durch „generic-hand“ aus webxr-input-profiles (MIT). `src/cockpit/griff.py` legt die Hand an den Kranz und schließt jeden Finger Glied für Glied bis zur Berührung, der Daumen wird auf den Kranz gerechnet. Zwei Haltungen, weil der Kranz des Trabant dünner ist.
- Haltung nach einem Foto aus einem Rallyeauto: Hände bei 9 und 3 Uhr, Handrücken zum Fahrer, Finger hinter dem Kranz, Unterarme fast senkrecht im Bild. Beim Einlenken gehen beide Hände höchstens 0,40 rad mit, sonst knickt das untere Handgelenk ab.
- Handschuh mit Naht, dunkler Innenfläche, Falten an den Gelenken, Riegel und Stulpe, Ärmel mit schrägen Falten. Nähte und Relief hängen an der Lage auf der flachen Hand, bleiben also beim Greifen an ihrer Stelle.

### Nachtrag: Außenspiegel (2026-12-28)

- Nutzer: Die Außenspiegel passen nicht, gerade am Subaru. Ursache: Das Automodell hatte ein rundes Gehäuse ohne Glas, der Innenraum setzte eine eigene rechteckige Platte daneben. Am Trabant schwebte rechts eine Platte ohne Halterung, das Modell hat dort gar keinen Spiegel.
- `SPIEGEL`: je Seite ein Spiegel für innen und außen. Der alte Kopf wird aus dem Netz genommen. Subaru: Gehäuse und Fuß in Wagenfarbe (Teil der Karosserie, gleicher Lack), schwarzes Dreieck in der Fensterecke, Glas mit Dichtung. Trabant: schwarzes, eckiges Gehäuse an der vorhandenen Stange, nur auf der Fahrerseite.
- Das Glas ist auf das Auge des Fahrers ausgerichtet und zeigt Himmel, Baumsaum, Boden und innen die eigene Flanke. Das ist gerechnet, kein zweites Bild der Szene, andere Autos sieht man darin nicht.

### Nachtrag: Alle Ansagen mit neuer Stimme (2026-12-28)

- Nutzer: „Überall die neue“. Alle Ansagen von Berta und Emil, deutsch und englisch, sind mit Chatterbox Multilingual V3 (MIT) neu gesprochen, ruhig, angespannt und gerufen. Tonhöhe und Tempo sind nicht nachträglich verändert. Namen, Schlüssel und Aufbau der vier Dateien in `ansage/` sind gleich geblieben.
- Einzeln gesprochene kurze Ansagen lässt das Modell ausufern. Darum je fünf Ansagen in einem Satz, getrennt an der Textausrichtung des Modells. Jede Aufnahme hat eine Spracherkennung geprüft, falsch verstandene oder zu lange wurden neu gesprochen. Angehört hat sie dabei niemand.
- `VO.dauer`: Hinweise mit Seite („Achtung, Steine links“) gelten jetzt als 0,25 s länger, weil die neuen Aufnahmen länger sind. Die übrigen sind im Mittel etwas kürzer als angenommen, kommen also nicht zu spät.

## 2026-12-29: Ansagen laufen immer zu Ende
- Eine neue Ansage brach die laufende ab. Außerdem galt „es redet“ erst nach dem Dekodieren, in dieser Lücke konnte die nächste Ansage die erste ganz verdrängen. Jetzt kommt eine neue immer hinter die laufende, `VO.redet` gilt ab dem Aufruf. Nur `VO.still()` bricht ab (Neustart, Hörprobe im Menü).
- Der Funk reicht jetzt bis etwa 4600 Hz. Bei 3400 Hz war das „s“ von „links“ und „sechs“ kaum noch da.
- Deutsche Ansagen neu: Berta komplett neu aufgenommen ohne gerolltes R (757 Fassungen), Emil neu geschnitten und ergänzt (854). Vorher fehlte oft das letzte „s“. Schnittregeln: `tools/rally-game/src/SPRECHANLAGE.md`.
- Englische Ansagen ebenso neu geschnitten und ergänzt: Berta 674, Emil 639 Fassungen, Emil deutsch jetzt 888. Stichprobe aus den fertigen Dateien: Bei 154 von 160 verstand die Spracherkennung Richtung und Zahl wörtlich.

## 2026-12-29: Nichts mehr abgeschnitten
- Ladebild und Streckenbilder: Rand für den Startpunkt (vorher lief er über das Bild hinaus). Knöpfe verkleinern ihre Schrift jetzt auch, wenn ein Wort nur in den Rand läuft („Logarithmisch“). Streckennamen laufen im Hochformat nicht mehr unter das Bild.
- Motorsound, Autopilot, Bildrate und Ergebnis bleiben als Fenster ganz auf dem Schirm und rollen innen. Uhr ab zehn Minuten kleiner, damit sie nicht unter die Tempoanzeige läuft. Lichttest: Bildrate steht unten statt auf der Tabelle.
- Geprüft bei 360 × 655, 412 × 892, 780 × 360, 640 × 330 und 1280 × 720.

## 2026-12-29: WP 7a, WP 7 mit feinerer Darstellung
- Nutzer: WP 7 als 7a zum Vergleichen, kleine Scans, sonst gerechnete Oberflächen, Auto mit mehr Glanz und festem Stand, Scheinwerfer müssen weiter richtig leuchten. WP 7 bleibt unverändert, 7a nutzt dieselben Streckendaten (`stammId`).
- `WP7A` in `index.html`: alles hängt am Schalter `FEIN` in den Shadern, ohne ihn entstehen dieselben Programme wie vorher. Beim Verlassen von 7a nimmt `schalte()` ihn überall zurück.
- Oberflächen: Fels, Boden, Asphalt und Himmel aus CC0-Vorlagen (`fein_bundle.js`, 1,4 MB, `src/fein_bauen.py`). Das Bruchsteinmauerwerk rechnet das Spiel beim Laden (`mauerwerk`). Alle wirken als Verhältnis zu ihrer Durchschnittsfarbe.
- Lichtkarte beim Laden aus dem Höhenraster: sichtbarer Himmel, Sonne mit Baumschatten, Abdunklung unter Bäumen. Sie wirkt nur auf Himmelslicht und Sonne. Bei Abendrot und Spätabend weniger Himmelslicht, mehr und wärmere Sonne, Rückstreulicht vom besonnten Boden.
- Auto: Klarlack spiegelt das Himmelsfoto mit scharfen Umrissen, weniger Staub, Glanzpunkt der Sonne. Unterboden und Reifen dunkeln Himmelslicht und Sonne am Boden ab, auch nachts und beim Gegner.
- Gemessen (Nacht, nur Lampen, gleiche Stelle, Bildhelligkeit 7a zu 7): Straße 0,99 bis 1,01, Mauer 0,98, Hang 0,99. Selbstfahrt auf beiden 2,38 km in 80 s. Bildrate auf Handy und Mac nicht gemessen.

## 2026-12-29: Feine Darstellung auf allen neun Autoprüfungen
- Nutzer: „das übernehmen wir für alles“. WP 7a entfällt, WP 7 ist jetzt die feine Fassung. Das Modul heißt `FEINB` (vorher `WP7A`).
- `FEINB.ART`: je Landschaft Farbanteil des Felsens, Bodenlage (Sand oder Gras und Laub), Maß und Farbe. Wald, Alpen und Felsenpass bekommen Gras und Laub erst hinter dem Schotterrand, der Asphalt nur die asphaltierten Teile. `fein_bundle.js` ist damit 2,2 MB groß.
- Nachts wirkt die Lichtkarte nur zu 45 %, sonst wird es im Wald zu dunkel. Blaue Stunde: Wolken aus dem Foto in der Farbe der blauen Stunde. Bei Regen, Schnee und Nacht bleibt der gerechnete Himmel.
- Außerhalb des Höhenrasters ist die Lichtkarte neutral, vorher zogen sich dort die Randwerte weiter.
- Lichttest und Fahrrad nutzen weiter die einfache Darstellung, dort gibt es keine Streckendaten oder es wird gemessen.
- Gemessen (Nacht, nur Lampen, ausgeleuchtete Fläche neu zu alt): WP 1 0,995, WP 4 1,001, WP 5 0,99 bis 1,03, WP 9 0,999. Bildrate auf Handy und Mac nicht gemessen.

## 2026-12-29: Feine Darstellung sparsamer, Schalter und Aufwandsmessung
- Anlass: Fahrten am Mac auf Hoch, WP 8 im Schnitt 54 fps (Wald 30 bis 45), WP 6 im Schnitt 42, auf Niedrig 60. Nebenbei lief ein Unreal-Bau, die Werte gelten also nicht für das Spiel allein. Ältere Messungen vom Mac gibt es nicht.
- Oberflächen: eine Textur statt zwei (R G Neigung, B Helligkeit im Verhältnis zum Mittel, A Farbstich), weniger überlappende Lagen, jenseits von 110 bis 160 m keine Einzelheiten. Kontaktschatten nur auf Straße, Boden und Autos im Umkreis von 5 m. Bild an derselben Stelle auf WP 8 im Mittel gleich (Farbmittel auf 0,1 Stufen), Lampenlicht nachts gleich auf 1 %.
- Schalter „Feine Darstellung“ unter „Bild“ (`OPT.fein`, voreingestellt an), wirkt ab dem nächsten Start.
- `KOST` („AUFWAND MESSEN“ im Bildraten-Protokoll): stellt das Auto an die langsamste Stelle der letzten Fahrt, lässt Teile des Bildes einzeln weg und misst die Bildzeit bis zum Ende der Grafikarbeit, zwei Runden, volles Bild vor und nach jedem Teil. Ergebnis in der Ablage `fps`.
- Der Gewinn auf einer echten Grafikkarte ist nicht gemessen.

## 2026-12-30: Bremsen auf dem Mac gefunden (WP 6, M1 Pro, Hoch)
- Messfahrt ohne andere Programme: im Mittel 46 fps bei Auflösung 1,25, Grafik 15 bis 27 ms, Prozessor 4 bis 5 ms. `KOST` bei 1250 m, 1150 × 1014, volles Bild 25,8 ms. Ohne den jeweiligen Teil weniger: Pflanzen 12,2, Kantenglättung vierfach 7,5, halbe Bildpunkte 6,3, Sonnenschatten 4,2, Lampenschatten 2,8, Straße 1,7, feine Darstellung 1,6, Autos 1,3, Boden 1,2, Dunst und Umgebungsschatten 1,1, Kamerafilter 0,4. Schattenkarten zeichnen kostet nichts Messbares, teuer ist das Abtasten. Die Teile überlappen sich und lassen sich nicht addieren.
- Geändert: Kantenglättung zweifach auch am Rechner. Pflanzen tasten jeden Schatten viermal statt siebzehnmal ab (`LAUB`, `USE_ALPHATEST`). Lampenschatten nur, wo die Lampe über 3 % des Himmelslichts bringt (`LAMPE_AB`). Bäume am Rechner ab etwa 72 statt 100 m als Fernbild, Zweigbäume ab 80 bis 112 m.
- Geprüft: Bilder WP 6 und WP 8 vorher und nachher im Farbmittel auf 0,2 Stufen gleich, Lampenlicht nachts auf WP 6 0,993. Der Gewinn auf dem Mac ist noch nicht gemessen.

## 2026-12-30: ZIP zum Spielen am Rechner
- `tools/rally-game/html/bau.sh` baut die Browser-Fassung als ZIP für den Doppelklick. Grund: Bei `file://` sperrt Chrome `fetch` und Module aus Nachbardateien, darum fehlten Stimmen und Musik, und three.js kam vom CDN. `index.html` bleibt unverändert, die Anpassung geschieht beim Bauen.
- Geprüft aus der entpackten ZIP mit `file://` und gesperrtem Netz: alle neun Autoprüfungen starten und fahren an, Motor, Musik und Stimmen (deutsch und englisch) sind da, kein Netzzugriff. Nur in Chrome unter Linux mit Software-Grafik, Bildrate und Firefox/Safari sind nicht geprüft.

### Nachtrag: Musik lädt man für die ZIP selbst (2026-12-30)
- Nutzer: In der APK bleibt die Musik, aus der HTML-ZIP kommt sie heraus. Das Spiel soll erkennen, ob die Titel da sind.
- Gemessen in Chrome bei `file://`: `fetch` auf die MP3 ist gesperrt, `createMediaElementSource` liefert Stille, ein Audio-Element allein lädt und spielt. `MUS.suche` prüft damit die fünf Originalnamen, `MUS.direkt` überträgt Einblenden, Regler und Spannung auf `el.volume`. Der Tiefpass bei ruhiger Fahrt fehlt dort. Fehlende Titel stehen im Menü unter „Ton“.
- Geprüft mit fünf, zwei und null Titeln sowie über http wie bisher: Menümusik, Start, M aus/an, Wechsel am Titelende.

## Variante Blecheinleger (2026-12-25)

- Nutzer: Idee, statt Chromlack ein 100–200 µm dünnes Alublech zwischen zwei Stempeln in Facettenform zu pressen, auch für den Schlitten; ausdrücklich aus einem Stück. Der direkt gedruckte und beschichtete Reflektor bleibt als zweiter Weg.
- `cad/variante_blecheinleger/`: Schlitten als Matrizenkern, Rahmen, Niederhalter, Stempel, Zuschnitt, dazu derselbe Schlitten zum Beschichten. v15b unverändert.
- Gerechnet: Dehnung im Einleger 95 % unter 4,8 %, örtlich bis 12 %. Facetten längs y verschoben (größte Stufe 2,09 → 1,31 mm), Rampen statt Wände. Raytrace gegen v15b: Fern-Spitze 19,5 → 17,2 kcd/klm, Abblend 13,7 → 12,2, Blendpunkt 0,04 → 0,31 kcd/klm (Streulicht der Kanten).
- Empfindlichkeit: Welligkeit der Spiegelfläche 0,5° (Normale je Achse) kostet 13 % Fern-Spitze, 1° kostet 29 %, 2° kostet 55 %.

### Nachtrag: zwei Werkzeuge, die formen und trennen (2026-12-25)

- Nutzer: Nur den Schlitten zu pressen ergibt keinen Sinn; Mitte aus einem Gesamtblech herausschneiden ist ein Problem. Besser zwei Werkzeuge: das eine drückt das Schlittenblech gleich durch, das andere stanzt den eckigen Slot ins Außenteil.
- Umgesetzt als Werkzeug A und B in `cad/variante_blecheinleger/` (Stand 2). Schnitt an flachen 0,5-mm-Stahlmessern, weil gedruckte Kanten 0,1 mm Alu nicht sauber trennen.
- Außenfacetten auf 60 % Neigung und verschoben: größte Stufe der Schale 4,84 → 1,67 mm. Raytrace gegen v15b: Fern-Spitze 19,5 → 16,4 kcd/klm, Abblend 13,7 → 12,0, Seite ±30° 0,29 → 0,11, Blendpunkt 0,04 → 0,55 kcd/klm.
- Dehnung bei freiem Nachfließen: 95 % unter 4,1 % (A) und 4,9 % (B), örtlich bis 10 und 12 %.

### Nachtrag: Trennen ohne Stahlmesser (2026-12-25)

- Nutzer: Stahlmesser sind nicht machbar, es muss mit gedruckten Teilen gehen. Stand 3: Blech wird beidseits geklemmt und über den 0,15-mm-Spalt abgerissen (5 mm Trennhub), Werkzeug B bekam dafür einen eigenen Kern. Dazu eine kleine ebene Trennprobe `p_*`. Ungetestet.

### Nachtrag: ein Werkzeug, erst formen, dann schneiden (2026-12-25)

- Nutzer: gestanztes Außenteil hält nicht (Steg an den Slot-Ecken nur 1,3 mm), besser alle Facetten in einem Arbeitsgang formen und danach schneiden. Stand 4: Matrize, Niederhalter, Stempel für ein durchgehendes Blech; Einkleben mit demselben Stempel über Reflektor und Schlitten, Schnitt erst danach in der 0,25-mm-Fuge. Werkzeuge A/B und Trennprobe entfallen. Ungetestet.

### Nachtrag: erst der Einteiler (2026-12-25)

- Nutzer: von Hand in der Fuge schneiden wird nichts. Entscheidung: zuerst der Einteiler ohne Umschaltung mit Blech am Stück, danach vielleicht eine verschiebbare Gesamtoptik (Raytrace: ganze Schale −6 mm gibt Fern-Spitze 17,6 statt 16,4 kcd/klm mit Schlitten).
- Stempel hat jetzt eine Aussparung für LED-Anschluss und Kabel und dient als Schneidschablone. Vorher lag das Blech rechnerisch 0,2 mm neben dem LED-Anschluss.

### Nachtrag: geteilte Lampe (2026-12-29)

- Nutzer: Blech gleich in die Lampe drücken statt eigener Matrize? In die einteilige Lampe geht das nicht (Balken über der Spiegelkante, Seitenwand gut 20 mm hoch). Neue Variante `cad/variante_geteilt/`: Frontrahmen getrennt, Schale mit flachem Klemmflansch ist zugleich Matrize. Druckvolumen aller Teile rund 1,3 statt 2,7 l (voll gerechnet). Front 5 mm länger. Ungetestet.
- Falle: Prozess-Fork nach OCC-Aufrufen hängt, `spawn` verwenden. Trennfläche in genaues Feld (bis 4 mm neben der Spiegelkante) und glatten Rand aufteilen, sonst laufen die Booleschen Operationen minutenlang.

- Nachtrag gleicher Tag: Nutzer will kein Silikon und weniger Tiefe. Rundschnur 2,5 mm in Nut am Frontrahmen (24 bis 26 % Pressung), trifft oben auf die Kühlkörperschnur. Front nur noch 2,5 statt 5 mm länger.

- Nachtrag gleicher Tag (Hinweise des Nutzers): Blechrand ist freihändig nicht sauber zu schneiden, neue Schneidschablone in Form der Pressung, geschnitten wird in der Schale mit Schneidrille innerhalb der Dichtschnur. Stempel der geteilten Lampe jetzt ohne Kerbe am LED-Anschluss, damit dort Druck ankommt.

### Nachtrag: Blechspiegel auf main (2026-12-30)
- Nutzer: Die Presse muss auf GitHub und in der README erwähnt sein. Branch `variante-blech` nach `main` übernommen, Ablauf in der README beschrieben, v15b bleibt Standard.
- Neu im Repo: `tools/blechspiegel/` mit Animation, 3D-Ansicht und den Skripten, die ihre Daten erzeugen. Die Skripte sind einmal komplett aus dem Repo heraus gelaufen.

### Lichttest steht, Tastenleiste (2026-12-30)
- Nutzer: Im Lichttest rollt das Auto immer rückwärts, unten stehen dort Tasten, die gar nicht gehen, und Uhrzeit, Wetter und Lichttest fehlen in der Leiste.
- Ursache des Rollens: Im Lichttest ist die Bremse gehalten, und gehaltene Bremse legt nach 0,3 s im Stand den Rückwärtsgang ein. Jetzt steht das Auto dort und hinter dem Hauptmenü fest.
- Leiste: T Tageszeit, N Wetter, B Lichttest dazu. Im Lichttest nur L, H, T, N, C, F, P und B, H nur bei Lampen mit Fernlicht. Tageszeit und Wetter aus dem Lichttest werden nicht mehr als Einstellung gespeichert. Die Leiste überdeckt weder Karte noch Tacho.

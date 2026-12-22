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

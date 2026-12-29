#!/bin/bash
# Baut die Android-App ohne Android Studio. Braucht: java, node, aapt, zipalign, apksigner, dalvik-exchange (Ubuntu-Pakete)
# bau.sh <android.jar> <three-Paketordner 0.170> <schluessel.jks> <passwortdatei> <versionsnummer> <ausgabe.apk>
# Musik: liegt der Ordner musik/ mit argent_1.mp3 bis argent_5.mp3 neben index.html (oder in $MUSIK), kommt er mit in die App. Die Dateien gibt es bei https://thodd.itch.io/argent
# android.jar: org.robolectric:android-all (Maven Central) oder platforms/android-34/android.jar aus dem SDK. Der Schlüssel gehört nicht ins Repo; Updates brauchen immer denselben
set -euo pipefail
JAR=$1 DREI=$2 KEY=$3 PW=$4 NR=$5 AUS=$(realpath -m "$6"); H=$(cd "$(dirname "$0")" && pwd); G=$H/..; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
S=$T/assets/spiel; mkdir -p "$S/models" "$S/three" "$T/klassen"
python3 "$H/packen.py" "$G/szene_bundle.js" "$S/szene_bundle.js"; cp "$G"/{lamps,klang_bundle,verdeckt_bundle,pflanzen_bundle,pflanzen_pass_bundle,fein_bundle,musik_dsp}.js "$H/app.js" "$S/"; MU=${MUSIK:-$G/musik}; if ls "$MU"/argent_*.mp3 >/dev/null 2>&1; then mkdir -p "$S/musik"; cp "$MU"/argent_*.mp3 "$S/musik/"; else echo "Hinweis: ohne Musik gebaut"; fi; cp -r "$G/ansage" "$S/"; cp "$G/models/cars_bundle.js" "$S/models/"; cp "$G/models/subaru_fein/license.txt" "$S/models/subaru_license.txt"; cp "$G/models/trabant/license.txt" "$S/models/trabant_license.txt"
node - "$G/index.html" "$DREI" "$S" <<'J'
const fs = require('fs'), path = require('path'), [, , ein, drei, aus] = process.argv; let h = fs.readFileSync(ein, 'utf8'); const eins = (a, b) => { if (h.split(a).length !== 2) throw new Error('nicht genau einmal: ' + a); h = h.replace(a, () => b); };
eins('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js', './three/three.module.min.js'); eins('https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/', './three/jsm/');
eins('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover"'); eins('<script type="importmap">', '<script src="app.js"></script>\n<script type="importmap">'); fs.writeFileSync(aus + '/index.html', h);
fs.copyFileSync(drei + '/build/three.module.min.js', aus + '/three/three.module.min.js'); fs.copyFileSync(drei + '/LICENSE', aus + '/three/LICENSE');
const da = new Set(), hol = p => { if (da.has(p)) return; da.add(p); const s = fs.readFileSync(drei + '/examples/jsm/' + p, 'utf8'), z = aus + '/three/jsm/' + p; fs.mkdirSync(path.dirname(z), { recursive: true }); fs.writeFileSync(z, s); for (const m of s.matchAll(/from\s+'(\.[^']+)'/g)) hol(path.posix.join(path.posix.dirname(p), m[1])); };
for (const m of h.matchAll(/from 'three\/addons\/([^']+)'/g)) hol(m[1]); console.log(da.size + ' Module von three.js');
J
aapt package -f -m -J "$T" -M "$H/AndroidManifest.xml" -S "$H/res" -A "$T/assets" -I "$JAR" --min-sdk-version 26 --target-sdk-version 34 --version-code "$NR" --version-name "1.$NR" -F "$T/roh.apk"
javac -nowarn --release 8 -cp "$JAR" -d "$T/klassen" "$H"/java/de/nachtrally/spiel/*.java "$T"/de/nachtrally/spiel/R.java
dalvik-exchange --dex --min-sdk-version=26 --output="$T/classes.dex" "$T/klassen"
(cd "$T" && aapt add roh.apk classes.dex >/dev/null); zipalign -f 4 "$T/roh.apk" "$T/eben.apk"
apksigner sign --ks "$KEY" --ks-pass "file:$PW" --min-sdk-version 26 --out "$AUS" "$T/eben.apk"; rm -f "$AUS.idsig"; apksigner verify --min-sdk-version 26 -v "$AUS" | head -6; ls -l "$AUS"

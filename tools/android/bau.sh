#!/bin/bash
# Baut die kleinen Android-Apps der Werkzeuge ohne Android Studio. Braucht: java, node, aapt, zipalign, apksigner, dalvik-exchange (Ubuntu-Pakete)
# bau.sh <reflector-sim|light-test-track|sound-generator> <android.jar> <node_modules> <schluessel.jks> <passwortdatei> <versionsnummer> <ausgabe.apk>
# node_modules: three@0.170.0, @fontsource-variable/inter und @fontsource-variable/space-grotesk (npm install). android.jar und Schlüssel wie bei tools/rally-game/android/bau.sh; der Schlüssel gehört nicht ins Repo
set -euo pipefail
W=$1 JAR=$2 MOD=$3 KEY=$4 PW=$5 NR=$6 AUS=$(realpath -m "$7"); H=$(cd "$(dirname "$0")" && pwd); G=$H/../$W; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
case $W in
  reflector-sim) PAKET=de.facettenlicht.reflektor NAME=Reflektor DATEN="beams.json meta.json lampe_block.gltf.json";;
  light-test-track) PAKET=de.facettenlicht.lichttest NAME=Lichttest DATEN="lamps.json";;
  sound-generator) PAKET=de.facettenlicht.motorsound NAME=Motorsound DATEN="";;
  *) echo "Unbekanntes Werkzeug: $W"; exit 1;;
esac
S=$T/assets/web; mkdir -p "$S" "$T/klassen" "$T/res/mipmap-xxxhdpi"; for d in $DATEN; do cp "$G/$d" "$S/"; done
cp -r "$H/res/." "$T/res/"; cp "$H/icons/$W.png" "$T/res/mipmap-xxxhdpi/ic_vorn.png"; sed "s/@PAKET@/$PAKET/; s/@NAME@/$NAME/" "$H/AndroidManifest.xml" > "$T/AndroidManifest.xml"
node - "$G/index.html" "$MOD" "$S" <<'J'
// Seite übernehmen, three.js und Schriften aus den Paketen statt aus dem Netz
const fs = require('fs'), path = require('path'), [, , ein, mod, aus] = process.argv; let h = fs.readFileSync(ein, 'utf8'); const eins = (a, b) => { if (h.split(a).length !== 2) throw new Error('nicht genau einmal: ' + a); h = h.replace(a, () => b); };
eins('initial-scale=1,viewport-fit=cover', 'initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover');
if (h.includes('type="importmap"')) { const drei = mod + '/three';
  eins('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js', './three/three.module.min.js'); eins('https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/', './three/jsm/');
  fs.mkdirSync(aus + '/three', { recursive: true }); fs.copyFileSync(drei + '/build/three.module.min.js', aus + '/three/three.module.min.js'); fs.copyFileSync(drei + '/LICENSE', aus + '/three/LICENSE');
  const da = new Set(), hol = p => { if (da.has(p)) return; da.add(p); const s = fs.readFileSync(drei + '/examples/jsm/' + p, 'utf8'), z = aus + '/three/jsm/' + p; fs.mkdirSync(path.dirname(z), { recursive: true }); fs.writeFileSync(z, s); for (const m of s.matchAll(/from\s+'(\.[^']+)'/g)) hol(path.posix.join(path.posix.dirname(p), m[1])); };
  for (const m of h.matchAll(/from 'three\/addons\/([^']+)'/g)) hol(m[1]); console.log(da.size + ' Module von three.js'); }
if (h.includes('fonts.googleapis.com')) { let css = ''; fs.mkdirSync(aus + '/schrift');
  for (const [ordner, name] of [['inter', 'Inter'], ['space-grotesk', 'Space Grotesk']]) { const q = `${mod}/@fontsource-variable/${ordner}`, f = `${ordner}-latin-wght-normal.woff2`;
    fs.copyFileSync(`${q}/files/${f}`, `${aus}/schrift/${f}`); fs.copyFileSync(`${q}/LICENSE`, `${aus}/schrift/${ordner}-LICENSE`); css += `@font-face{font-family:"${name}";src:url(schrift/${f}) format("woff2");font-weight:300 700}`; }
  h = h.replace(/<link[^>]*rel="preconnect"[^>]*>\n?/g, ''); h = h.replace(/<link[^>]*fonts\.googleapis\.com[^>]*>/, () => `<style>${css}</style>`); }
const rest = h.match(/(?:src|href)="https?:[^"]*"|fetch\('https?:[^']*'|https:\/\/cdn[^'"]*/g); if (rest) throw new Error('lädt noch aus dem Netz: ' + rest); fs.writeFileSync(aus + '/index.html', h);
J
if [ -n "${NUR_SEITE:-}" ]; then mkdir -p "$NUR_SEITE/$W"; cp -r "$S/." "$NUR_SEITE/$W/"; echo "Seite in $NUR_SEITE/$W"; fi   # zum Prüfen im Browser
aapt package -f -M "$T/AndroidManifest.xml" -S "$T/res" -A "$T/assets" -I "$JAR" --min-sdk-version 26 --target-sdk-version 34 --version-code "$NR" --version-name "1.$NR" -F "$T/roh.apk"
javac -nowarn --release 8 -cp "$JAR" -d "$T/klassen" "$H"/java/de/facettenlicht/huelle/*.java
dalvik-exchange --dex --min-sdk-version=26 --output="$T/classes.dex" "$T/klassen"
(cd "$T" && aapt add roh.apk classes.dex >/dev/null); zipalign -f 4 "$T/roh.apk" "$T/eben.apk"
apksigner sign --ks "$KEY" --ks-pass "file:$PW" --min-sdk-version 26 --out "$AUS" "$T/eben.apk"; rm -f "$AUS.idsig"; apksigner verify --min-sdk-version 26 -v "$AUS" | head -6; ls -l "$AUS"

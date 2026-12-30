#!/bin/bash
# Baut die ZIP zum Spielen am Rechner: entpacken, index.html doppelklicken, kein Internet, kein Server. Braucht node, python3, zip
# bau.sh <Ordner mit node_modules (three 0.170.0, esbuild)> <versionsnummer> <ausgabe.zip>
# Musik wie bei android/bau.sh: aus musik/ neben index.html oder aus $MUSIK
set -euo pipefail
NM=$(realpath "$1") NR=$2 AUS=$(realpath -m "$3"); H=$(cd "$(dirname "$0")" && pwd); G=$H/..; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
S=$T/Nachtrally; mkdir -p "$S"/{models,ansage,lizenzen}
python3 "$G/android/packen.py" "$G/szene_bundle.js" "$S/szene_bundle.js"
cp "$G"/{lamps,klang_bundle,verdeckt_bundle,pflanzen_bundle,pflanzen_pass_bundle,fein_bundle,musik_dsp}.js "$H/start.js" "$S/"; cp "$G/models/cars_bundle.js" "$S/models/"
cp "$G/models/subaru_fein/license.txt" "$S/lizenzen/subaru.txt"; cp "$G/models/trabant/license.txt" "$S/lizenzen/trabant.txt"; cp "$G/src/cockpit/HANDMODELL_LIZENZ.md" "$S/lizenzen/haende.txt"; cp "$NM/node_modules/three/LICENSE" "$S/lizenzen/three.js.txt"
sed "s/@NR@/$NR/" "$H/LIESMICH.txt" > "$S/LIESMICH.txt"
python3 - "$G" "${MUSIK:-$G/musik}" "$S" <<'P'
import base64, glob, json, os, sys
g, m, s = sys.argv[1:]
def lege(u, d): open(f'{s}/{u}.js', 'w', encoding='utf-8').write(f'NACHTRALLY_DATEI[{json.dumps(u)}]={d};\n')
for f in sorted(glob.glob(g + '/ansage/*.json')): lege('ansage/' + os.path.basename(f), json.dumps(json.load(open(f, encoding='utf-8')), ensure_ascii=False, separators=(',', ':')))
L = sorted(glob.glob(m + '/argent_*.mp3'))
if L: os.makedirs(s + '/musik')
else: print('Hinweis: ohne Musik gebaut')
for f in L: lege('musik/' + os.path.basename(f), json.dumps(base64.b64encode(open(f, 'rb').read()).decode()))
P
# three.js samt Zusätzen als ein gewöhnliches Skript, weil file:// auch Module nicht lädt
node - "$G/index.html" "$NM" "$S" <<'J'
const fs = require('fs'), [, , ein, nm, aus] = process.argv, eb = require(nm + '/node_modules/esbuild'); let h = fs.readFileSync(ein, 'utf8');
const eins = (a, b) => { if (h.split(a).length !== 2) throw new Error('nicht genau einmal: ' + a); h = h.replace(a, () => b); }, L = [];
h = h.replace(/^import (.+) from '(three[^']*)';$/gm, (_, was, p) => { L.push(`export ${was} from '${p}';`); return was.startsWith('*') ? 'const THREE = NACHTRALLY_THREE.THREE;' : `const ${was} = NACHTRALLY_THREE;`; });
if (L.length < 2) throw new Error('keine Importe gefunden'); if (/^import /m.test(h)) throw new Error('Import übrig');
h = h.replace(/<script type="importmap">.*?<\/script>/, () => '<script src="three.js"></script>\n<script src="start.js"></script>'); if (h.includes('cdn.jsdelivr')) throw new Error('CDN übrig');
fs.writeFileSync(aus + '/index.html', h);
eb.buildSync({ stdin: { contents: L.join('\n'), resolveDir: nm }, bundle: true, minify: true, format: 'iife', globalName: 'NACHTRALLY_THREE', legalComments: 'inline', outfile: aus + '/three.js' }); console.log(L.length + ' Importe gebündelt');
J
rm -f "$AUS"; (cd "$T" && zip -q -9 -r "$AUS" Nachtrally); ls -l "$AUS"

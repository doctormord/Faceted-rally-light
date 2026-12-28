#!/bin/bash
# Baut das Zusatzpaket mit der Musik. musik.sh <android.jar> <schluessel.jks> <passwortdatei> <versionsnummer> <ausgabe.apk>, Musik aus ../musik oder $MUSIK (siehe bau.sh). Derselbe Schlüssel wie beim Spiel
set -euo pipefail
JAR=$1 KEY=$2 PW=$3 NR=$4 AUS=$(realpath -m "$5"); H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/assets/musik"; cp "${MUSIK:-$H/../musik}"/argent_[1-5].mp3 "$T/assets/musik/"
aapt package -f -0 mp3 -M "$H/musik/AndroidManifest.xml" -S "$H/res" -A "$T/assets" -I "$JAR" --min-sdk-version 26 --target-sdk-version 34 --version-code "$NR" --version-name "1.$NR" -F "$T/roh.apk"
zipalign -f 4 "$T/roh.apk" "$T/eben.apk"; apksigner sign --ks "$KEY" --ks-pass "file:$PW" --min-sdk-version 26 --out "$AUS" "$T/eben.apk"; rm -f "$AUS.idsig"; apksigner verify --min-sdk-version 26 "$AUS"; ls -l "$AUS"

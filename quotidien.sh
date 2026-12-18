#!/usr/bin/env bash
# La publication du jour : choisit le sujet, filme une vraie partie sur le site public du jeu, monte la vidéo.
# Usage : ./quotidien.sh [AAAA-MM-JJ]   (sortie : sortie/<jour>/video.mp4, plan.json, couverture.jpg)
set -euo pipefail
cd "$(dirname "$0")"
jour=${1:-$(TZ=Europe/Paris date +%F)}
SITE=${SITE:-https://palissade-proto.vercel.app/}
out="sortie/$jour"; mkdir -p "$out"
python3 plan.py "$jour" > "$out/plan.json"
lire() { python3 -c "import json,sys; print(json.load(open('$out/plan.json'))['$1'])"; }
mode=$(lire mode); theme=$(lire theme); moment=$(lire moment); accroche=$(lire accroche)
tmp=$(mktemp -d)
( cd "$tmp" && python3 "$OLDPWD/video/filmer.py" "$SITE" partie "$mode" 50 "$theme" )
debut=$(python3 video/moment.py "$tmp/partie/info.json" "$moment" 15)
FIN="$(lire fin)" bash video/monter.sh "$tmp/partie" "$debut" 15 "$theme" "$out/video.mp4" "$accroche"
ffmpeg -loglevel error -y -ss 4 -i "$out/video.mp4" -frames:v 1 -q:v 3 "$out/couverture.jpg"
cp "$tmp/partie/info.json" "$out/partie.json"
rm -rf "$tmp"
echo "$out/video.mp4 prêt ($(lire sujet), mode $mode, $theme, début $debut s)"

#!/usr/bin/env bash
# Usage : monter.sh <dossier d'images> <début s> <durée s> <light|dark> <sortie.mp4> "<accroche>"
# Assemble les images de filmer.py, coupe le passage voulu, pose l'accroche (3 s) et la carte de fin (2 s).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$1; ss=$2; dur=$3; theme=$4; out=$5; hook=$6
tmp=$(mktemp -d)
ffmpeg -loglevel error -y -f concat -safe 0 -i "$src/concat.txt" -vf "fps=30,format=yuv420p" -c:v libx264 -preset veryfast -crf 18 "$tmp/full.mp4"
python3 "$here/texte.py" "$hook" "$theme" "$tmp/hook.png"
python3 "$here/texte.py" "${FIN:-Palissade · bientôt sur iPhone}" "$theme" "$tmp/end.png"
endst=$(python3 -c "print($dur - 2.2)")
# Accéléré (VITESSE, 1,25 par défaut) : on prend dur × VITESSE secondes de partie pour une vidéo de dur secondes.
v=${VITESSE:-1.25}
src_dur=$(python3 -c "print($dur * $v)")
ffmpeg -loglevel error -y -ss "$ss" -t "$src_dur" -i "$tmp/full.mp4" -i "$tmp/hook.png" -i "$tmp/end.png" \
  -filter_complex "[0]setpts=PTS/$v[s];[s][1]overlay=enable='lt(t,2.4)'[a];[a][2]overlay=enable='gt(t,$endst)'" \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -movflags +faststart "$out"
rm -rf "$tmp"

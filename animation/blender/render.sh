#!/bin/bash
# Rendu d'une animation et encodage pour le site.
# Usage : ./render.sh c_coins [still|draft|final]
#   still : 3 images fixes (aperçu rapide, ~30 s)
#   draft : brouillon 400 px, 1 image sur 2 (~2 min)
#   final : 900 px, 96 échantillons (~35 min sur 4 cœurs), puis MP4 + WebM + image fixe dans ../
set -e
cd "$(dirname "$0")"
SCENE=${1:-c_coins}; MODE=${2:-draft}; OUT="rendu/$SCENE-$MODE"
mkdir -p "$OUT"
if [ "$MODE" = still ]; then
  blender -b -P "$SCENE.py" -- still "$OUT/img"; echo "Images : $OUT"; exit
fi
blender -b -P "$SCENE.py" -- "$MODE" "$OUT"
FPS=24; [ "$MODE" = draft ] && FPS=12
ffmpeg -loglevel error -y -framerate $FPS -i "$OUT/f_%04d.png" -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart -an "$OUT.mp4"
if [ "$MODE" = final ]; then
  NAME=animation-$SCENE
  cp "$OUT.mp4" "../$NAME.mp4"
  ffmpeg -loglevel error -y -framerate 24 -i "$OUT/f_%04d.png" -c:v libvpx-vp9 -b:v 0 -crf 36 -row-mt 1 -an "../$NAME.webm"
  ffmpeg -loglevel error -y -i "$OUT/f_0130.png" -q:v 4 "../$NAME.jpg"
  echo "Fichiers du site : animation/$NAME.{mp4,webm,jpg}"
fi
echo "Vidéo : $OUT.mp4"

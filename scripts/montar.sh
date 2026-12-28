#!/usr/bin/env bash
# Refaz o vídeo inteiro. Uso: scripts/montar.sh caminho/do/video_do_drone.mp4
set -euo pipefail
ORIG=$(realpath "$1"); cd "$(dirname "$0")/.."; mkdir -p w fonts
ln -sf "$ORIG" w/in.mp4
G=https://raw.githubusercontent.com/google/fonts/main/ofl
[ -f fonts/Anton-Regular.ttf ] || curl -sfL -o fonts/Anton-Regular.ttf $G/anton/Anton-Regular.ttf
[ -f fonts/Pacifico-Regular.ttf ] || curl -sfL -o fonts/Pacifico-Regular.ttf $G/pacifico/Pacifico-Regular.ttf
python3 scripts/track.py    # posição do barquinho
python3 scripts/music.py    # trilha original
python3 scripts/render.py   # cenas com textos
for i in $(seq -w 0 17); do echo "file 's$i.mp4'"; done > w/l.txt
ffmpeg -v error -y -f concat -safe 0 -i w/l.txt -c copy w/video.mp4
python3 scripts/mix.py      # narração + música -> w/guaruja_youtube_16x9.mp4
python3 scripts/thumb.py    # capa -> w/capa.jpg

#!/usr/bin/env bash
# Kullanım: make_video.sh <iş_klasörü> <çıktı.mp4> [--calm] [port]
# voice.sh çalışmış olmalı (vo/ dolu). Altyazı -> miks -> önizleme yok -> tam render -> ffmpeg birleştirme.
set -e
W=$(realpath "$1"); OUT=$(realpath -m "$2"); CALM=$3; PORT=${4:-8790}; S=$(dirname "$(realpath "$0")"); C=${KMS_CACHE:-$HOME/.cache/kmshorts}
python3 "$S/build_project.py" "$W" $CALM
cd "$W"; python3 captions.py >/dev/null; python3 audio.py | tail -1
ln -sfn "$C/fonts" fonts; [ -e node_modules ] || true
(python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 &) ; sleep 1
cp "$S/render.js" .
if [ -n "$PREVIEW" ]; then mkdir -p prev; PORT=$PORT node render.js preview $PREVIEW > render.log 2>&1; echo "önizleme: $W/prev"; exit 0; fi
PORT=$PORT node render.js full > render.log 2>&1
ffmpeg -v error -y -i video_noaudio.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "VİDEO: $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") sn)"

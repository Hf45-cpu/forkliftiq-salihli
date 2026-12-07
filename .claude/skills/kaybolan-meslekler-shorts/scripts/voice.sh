#!/usr/bin/env bash
# Kullanım: voice.sh <iş_klasörü> [normal|calm]   -> <iş>/vo/l0..l7.wav
set -e
W=$(realpath "$1"); MODE=${2:-normal}; S=$(dirname "$(realpath "$0")"); C=${KMS_CACHE:-$HOME/.cache/kmshorts}
. "$C/venv/bin/activate"; mkdir -p "$W/tts" "$W/vo"
N=$(python -c "import json;print(','.join(map(str,range(len(json.load(open('$W/narration.json')))))))")
if [ "$MODE" = calm ]; then EX=0.5; CF=0.5; PITCH=132; SPREAD=1.35; EQ="highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=450:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2,highshelf=f=6000:g=3,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=3dB"
else EX=1.3; CF=0.3; PITCH=138; SPREAD=2.0; EQ="highpass=f=70,equalizer=f=450:t=q:w=1:g=-2.5,equalizer=f=3500:t=q:w=1:g=3,highshelf=f=5500:g=5,acompressor=threshold=-20dB:ratio=3:attack=5:release=100:makeup=3dB"; fi
HF_HUB_OFFLINE=1 python "$S/gen_voice.py" "$W/narration.json" "$N" "$C/ref_tr_m.wav" "$W/tts" $EX $CF 2>/dev/null | grep -E "^BEST" | tee "$W/tts/whisper.txt"
for i in ${N//,/ }; do python "$S/shape.py" "$W/tts/n$i.wav" "$W/tts/s$i.wav" $PITCH $SPREAD 2>/dev/null; ffmpeg -v error -y -i "$W/tts/s$i.wav" -af "$EQ" "$W/tts/f$i.wav"; done
python - "$W" <<'PY'
import sys, librosa, soundfile as sf, numpy as np, glob
W=sys.argv[1]
for f in sorted(glob.glob(f"{W}/tts/f*.wav")):
    i=f.split('/f')[-1][:-4]; y,_=librosa.load(f, sr=44100); y,_=librosa.effects.trim(y, top_db=38)
    y=np.concatenate([np.zeros(1323), y, np.zeros(3528)]); sf.write(f"{W}/vo/l{i}.wav", (y/np.abs(y).max()*.9*32767).astype(np.int16), 44100)
PY
echo "ses tamam ($MODE). Whisper skorları: $W/tts/whisper.txt"

#!/usr/bin/env bash
# Tek seferlik kurulum: Chatterbox TTS + Whisper + WORLD, referans ses, fontlar. Önbellek: ~/.cache/kmshorts
set -e
C=${KMS_CACHE:-$HOME/.cache/kmshorts}; mkdir -p "$C"
[ -d "$C/venv" ] || python3 -m venv "$C/venv"
. "$C/venv/bin/activate"
python -c "import chatterbox, faster_whisper, pyworld" 2>/dev/null || pip install -q chatterbox-tts==0.1.7 faster-whisper pyworld "setuptools<81" scipy
[ -f "$C/ref_tr_m.wav" ] || { curl -sS -o "$C/tr_m.flac" https://storage.googleapis.com/chatterbox-demo-samples/mtl_prompts/tr_m.flac && ffmpeg -v error -y -i "$C/tr_m.flac" -ac 1 -ar 24000 "$C/ref_tr_m.wav"; }
mkdir -p "$C/fonts"; cp -n /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf /usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf "$C/fonts/" 2>/dev/null || true
HF_HUB_DISABLE_XET=1 python -c "from chatterbox.mtl_tts import ChatterboxMultilingualTTS as M; M.from_pretrained(device='cpu')" >/dev/null 2>&1
python -c "from faster_whisper import WhisperModel as W; W('small', device='cpu', compute_type='int8')" >/dev/null 2>&1
echo "kurulum tamam: $C"

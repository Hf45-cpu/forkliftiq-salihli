set -e
P=/tmp/claude-0/-home-user-forkliftiq-salihli/2dc5a21c-e011-5b01-b859-14ffbfbdb788/scratchpad/p11; cd $P
. ../tts/venv/bin/activate; SH=/home/user/forkliftiq-salihli/.claude/skills/kaybolan-meslekler-shorts/scripts/shape.py
EQ="highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=450:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2,highshelf=f=6000:g=3,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=3dB"
for f in tts/n*.wav; do i=$(basename $f .wav | tr -d n); [ tts/f$i.wav -nt $f ] && continue; python $SH $f tts/s$i.wav 132 1.5 2>/dev/null; ffmpeg -v error -y -i tts/s$i.wav -af "$EQ" tts/f$i.wav; done
python - <<'PY'
import librosa, soundfile as sf, numpy as np, glob
for f in glob.glob('tts/f*.wav'):
    i=f.split('/f')[-1][:-4]; y,_=librosa.load(f,sr=44100); y,_=librosa.effects.trim(y,top_db=38)
    y=np.concatenate([np.zeros(1323),y,np.zeros(2646)]); sf.write(f'vo/l{i}.wav',(y/np.abs(y).max()*.9*32767).astype(np.int16),44100)
PY
python audio.py && python captions.py

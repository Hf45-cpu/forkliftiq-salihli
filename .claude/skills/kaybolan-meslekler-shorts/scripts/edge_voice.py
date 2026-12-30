import asyncio, json, sys, edge_tts, subprocess, numpy as np, soundfile as sf
D = sys.argv[1]; V = sys.argv[2] if len(sys.argv) > 2 else 'tr-TR-AhmetNeural'
L = json.load(open(f'{D}/narration.json')); words = []
async def one(i, t):
    c = edge_tts.Communicate(t, V, rate='+6%', pitch='-4Hz', proxy=__import__('os').environ.get('HTTPS_PROXY'), boundary='WordBoundary')
    mp3 = b''; wb = []
    async for ch in c.stream():
        if ch['type'] == 'audio': mp3 += ch['data']
        elif ch['type'] == 'WordBoundary': wb.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    open(f'{D}/tts/e{i}.mp3', 'wb').write(mp3); return wb
for i, l in enumerate(L):
    wb = asyncio.run(one(i, l['text']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/tts/e{i}.mp3', '-af', 'highpass=f=60,equalizer=f=150:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120:makeup=2dB', '-ar', '44100', '-ac', '1', f'{D}/tts/g{i}.wav'], check=True)
    y, _ = sf.read(f'{D}/tts/g{i}.wav'); nz = np.where(np.abs(y) > .01)[0]; a = max(0, nz[0] - 400); y = y[a:nz[-1] + 2000]
    pre = 1323 / 44100 - a / 44100
    y = np.concatenate([np.zeros(1323), y, np.zeros(3528)]); sf.write(f'{D}/vo/l{i}.wav', (y / np.abs(y).max() * .9 * 32767).astype(np.int16), 44100)
    words.append([(s + pre, e + pre, w) for s, e, w in wb])
json.dump(words, open(f'{D}/words.json', 'w'), ensure_ascii=False); print('ok', [round(len(sf.read(f"{D}/vo/l{i}.wav")[0]) / 44100, 2) for i in range(len(L))])

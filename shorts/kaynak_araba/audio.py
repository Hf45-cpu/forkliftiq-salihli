import json, numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, lfilter
D = '/tmp/claude-0/s/947538453811/scratchpad/car'; SR = 44100
T = json.load(open(f'{D}/timing.json')); t0, dur, TOTAL = T['t0'], T['dur'], T['total']
N = int(TOTAL * SR); vo = np.zeros(N); mus = np.zeros(N); sfx = np.zeros(N)
for i, t in enumerate(t0):
    y, _ = sf.read(f'{D}/vo/l{i}.wav'); s = int(t * SR); vo[s:s + len(y)] += y[:N - s]
rng = np.random.default_rng(1); tt = np.arange(N) / SR
lp = lambda x, f: lfilter(*butter(2, f / (SR / 2)), x); hp = lambda x, f: lfilter(*butter(2, f / (SR / 2), 'high'), x)
def env(n, a, r): e = np.ones(n); a = int(a * SR); r = int(r * SR); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r); return e
def put(buf, t, x, g=1.): s = int(t * SR); x = x[:max(0, N - s)]; buf[s:s + len(x)] += x * g
# müzik: 96 bpm sinematik nabız (Am - F - C - G)
bpm = 96; beat = 60 / bpm; prog = [110, 87.31, 130.81, 98]
for b in range(int(TOTAL / beat)):
    t = b * beat; root = prog[(b // 8) % 4]; n = int(beat * SR); x = np.arange(n) / SR
    k = np.sin(2 * np.pi * (50 + 80 * np.exp(-x * 30)) * x) * np.exp(-x * 9); put(mus, t, k, .9)  # davul
    if b % 2: put(mus, t, hp(rng.standard_normal(int(.12 * SR)), 5000) * np.exp(-np.arange(int(.12 * SR)) / SR * 40), .12)
    bass = np.sin(2 * np.pi * root / 2 * x) * np.exp(-x * 2.5); put(mus, t, bass, .35)
    if b % 8 == 0:  # pad
        n2 = int(beat * 8 * SR); x2 = np.arange(n2) / SR
        pad = sum(np.sin(2 * np.pi * root * m * x2 + np.sin(x2 * 3) * .3) for m in (1, 1.5, 2, 2.52)) * env(n2, 1, 1.5) / 4
        put(mus, t, lp(pad, 1800), .18)
# sfx
def whoosh(d=.45): n = int(d * SR); x = rng.standard_normal(n); e = np.sin(np.linspace(0, np.pi, n)) ** 2; return lp(hp(x, 300), 3500) * e
L = lambda i, f=0.: t0[i] + dur[i] * f
for t in [L(1), L(2), L(3), L(4), L(5), L(6), L(6, .52), L(7)]: put(sfx, t - .15, whoosh(), .5)
n = int(4.5 * SR); put(sfx, 0, hp(rng.standard_normal(n), 2500) * env(n, .3, 1.5), .08)           # buhar
ct = L(1, .72); n = int(1.6 * SR); x = np.arange(n) / SR                                          # çarpma
put(sfx, ct, (lp(rng.standard_normal(n), 900) * np.exp(-x * 4) + np.sin(2 * np.pi * 45 * x) * np.exp(-x * 5)), 1.0)
for i in (2, 3):  # eski motor pıtpıt
    n = int(dur[i] * SR); x = np.arange(n) / SR; pulse = (np.sin(2 * np.pi * 9 * x) > .7).astype(float)
    put(sfx, L(i), lp(rng.standard_normal(n) * pulse, 400) * env(n, .3, .5), .35)
n = int(dur[6] * .52 * SR); x = np.arange(n) / SR                                                 # elektrik vınlama
put(sfx, L(6), np.sin(2 * np.pi * (300 + 500 * x / x[-1]) * x) * env(n, .5, .5) * .5 + lp(rng.standard_normal(n), 600) * .3, .12)
put(sfx, L(7) + .2, np.sin(2 * np.pi * 1320 * np.arange(int(.25 * SR)) / SR) * np.exp(-np.arange(int(.25 * SR)) / SR * 12), .25)  # abone ding
# ducking
venv = np.convolve(np.abs(vo), np.ones(2205) / 2205, 'same'); duck = np.where(venv > .02, .35, 1.0)
duck = np.convolve(duck, np.ones(8820) / 8820, 'same')
mus = mus / np.abs(mus).max() * .32 * duck
mix = vo * 1.0 + mus + sfx * .55; mix *= env(N, .05, .8)
sf.write(f'{D}/mix_raw.wav', mix / np.abs(mix).max() * .9, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', f'{D}/mix.wav'], check=True)
print('audio ok', TOTAL)

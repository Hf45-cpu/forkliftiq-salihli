# 1453 Topçu — zaman çizelgesi, müzik (hicaz), efektler, miks
import json, subprocess, numpy as np, os
from scipy.io import wavfile
from scipy import signal
SR = 44100; OUT = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1453)
L = json.load(open(f"{OUT}/narration.json")); NCH = max(l["ch"] for l in L) + 1
lines = []
for i in range(len(L)):
    _, d = wavfile.read(f"{OUT}/vo/l{i}.wav"); lines.append(d.astype(np.float32) / 32768.0)
durs = [len(l) / SR for l in lines]
CARD = 2.6          # bölüm başlık kartı
GAP = 0.32          # cümle arası
starts, cs = [], []
t = 0.6
for i, l in enumerate(L):
    if i == 0 or L[i - 1]["ch"] != l["ch"]:
        if i: t += 0.9
        cs.append(t); t += CARD if l["ch"] not in (0,) else 1.2
    starts.append(t); t += durs[i] + GAP
TOTAL = round(t + 3.0, 2); N = int(TOTAL * SR)
idx = {}
for i, l in enumerate(L): idx.setdefault(l["ch"], []).append(i)
json.dump({"starts": starts, "durs": durs, "chap": cs, "idx": [idx[c] for c in range(NCH)], "card": CARD, "total": TOTAL}, open(f"{OUT}/timeline.json", "w"))
print("total", TOTAL, "chap", [round(c, 1) for c in cs])
def S(c, k): return starts[idx[c][k]]
def tN(t): return int(t * SR)

vo = np.zeros(N, np.float32)
for i, l in enumerate(lines): vo[tN(starts[i]):tN(starts[i]) + len(l)] += l
wavfile.write(f"{OUT}/vo_raw.wav", SR, vo)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/vo_raw.wav", "-af",
    "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=3dB,aecho=0.8:0.6:45|80:0.10|0.06",
    f"{OUT}/vo_fx.wav"], check=True)
_, vo = wavfile.read(f"{OUT}/vo_fx.wav"); vo = vo.astype(np.float32)
if vo.ndim > 1: vo = vo.mean(1)
if np.abs(vo).max() > 2: vo /= 32768.0
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]

def noise(n): return rng.standard_normal(n).astype(np.float32)
def lp(x, fc, o=2): b, a = signal.butter(o, min(fc, SR/2*.95)/(SR/2), "low"); return signal.lfilter(b, a, x)
def hp(x, fc, o=2): b, a = signal.butter(o, fc/(SR/2), "high"); return signal.lfilter(b, a, x)
def bp(x, lo, hi, o=2): b, a = signal.butter(o, [lo/(SR/2), min(hi, SR/2*.95)/(SR/2)], "band"); return signal.lfilter(b, a, x)
def add(buf, x, t, g=1.0):
    a = tN(t)
    if a >= len(buf): return
    if a < 0: x = x[-a:]; a = 0
    x = x[:len(buf) - a]
    if buf.ndim == 2 and x.ndim == 1: x = np.stack([x, x], 1)
    buf[a:a+len(x)] += g * x
def pan(x, p): return np.stack([x*np.sqrt((1-p)/2), x*np.sqrt((1+p)/2)], 1)
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def fade(n, a, r): e = np.ones(n); a = min(int(a*SR), n//2); r = min(int(r*SR), n//2); e[:a] = np.linspace(0, 1, a); e[n-r:] = np.linspace(1, 0, r); return e

# ---------- müzik ----------
# bölüm ruh hali: (yoğunluk 0-1, perküsyon, karanlık)
MOOD = {0: (.6, 1, 1), 1: (.35, 0, 0), 2: (.4, 1, 0), 3: (.7, 2, 0), 4: (.6, 1, 0), 5: (.65, 1, 0), 6: (.6, 1, 1), 7: (.4, 0, 1), 8: (1., 2, 1), 9: (.35, 0, 0), 10: (.5, 0, 0)}
music = np.zeros((N, 2), np.float32)
HIC = [62, 63, 66, 67, 69, 70, 72, 74]   # D hicaz
bounds = cs + [TOTAL]
for c in range(NCH):
    a, b = bounds[c], bounds[c + 1] + .6; n = tN(b) - tN(a); x = np.arange(n) / SR
    inten, perc, dark = MOOD[c]
    root = 38 if dark else 50 - 12
    dr = sum(np.sin(2*np.pi*mtof(root + iv)*x*(1+.0015*k)) * g for k, (iv, g) in enumerate([(0, .5), (7, .25), (12, .18)]))
    dr = lp(dr + .3*lp(noise(n), 300), 900) * (.55 + .2*np.sin(2*np.pi*x/9)) * fade(n, 1.5, 1.5)
    add(music, np.stack([dr, np.roll(dr, 400)], 1), a, .16)
    # ney benzeri melodi
    tt = 1.5; note = 4
    while tt < (b - a) - 2:
        dur = rng.choice([.8, 1.2, 1.6, 2.4]); note = int(np.clip(note + rng.choice([-2, -1, -1, 0, 1, 1, 2]), 0, 7))
        f = mtof(HIC[note] - (12 if dark else 0)); m = int(dur*SR); xm = np.arange(m)/SR
        vib = 1 + .006*np.sin(2*np.pi*5.2*xm)*np.clip(xm/.4, 0, 1)
        ph = 2*np.pi*np.cumsum(f*vib)/SR
        v = (np.sin(ph) + .25*np.sin(2*ph) + .08*np.sin(3*ph)) + .25*bp(noise(m), f*.8, f*3)
        v *= np.sin(np.pi*np.clip(xm/dur, 0, 1))**1.5
        add(music, pan(v.astype(np.float32), rng.uniform(-.3, .3)), a + tt, .05*(.6 + inten*.6))
        tt += dur + (rng.choice([0, 0, .4, 1.5]) if inten < .6 else rng.choice([0, 0, .3]))
    # perküsyon: davul (düm) + kudüm (tek)
    if perc:
        bpm = 84 if perc == 1 else 100; beat = 60/bpm
        k = 0; tt = 0.0
        while tt < b - a - .5:
            pos = k % 8
            if pos in (0, 3, 6) or (perc == 2 and pos == 4):
                m = int(.6*SR); xm = np.arange(m)/SR; fq = 55 + 60*np.exp(-xm*25)
                d = np.sin(2*np.pi*np.cumsum(fq)/SR)*np.exp(-xm*6) + lp(noise(m), 800)*np.exp(-xm*30)*.4
                add(music, pan(d, 0), a + tt, .42*inten*(1 if pos == 0 else .7))
            if pos in (2, 5, 7) or perc == 2:
                m = int(.15*SR); xm = np.arange(m)/SR
                add(music, pan(bp(noise(m), 900, 4000)*np.exp(-xm*45), .35), a + tt, .12*inten)
            k += 1; tt += beat / 2
music = np.tanh(music * 1.5) / 1.5

# ---------- efektler ----------
sfx = np.zeros((N, 2), np.float32)
def boom(g=1.0, long=2.5):
    n = int(long*SR); x = np.arange(n)/SR; f = 28 + 90*np.exp(-x*12)
    low = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*2.2)
    crack = hp(noise(n), 900)*np.exp(-x*22)
    rumble = lp(noise(n), 220)*np.exp(-x*1.4)*1.4
    return ((low*1.1 + crack*.6 + rumble)*g).astype(np.float32)
def crumble(d=2.0):
    n = int(d*SR); out = lp(noise(n), 1500)*np.exp(-np.arange(n)/SR*1.8)*.4
    for _ in range(40):
        p = int(rng.random()*n*.8); m = int(.05*SR); xm = np.arange(m)/SR
        seg = bp(noise(m), 600, 3500)*np.exp(-xm*60)*rng.uniform(.3, 1); out[p:p+m] += seg[:len(out[p:p+m])]
    return out.astype(np.float32)
def whoosh(d=.7):
    n = int(d*SR); x = np.arange(n)/SR; out = np.zeros(n); nz = noise(n)
    for i in range(0, n, 1024):
        f = 300 + 5000*(i/n); out[i:i+1024] = bp(nz[i:i+1024], f*.6, f*1.6)
    return (out*np.sin(np.pi*x/d)**2*.6).astype(np.float32)
def hit():
    n = int(2.5*SR); x = np.arange(n)/SR
    return (np.sin(2*np.pi*45*x)*np.exp(-x*2.5) + lp(noise(n), 3000)*np.exp(-x*7)*.3 + np.sin(2*np.pi*90*x)*np.exp(-x*4)*.3).astype(np.float32)
def bed(kind, d):
    n = int(d*SR); x = np.arange(n)/SR; nz = noise(n)
    if kind == 'wind': v = bp(nz, 200, 1200)*(.5 + .5*np.sin(2*np.pi*x/5.3)**2)*.35
    elif kind == 'sea': v = lp(nz, 900)*(.35 + .65*np.sin(2*np.pi*x/6.1)**4)*.5
    elif kind == 'fire':
        v = lp(nz, 500)*.15
        for _ in range(int(d*9)):
            p = int(rng.random()*(n-500)); v[p:p+300] += hp(noise(300), 2000)*np.exp(-np.arange(300)/40)*rng.uniform(.2, .8)
    elif kind == 'crowd': v = sum(bp(noise(n), 300+120*k, 900+200*k)*(.5+.5*np.sin(2*np.pi*x*(.2+.07*k)+k)) for k in range(5))*.18
    elif kind == 'dig':
        v = lp(nz, 300)*.1
        for k in np.arange(.3, d, .9): p = int(k*SR); m = int(.12*SR); v[p:p+m] += (bp(noise(m), 300, 2500)*np.exp(-np.arange(m)/SR*40))[:len(v[p:p+m])]*.8
    elif kind == 'creak':
        v = lp(nz, 400)*.1
        for k in np.arange(.5, d, 1.7):
            p = int(k*SR); m = int(.6*SR); xm = np.arange(m)/SR; f = 180 + 60*np.sin(xm*9)
            v[p:p+m] += (np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.15*np.sin(np.pi*xm/.6))[:len(v[p:p+m])]
    return (v*fade(n, .8, .8)).astype(np.float32)
def horns(d=2.5):
    n = int(d*SR); x = np.arange(n)/SR; v = np.zeros(n)
    for m_ in (50, 57, 62):
        f = mtof(m_); v += lp(2*((f*x) % 1) - 1, 1800)*.3
    return (v*fade(n, .15, .6)).astype(np.float32)
def clink():
    n = int(.6*SR); x = np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*x)*np.exp(-x*d)*g for f, d, g in [(2100, 9, .4), (3400, 14, .25), (5200, 20, .15)]).astype(np.float32)
def click(): n = int(.03*SR); x = np.arange(n)/SR; return (bp(noise(n), 1500, 7000)*np.exp(-x*300)).astype(np.float32)

for c, a in enumerate(cs):
    add(sfx, pan(whoosh(.8), 0), a - .3, .55)
    if c: add(sfx, pan(hit(), 0), a + .45, .55)
def CE(c): return bounds[c + 1]
# ortam yatakları
for c, kind, g in [(1, 'fire', .5), (2, 'wind', .6), (3, 'wind', .35), (5, 'sea', .7), (6, 'creak', .6), (7, 'dig', .5), (8, 'crowd', .35), (9, 'wind', .3)]:
    add(sfx, pan(bed(kind, CE(c) - cs[c]), 0), cs[c], g)
# 0 giriş: uzak top atışları
for k, tt in enumerate([S(0, 0) + 1.5, S(0, 2) + .3, S(0, 3) + 1.4]): add(sfx, pan(boom(.9 if k == 2 else .45), (-.4, .4, 0)[k]), tt, 1)
add(sfx, pan(whoosh(1.4)[::-1].copy(), 0), S(0, 6) + .6, .8)
# 1 Edirne
for k in range(10): add(sfx, pan(clink(), rng.uniform(-.5, .5)), S(1, 7) + k*.55, .25)
add(sfx, pan(boom(1.2, 3.5), 0), S(1, 10) + 1.4, 1)
add(sfx, pan(whoosh(1.2), .5), S(1, 11) + .2, .6); add(sfx, pan(boom(.5), .6), S(1, 11) + 1.6, .7)
# 3 surlar: mehter boruları
add(sfx, pan(horns(3), 0), S(3, 7) + .2, .3)
# 4 topçunun günü
add(sfx, pan(boom(1.3, 3.5), 0), S(4, 5) + .5, 1); add(sfx, pan(crumble(2.5), .3), S(4, 6) + .2, .9)
for k in range(5): add(sfx, pan(clink(), -.3), S(4, 8) + .5 + k*.7, .12)
# 5 deniz: çatışma + sevinç
for k in range(6): add(sfx, pan(boom(.35, 1.5), rng.uniform(-.7, .7)), S(5, 2) + k*1.3, .6)
add(sfx, pan(bed('crowd', 4), 0), S(5, 5), .9)
# 6 karadan gemiler: top atışları (dikkat dağıtma)
for k in range(5): add(sfx, pan(boom(.6, 2), rng.uniform(-.6, .6)), S(6, 4) + .6 + k*1.6, .8)
# 7 ay tutulması: alçak uğultu
n = int(10*SR); xx = np.arange(n)/SR; add(sfx, pan((np.sin(2*np.pi*55*xx)*.2 + lp(noise(n), 200)*.3)*fade(n, 2, 3), 0), S(7, 5), .6)
# 8 son saldırı
add(sfx, pan(horns(3.5), 0), S(8, 2) + .4, .5)
for k in range(10): add(sfx, pan(boom(.7, 2), rng.uniform(-.7, .7)), S(8, 3) + k*1.5, .75)
add(sfx, pan(crumble(3), 0), S(8, 8) - .3, .7); add(sfx, pan(hit(), 0), S(8, 12) + 2.1, .8)
# final: abone tıklaması + zil
PRESS = S(10, 2) + 3.0
add(sfx, pan(click(), 0), PRESS, 1.2)
for k, f in enumerate([1568, 2093]):
    m = int(1.5*SR); xm = np.arange(m)/SR; add(sfx, pan(np.sin(2*np.pi*f*xm)*np.exp(-xm*2.2)*.12, .25), PRESS + .45 + k*.18)

# ---------- miks ----------
envv = np.abs(vo); a1 = np.exp(-1/(.03*SR)); envv = signal.lfilter([1-a1], [1, -a1], envv); envv /= envv.max() + 1e-9
duck = 1 - .62*np.clip(envv*4, 0, 1); a2 = np.exp(-1/(.25*SR)); duck = signal.lfilter([1-a2], [1, -a2], duck)
MG = .5
mix = music*duck[:, None]*MG + sfx*.7 + np.stack([vo, vo], 1)*1.25
fo = int(2*SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= np.abs(mix).max()*1.05
wavfile.write(f"{OUT}/mix_pre.wav", SR, (mix*32767).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/mix_pre.wav", "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
m_rms = np.sqrt(np.mean((music[:, 0]*duck*MG)[np.abs(vo) > .05]**2)); v_rms = np.sqrt(np.mean((vo*1.25)[np.abs(vo) > .05]**2))
json.dump({"press": PRESS}, open(f"{OUT}/extra.json", "w"))
print("ok", TOTAL, "music-vs-voice dB:", round(20*np.log10(m_rms/v_rms), 1))

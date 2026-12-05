import json, os, re, numpy as np
from scipy.io import wavfile
OUT = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(f"{OUT}/narration.json")); TL = json.load(open(f"{OUT}/timeline.json"))
MAXC = 40
def chunks(cap):
    words = []; hl = False
    for w in cap.split():
        s = w.count('*'); core = w.replace('*', '')
        on = hl or w.startswith('*'); words.append((core, on))
        if s % 2: hl = not hl
    out, cur = [], []
    for w in words:
        if cur and len(' '.join(c for c, _ in cur + [w])) > MAXC: out.append(cur); cur = []
        cur.append(w)
        if w[0][-1] in '.?!' and len(' '.join(c for c, _ in cur)) > 14: out.append(cur); cur = []
    if cur: out.append(cur)
    if len(out) > 1 and len(out[-1]) == 1: last = out.pop(); out[-1] += last
    return [' '.join(f"*{c}*" if h else c for c, h in ch).replace('* *', ' ') for ch in out]
res = []
for i, l in enumerate(L):
    CH = chunks(l["cap"]); st = TL["starts"][i]
    sr, d = wavfile.read(f"{OUT}/vo/l{i}.wav"); d = d.astype(float) / 32768
    hop = int(sr * .01); e = np.array([np.sqrt(np.mean(d[k:k+hop]**2)) for k in range(0, len(d) - hop, hop)])
    sil = e < max(e.max() * .06, 1e-3); runs = []; k = 0
    while k < len(sil):
        if sil[k]:
            j = k
            while j < len(sil) and sil[j]: j += 1
            if j - k >= 9 and k > 0 and j < len(sil): runs.append((k + j) / 2 * .01)
            k = j
        else: k += 1
    sp = np.where(~sil)[0]; a, b = sp[0] * .01, sp[-1] * .01
    w = [len(c.replace('*', '')) + 4 for c in CH]; cum = np.cumsum(w) / sum(w); bnd = [a]; used = set()
    for c in cum[:-1]:
        est = a + (b - a) * c
        cand = [(abs(m - est), j, m) for j, m in enumerate(runs) if j not in used and abs(m - est) < .5]
        if cand: _, j, m = min(cand); used.add(j); est = m
        bnd.append(max(est, bnd[-1] + .3))
    bnd.append(b + .3)
    for j, c in enumerate(CH): res.append({"t0": round(st + bnd[j], 3), "t1": round(st + bnd[j + 1], 3), "text": c, "line": i, "ch": l["ch"]})
json.dump(res, open(f"{OUT}/captions.json", "w"), ensure_ascii=False)
print(len(res), "altyazı")

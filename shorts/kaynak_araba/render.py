# Gerçekçi görsellerden hareketli Shorts: python render.py out.mp4
import json, math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, FPS = 1080, 1920, 30
D = '/tmp/claude-0/s/947538453811/scratchpad/car'
FONT = '/root/.cache/kmshorts/fonts/Anton-Regular.ttf'
F_CAP, F_YEAR, F_SM = ImageFont.truetype(FONT, 66), ImageFont.truetype(FONT, 150), ImageFont.truetype(FONT, 54)
lines = json.load(open(f'{D}/narration.json'))
GAP = .3
dur = []
for i in range(len(lines)):
    try:
        with wave.open(f'{D}/vo/l{i}.wav') as w: dur.append(w.getnframes() / w.getframerate())
    except FileNotFoundError: dur.append(len(lines[i]['text']) * .072)
t0 = np.cumsum([0] + [d + GAP for d in dur])[:-1]; TOTAL = t0[-1] + dur[-1] + 1.2
json.dump(dict(t0=list(map(float, t0)), dur=dur, total=TOTAL), open(f'{D}/timing.json', 'w'))
# sahneler: (görsel, başlangıç, mod, yön, yıl)  mod: side=yan hareket, front=yaklaşan, crash, still
L = lambda i, f=0.: float(t0[i] + dur[i] * f)
crash_t = L(1, .72)
SC = [(1, 0, 'front', 1, None), (1, L(1), 'side', -1, '1769'), (2, crash_t, 'crash', 1, None), (3, L(2), 'side', 1, '1886'),
      (4, L(3), 'front', 1, '1888'), (5, L(4), 'line', 1, '1908'), (6, L(5), 'front', 1, '1961'), (7, L(6), 'front', 1, 'BUGÜN'),
      (8, L(6, .52), 'side', 1, '2125?'), (8, L(7), 'end', 1, None)]
IM = {k: np.asarray(Image.open(f'{D}/img/{k}.jpg').convert('RGB').resize((1215, 2160), Image.LANCZOS)) for k in range(1, 9)}
IMG = {k: Image.fromarray(v) for k, v in IM.items()}
rng = np.random.default_rng(3)
STREAKS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(80, 380), rng.uniform(1.5, 4), rng.uniform(.6, 1.6)) for _ in range(45)]
PART = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(6, 28), rng.uniform(.3, 1)) for _ in range(40)]

def cam(img, s, cx, cy, ang=0.):  # s: ölçek (>1 yakın), cx,cy merkez (görsel koordinatı oranı)
    iw, ih = img.size; vw, vh = iw / s * (W / iw) * (iw / W), ih / s
    vw = W * (ih / H) / s; vh = ih / s
    x0 = min(max(cx * iw - vw / 2, 0), iw - vw); y0 = min(max(cy * ih - vh / 2, 0), ih - vh)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + vw, y0 + vh), Image.BILINEAR)

def streaks(fr, t, dirx, alpha=.5, region=(0, H)):
    d = ImageDraw.Draw(fr, 'RGBA')
    for x, y, ln, th, sp in STREAKS:
        if not region[0] <= y <= region[1]: continue
        xx = (x - dirx * t * 2200 * sp) % (W + 400) - 200
        d.line([(xx, y), (xx + ln * dirx, y)], fill=(255, 255, 255, int(70 * alpha)), width=int(th))

def radial(fr, t, k=1.):
    d = ImageDraw.Draw(fr, 'RGBA'); cx, cy = W / 2, H * .55
    for i, (x, y, ln, th, sp) in enumerate(STREAKS):
        a = i / len(STREAKS) * 2 * math.pi; r0 = ((t * 900 * sp + x) % 900) + 380
        if abs(math.sin(a)) < .25 and False: continue
        p1 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 1.5); p2 = (cx + math.cos(a) * (r0 + ln), cy + math.sin(a) * (r0 + ln) * 1.5)
        d.line([p1, p2], fill=(255, 255, 255, int(55 * k)), width=int(th))

def dust(fr, t, col=(225, 200, 160), up=False, k=1.):
    d = ImageDraw.Draw(fr, 'RGBA')
    for x, y, r, a in PART:
        if up: px, py = (x * W + math.sin(t * 2 + y * 9) * 40), H - ((y * H + t * 260) % H)
        else: px, py = W - ((x * W + t * 700) % W), H * .72 + y * H * .28
        d.ellipse([px - r, py - r, px + r, py + r], fill=(*col, int(40 * a * k)))

def text_c(d, y, s, font, fill, stroke=8, sc=(0, 0, 0)):
    w = d.textlength(s, font=font); d.text(((W - w) / 2, y), s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc)

def chunks(text):
    ws = text.split(); out = []; cur = []
    for w in ws:
        cur.append(w)
        if len(' '.join(cur)) > 15 or w[-1] in '.,!?': out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out
WORDS = json.load(open(f'{D}/words.json'))
REPL = [('yedi yüz altmış dokuz.', None), ('bin yedi yüz altmış dokuz.', '1769.'), ('bin sekiz yüz seksen altıda', "1886'da"), ('bin dokuz yüz sekizde', "1908'de"),
        ('bin dokuz yüz altmış birde', "1961'de"), ('dört kilometre', '4 KM'), ('yüz kilometreden', "100 KM'den"), ('yüz otuz günde', '130 günde'), ('yüz yıl', '100 yıl')]
norm = lambda w: w.lower().replace('İ', 'i').strip('.,!?')
CAPS = []
for i, wl in enumerate(WORDS):
    sh = 0.03 + 1323 / 44100 * 0 - (wl[0][0] if wl else 0) + 0.03
    toks = [[t0[i] + s_ + sh, t0[i] + e_ + sh, w] for s_, e_, w in wl]
    ow = lines[i]['text'].split()
    if len(ow) == len(toks):
        for tk, o in zip(toks, ow): tk[2] = o
    else: print('UYARI kelime sayısı', i, len(ow), len(toks))
    for ph, rp in REPL:
        if not rp: continue
        p = ph.split(); n = len(p); j = 0
        while j + n <= len(toks):
            if [norm(x[2]) for x in toks[j:j + n]] == [norm(x) for x in p]:
                toks[j:j + n] = [[toks[j][0], toks[j + n - 1][1], rp + ('' if rp[-1] in '.,' else toks[j + n - 1][2][len(toks[j + n - 1][2].rstrip('.,!?')):])]]
            j += 1
    g = []
    for k_, tk in enumerate(toks):
        g.append(tk)
        if len(g) == 3 or len(' '.join(x[2] for x in g)) > 13 or tk[2][-1] in '.,!?' or k_ == len(toks) - 1:
            CAPS.append(g); g = []
for k_ in range(len(CAPS)):
    nxt = CAPS[k_ + 1][0][0] if k_ + 1 < len(CAPS) else 1e9
    CAPS[k_][-1][1] = min(max(CAPS[k_][-1][1], CAPS[k_][-1][1] + .25), nxt)
FC = ImageFont.truetype(FONT, 104); FC2 = ImageFont.truetype(FONT, 116)
up = lambda w: w.replace('i', 'İ').replace('ı', 'I').upper()

def caption(fr, t):
    d = ImageDraw.Draw(fr)
    for g in CAPS:
        if g[0][0] - .05 <= t < g[-1][1]:
            pop = min(1, (t - g[0][0] + .05) / .1); sp = 26
            ws = [(up(w), (255, 214, 0) if s_ <= t < e_ + .05 or (t >= e_ and w is g[-1][2]) and False else (255, 255, 255), s_ <= t) for s_, e_, w in g]
            cur = max([k for k, (s_, e_, w) in enumerate(g) if s_ <= t] or [0])
            widths = [d.textlength(w, font=FC2 if k == cur else FC) for k, (w, c, _) in enumerate(ws)]
            x = (W - sum(widths) - sp * (len(ws) - 1)) / 2; y = H * .68 + (1 - pop) * 30
            for k, (w, c, _) in enumerate(ws):
                f = FC2 if k == cur else FC; col = (255, 214, 0) if k == cur else (255, 255, 255)
                d.text((x, y - (8 if k == cur else 0)), w, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0)); x += widths[k] + sp
            break

def year(fr, t, s, ts):
    if not s: return
    e = t - ts
    if e < 0 or e > 2.6: return
    k = min(1, e / .18) * min(1, (2.6 - e) / .3)
    ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
    sc = 1 + (1 - min(1, e / .18)) * .4
    f = ImageFont.truetype(FONT, int(200 * sc)); w = d.textlength(s, font=f)
    d.text(((W - w) / 2, 250), s, font=f, fill=(255, 214, 0, int(255 * k)), stroke_width=10, stroke_fill=(0, 0, 0, int(255 * k)))
    fr.alpha_composite(ov)

def grade(a, t):  # film tanesi + vinyet
    n = rng.integers(-9, 9, (H // 4, W // 4, 1), dtype=np.int16).repeat(4, 0).repeat(4, 1)
    return np.clip(a.astype(np.int16) + n, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .55 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)).clip(.35, 1)[..., None].astype(np.float32)

def frame(t):
    si = max(i for i, s in enumerate(SC) if s[1] <= t); k, ts, mode, dr, yr = SC[si]
    te = SC[si + 1][1] if si + 1 < len(SC) else TOTAL; u = (t - ts) / max(.01, te - ts); e = t - ts
    img = IMG[k]; shake = (0, 0)
    vib = math.sin(t * 55) * .0012 + math.sin(t * 31) * .0008
    if mode == 'front': s = 1.05 + u * .22; cx, cy = .5, .55 + vib
    elif mode == 'side': s = 1.18 + u * .06; cx = .5 - dr * .07 + dr * u * .14; cy = .52 + vib
    elif mode == 'crash':
        a = math.exp(-e * 4); s = 1.12 + .1 * min(1, e * 3); cx = .58 + math.sin(e * 70) * .02 * a; cy = .5 + math.cos(e * 63) * .018 * a
    elif mode == 'line': s = 1.08 + u * .12; cx = .35 + u * .25; cy = .55
    else: s = 1.05 + u * .08; cx, cy = .5, .5
    fr = cam(img, s, cx, cy).convert('RGBA')
    # hareket: yan sahnelerde yatay hız çizgileri, yaklaşanlarda radyal çizgiler
    if mode == 'side': streaks(fr, t, -dr, .7, (H * .82, H * .98))
    if mode in ('front',) and k in (4, 6, 7): radial(fr, t, 1.0 if k == 7 else .7)
    if False: dust(fr, t, (230, 205, 165) if k != 1 else (245, 245, 245), up=(k == 1), k=1.2)
    if False: dust(fr, t, (255, 220, 160), up=True, k=.8)
    if mode == 'crash' and e < .12: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(220 * (1 - e / .12)))))
    # sahne geçişi: hızlı kaydırma (whip) ilk 0.22 sn
    if e < .22 and si > 0 and mode != 'crash':
        pk = SC[si - 1]; prev = cam(IMG[pk[0]], 1.2, .5, .5).convert('RGBA'); q = e / .22
        off = int((1 - q) ** 2 * W); a = np.asarray(fr); b = np.asarray(prev)
        comb = np.concatenate([b[:, W - off:] if off else b[:, :0], a[:, :W - off]], 1) if off else a
        fr = Image.fromarray(comb).filter(ImageFilter.BoxBlur(int(18 * (1 - q)))) if off > 4 else Image.fromarray(comb)
    year(fr, t, yr, ts)
    if mode == 'end':
        d = ImageDraw.Draw(fr, 'RGBA'); p = min(1, e / .35); bw, bh = 640, 150; y = H * .42
        bounce = 1 + .06 * math.sin(e * 7) * math.exp(-e)
        x0 = (W - bw * bounce) / 2; d.rounded_rectangle([x0, y, x0 + bw * bounce, y + bh * bounce], 40, fill=(220, 0, 0, int(240 * p)))
        text_c(d, y + 38, 'ABONE OL', ImageFont.truetype(FONT, 92), (255, 255, 255), 0)
        if e > 1.3: text_c(d, y + 200, '🔔 bildirimleri aç'.replace('🔔 ', ''), F_SM, (255, 255, 255), 6)
    caption(fr, t)
    a = np.asarray(fr.convert('RGB')).astype(np.float32) * VIG
    fade = min(1, t / .25, (TOTAL - t) / .5)
    return grade((a * fade).astype(np.uint8), t)

if __name__ == '__main__':
    out = sys.argv[1]; a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, TOTAL)
    if out.endswith('.jpg'):
        Image.fromarray(frame(a)).save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(a * FPS), int(b * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, TOTAL)

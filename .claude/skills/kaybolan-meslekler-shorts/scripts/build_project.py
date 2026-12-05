# Kullanım: python build_project.py <iş_klasörü> [--calm]
# Girdi: narration.json, cfg.json (hook, bubble, chaps, chunks), scenes.js (sahne 0-5), sfx.py
# Çıktı: index.html, captions.py, audio.py  (sonra: captions.py -> audio.py -> render)
import sys, json, re, os
W=os.path.realpath(sys.argv[1]); calm='--calm' in sys.argv; A=os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','assets')
cfg=json.load(open(f"{W}/cfg.json"))
src=open(f"{A}/template.html").read()
a=src.index("const scenes = ["); o=src.index("// 6 OUTRO"); e=src.index("\n];\nfunction carton")
outro=re.sub(r"bubble\(0, 0, '[^']*'", "bubble(0, 0, "+json.dumps(cfg["bubble"], ensure_ascii=False), src[o:e])
html=src[:a]+open(f"{W}/scenes.js").read()+"\n"+outro+src[e:]
html=re.sub(r"c\.text\.includes\('[^']*'\)\) \|\| \{ t0: 3 \}", "c.text.includes("+json.dumps(cfg["hook"], ensure_ascii=False)+")) || { t0: 3 }", html)
html=re.sub(r"const CHAPS = \[.*?\];", "const CHAPS = "+json.dumps(cfg["chaps"], ensure_ascii=False)+";", html)
open(f"{W}/index.html","w").write(html)
gaps="[1.5,1.5,1.5,1.5,1.5,1.6,0.8]" if calm else "[1.3,1.3,1.3,1.3,1.3,1.5,0.8]"
c=open(f"{A}/captions_template.py").read()
i=c.index("CH=["); j=c.index("import numpy as _np")
c=c[:i]+"CH="+json.dumps(cfg["chunks"], ensure_ascii=False)+"\n"+c[j:]
c=re.sub(r'VO="[^"]*"', f'VO="{W}/vo"', c); c=re.sub(r"_g=\[[^\]]*\]", "_g="+gaps, c)
open(f"{W}/captions.py","w").write(c)
au=open(f"{A}/audio_template.py").read()
au=re.sub(r'VO, OUT = .*', f'VO, OUT = "{W}/vo", "{W}"', au)
au=re.sub(r"gaps = \[[^\]]*\]", "gaps = "+gaps.replace(",", ", "), au)
au=re.sub(r'HOOK = next\(c\["t0"\] for c in caps if .*? in c\["text"\]\)', lambda m: 'HOOK = next(c["t0"] for c in caps if '+json.dumps(cfg["hook"], ensure_ascii=False)+' in c["text"])', au, count=1)
if calm:
    au=au.replace("def in_break(t): return BREAK[0] <= t < BREAK[1]", "def in_break(t): return t < scenes[6]   # sakin mod: davulsuz")
    au=re.sub(r"MUSIC_GAIN = [0-9.]+", "MUSIC_GAIN = 0.36", au)
au=au.replace("#__SFX__", open(f"{W}/sfx.py").read())
open(f"{W}/audio.py","w").write(au)
print("hazır:", W, "(sakin mod)" if calm else "")

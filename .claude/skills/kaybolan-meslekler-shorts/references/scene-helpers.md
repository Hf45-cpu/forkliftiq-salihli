# Sahne yardımcıları (assets/template.html içinde hazır)

Tuval 1080x1920, `x` = 2D context, `W`,`H`. Zemin çizgisi genelde y≈1400-1700. Altyazı y≈1250-1450 arasını kaplar; önemli nesneyi oraya koyma. Üstte 150-400 arası OSD/bölüm etiketi var.

**Zaman**: `S[i]` sahne başı, `ST[i]` cümle başı, `capT('KELİME')` o kelimeyi içeren altyazının başladığı saniye, `HOOK`, `SUB`, `PRESS`.
**Easing**: `clamp, lerp, ease, eout, back(t)` (zıplayarak gelme), `hash(n)` (deterministik rastgele).

**Temel çizim**
- `shape(fn, fill, stroke=OL, lw=7)` — fn yolu tanımlar; konturlu çizgi film stili.
- yol üreticiler: `rr(x,y,w,h,r)`, `circ(x,y,r)`, `ell(x,y,rx,ry,rot)`
- `grad(y0,y1,[[0,'#..'],[1,'#..']])`, `sky(top,bot,sunY?,sunColor?)`, `cloud(x,y,s,c?)`
- `label(x,y,text,bg,fg,fs=60,rot=0)` — kutulu etiket · `bubble(x,y,text,fill,fs)` — konuşma balonu

**Karakter / nesne**
- `man(x,y,s,{armR,armL,leg,head,itemR,itemL})` — kasketli bıyıklı esnaf; `itemR: () => bell(0,10,1)` gibi eline nesne verir. `leg` yürüme fazı.
- `mom(x,y,s,{arm})` — yazmalı anne (bel üstü)
- `horse(x,y,s,phase)`, `cart(x,y,s,wheelRot)`, `gugum(x,y,s)`, `bell(x,y,s,rot)`
- `apartment(x,yBase,w,h,wall,seed,lit,night)`, `street(t,palette0|1)` (1 = solgun/bugün)
- `carton(x,y,s,k)`, `bottle()` (kendi translate'in içinde)
- Örnek dosyalarda ayrıca: `kid()`, `shop()`, `jar()` (p6) · `crt()`, `chair()`, `win()` (p7). Gerekirse scenes.js başına kopyala.

**Kalıplar**
- Gelen başlık: `const s = back((lt - t0)/.5); x.save(); x.translate(cx,cy); x.scale(s,s); ...; x.restore();`
- Hafif kamera: `x.save(); const z = lerp(1,1.1,ease(lt/6)); x.translate(W/2,1000); x.scale(z,z); x.translate(-W/2,-1000); ... x.restore();`
- "?" kartı (sahne 4 başı) ve "dönüşüm" (eski→yeni nesne) iyi çalışıyor; sahne 5'te soluk palet + yaprak/kar.
- Gerçek marka/logo/oyun görüntüsü çizme; genel çizimler kullan.

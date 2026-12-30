---
name: kaybolan-meslekler-shorts
description: Türkçe nostalji / "Kaybolan Meslekler" temalı, 50-60 saniyelik dikey (1080x1920) 2D animasyonlu YouTube Shorts videosu üretir — senaryo, ücretsiz Türkçe erkek seslendirme (kapıcı videosundaki "Doğa" tınısına ayarlı; normal veya sakin mod), sarı vurgulu altyazı, sentez müzik ve efekt, Canvas2D çizgi film sahneleri, render ve git'e yükleme. Kullanıcı Shorts / kısa video / nostalji videosu / "kaybolan meslek" / 90'lar / eski mahalle hayatı / "aynı formatta yeni video" / "yeni bölüm" istediğinde, bir meslek ya da eski bir alışkanlık adı verip video istediğinde, hatta sadece "3 video daha yap" dediğinde bu skill'i kullan.
---

# Kaybolan Meslekler Shorts

Bu kanalın kullanıcısı, kapıcı videosundaki gibi **enerjik ama sıcak bir erkek anlatıcı** (vidIQ "Doğa" tınısı), **2D çizgi film** görüntü, **VHS ekran yazıları**, **sarı vurgulu altyazı** ve sonda **ABONE OL** tıklaması olan videoları seviyor. 3D'yi sevmedi; ücretli araç istemiyor; token israfından hoşlanmıyor. Bu skill o formatı birkaç komutla yeniden üretir. Kısa ve net konuş, gereksiz ara rapor verme.

## Kurulum (oturum başına bir kez)
`bash scripts/setup.sh` — Chatterbox (MIT lisanslı Türkçe TTS), Whisper, WORLD vokoder, referans ses ve fontları `~/.cache/kmshorts` altına kurar.
Ağ izni gerekenler: `huggingface.co`, `us.aws.cdn.hf.co`, `storage.googleapis.com` (PyPI zaten açık). Bloklanırsa ortam ağ ayarına bu host'ları ekle. `HF_HUB_DISABLE_XET=1` kullan (xet sunucusu kapalı).

## Bir video = bir iş klasörü
Klasöre 4 dosya yaz; örnekler: `assets/examples/p6` (bakkal), `assets/examples/p7` (internet kafe).

1. **narration.json** — 8 cümle, hep bu iskelet (sahne 0-5 = cümle 0-5, sahne 6 = cümle 6+7):
   0 kanca (somut bir an/replik) · 1-3 üç canlı anı · 4 "Peki ne oldu?" (neden kayboldu) · 5 bugün (hüzünlü kapanış) · 6 "Senin … neydi? Yorumlara yaz." · 7 "Kaybolan meslekler serisini kaçırmamak için... hemen abone ol!"
   Cümleleri kısa tut (toplam ~550-650 karakter → 52-59 sn). Rakam/iddia kullanacaksan web'den doğrula; doğrulanamayanı genel ifade et.
2. **cfg.json** — `hook` (kanca altyazısındaki bir kelime; büyük başlık o anda çıkar), `bubble` (finaldeki soru balonu), `chaps` (7 elemanlı; 0 ve 6 `null`), `chunks` (her cümlenin altyazı parçaları, BÜYÜK HARF, vurgular `*yıldız*` içinde). Sahne kodunda `capT('KELİME')` ile çağıracağın her kelime bir chunk'ta geçmeli.
3. **scenes.js** — `const scenes = [ ...sahne 0-5... ,` (sonu virgülle biter; outro şablondan eklenir). Her sahne `(lt, t) => {}`; `lt` sahne içi saniye. Olayları sabit saniyeye değil `capT('…') - S[i]` ile altyazıya bağla — ses hızı değişince senkron bozulmasın. Çizim yardımcıları: `references/scene-helpers.md`.
4. **sfx.py** — konuya özel 3-6 efekt; `capT`, `tone`, `beep`, `nz`, `click`, `whoosh`, `noise`, `add`, `pan`, `scenes`, `starts` hazır (bkz. örnekler).

## Komutlar
```bash
S=<skill>/scripts
bash $S/voice.sh <iş> normal        # veya: calm (sakin mod: yumuşak tonlama, daha kalın ses)
PREVIEW="2 9 16 24 31 40 50" bash $S/make_video.sh <iş> out.mp4 [--calm] 8791   # birkaç kare önizleme
bash $S/make_video.sh <iş> /home/user/forkliftiq-salihli/shorts/<ad>.mp4 [--calm] 8791
```
- `voice.sh` her cümleye 3 aday üretir, Whisper'ın en doğru anladığını seçer (`<iş>/tts/whisper.txt`). 0.95 altı satırı oku: kelime yanlışsa **eş anlamlıyla değiştir** ("hijyen"→"sağlık kuralları"), tek satırı yeniden üret: `python gen_voice.py narration.json <i> <ref> <iş>/tts <ex> <cfg>` sonra voice.sh'in shape+EQ adımı. Whisper rakamları yazıyla yazmaz; skor farkı sadece buysa sorun değil.
- Süre 60 sn'yi aşarsa `--calm` olmayan modda cümle kısalt; `build_project.py` aralıkları (gaps) sabit tutar.
- Birden fazla videoyu paralel render ederken her birine farklı port ver.
- Önizlemeyi `ffmpeg ... tile` ile tek görsele dizip **kendin bak**: kesilen yazı, üst üste binen etiket, boş sahne, yanlış zamanlanmış görsel var mı. Düzeltip sonra tam render al.

## Ses hakkında (önemli)
"Doğa" vidIQ/ElevenLabs'ın gerçek bir seslendirme sanatçısına ait sesi; başka araçla klonlama. Ücretsiz yol: Resemble'ın resmi Türkçe referans sesi + WORLD ile perde/tonlama şekillendirme (normal: ~138 Hz, geniş tonlama ≈ Doğa; sakin: ~132 Hz, yumuşak). Kullanıcı kredi yüklerse (`vidiq_voiceover_generate`, voiceId Doğa: `IuRRIAcbQK5AQk1XevPj`, ~28 kredi/video) aynı klasörün `vo/` dosyalarını onunla değiştirip yalnızca `make_video.sh` çalıştır.

## Teslim
Videoyu `SendUserFile` ile gönder, kaynak dosyaları `shorts/kaynak_<ad>/` altına kopyala, `claude/...` dalına commit+push et, raw indirme linkini ver:
`https://github.com/Hf45-cpu/forkliftiq-salihli/raw/<dal>/shorts/<ad>.mp4`
Kısa özet yaz: konu, süre, sahneler (madde madde), Whisper sonucu, bilinen kusur varsa açıkça.

## Yeni (v2): Doğal ses + gerçekçi görsel hattı
- **Ses (önerilen, ücretsiz):** `scripts/edge_voice.py <iş> [tr-TR-AhmetNeural]` → Microsoft Edge nöral Türkçe ses. `vo/l*.wav` + kelime zamanları `words.json` üretir (altyazı kelime kelime senkron). Gerekli: `pip install edge-tts`, ortamda `speech.platform.bing.com` izni, `SSL_CERT_FILE=/root/.ccr/ca-bundle.crt`. Chatterbox (`voice.sh`) yalnızca yedek.
- **Font:** Anton (`~/.cache/kmshorts/fonts/Anton-Regular.ttf`, google/fonts reposundan) — kalın Shorts altyazısı; o anki kelime sarı ve büyük.
- **Gerçekçi görsel:** vidIQ `vidiq_image_generate` 9:16 (12 kredi/görsel, onay al) → `shorts/kaynak_araba/render.py` kamera hareketi, hız çizgileri, sarsıntı, whip geçiş; `audio.py` müzik + efekt + ducking.

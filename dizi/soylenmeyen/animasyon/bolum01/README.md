# Söylenmeyen — Bölüm 1 "Son Vapur" animasyon kaynağı

Kodla çizilmiş 2D animasyon: 1920x1080, 30 fps, yaklaşık 2 dk 28 sn.

- **Seslendirme:** Piper TTS. Ada ve çaycı için `tr_TR fettah` sesi perdesi kaydırılarak, Selim için `fahrettin` kullanıldı (ikisi de CC0). İç sesler yakın mikrofon, hafif yankı ve italik altyazıyla verilir. 2021 sahnelerinde maskeli konuşmayı taklit eden bir filtre var.
- **Müzik ve efektler** kodla sentezlenir, yani tamamen telifsiz: piyano teması (Re minör, 2021 sahnelerinde Fa majör), vapur motoru, yağmur, deniz, vapur düdüğü, ayak sesleri, çay bardağı, iskeleye yanaşma.

Ses modelleri `dizi/animasyon/voices/` içinde olmalı. HuggingFace erişimi yoksa sherpa-onnx GitHub sürümlerinden indirilebilir:

```
for v in fahrettin fettah; do
  curl -L -o $v.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-tr_TR-$v-medium.tar.bz2
  tar xjf $v.tar.bz2 && cp vits-piper-tr_TR-$v-medium/*.onnx* ../../../animasyon/voices/
done
```

```
pip install piper-tts opencv-python-headless scipy pillow numpy
python3 voice.py          # seslendirme + plan.json
python3 render.py test    # test kareleri (test/*.jpg)
python3 render.py all     # sahne klipleri (clips/)
python3 audio.py          # mix.wav + subs.ass + .srt
ffmpeg -f concat -safe 0 -i clips/list.txt -c copy joined.mp4
ffmpeg -i joined.mp4 -i mix.wav -vf ass=subs.ass -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest Bolum01_Son_Vapur.mp4
```

| Dosya | İçerik |
|---|---|
| `content.py` | Çekimler, replikler, ses ayarları |
| `characters.py` | Ada, Selim (2021 ve 2026), çaycı İsmail Abi, maske |
| `render.py` | Arka planlar, vapur içi perspektifi, çekimler |
| `audio.py` | Miks, müzik, efektler, altyazı |
| `engine.py` | Ortak çizim yardımcıları (Planlanmış Yayın'dan) |

# Planlanmış Yayın — Bölüm 1 animasyon kaynağı

Kodla çizilen 2D animasyon: 1920x1080, 30 fps, ~2 dk 4 sn. Seslendirme Piper TTS (tr_TR fahrettin / fettah, CC0). Müzik ve efektler kodla üretilir, yani telifsiz.

Sesler `../voices/` klasöründe olmalı (`tr_TR-fahrettin-medium.onnx(.json)`, `tr_TR-fettah-medium.onnx(.json)`).

```
pip install piper-tts opencv-python-headless scipy pillow numpy
python3 voice.py          # seslendirme + plan.json
python3 render.py test    # test kareleri (test/*.jpg)
python3 render.py all     # sahne klipleri (clips/)
python3 audio.py          # mix.wav + subs.ass + .srt
ffmpeg -f concat -safe 0 -i clips/list.txt -c copy joined.mp4
ffmpeg -i joined.mp4 -i mix.wav -vf ass=subs.ass -map 0:v -map 1:a -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest Bolum01.mp4
```

- `content.py`: sahneler ve diyaloglar
- `characters.py`: Defne, Kerem ve geçmişteki Defne'nin çizimi

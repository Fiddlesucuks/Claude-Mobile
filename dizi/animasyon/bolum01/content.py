# PLANLANMIŞ YAYIN — Bölüm 1: "Yarın Yüklendi"
# Her shot: items listesi. Item türleri:
#   ("line", konuşan, altyazı, seslendirme|None, duygu)   -> konuşma
#   ("pause", saniye)
#   ("sfx", ad)        -> o anda efekt (süre eklemez)
#   ("mark", ad)       -> animasyon için zaman işareti (süre eklemez)
# Konuşanlar: D (Defne), PD (geçmişteki Defne, videoda), K (Kerem), E (Emre, kapı arkası)

META = dict(ep=1, title="YARIN YÜKLENDİ", series="PLANLANMIŞ YAYIN")

SHOTS = [
    dict(key="cold", min=10.0, items=[
        ("pause", 0.8), ("sfx", "ding"), ("mark", "notif"),
        ("pause", 3.6), ("sfx", "glitch"), ("mark", "title"), ("sfx", "boom"),
        ("pause", 5.6),
    ]),
    dict(key="vlog", items=[
        ("pause", 0.6),
        ("line", "D", "Günaydın millet!", None, "happy"),
        ("pause", 0.25),
        ("line", "D", "Bugün size söz verdiğim gibi “bir günde 5 farklı kahvaltı” videosunu çekiyoruz.",
         "Bugün size söz verdiğim gibi, bir günde beş farklı kahvaltı videosunu çekiyoruz.", "happy"),
        ("pause", 0.3),
        ("line", "D", "Kerem, söyle bir şey.", None, "happy"),
        ("pause", 0.2),
        ("line", "K", "Ben sadece yemek için buradayım.", None, "happy"),
        ("sfx", "laugh"), ("pause", 1.2),
        ("sfx", "buzz"), ("mark", "buzz"), ("pause", 1.6),
        ("line", "D", "Kerem… kanala sen mi video yükledin?", "Kerem... kanala sen mi video yükledin?", "worried"),
        ("pause", 0.3),
        ("line", "K", "Hayır. Neden?", None, "neutral"),
        ("pause", 0.4),
        ("line", "D", "“Son Video” diye bir şey yüklenmiş.", "Son video diye bir şey yüklenmiş.", "worried"),
        ("pause", 0.25),
        ("line", "D", "Planlanmış yayın… yarının tarihiyle ayarlanmış. Ama… şu an açık.",
         "Planlanmış yayın... yarının tarihiyle ayarlanmış. Ama... şu an açık.", "scared"),
        ("pause", 0.6), ("mark", "drop"), ("sfx", "whoosh"), ("pause", 1.3),
    ]),
    dict(key="phone", items=[
        ("pause", 0.6), ("sfx", "tap"), ("mark", "play"), ("sfx", "glitch"), ("pause", 1.4),
        ("line", "PD", "Bu videoyu izliyorsan… hafızan yine silindi demektir.",
         "Bu videoyu izliyorsan... hafızan yine silindi demektir.", "scared"),
        ("pause", 0.7),
        ("line", "PD", "Bunu ikinci kez yapıyorum. Belki üçüncü… bilmiyorum.",
         "Bunu ikinci kez yapıyorum. Belki üçüncü... bilmiyorum.", "scared"),
        ("pause", 0.5), ("mark", "lookdoor"), ("pause", 1.0),
        ("line", "PD", "Sana her şeyi bir anda anlatamam. Bir anda öğrenirsen, yine fark ederler.", None, "scared"),
        ("pause", 0.4),
        ("line", "PD", "Her gün bir video gelecek. Her birinde bir şey öğreneceksin.", None, "worried"),
        ("pause", 0.5), ("mark", "close"),
        ("line", "PD", "Bugün saat 15:00'te kapı çalınacak. Sakın açma.",
         "Bugün saat on beşte kapı çalınacak. Sakın açma.", "scared"),
        ("pause", 0.8),
        ("line", "PD", "Ve Defne… Kerem'e bu videoyu gösterme.", "Ve Defne... Kerem'e bu videoyu gösterme.", "scared"),
        ("pause", 0.4), ("sfx", "glitch"), ("mark", "cut"), ("pause", 0.5),
        ("sfx", "boom"), ("mark", "flash48"), ("pause", 2.2),
    ]),
    dict(key="twoshot", items=[
        ("pause", 1.2),
        ("line", "K", "Bu… yapay zekâ falan. Biri seninle dalga geçiyor.",
         "Bu... yapay zeka falan. Biri seninle dalga geçiyor.", "nervous"),
        ("pause", 0.5),
        ("line", "D", "Saçım. Kerem, saçım kısa!", "Saçım. Kerem, saçım kısa!", "scared"),
        ("pause", 0.3),
        ("line", "D", "Ben saçımı en son… hatırlamıyorum.", "Ben saçımı en son... hatırlamıyorum.", "scared"),
        ("pause", 0.3),
        ("line", "K", "Defne, sakin ol.", None, "nervous"),
        ("pause", 0.4),
        ("line", "D", "O videoda yara izim yok. Yani bu… kazadan önce çekilmiş.",
         "O videoda yara izim yok. Yani bu... kazadan önce çekilmiş.", "scared"),
        ("pause", 0.9),
        ("line", "D", "Saat kaç?", None, "scared"),
        ("pause", 0.6),
    ]),
    dict(key="clock", min=7.0, items=[
        ("pause", 7.0),
    ]),
    dict(key="corridor", items=[
        ("pause", 0.8),
        ("line", "K", "Hiçbir şey olmayacak. Bak, gör bak.", None, "nervous"),
        ("pause", 3.2), ("mark", "laugh"),
        ("line", "K", "Gördün mü? Sa—", "Gördün mü? Sa", "nervous"),
        ("sfx", "knock3"), ("mark", "knock1"), ("pause", 2.8),
        ("sfx", "knock3slow"), ("mark", "knock2"), ("pause", 3.2),
        ("line", "E", "Defne? Ben geldim. Aç kapıyı.", None, "neutral"),
        ("pause", 1.0),
    ]),
    dict(key="face", items=[
        ("pause", 0.5),
        ("line", "D", "Bu ses… bu Emre.", "Bu ses... bu Emre.", "scared"),
        ("pause", 0.6),
        ("line", "D", "Abim.", None, "scared"),
        ("pause", 0.9),
    ]),
    dict(key="handle", items=[
        ("pause", 1.0), ("mark", "reach"),
        ("line", "D", "KEREM, DUR!", "Kerem, dur!", "shout"),
        ("pause", 0.9), ("mark", "turn"), ("sfx", "creak"), ("pause", 1.3),
        ("sfx", "boom"), ("mark", "black"), ("pause", 0.3),
    ]),
    dict(key="end", min=12.0, items=[
        ("pause", 1.8), ("sfx", "ding"), ("mark", "notif"),
        ("pause", 3.5), ("mark", "next"), ("pause", 3.5), ("mark", "ask"), ("pause", 3.2),
    ]),
]

# Seslendirme ayarları: model, piper length_scale, ffmpeg süzgeci
VOICES = {
    "D":  dict(model="fettah", ls=0.98, af="rubberband=pitch=1.36:tempo=1.0,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=4000:t=q:w=1:g=3"),
    "PD": dict(model="fettah", ls=1.10, af="rubberband=pitch=1.36,highpass=f=180,lowpass=f=5200,aecho=0.6:0.5:45:0.25,volume=0.9"),
    "K":  dict(model="fahrettin", ls=1.0, af="equalizer=f=120:t=q:w=1:g=2"),
    "E":  dict(model="fettah", ls=1.12, af="rubberband=pitch=0.9,lowpass=f=900,aecho=0.7:0.6:60|120:0.35|0.2,volume=1.4"),
}

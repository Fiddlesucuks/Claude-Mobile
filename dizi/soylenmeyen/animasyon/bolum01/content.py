# SÖYLENMEYEN — Bölüm 1: "Son Vapur"
# Item türleri:
#   ("line", konuşan, altyazı, seslendirme|None, duygu)
#   ("pause", saniye) · ("sfx", ad) · ("mark", ad)
# Konuşanlar:
#   AI / SI  : Ada'nın / Selim'in iç sesi (2026)
#   A  / S   : Ada / Selim sesli (2026)
#   AF / SF  : Ada / Selim, 2021 (maskeli)
#   C        : İsmail Abi, çaycı

META = dict(ep=1, title="SON VAPUR", series="SÖYLENMEYEN", next="EMANET")

SHOTS = [
    dict(key="cold", min=14.0, items=[
        ("pause", 1.6),
        ("line", "AI", "Bazı cümleler söylenmez.", None, "neutral"),
        ("pause", 0.9),
        ("line", "AI", "Yıllarca taşınır.", None, "neutral"),
        ("pause", 0.6),
        ("line", "AI", "Bir kitabın arasında… bir bakışın ucunda.", "Bir kitabın arasında... bir bakışın ucunda.", "neutral"),
        ("pause", 0.8), ("mark", "title"), ("sfx", "swell"), ("pause", 5.0),
    ]),
    dict(key="ext", min=8.5, items=[
        ("pause", 1.2), ("sfx", "horn"), ("mark", "cap"), ("pause", 7.3),
    ]),
    dict(key="inside", items=[
        ("pause", 1.0),
        ("line", "AI", "Beş yıl oldu. Aynı vapur, aynı saat.", None, "neutral"),
        ("pause", 0.6), ("sfx", "door"), ("mark", "enter"), ("pause", 2.6), ("mark", "stop"), ("pause", 0.6),
        ("line", "SI", "Ada.", None, "worried"),
        ("pause", 1.2),
        ("line", "SI", "Geri dön. Bir sonrakine binersin.", None, "worried"),
        ("pause", 0.4),
        ("line", "SI", "…Son vapur bu.", "Son vapur bu.", "sad"),
        ("pause", 0.3), ("mark", "walk2"), ("pause", 2.2), ("mark", "sit"), ("pause", 0.9),
        ("line", "AI", "Oraya oturma. Lütfen oraya oturma.", None, "worried"),
        ("pause", 1.4),
    ]),
    dict(key="ada_cu", items=[
        ("pause", 1.2),
        ("line", "AI", "Camda görüyorum onu. Bana bakmıyor.", None, "sad"),
        ("pause", 1.0),
        ("line", "AI", "Hep böyleydi. Bakmadan bakardı.", None, "sad"),
        ("pause", 1.4),
    ]),
    dict(key="selim_cu", items=[
        ("pause", 1.0),
        ("line", "SI", "Saçlarını kestirmiş.", None, "sad"),
        ("pause", 1.1),
        ("line", "SI", "Sorma. Hiçbir şey sorma.", None, "worried"),
        ("pause", 0.5),
        ("line", "SI", "Sormaya hakkın yok.", None, "sad"),
        ("pause", 1.3),
    ]),
    dict(key="tea", items=[
        ("pause", 0.8), ("mark", "cin"),
        ("line", "C", "Çay! Sıcak çay!", "Çay! Sıcak çay!", "happy"),
        ("pause", 1.5), ("mark", "stopc"),
        ("line", "A", "Bir çay, lütfen.", None, "neutral"),
        ("pause", 0.12),
        ("line", "S", "Bir çay.", None, "neutral"),
        ("sfx", "clink"), ("pause", 1.0),
        ("mark", "look"),
        ("line", "C", "Ooo… Siz… siz eskiden hep beraber otururdunuz, değil mi?",
         "Ooo... Siz... siz eskiden hep beraber otururdunuz, değil mi?", "happy"),
        ("pause", 0.3),
        ("line", "C", "Korona zamanı. Her gece, bu sefer.", "Korona zamanı. Her gece, bu sefer.", "happy"),
        ("pause", 2.2), ("mark", "silence"),
        ("line", "A", "Karıştırıyorsunuz.", None, "sad"),
        ("pause", 1.6),
        ("line", "SI", "Karıştırmıyor.", None, "sad"),
        ("pause", 1.6),
    ]),
    dict(key="flash", items=[
        ("sfx", "flashin"), ("pause", 2.0),
        ("mark", "fall"), ("sfx", "bookdrop"), ("pause", 1.2), ("mark", "wake"), ("pause", 0.8), ("mark", "pick"), ("pause", 1.0),
        ("line", "SF", "Düşürdünüz.", None, "neutral"),
        ("pause", 0.5),
        ("line", "AF", "Teşekkürler. Her gece burada uyuyorsunuz.", None, "happy"),
        ("pause", 0.4),
        ("line", "SF", "Vardiyadan sonra vapurdan başka yerde uyuyamıyorum.", None, "neutral"),
        ("pause", 0.8), ("mark", "read"),
        ("line", "SF", "“Kıyıda Bekleyenler.” İyi mi?", "Kıyıda bekleyenler. İyi mi?", "neutral"),
        ("pause", 0.3),
        ("line", "AF", "Bilmiyorum, bitirmedim. Bitince size veririm.", None, "happy"),
        ("pause", 0.6),
        ("line", "SF", "Yarın?", None, "happy"),
        ("pause", 0.5),
        ("line", "AF", "Yarın.", None, "happy"),
        ("pause", 1.2),
        ("line", "AI", "O “yarın” kırk iki gün sürdü.", "O yarın, kırk iki gün sürdü.", "neutral"),
        ("pause", 0.5),
        ("line", "AI", "Her gece aynı saatte. Hiç numara istemedi. Ben de vermedim.", None, "neutral"),
        ("pause", 1.2), ("sfx", "flashout"), ("pause", 0.6),
    ]),
    dict(key="arrive", items=[
        ("pause", 0.6), ("sfx", "horn"), ("pause", 1.6), ("sfx", "dock"), ("mark", "dock"), ("pause", 1.2),
        ("mark", "stand"), ("pause", 1.8), ("mark", "bag"), ("pause", 1.6),
    ]),
    dict(key="book", min=6.0, items=[
        ("pause", 1.4),
        ("line", "AI", "O kitap…", "O kitap...", "scared"),
        ("pause", 2.6),
    ]),
    dict(key="ada_end", items=[
        ("pause", 0.8),
        ("line", "AI", "O kitabı ona ben vermedim.", None, "scared"),
        ("pause", 0.9),
        ("line", "AI", "Son akşam kardeşime verdim. Can'a. Ona götürsün diye.", None, "sad"),
        ("pause", 1.6), ("mark", "last"),
        ("line", "AI", "Can o gece eve dönmedi.", None, "sad"),
        ("pause", 0.9), ("sfx", "boom"), ("mark", "black"), ("pause", 1.2),
    ]),
    dict(key="end", min=13.0, items=[
        ("pause", 1.0), ("mark", "t1"), ("pause", 3.6), ("mark", "t2"), ("pause", 3.6), ("mark", "t3"), ("pause", 4.8),
    ]),
]

_INNER = ",equalizer=f=180:t=q:w=1:g=2,highpass=f=70,aecho=0.85:0.55:28|61:0.16|0.09"
_MASK = ",lowpass=f=3000,equalizer=f=900:t=q:w=1:g=-2"
_ADA = "rubberband=pitch=1.3,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3500:t=q:w=1:g=2"
_SEL = "equalizer=f=120:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1:g=1"
VOICES = {
    "AI": dict(model="fettah", ls=1.2, af=_ADA + _INNER + ",volume=0.95", inner=True),
    "A":  dict(model="fettah", ls=1.04, af=_ADA),
    "AF": dict(model="fettah", ls=1.0, af=_ADA + _MASK),
    "SI": dict(model="fahrettin", ls=1.2, af=_SEL + _INNER, inner=True),
    "S":  dict(model="fahrettin", ls=1.05, af=_SEL),
    "SF": dict(model="fahrettin", ls=1.02, af=_SEL + _MASK),
    "C":  dict(model="fettah", ls=1.0, af="rubberband=pitch=0.84,equalizer=f=1800:t=q:w=1.5:g=3,volume=1.1"),
}

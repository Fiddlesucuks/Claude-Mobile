import wave, math, numpy as np
from scipy.signal import butter, lfilter, fftconvolve
from timing import P, SH, LINES
from content import VOICES

SR = 48000; TOTAL = P["total"]; n = int((TOTAL + 1.0) * SR)
rng = np.random.default_rng(1)
voice = np.zeros((n, 2), np.float32); mus = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32); amb = np.zeros((n, 2), np.float32)
tt = np.arange(n) / SR

def add(buf, t, sig, gain=1.0, pan=0.0):
    s = int(t * SR)
    if s >= n or s < 0: return
    sig = np.asarray(sig, np.float32)[: n - s]
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    buf[s:s + len(sig)] += sig * gain

def T(d): return np.arange(int(d * SR)) / SR
def flt(x, fc, kind="low", order=2):
    b, a = butter(order, np.array(fc) / (SR / 2), kind); return lfilter(b, a, x).astype(np.float32)
def noise(d): return rng.normal(0, 1, int(d * SR)).astype(np.float32)
def shot_t(key, m=None): s = SH[key]; return s["start"] + (s["marks"][m] if m else 0)
def shot_end(key): s = SH[key]; return s["start"] + s["dur"]

# ---------------- ses ----------------
for l in LINES:
    w = wave.open(l["file"]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    g = (0.95 if VOICES[l["spk"]].get("inner") else 1.0) * (1.3 if l["spk"].startswith("A") else 1.0)
    pan = {"S": .12, "SF": .18, "SI": .06, "A": -.12, "AF": -.18, "AI": -.04, "C": 0}[l["spk"]]
    add(voice, l["start"], a[:, 0], g, pan)

# ---------------- ortam ----------------
def env(a, b, fi=0.8, fo=0.8): return np.clip((tt - a) / fi, 0, 1) * np.clip((b - tt) / fo, 0, 1)
def seg_env(keys, fi=.6, fo=.6):
    e = np.zeros(n, np.float32)
    for k in keys: e = np.maximum(e, env(SH[k]["start"], shot_end(k), fi, fo))
    return e
INSIDE = ["inside", "ada_cu", "selim_cu", "tea", "arrive", "book", "ada_end"]
# motor uğultusu
hum = (np.sin(2 * np.pi * 41 * tt) * .5 + np.sin(2 * np.pi * 82.3 * tt) * .25 + np.sin(2 * np.pi * 123 * tt) * .08) * (0.8 + 0.2 * np.sin(2 * np.pi * 1.9 * tt))
hum += flt(rng.normal(0, 1, n).astype(np.float32), 180) * .6
e_in = seg_env(INSIDE); e_in[tt > shot_t("ada_end", "black")] = 0
e_fl = seg_env(["flash"], 1.0, 1.0)
amb += np.stack([hum, hum * .96], 1) * (.10 * e_in + .06 * e_fl + .05 * seg_env(["ext"]))[:, None]
# yağmur: geniş bantlı hışırtı + damla tıkırtıları
rain = flt(rng.normal(0, 1, n).astype(np.float32), [900, 7000], "band") * .5
rain2 = flt(rng.normal(0, 1, n).astype(np.float32), [900, 7000], "band") * .5
drops = np.zeros(n, np.float32); k = int(.004 * SR)
for i in rng.integers(0, n - k, int(TOTAL * 22)):
    drops[i:i + k] += np.exp(-np.arange(k) / (k / 5)) * rng.uniform(-.6, .6)
drops = flt(drops, [1500, 9000], "band")
e_rain = .16 * seg_env(["cold", "end"], 2, 2) + .2 * seg_env(["ext"]) + .07 * e_in
amb += np.stack([rain + drops, rain2 + drops * .8], 1) * e_rain[:, None]
# deniz: dış çekim
waves = flt(rng.normal(0, 1, n).astype(np.float32), 500) * (0.55 + 0.45 * np.sin(2 * np.pi * .18 * tt) ** 2)
amb += np.stack([waves, np.roll(waves, 900)], 1) * (.35 * seg_env(["ext"], 1.2, 1.2))[:, None]

# ---------------- efektler ----------------
def s_horn(d=2.6):
    t = T(d); e = np.clip(t / .25, 0, 1) * np.clip((d - t) / .6, 0, 1)
    x = sum(np.sign(np.sin(2 * np.pi * f * t + p)) * g for f, p, g in [(98, 0, .5), (123.5, 1, .4), (147, 2, .25)])
    return flt(x * e, 900) * .5
def s_door():
    t = T(1.0); x = flt(noise(1.0), [200, 2000], "band") * np.exp(-t * 3) * .25
    c = T(.25); x[int(.7 * SR):int(.7 * SR) + len(c)] += (np.sin(2 * np.pi * 90 * c) * np.exp(-c * 25) + flt(noise(.25), 600) * np.exp(-c * 30)) * .6
    return x
def s_clink():
    out = np.zeros(int(1.5 * SR), np.float32)
    for k, t0 in enumerate([0, .38, .55, .72]):
        t = T(.6); f = rng.uniform(3200, 4200)
        out[int(t0 * SR):int(t0 * SR) + len(t)] += (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 14) * (.25 if k == 0 else .12)
    return out
def s_step(k=1.0):
    t = T(.18); return (flt(noise(.18), 300) * np.exp(-t * 40) * 1.4 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 35) * .5) * k
def s_bookdrop():
    t = T(.6); return (flt(noise(.6), 500) * np.exp(-t * 22) * 1.6 + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 18)) * .7
def s_swell(d=4.0):
    t = T(d); x = flt(noise(d), [300, 3000], "band") * (t / d) ** 2 * np.exp(-np.maximum(0, t - d * .85) * 20)
    return x * .25
def s_flash():
    t = T(2.0); x = flt(noise(2.0), [1500, 8000], "band") * np.sin(np.pi * t / 2.0) ** 2 * .2
    for f in (1568, 2093, 2637): x += np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) * .05
    return x
def s_dock():
    t = T(2.0); x = np.sin(2 * np.pi * 48 * t) * np.exp(-t * 4) * .9 + flt(noise(2.0), 250) * np.exp(-t * 6) * 1.2
    cr = T(1.4); f = 210 + 40 * np.sin(2 * np.pi * .8 * cr); ph = 2 * np.pi * np.cumsum(f) / SR
    x[int(.3 * SR):int(.3 * SR) + len(cr)] += flt((2 * ((ph / (2 * np.pi)) % 1) - 1).astype(np.float32), 1600) * np.sin(np.pi * cr / 1.4) * .12
    return x
def s_boom():
    t = T(4.0); f = 46 * np.exp(-t * .5) + 24; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 1.1) * .9 + flt(noise(4.0), 200) * np.exp(-t * 4) * .5

SFX = dict(horn=s_horn, door=s_door, clink=s_clink, bookdrop=s_bookdrop, swell=s_swell, flashin=s_flash, flashout=s_flash, dock=s_dock, boom=s_boom)
GAIN = dict(horn=.7, door=.7, clink=.8, bookdrop=.9, swell=1, flashin=1, flashout=1, dock=.9, boom=1.1)
for e in P["sfx"]:
    if e["name"] in SFX:
        g = GAIN[e["name"]] * (.55 if e["name"] == "horn" and e["t"] > shot_t("arrive") else 1)
        add(fx, e["t"], SFX[e["name"]](), g)

def steps(t0, t1, per=.55, k=1.0, pan=0.0):
    t = t0; i = 0
    while t < t1: add(fx, t, s_step(k * (0.85 + 0.15 * (i % 2))), .5, pan + (.05 if i % 2 else -.05)); t += per; i += 1
steps(shot_t("inside", "enter") + .3, shot_t("inside", "stop"), .55, .5, .05)
steps(shot_t("inside", "walk2"), shot_t("inside", "walk2") + 1.3, .55, .7, .05)
steps(SH["tea"]["start"], shot_t("tea", "stopc"), .6, .7, -.02)
steps(shot_t("arrive", "bag"), shot_end("arrive"), .55, .5, .1)

# ---------------- müzik: sentezlenmiş piyano + pad ----------------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
_pc = {}
def piano(m, L=4.0):
    if (m, L) in _pc: return _pc[(m, L)]
    f = hz(m); t = T(L); B = .00035; x = np.zeros(len(t), np.float32)
    for k in range(1, 10):
        fk = k * f * math.sqrt(1 + B * k * k)
        if fk > 12000: break
        dec = 1.2 + .55 * k + f / 500
        x += (np.sin(2 * np.pi * fk * t + k) * np.exp(-t * dec) / k ** 1.25).astype(np.float32)
    hn = flt(noise(.03), 2500) * np.exp(-T(.03) * 160) * .08; x[:len(hn)] += hn
    x *= np.clip(t / .004, 0, 1); x *= np.clip((L - t) / .3, 0, 1)
    _pc[(m, L)] = x * .5; return _pc[(m, L)]

def pad(m_list, t0, t1, g=.05, bright=900):
    d = t1 - t0; t = T(d); x = np.zeros(len(t), np.float32)
    for m in m_list:
        for det in (-.12, .12):
            ph = 2 * np.pi * hz(m + det) * t; x += (2 * ((ph / (2 * np.pi)) % 1) - 1).astype(np.float32)
    x = flt(x, bright) * np.clip(t / 1.8, 0, 1) * np.clip((d - t) / 1.8, 0, 1) * g
    add(mus, t0, x, 1.0)

def note(t, m, v=.5, pan=0.0, L=4.0): add(mus, t, piano(m, L), v, pan)

MIN = [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 60, 64])]   # Dm Bb F C
MAJ = [(41, [65, 69, 72]), (36, [64, 67, 72]), (38, [62, 65, 69]), (34, [62, 65, 70])]   # F C Dm Bb
MEL = [[69, None, 65, None], [74, 72, 70, None], [69, None, None, 65], [67, None, 64, None]]

def arps(t0, t1, prog, bar=2.4, v=.28, mel=False, oct_=0, pad_g=.0):
    t = t0; b = 0
    while t < t1 - .2:
        root, ch = prog[b % len(prog)]
        note(t, root + 12, v * .9, -.15, 5.0)
        for i, m in enumerate([ch[0], ch[1], ch[2], ch[1]]):
            if t + i * bar / 4 < t1: note(t + i * bar / 4, m + oct_, v * (.55 if i else .7), .2 * (i - 1.5) / 1.5)
        if mel:
            for i, m in enumerate(MEL[b % 4]):
                if m and t + i * bar / 4 < t1: note(t + i * bar / 4 + .02, m + 12, v * 1.05, .05, 4.5)
        if pad_g: pad([root + 24, ch[0], ch[2]], t, min(t1, t + bar) + .8, pad_g)
        t += bar; b += 1

# açılış: başlıkla birlikte tema
arps(shot_t("cold", "title") - 0.2, shot_end("cold") + 0.5, MIN, 2.4, .24, mel=True)
pad([50, 57, 62], SH["cold"]["start"] + 1, shot_end("ext"), .035, 700)
# vapur içi: seyrek piyano
arps(SH["inside"]["start"] + 1.0, shot_end("selim_cu") - .5, MIN, 3.2, .14)
pad([38, 45, 53], SH["inside"]["start"], shot_end("selim_cu"), .03, 500)
# çay: sessizlikte tek bir pes nota
note(shot_t("tea", "silence") - .5, 38, .35, 0, 6.0); note(shot_t("tea", "silence") - .5, 50, .2, 0, 6.0)
pad([50, 53, 57], shot_t("tea", "silence") - 1, shot_end("tea"), .03, 450)
# 2021: sıcak, majör
arps(SH["flash"]["start"] + .8, shot_end("flash") - .3, MAJ, 2.2, .2, oct_=12, pad_g=.025)
# varış / kitap: gerilim
pad([38, 39, 45], SH["arrive"]["start"], shot_end("book"), .045, 600)
note(shot_t("book") + 1.3, 81, .25, .1, 6.0); note(shot_t("book") + 1.31, 74, .18, -.1, 6.0)
# final
arps(SH["ada_end"]["start"] + .4, shot_t("ada_end", "black") - .3, MIN, 3.0, .18, mel=True)
pad([38, 45, 50], SH["ada_end"]["start"], shot_t("ada_end", "black"), .03, 600)
arps(shot_t("end", "t1"), shot_end("end"), MIN, 2.4, .22, mel=True, pad_g=.02)

# yankı (sentetik oda tepkisi)
L_ = int(2.8 * SR); ir_t = np.arange(L_) / SR
irL = rng.normal(0, 1, L_) * np.exp(-ir_t * 2.4); irR = rng.normal(0, 1, L_) * np.exp(-ir_t * 2.4)
irL[:int(.012 * SR)] = 0; irR[:int(.017 * SR)] = 0
irL = flt(irL.astype(np.float32), 5000) / 40; irR = flt(irR.astype(np.float32), 5000) / 40
wet = np.stack([fftconvolve(mus[:, 0], irL)[:n], fftconvolve(mus[:, 1], irR)[:n]], 1).astype(np.float32)
mus = mus * .7 + wet * .9
# karartmada sessizlik
blk = shot_t("ada_end", "black")
cut = ((tt > blk - .05) & (tt < SH["end"]["start"] + .6)).astype(np.float32)
mus *= (1 - cut)[:, None]; amb *= (1 - cut)[:, None]

# ---------------- miks ----------------
def ma(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + k - h, 0, len(x))
    return ((c[i1] - c[i0]) / k).astype(np.float32)
e = ma(np.abs(voice[:, 0]), int(.05 * SR))
act = ma((ma((e > .01).astype(np.float32), int(.6 * SR)) > 0).astype(np.float32), int(.4 * SR))
mix = voice * 3.0 + mus * (1 - .45 * act)[:, None] * .32 + fx * .55 + amb * (1 - .3 * act)[:, None] * .6
mix = np.tanh(mix * 1.2) / np.tanh(1.2); mix = mix / max(1e-6, np.abs(mix).max()) * .89
with wave.open("mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------------- altyazı ----------------
def ts(x, ass=True):
    h = int(x // 3600); m_ = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m_:02d}:{s:05.2f}" if ass else f"{h:02d}:{m_:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
COL = {"A": "&H00F4F0FF", "AI": "&H00E0E8FF", "AF": "&H00C8E4FF", "S": "&H00FFF0E0", "SI": "&H00FFE6D2", "SF": "&H00F0E0C8", "C": "&H00B4DCFF"}
NAMES = {"A": "ADA", "AI": "ADA (iç ses)", "AF": "ADA", "S": "SELİM", "SI": "SELİM (iç ses)", "SF": "SELİM", "C": "ÇAYCI"}
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Sub,Caladea,52,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,0.5,0,1,2.6,1.2,2,220,220,96,1",
       "Style: Inner,Caladea,52,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,1,0,0,100,100,0.5,0,1,2.6,1.2,2,220,220,96,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
srt = []
for i, l in enumerate(LINES, 1):
    a, b = l["start"], l["start"] + l["dur"] + .35
    inner = VOICES[l["spk"]].get("inner")
    ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},{'Inner' if inner else 'Sub'},,0,0,0,,{{\\fad(180,180)\\c{COL[l['spk']]}}}{l['sub']}")
    srt += [str(i), f"{ts(a, False)} --> {ts(b, False)}", f"{NAMES[l['spk']]}: {l['sub']}", ""]
open("subs.ass", "w", encoding="utf-8").write("\n".join(ass) + "\n")
open("Bolum01_Son_Vapur_altyazi.srt", "w", encoding="utf-8").write("\n".join(srt))
print("audio ok", round(TOTAL, 2))
if __name__ == "__main__":
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    on = act > .5
    print("voice", round(db(voice[on]), 1), "mus", round(db(mus), 1), "fx", round(db(fx), 1), "amb", round(db(amb), 1))

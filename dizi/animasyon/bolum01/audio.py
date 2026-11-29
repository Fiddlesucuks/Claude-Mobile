import json, wave, math, numpy as np
from timing import P, SH, LINES, knock_times, clock_sec, corridor_sec

SR = 48000; TOTAL = P["total"]; n = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(1)
voice = np.zeros((n, 2), np.float32); mus = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32)

def add(buf, t, sig, gain=1.0, pan=0.0):
    s = int(t * SR)
    if s >= n or s < 0: return
    sig = sig[: n - s]
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    buf[s:s + len(sig)] += sig * gain

for l in LINES:
    w = wave.open(l["file"]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    if l["sub"].endswith("—"):
        k = int(len(a) * 0.82); a = a[:k]; a[-400:] *= np.linspace(1, 0, 400)[:, None]
    add(voice, l["start"], a)

T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, a):  # tek kutuplu alçak geçiren
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def lpf(x, fc):
    from scipy.signal import butter, lfilter
    b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x).astype(np.float32)
try:
    import scipy  # noqa
except ImportError:
    import subprocess, sys; subprocess.run([sys.executable, "-m", "pip", "install", "-q", "scipy"]); import scipy  # noqa

def s_ding():
    t = T(1.4); return (np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 5) * (t < .7) + np.sin(2 * np.pi * 1760 * t) * np.exp(-np.maximum(0, t - .12) * 4) * (t > .12)) * .35
def s_buzz():
    t = T(1.0); car = np.sign(np.sin(2 * np.pi * 150 * t)) * .5 + np.sin(2 * np.pi * 150 * t) * .5
    gate = ((t % .33) < .22).astype(np.float32); return lpf(car * gate, 900) * .5
def s_tap():
    t = T(.06); return rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-t * 120) * .3
def s_glitch():
    d = .45; x = rng.normal(0, 1, int(d * SR)).astype(np.float32)
    g = np.repeat(rng.random(int(d * 60)) > .45, SR // 60 + 1)[:len(x)]
    x = np.round(x * 3) / 3 * g; x += np.sign(np.sin(2 * np.pi * 60 * T(d))) * .3 * g
    return x * .28
def s_boom():
    t = T(3.0); f = 55 * np.exp(-t * .4) + 25
    ph = 2 * np.pi * np.cumsum(f) / SR
    b = np.sin(ph) * np.exp(-t * 1.3) * .9 + lpf(rng.normal(0, 1, len(t)).astype(np.float32), 300) * np.exp(-t * 6) * .8
    return b
def s_whoosh():
    t = T(.8); x = lpf(rng.normal(0, 1, len(t)).astype(np.float32), 1800); return x * np.sin(np.pi * t / .8) ** 2 * .35
def s_knock():
    t = T(.35); x = lpf(rng.normal(0, 1, len(t)).astype(np.float32), 400) * np.exp(-t * 45) * 1.6
    return x + np.sin(2 * np.pi * 105 * t) * np.exp(-t * 28) * .9 + np.sin(2 * np.pi * 230 * t) * np.exp(-t * 40) * .3
def s_creak():
    t = T(1.3); f = 160 + 60 * np.sin(2 * np.pi * .6 * t) + 25 * rng.standard_normal(len(t)).cumsum() / 400
    ph = 2 * np.pi * np.cumsum(f) / SR; x = (2 * ((ph / (2 * np.pi)) % 1) - 1)
    x *= (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2)
    return lpf(x.astype(np.float32), 2500) * np.sin(np.pi * t / 1.3) * .22
def s_tick(k=1.0):
    t = T(.04); return np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 250) * .35 * k + rng.normal(0, 1, len(t)) * np.exp(-t * 400) * .12 * k
def s_heart():
    t = T(.5); b = lambda d: np.sin(2 * np.pi * 52 * np.maximum(0, t - d)) * np.exp(-np.maximum(0, t - d) * 18) * (t >= d)
    return (b(0) + .7 * b(.18)) * .9

SFX = dict(ding=s_ding, buzz=s_buzz, tap=s_tap, glitch=s_glitch, boom=s_boom, whoosh=s_whoosh, creak=s_creak)
for e in P["sfx"]:
    if e["name"] in SFX: add(fx, e["t"], SFX[e["name"]]().astype(np.float32))
cs = SH["corridor"]["start"]
for kt in knock_times(): add(fx, cs + kt, s_knock().astype(np.float32), 1.0, rng.uniform(-.1, .1))

# saat tik takları
def ticks(shot, fn, gain):
    s = SH[shot]; last = math.floor(fn(0))
    for i in range(1, int(s["dur"] * 200)):
        t = i / 200; v = math.floor(fn(t))
        if v != last:
            sp = v - last; last = v
            add(fx, s["start"] + t, s_tick(gain if sp < 3 else gain * .5).astype(np.float32), 1.0, .2 * (1 if v % 2 else -1))
ticks("clock", clock_sec, 1.0); ticks("corridor", corridor_sec, .55)

# kalp atışı: saat sahnesinden ilk vuruşa kadar
hb0 = SH["clock"]["start"] + 1.0; hb1 = cs + knock_times()[0]; t = hb0; per = 1.0
while t < hb1 - .3:
    add(fx, t, s_heart().astype(np.float32), .55 + .35 * (t - hb0) / (hb1 - hb0)); per = max(.62, per - .015); t += per

# ---- müzik ----
tt = np.arange(n) / SR
def env_seg(a, b, fi=1.5, fo=1.5):
    return np.clip((tt - a) / fi, 0, 1) * np.clip((b - tt) / fo, 0, 1)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# 1) neşeli vlog müziği: buzz'a kadar
vs = SH["vlog"]; v0 = vs["start"]; v1 = v0 + vs["marks"]["buzz"]
prog = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]
def pluck(f, L=1.2):
    N = int(SR / f); buf = rng.uniform(-1, 1, N).astype(np.float32); out = np.zeros(int(L * SR), np.float32); idx = 0
    for i in range(len(out)):
        out[i] = buf[idx]; nxt = (idx + 1) % N; buf[idx] = .995 * .5 * (buf[idx] + buf[nxt]); idx = nxt
    return out
cache = {}
beat = 0.42; k = 0; t = v0 + .2
while t < v1:
    ch = prog[(k // 8) % 4]; m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
    if m not in cache: cache[m] = pluck(hz(m))
    add(mus, t, cache[m], .16, .3 * math.sin(k))
    if k % 2 == 0:
        bt = T(.25); add(mus, t, (np.sin(2 * np.pi * hz(ch[0] - 12) * bt) * np.exp(-bt * 8)).astype(np.float32), .25)
    if k % 4 == 2:
        bt = T(.15); add(mus, t, (rng.normal(0, 1, len(bt)) * np.exp(-bt * 30)).astype(np.float32), .05)
    k += 1; t += beat
# 2) karanlık drone: buzz'dan sona kadar, koridorda 15:00 sessizliğinde kesilir
d0 = v1; dE = TOTAL
drone = np.zeros(n, np.float32)
for m, g in [(38, .35), (45, .22), (50, .14), (51, .06)]:
    f = hz(m); drone += g * np.sin(2 * np.pi * f * tt + .3 * np.sin(2 * np.pi * .07 * tt)) + g * .5 * np.sin(2 * np.pi * f * 1.004 * tt)
noise = lpf(rng.normal(0, 1, n).astype(np.float32), 500) * .08 * (0.6 + 0.4 * np.sin(2 * np.pi * .11 * tt))
high = np.sin(2 * np.pi * hz(86) * tt) * .025 * (0.5 + 0.5 * np.sin(2 * np.pi * .3 * tt))
ph = SH["phone"]; high_env = env_seg(ph["start"] + 1, ph["start"] + ph["dur"], 3, 1)
cor = SH["corridor"]; silence_a = cs + cor["marks"]["laugh"] - 2.0; silence_b = cs + knock_times()[0] + .05
dr_env = env_seg(d0, dE, 2.5, 3.0) * (1 - np.clip((tt - silence_a) / 1.5, 0, 1) * (tt < silence_b))
rise = np.clip((tt - silence_b) / (SH["handle"]["start"] + SH["handle"]["marks"]["black"] - silence_b), 0, 1) * (tt >= silence_b)
hm = SH["handle"]["start"] + SH["handle"]["marks"]["black"]
riser = np.sin(2 * np.pi * (200 + 500 * rise ** 2) * tt) * .05 * rise ** 2 * (tt < hm)
dr = (drone + noise) * dr_env * (1 + .8 * rise) + high * high_env + riser
dr[(tt > hm) & (tt < hm + 1.6)] *= 0.0
mus += np.stack([dr, dr * .97], 1) * .55

# ducking
def ma(x, k):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); h = k // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + k - h, 0, len(x))
    return ((c[i1] - c[i0]) / k).astype(np.float32)
e = ma(np.abs(voice[:, 0]), int(.05 * SR))
act = (ma((e > .01).astype(np.float32), int(.5 * SR)) > 0).astype(np.float32)
act = ma(act, int(.3 * SR))
mix = voice * 1.0 + mus * (1 - .55 * act)[:, None] + fx * .8
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix = mix / max(1e-6, np.abs(mix).max()) * .9
with wave.open("mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

def ts(x, ass=True):
    h = int(x // 3600); m_ = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m_:02d}:{s:05.2f}" if ass else f"{h:02d}:{m_:02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
COL = {"D": "&H00FFFFFF", "PD": "&H00C8E6FF", "K": "&H00B8F0C8", "E": "&H008CB4FF"}
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Sub,DejaVu Sans,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,1,0,0,0,100,100,0,0,1,3,1.5,2,220,220,110,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
NAMES = {"D": "DEFNE", "PD": "VİDEODAKİ DEFNE", "K": "KEREM", "E": "KAPIDAKİ SES"}
srt = []
for i, l in enumerate(LINES, 1):
    a, b = l["start"], l["start"] + l["dur"] + .25
    ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\fad(120,120)\\c{COL[l['spk']]}}}{l['sub']}")
    srt += [str(i), f"{ts(a, False)} --> {ts(b, False)}", f"{NAMES[l['spk']]}: {l['sub']}", ""]
open("subs.ass", "w", encoding="utf-8").write("\n".join(ass) + "\n")
open("Bolum01_Yarin_Yuklendi_altyazi.srt", "w", encoding="utf-8").write("\n".join(srt))
print("audio ok", round(TOTAL, 2))

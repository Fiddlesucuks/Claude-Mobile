import json, wave, subprocess, os, numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
from content import SHOTS, VOICES

VD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "animasyon", "voices")
FPS = 30
os.makedirs("vo", exist_ok=True)
models = {}
def model(n):
    if n not in models: models[n] = PiperVoice.load(f"{VD}/tr_TR-{n}-medium.onnx")
    return models[n]

def read_wav(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1), w.getframerate()

plan = dict(shots=[], lines=[], sfx=[]); T = 0.0; li = 0
for si, sh in enumerate(SHOTS):
    t = 0.0; marks = {}; lines = []
    for it in sh["items"]:
        k = it[0]
        if k == "pause": t += it[1]
        elif k == "mark": marks[it[1]] = t
        elif k == "sfx": plan["sfx"].append(dict(name=it[1], t=T + t))
        elif k == "line":
            spk, sub, say, emo = it[1:]
            vc = VOICES[spk]; raw = f"vo/{li:03d}_raw.wav"; out = f"vo/{li:03d}.wav"
            with wave.open(raw, "wb") as w:
                model(vc["model"]).synthesize_wav(say or sub, w, syn_config=SynthesisConfig(length_scale=vc["ls"], noise_scale=0.62, noise_w_scale=0.8))
            af = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                  + vc["af"] + ",acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aresample=48000")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ac", "2", out], check=True)
            a, sr = read_wav(out); dur = len(a) / sr
            n = int(dur * FPS) + 1; hop = sr // FPS
            env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
            env = np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1.2)
            ln = dict(idx=li, shot=si, spk=spk, sub=sub, emo=emo, file=out, local=t, start=T + t, dur=dur, env=[round(float(x), 3) for x in env])
            lines.append(ln); plan["lines"].append(ln); t += dur; li += 1
    dur = max(t, sh.get("min", 0))
    plan["shots"].append(dict(key=sh["key"], start=T, dur=dur, marks=marks, lines=[l["idx"] for l in lines]))
    T += dur
plan["total"] = T
json.dump(plan, open("plan.json", "w"), ensure_ascii=False)
for s in plan["shots"]: print(f'{s["key"]:9s} {s["start"]:7.2f} +{s["dur"]:6.2f}')
print("TOTAL", round(T, 2))

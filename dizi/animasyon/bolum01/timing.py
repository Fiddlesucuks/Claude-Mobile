import json
P = json.load(open("plan.json"))
SH = {s["key"]: s for s in P["shots"]}
LINES = P["lines"]

def sfx_local(key, name):
    s = SH[key]
    return [x["t"] - s["start"] for x in P["sfx"] if x["name"] == name and s["start"] - 1e-6 <= x["t"] < s["start"] + s["dur"]]

KNOCK_PATTERN = {"knock3": [0, .26, .52], "knock3slow": [0, .75, 1.5]}
def knock_times():
    out = []
    for n, offs in KNOCK_PATTERN.items():
        for t0 in sfx_local("corridor", n): out += [t0 + o for o in offs]
    return sorted(out)

# Saat sürekliliği: koridorda 15:00:00, "laugh" işaretinden 0.5 sn önce
def corridor_sec(t):
    c = SH["corridor"]; return 15 * 3600 - (c["marks"]["laugh"] - 0.5) + t
def clock_sec(t):
    s0 = 14 * 3600 + 57 * 60; end = corridor_sec(0); d = SH["clock"]["dur"]
    if t < 1.6: return s0 + t
    a, b = 1.6, d - 1.8
    if t < b:
        u = (t - a) / (b - a); u = u * u * (3 - 2 * u)
        return (s0 + a) + ((end - 1.8) - (s0 + a)) * u
    return end - (d - t)

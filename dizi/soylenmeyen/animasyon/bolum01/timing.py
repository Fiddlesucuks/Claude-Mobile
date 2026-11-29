import json
P = json.load(open("plan.json"))
SH = {s["key"]: s for s in P["shots"]}
LINES = P["lines"]

def sfx_local(key, name):
    s = SH[key]
    return [x["t"] - s["start"] for x in P["sfx"] if x["name"] == name and s["start"] - 1e-6 <= x["t"] < s["start"] + s["dur"]]

def line_local(key, n):
    """Shot içindeki n'inci repliğin (başlangıç, süre) bilgisi."""
    l = LINES[SH[key]["lines"][n]]; return l["local"], l["dur"]

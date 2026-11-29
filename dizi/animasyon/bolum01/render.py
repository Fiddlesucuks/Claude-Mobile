import sys, os, subprocess
from engine import *
from characters import *
from timing import P, SH, LINES, sfx_local, knock_times, corridor_sec, clock_sec

def talk(key, spk, t, default="neutral"):
    m = 0.0; emo = default; speaking = False
    for i in SH[key]["lines"]:
        l = LINES[i]
        if l["spk"] != spk: continue
        if l["local"] <= t + 0.05: emo = l["emo"]
        if l["local"] <= t < l["local"] + l["dur"]:
            e = l["env"]; k = int((t - l["local"]) * FPS)
            m = 0.6 * e[min(k, len(e) - 1)] + 0.4 * e[max(0, min(k - 1, len(e) - 1))]; speaking = True
    return m, emo, speaking

def state(key, spk, t, default="neutral", seed=0, mouth_k=1.0):
    m, emo, sp = talk(key, spk, t, default)
    st = dict(EMO[emo]); st["mouth"] = min(1, m * mouth_k); st["bob"] = -0.02 * m
    st["blink"] = blink(t, seed); return st, sp

def line_at(key, t):
    for i in SH[key]["lines"]:
        l = LINES[i]
        if l["local"] <= t < l["local"] + l["dur"]: return l
    return None

# ---------------- arka planlar ----------------
_bg = {}
def fill_poly(d, pts, c): d.polygon(pts, fill=c)

def bg_room():
    if "room" in _bg: return _bg["room"]
    a = grad((241, 220, 202), (222, 188, 166))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle([1320, 110, 1770, 650], fill=(250, 246, 240))
    sky = Image.fromarray((grad((150, 196, 236), (218, 234, 246), 410, 500) * 255).astype(np.uint8)); im.paste(sky, (1340, 130))
    d = ImageDraw.Draw(im)
    for c in [(1500, 520, 1640, 560), (1380, 560, 1760, 640)]: d.ellipse(c, fill=(120, 160, 120))
    d.rectangle([1540, 130, 1550, 630], fill=(250, 246, 240)); d.rectangle([1340, 375, 1750, 385], fill=(250, 246, 240))
    d.rectangle([1230, 66, 1860, 82], fill=(120, 90, 70))
    d.rounded_rectangle([1245, 76, 1365, 780], 40, fill=(196, 112, 104)); d.rounded_rectangle([1725, 76, 1845, 780], 40, fill=(196, 112, 104))
    for x in (1275, 1305, 1335, 1755, 1785, 1815): d.line([(x, 90), (x, 770)], fill=(176, 98, 92), width=4)
    d.rectangle([110, 330, 610, 348], fill=(150, 104, 72))
    rng = random.Random(3); x = 130; pal = [(70, 96, 140), (180, 70, 64), (220, 180, 80), (90, 130, 100), (120, 80, 120), (230, 220, 200)]
    while x < 470:
        w = rng.randint(24, 42); h = rng.randint(110, 165); c = rng.choice(pal)
        d.rectangle([x, 330 - h, x + w, 330], fill=c); d.rectangle([x + 4, 330 - h + 14, x + w - 4, 330 - h + 20], fill=shade(c, 1.3)); x += w + 3
    d.polygon([(520, 330), (590, 330), (580, 270), (530, 270)], fill=(196, 112, 80))
    for (a_, b_, c_, d_) in [(500, 190, 560, 275), (545, 170, 610, 270), (520, 150, 575, 240)]: d.ellipse([a_, b_, c_, d_], fill=(86, 140, 90))
    d.rectangle([170, 430, 430, 700], fill=(250, 248, 242)); d.rectangle([190, 450, 410, 680], fill=(130, 176, 196))
    d.polygon([(190, 680), (260, 560), (320, 640), (360, 590), (410, 680)], fill=(80, 110, 120)); d.ellipse([340, 480, 380, 520], fill=(250, 220, 140))
    d.rectangle([0, 930, 1920, 1080], fill=(176, 128, 92)); d.rectangle([0, 930, 1920, 942], fill=(198, 148, 110))
    pts = [(60 + i * 30, 70 + 95 * math.sin(math.pi * i / 38)) for i in range(39)]
    d.line(pts, fill=(80, 70, 60), width=2)
    im = im.filter(ImageFilter.GaussianBlur(2.4)); a = to_f(im)
    a = radial(a, 1550, 380, 320, (255, 240, 200), .3)
    for i, (px, py) in enumerate(pts[1::2]): glow_dot(a, px, py + 6, 7, (255, 200, 110), 1.0)
    a = radial(a, 960, 430, 520, (255, 240, 225), .1)
    _bg["room"] = np.clip(a, 0, 1); _bg["room_pts"] = pts; return _bg["room"]

def bg_dark_room():
    if "dark" not in _bg:
        a = cv2.GaussianBlur(bg_room(), (0, 0), 28) * 0.22
        r = random.Random(5)
        for _ in range(26): glow_dot(a, r.uniform(0, W), r.uniform(0, H * .7), r.uniform(18, 40), (255, 190, 110), r.uniform(.08, .2))
        _bg["dark"] = a
    return _bg["dark"]

SW, SHh = 1380, 650
def bg_inner():
    if "inner" in _bg: return _bg["inner"]
    a = grad((30, 38, 64), (12, 14, 26), SW, SHh)
    a = radial(a, 170, 210, 230, (255, 170, 100), .35)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle([1090, 0, SW, SHh], fill=(14, 15, 22)); d.rectangle([1080, 0, 1094, SHh], fill=(40, 40, 52))
    d.rectangle([1100, 0, 1106, SHh], fill=(150, 140, 110))
    d.rectangle([90, 330, 250, 520], fill=(36, 30, 30)); d.polygon([(110, 330), (230, 330), (200, 230), (140, 230)], fill=(200, 150, 90))
    im = im.filter(ImageFilter.GaussianBlur(3)); a = to_f(im)
    _bg["inner"] = a; return a

def bg_corridor():
    if "cor" in _bg: return _bg["cor"]
    a = grad((48, 52, 68), (24, 26, 34))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (520, 120), (520, 900), (0, 1080)], fill=(36, 39, 52))
    d.polygon([(1920, 0), (1400, 120), (1400, 900), (1920, 1080)], fill=(30, 33, 45))
    d.polygon([(0, 1080), (520, 900), (1400, 900), (1920, 1080)], fill=(44, 34, 30))
    for i in range(1, 9):
        xl = lerp(520, 0, i / 9); xr = lerp(1400, 1920, i / 9); yy = lerp(900, 1080, i / 9)
        d.line([(xl, yy), (xr, yy)], fill=(38, 30, 27), width=2)
    d.rectangle([520, 120, 1400, 900], fill=(42, 46, 60))
    d.rectangle([742, 170, 1178, 902], fill=(58, 48, 42))
    d.rectangle([768, 192, 1152, 900], fill=(86, 60, 44))
    for (y0, y1) in [(240, 520), (580, 860)]: d.rectangle([810, y0, 1110, y1], outline=(64, 44, 32), width=6)
    d.ellipse([950, 410, 970, 430], fill=(150, 150, 140)); d.ellipse([954, 414, 966, 426], fill=(20, 20, 24))
    d.rounded_rectangle([1090, 560, 1124, 680], 10, fill=(150, 146, 132))
    d.rounded_rectangle([1000, 588, 1112, 610], 10, fill=(176, 172, 158))
    d.rectangle([1440, 300, 1470, 316], fill=(90, 80, 70))
    d.polygon([(1430, 312), (1490, 316), (1540, 720), (1400, 760)], fill=(26, 28, 36))
    im = im.filter(ImageFilter.GaussianBlur(1.2)); a = to_f(im)
    a = radial(a, 960, 330, 380, (120, 130, 160), .12)
    _bg["cor"] = a; return a

def bg_handle():
    if "hdl" in _bg: return _bg["hdl"]
    a = grad((110, 76, 54), (70, 48, 34))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = 0.04 * np.sin(xx / 9 + 3 * np.sin(yy / 140) + 2 * np.sin(xx / 61)) + 0.02 * np.sin(xx / 3.1 + yy / 400)
    a = a * (1 + g[..., None])
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 120, H], fill=(40, 32, 28)); d.rectangle([120, 0, 132, H], fill=(230, 190, 130))
    d.rectangle([420, 140, 820, 940], outline=(80, 54, 38), width=10)
    d.rounded_rectangle([1070, 420, 1170, 760], 28, fill=(150, 146, 134)); d.rounded_rectangle([1078, 428, 1162, 752], 24, fill=(176, 172, 160))
    d.ellipse([1104, 650, 1136, 682], fill=(30, 30, 30)); d.rectangle([1114, 668, 1126, 712], fill=(30, 30, 30))
    im = im.filter(ImageFilter.GaussianBlur(1.0)); a = to_f(im)
    a = radial(a, 130, 540, 200, (255, 200, 130), .35)
    _bg["hdl"] = a; return a

# ---------------- ortak UI ----------------
def notif(a, cy, title, body, alpha=1.0, right="şimdi"):
    x0, x1 = W // 2 - 520, W // 2 + 520; y0, y1 = int(cy - 80), int(cy + 80)
    p = Pen(x0 - 20, y0 - 20, x1 + 20, y1 + 30)
    p.rrect(x0, y0 + 8, x1, y1 + 8, 40, (0, 0, 0, 90))
    p.rrect(x0, y0, x1, y1, 40, (40, 40, 48, 240))
    p.rrect(x0 + 30, y0 + 30, x0 + 130, y0 + 130, 26, (150, 70, 210, 255))
    p.text(x0 + 80, y0 + 80, "D", 58, (255, 255, 255), anchor="mm")
    p.text(x0 + 160, y0 + 42, title, 34, (255, 255, 255))
    p.text(x0 + 160, y0 + 92, body, 30, (210, 210, 218), bold=False)
    p.text(x1 - 30, y0 + 42, right, 26, (160, 160, 170), bold=False, anchor="ra")
    p.onto(a, alpha=alpha)

def glitch(a, amt, seed):
    if amt <= 0.01: return a
    r = random.Random(seed); b = a.copy()
    sh = int(18 * amt) + 1
    b[..., 0] = np.roll(a[..., 0], sh, 1); b[..., 2] = np.roll(a[..., 2], -sh, 1)
    for _ in range(int(3 + 10 * amt)):
        y0 = r.randint(0, H - 20); hh = r.randint(6, int(20 + 90 * amt)); dx = r.randint(-int(120 * amt) - 1, int(120 * amt) + 1)
        b[y0:y0 + hh] = np.roll(b[y0:y0 + hh], dx, 1)
        if r.random() < .3 * amt: b[y0:y0 + hh] += r.uniform(-.2, .3)
    return b

def vlog_ui(a, t):
    p = Pen(0, 0, W, 200)
    if int(t * 1.6) % 2 == 0: p.ellipse(78, 66, 110, 98, (230, 40, 40, 255))
    p.text(126, 82, "REC", 34, (255, 255, 255), anchor="lm")
    tc = 734 + t; p.text(W - 90, 82, f"00:{int(tc // 60):02d}:{int(tc % 60):02d}:{int((tc % 1) * 30):02d}", 32, (255, 255, 255), anchor="rm", mono=True)
    p.rrect(W - 420, 68, W - 360, 96, 5, None, (255, 255, 255, 255), 3); p.rect(W - 415, 73, W - 380, 91, (255, 255, 255, 255))
    p.onto(a)
    q = Pen(0, 0, W, H, ss=1)
    for (x, y, sx, sy) in [(50, 50, 1, 1), (W - 50, 50, -1, 1), (50, H - 50, 1, -1), (W - 50, H - 50, -1, -1)]:
        q.line([(x, y + sy * 70), (x, y), (x + sx * 70, y)], (255, 255, 255, 200), 4)
    q.onto(a)

# ---------------- sahneler ----------------
def shot_cold(t, fi):
    s = SH["cold"]; mk = s["marks"]; a = np.zeros((H, W, 3), np.float32) + np.array([5, 5, 9], np.float32) / 255
    a = radial(a, W / 2, H * .35, 500, (60, 50, 120), .25)
    put_text(a, "00:00", 190, W // 2, 520, (255, 255, 255), alpha=.18 * ease((t) / 1.0) * (1 - ease((t - mk["title"]) / .3)), bold=False, shadow=False)
    if mk["notif"] <= t < mk["title"]:
        u = eout((t - mk["notif"]) / .5); notif(a, lerp(-120, 170, u), "Defne Günlük", "yeni bir video yükledi: SON VİDEO")
    if t >= mk["title"]:
        tt = t - mk["title"]; fade = 1 - ease((t - (s["dur"] - .8)) / .8)
        put_text(a, "PLANLANMIŞ YAYIN", 150, W // 2, 470, (245, 245, 250), alpha=fade)
        put_text(a, "BÖLÜM 1  ·  YARIN YÜKLENDİ", 52, W // 2, 610, (230, 70, 70), alpha=ease((tt - .8) / .8) * fade)
        g = max(0, 1 - tt / .5) + (0.5 if 2.2 < tt < 2.32 else 0)
        a = glitch(a, g, fi)
    elif mk["title"] - .25 < t: a = glitch(a, .7, fi)
    return finish(a, fi, vig=.5, gr=.03)

def shot_vlog(t, fi):
    s = SH["vlog"]; mk = s["marks"]; a = bg_room().copy()
    st, sp = state("vlog", "D", t, "happy", seed=1)
    _, kemo, ksp = talk("vlog", "K", t)
    kl = [LINES[i] for i in s["lines"] if LINES[i]["spk"] == "K"][0]
    if kl["local"] <= t < mk["buzz"]:
        st.update(EMO["happy"]); st["mouth"] = 0.25 + 0.15 * abs(math.sin(t * 14)); st["bob"] = -0.03 * abs(math.sin(t * 9))
    after = t >= mk["buzz"]
    if after and not sp: st["look"] = (-0.5, 0.95)
    st["tilt"] = 0.04 * math.sin(t * .9) if not after else 0.0
    p = Pen(560, 0, 1360, H)
    person(p, 960, 400, 160, DEFNE, st)
    if after:
        u = eout((t - mk["buzz"] - .15) / .6); py = lerp(1250, 860, u)
        p.rrect(690, py - 140, 850, py + 140, 24, (24, 24, 30, 255)); p.rrect(700, py - 128, 840, py + 128, 18, (190, 210, 240, 255))
        p.rrect(708, py - 110, 832, py - 70, 8, (60, 60, 70, 255))
        hand(p, 690, py + 60, 60, DEFNE["skin"], 70); hand(p, 850, py + 60, 60, DEFNE["skin"], -70)
    p.onto(a)
    if after: a = radial(a, 770, 860, 160, (150, 180, 255), .25 * eout((t - mk["buzz"]) / .8))
    sx, sy = shake(t, 7, 11, 1.2)
    z = 1.0 + 0.04 * t / s["dur"]; rot = 0.4 * math.sin(t * .7); dy = 0
    if t >= mk["drop"]:
        u = ein((t - mk["drop"]) / .75); rot += 28 * u; dy = -1000 * u
        k = int(1 + 60 * math.sin(math.pi * clamp(u)))
        a = camera(a, z, dx=sx, dy=sy + dy, rot=rot); a = cv2.blur(a, (3, k))
    else:
        a = camera(a, z, dx=sx, dy=sy, rot=rot)
    if t < mk["drop"] + .4: vlog_ui(a, t)
    if mk["buzz"] <= t < mk["buzz"] + 1.2:
        a += 0.0
    f = finish(a, fi, vig=.35, gr=.02)
    return f * (1 - ease((t - mk["drop"] - .5) / .5))

def inner_frame(t, fi, mk):
    a = bg_inner().copy()
    st, sp = state("phone", "PD", t, "scared", seed=4, mouth_k=0.75)
    r = 135; hx, hy = 690, 300
    if t >= mk["close"]:
        u = ease((t - mk["close"]) / 1.5); r = lerp(135, 175, u); hy = lerp(300, 330, u)
    if mk["lookdoor"] <= t < mk["lookdoor"] + 1.1:
        st["look"] = (1.0, 0.0); st["tilt"] = 0.06
    jx, jy = shake(t, 4, 9, 2.0)
    p = Pen(hx - 2.2 * r + jx, hy - 1.4 * r + jy, hx + 2.2 * r + jx, SHh)
    person(p, hx + jx, hy + jy, r, PAST_DEFNE, st)
    p.onto(a, tint=(0.7, 0.74, 0.95))
    a = radial(a, hx - 300, hy, 300, (255, 160, 90), .12)
    # VHS
    a[::3] *= 0.88
    b = a.copy(); b[..., 0] = np.roll(a[..., 0], 3, 1); b[..., 2] = np.roll(a[..., 2], -2, 1); a = b
    rng = np.random.default_rng(fi); a += rng.normal(0, .035, (SHh, SW, 1)).astype(np.float32)
    rr = random.Random(fi // 3)
    if rr.random() < .12:
        y0 = rr.randint(0, SHh - 40); a[y0:y0 + 30] = np.roll(a[y0:y0 + 30], rr.randint(-40, 40), 1)
    pp = Pen(0, 0, SW, 80, ss=1)
    pp.text(SW - 30, 40, "● REC", 28, (255, 70, 70), anchor="rm"); pp.onto(a)
    return np.clip(a, 0, 1)

def shot_phone(t, fi):
    s = SH["phone"]; mk = s["marks"]; a = bg_dark_room().copy()
    x0, y0 = 270, 215
    if t < mk["flash48"]:
        p = Pen(0, 0, W, H)
        p.rrect(220, 180, 1700, 900, 70, (20, 20, 24, 255)); p.rrect(226, 186, 1694, 894, 66, (34, 34, 40, 255))
        p.ellipse(238, 528, 256, 546, (10, 10, 12, 255))
        p.onto(a)
        if t < mk["play"]:
            inner = bg_inner() * 0.6
        elif t < mk["cut"]:
            inner = inner_frame(t - mk["play"] + 0.0, fi, {k: v - mk["play"] for k, v in mk.items()}) if False else inner_frame(t, fi, mk)
        else:
            rng = np.random.default_rng(fi); inner = rng.uniform(0, 1, (SHh, SW, 1)).astype(np.float32).repeat(3, 2) * (0.6 if t < mk["cut"] + .25 else 0.03)
        inner = inner.copy()
        ui = Pen(0, 0, SW, SHh)
        ui.rect(0, 0, SW, 90, (0, 0, 0, 120))
        ui.text(30, 30, "SON VİDEO", 30, (255, 255, 255))
        ui.text(30, 66, "Defne Günlük  ·  Planlanmış yayın: YARIN", 22, (220, 220, 220), bold=False)
        if t < mk["play"]:
            ui.ellipse(SW / 2 - 70, SHh / 2 - 70, SW / 2 + 70, SHh / 2 + 70, (0, 0, 0, 150))
            ui.poly([(SW / 2 - 22, SHh / 2 - 38), (SW / 2 - 22, SHh / 2 + 38), (SW / 2 + 40, SHh / 2)], (255, 255, 255, 255))
        prog = clamp((t - mk["play"]) / (mk["cut"] - mk["play"])) if t >= mk["play"] else 0
        ui.rect(30, SHh - 40, SW - 30, SHh - 34, (255, 255, 255, 90)); ui.rect(30, SHh - 40, 30 + (SW - 60) * prog, SHh - 34, (230, 40, 40, 255))
        ui.ellipse(30 + (SW - 60) * prog - 9, SHh - 46, 30 + (SW - 60) * prog + 9, SHh - 28, (230, 40, 40, 255))
        sec = int(prog * 52); ui.text(SW - 30, SHh - 62, f"0:{sec:02d} / 0:52", 22, (230, 230, 230), anchor="rm", bold=False)
        ui.onto(inner, alpha=1.0 if t < mk["play"] + 2.5 or t > mk["cut"] - 1 else 0.35)
        a[y0:y0 + SHh, x0:x0 + SW] = inner
        a = radial(a, 960, 540, 700, (120, 140, 200), .12)
        hp = Pen(0, 560, W, H)
        sk = shade(DEFNE["skin"], .5); sl = shade(DEFNE["shirt"], .45)
        hp.line([(-60, 1150), (150, 900)], sl, 180); hp.line([(1980, 1150), (1770, 900)], sl, 180)
        hp.ellipse(110, 760, 300, 960, sk); hp.line([(230, 850), (262, 760)], sk, 46); hp.ellipse(240, 735, 284, 779, sk)
        hp.ellipse(1620, 760, 1810, 960, sk); hp.line([(1690, 850), (1658, 760)], sk, 46); hp.ellipse(1636, 735, 1680, 779, sk)
        hp.onto(a)
        u = ease((t - mk["play"]) / (mk["cut"] - mk["play"])); z = 1.0 + 0.3 * u
        if t > mk["close"]: z += 0.06 * ease((t - mk["close"]) / 2)
        sx, sy = shake(t, 5, 3, 1.4)
        a = camera(a, z, 960, 540, sx, sy, 0.6 * math.sin(t * .5))
        g = 0.8 if (mk["play"] <= t < mk["play"] + .25) or (mk["cut"] - .1 <= t < mk["cut"] + .3) else 0
        a = glitch(a, g, fi)
        return finish(a, fi, vig=.6, gr=.03)
    tt = t - mk["flash48"]; a = np.zeros((H, W, 3), np.float32)
    on = (int(tt * 12) % 3 != 0) if tt < 0.6 else (tt < 1.8 and not (1.1 < tt < 1.18))
    if on:
        put_text(a, "4/8", 300, W // 2, H // 2, (255, 255, 255), mono=True)
        a = glitch(a, .5 if tt < .6 else .1, fi)
    return finish(a, fi, vig=.4, gr=.04)

def cam_target(key, t, xs, default=960):
    cx = default
    for i in SH[key]["lines"]:
        l = LINES[i]
        if l["spk"] in xs: cx = lerp(cx, xs[l["spk"]], ease((t - l["local"] + .4) / .9))
    return cx

def shot_twoshot(t, fi):
    s = SH["twoshot"]; a = bg_room().copy()
    std, spd = state("twoshot", "D", t, "scared", seed=5)
    stk, spk_ = state("twoshot", "K", t, "nervous", seed=6)
    std["look"] = (0.9, 0.05); stk["look"] = (-0.9, 0.05)
    last = LINES[s["lines"][-1]]
    if t >= last["local"] - .1: std["look"] = (-0.8, -0.8); stk["look"] = (-0.7, -0.8)
    p = Pen(300, 0, 1700, H)
    person(p, 640, 480, 125, DEFNE, std)
    hp_y = 480 + 125 * 3.35
    p.rrect(580, hp_y - 70, 700, hp_y + 70, 16, (24, 24, 30, 255)); p.rrect(588, hp_y - 62, 692, hp_y + 62, 12, (40, 46, 70, 255))
    hand(p, 580, hp_y + 40, 48, DEFNE["skin"], 70); hand(p, 700, hp_y + 40, 48, DEFNE["skin"], -70)
    person(p, 1300, 470, 132, KEREM, stk)
    p.onto(a)
    cx = cam_target("twoshot", t, {"D": 820, "K": 1120})
    sx, sy = shake(t, 3, 21)
    a = camera(a, 1.12, cx, 560, sx, sy)
    f = finish(a, fi, grade=(.78, .8, .92), vig=.65, gr=.025, contrast=1.05)
    letterbox(f); return f * ease(t / .5)

def draw_clock(p, cx, cy, R, sec, face=(246, 242, 232), rim=(80, 58, 44)):
    p.ellipse(cx - R + 10, cy - R + 18, cx + R + 10, cy + R + 18, (0, 0, 0, 80))
    p.ellipse(cx - R, cy - R, cx + R, cy + R, rim); p.ellipse(cx - R * .9, cy - R * .9, cx + R * .9, cy + R * .9, face)
    ink = (30, 30, 34)
    for i in range(60):
        a_ = math.radians(i * 6); L = .12 if i % 5 == 0 else .05; w = .022 if i % 5 == 0 else .008
        p.line([(cx + math.sin(a_) * R * .84, cy - math.cos(a_) * R * .84), (cx + math.sin(a_) * R * (.84 - L), cy - math.cos(a_) * R * (.84 - L))], ink, R * w)
    if R > 150:
        for n in range(1, 13):
            a_ = math.radians(n * 30); p.text(cx + math.sin(a_) * R * .6, cy - math.cos(a_) * R * .6, str(n), R * .15, ink, anchor="mm")
    hh = (sec / 3600) % 12; mm = (sec / 60) % 60; ss = math.floor(sec % 60)
    def hand_(ang, L, w, c, back=.12):
        a_ = math.radians(ang)
        p.line([(cx - math.sin(a_) * R * back, cy + math.cos(a_) * R * back), (cx + math.sin(a_) * R * L, cy - math.cos(a_) * R * L)], c, R * w)
    hand_(hh * 30, .45, .05, ink); hand_(mm * 6, .7, .035, ink); hand_(ss * 6, .78, .012, (200, 40, 40), .2)
    p.ellipse(cx - R * .04, cy - R * .04, cx + R * .04, cy + R * .04, (200, 40, 40))

def shot_clock(t, fi):
    s = SH["clock"]; a = grad((180, 168, 156), (130, 120, 112))
    a = radial(a, 960, 520, 600, (255, 230, 200), .1)
    sec = clock_sec(t)
    p = Pen(500, 60, 1420, 1020)
    draw_clock(p, 960, 520, 400, sec)
    p.onto(a)
    z = 1.0 + 0.18 * ease(t / s["dur"])
    a = camera(a, z, 960, 520, *shake(t, 2, 4))
    hh = int(sec // 3600); mm = int(sec % 3600 // 60)
    f = finish(a, fi, grade=(.85, .85, .9), vig=.7, gr=.03)
    put_text(f, f"{hh:02d}:{mm:02d}", 64, W - 200, 130, (255, 255, 255), alpha=.85, mono=True)
    letterbox(f); return f

def shot_corridor(t, fi):
    s = SH["corridor"]; mk = s["marks"]; a = bg_corridor().copy()
    ks = knock_times(); door_dx = 0.0; cam_k = 0.0
    for kt in ks:
        if kt <= t: e = math.exp(-(t - kt) * 18); door_dx += 5 * e * math.sin((t - kt) * 90); cam_k += e
    k1 = ks[0] if ks else 1e9
    feet = ease((t - (k1 - 1.0)) / .5)
    strip = 0.9 + (0.1 * math.sin(t * 37) if t > LINES[s["lines"][-1]]["local"] else 0)
    a[900:908, 770:1150] = a[900:908, 770:1150] * 0 + np.array([1.0, .78, .5], np.float32) * strip
    a = radial(a, 960, 920, 220, (255, 190, 120), .25 * strip)
    if feet > 0:
        for fx in (900, 1015):
            a[899:910, fx - 40:fx + 40] *= (1 - .92 * feet)
    if abs(door_dx) > .3:
        reg = a[170:905, 740:1180].copy(); a[170:905, 740:1180] = np.roll(reg, int(door_dx), 1)
    pc = Pen(250, 250, 410, 410); draw_clock(pc, 330, 330, 72, corridor_sec(t)); pc.onto(a, tint=(.55, .58, .68))
    stk, ksp = state("corridor", "K", t, "nervous", seed=7)
    jump = 0.0
    if t >= k1: jump = -0.12 * math.exp(-(t - k1) * 6)
    step = ease((t - k1) / .6) if t >= k1 else 0
    p = Pen(250, 400, 1700, H)
    person_back(p, 600 - 30 * step, 650 + 15 * step, 95, DEFNE, dict(bob=jump))
    ktilt = -0.12 * ease((t - mk["laugh"]) / .4) * (1 - ease((t - k1) / .3)) if t >= mk["laugh"] else 0
    person_back(p, 1330, 640, 102, KEREM, dict(bob=jump - 0.03 * stk["mouth"], tilt=ktilt))
    p.onto(a, tint=(.42, .45, .55))
    sx, sy = shake(t, 2 + 14 * min(1, cam_k), 31, 1 + 6 * min(1, cam_k))
    z = 1.0 + 0.09 * ease(t / s["dur"])
    a = camera(a, z, 960, 560, sx, sy)
    f = finish(a, fi, grade=(.9, .92, 1.0), vig=.75, gr=.035)
    letterbox(f); return f

def shot_face(t, fi):
    s = SH["face"]; a = cv2.GaussianBlur(bg_corridor(), (0, 0), 14) * .7
    st, sp = state("face", "D", t, "scared", seed=8, mouth_k=0.6)
    st["look"] = (0.7, 0.1); st.update(wide=0.9)
    p = Pen(260, 0, 1660, H)
    person(p, 960, 500, 270, DEFNE, st)
    p.onto(a, tint=(.5, .55, .72))
    a = radial(a, 1500, 900, 420, (255, 170, 100), .18)
    z = 1.0 + 0.08 * ease(t / s["dur"])
    a = camera(a, z, 960, 470, *shake(t, 3, 41, 2))
    f = finish(a, fi, vig=.8, gr=.035, contrast=1.08); letterbox(f); return f

def shot_handle(t, fi):
    s = SH["handle"]; mk = s["marks"]
    if t >= mk["black"]: return np.zeros((H, W, 3), np.float32)
    a = bg_handle().copy()
    ang = 32 * ease((t - mk["turn"]) / .7) if t >= mk["turn"] else 0
    px, py = 1120, 560; L = 300
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    tip = (px - L * ca, py + L * sa)
    p = Pen(0, 0, W, H)
    nx, ny = sa, ca
    p.poly([(px + 26 * nx, py - 26 * ny + 0), (tip[0] + 26 * nx, tip[1] - 26 * ny), (tip[0] - 26 * nx, tip[1] + 26 * ny), (px - 26 * nx, py + 26 * ny)], (186, 182, 168, 255))
    p.ellipse(tip[0] - 28, tip[1] - 28, tip[0] + 28, tip[1] + 28, (186, 182, 168, 255))
    p.ellipse(px - 46, py - 46, px + 46, py + 46, (200, 196, 182, 255)); p.ellipse(px - 30, py - 30, px + 30, py + 30, (160, 156, 144, 255))
    p.line([(px - 6, py - 22), (tip[0] - 6, tip[1] - 22)], (235, 232, 222, 255), 6)
    u = eout((t - mk["reach"]) / 1.4) if t >= mk["reach"] else 0
    grab = (px - L * .62 * ca, py + L * .62 * sa)
    hx, hy = lerp(1750, grab[0], u), lerp(1250, grab[1] + 40, u)
    sleeve = KEREM["shirt"]
    p.line([(2100, 1500), (hx + 160, hy + 150)], sleeve, 230)
    p.line([(hx + 160, hy + 150), (hx + 40, hy + 40)], shade(KEREM["skin"], .8), 120)
    hand(p, hx, hy, 85, shade(KEREM["skin"], .85), -40 + 25 * u)
    p.onto(a)
    a = radial(a, 960, 540, 900, (0, 0, 0), .0)
    m, _, sp = talk("handle", "D", t)
    sh_ = shake(t, 2 + (16 if sp else 0) + 6 * (t > mk["turn"]), 51, 3)
    a = camera(a, 1.0 + .06 * ease(t / s["dur"]), 1000, 560, *sh_)
    f = finish(a, fi, grade=(.62, .62, .72), vig=.85, gr=.04, contrast=1.1)
    letterbox(f); return f

def shot_end(t, fi):
    s = SH["end"]; mk = s["marks"]; a = np.zeros((H, W, 3), np.float32) + np.array([5, 5, 9], np.float32) / 255
    if t >= mk["notif"]:
        u = eout((t - mk["notif"]) / .5); al = 1 - ease((t - mk["next"] - 0.0) / .4) * .0
        notif(a, lerp(-120, 200, u), "Defne Günlük", "yeni bir video planladı: 5/8  ·  Yarın 09:00", right="planlandı")
    if t >= mk["next"]:
        u = ease((t - mk["next"]) / .8)
        put_text(a, "SONRAKİ BÖLÜM", 40, W // 2, 470, (230, 70, 70), alpha=u)
        put_text(a, "KAPININ ARKASI", 120, W // 2, 570, (245, 245, 250), alpha=u)
    if t >= mk["ask"]:
        u = ease((t - mk["ask"]) / .8)
        put_text(a, "Sizce kapıyı açmalı mıydı? Yorumlara yazın.", 44, W // 2, 760, (235, 235, 240), alpha=u, bold=False)
        put_text(a, "ABONE OL  ·  BİLDİRİMLERİ AÇ", 34, W // 2, 840, (150, 150, 165), alpha=u)
    a *= 1 - ease((t - (s["dur"] - .8)) / .8)
    if mk["notif"] <= t < mk["notif"] + .25: a = glitch(a, .5, fi)
    return finish(a, fi, vig=.5, gr=.03)

SHOTFN = dict(cold=shot_cold, vlog=shot_vlog, phone=shot_phone, twoshot=shot_twoshot, clock=shot_clock,
              corridor=shot_corridor, face=shot_face, handle=shot_handle, end=shot_end)

def u8(f): return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def render_shot(key):
    s = SH[key]; n = int(round(s["dur"] * FPS)); idx = [x["key"] for x in P["shots"]].index(key)
    out = f"clips/{idx:02d}_{key}.mp4"; os.makedirs("clips", exist_ok=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    gi = int(round(s["start"] * FPS))
    for i in range(n):
        pr.stdin.write(u8(SHOTFN[key](i / FPS, gi + i)).tobytes())
    pr.stdin.close(); pr.wait(); return out, n

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "test":
        os.makedirs("test", exist_ok=True)
        keys = sys.argv[2:] or list(SHOTFN)
        for key in keys:
            s = SH[key]; ts = [s["dur"] * k for k in (.15, .5, .85)] + [m + .3 for m in s["marks"].values()]
            ims = [Image.fromarray(u8(SHOTFN[key](min(t, s["dur"] - .05), 1))).resize((640, 360)) for t in ts[:6]]
            sheet = Image.new("RGB", (640 * 3, 360 * ((len(ims) + 2) // 3)))
            for j, im in enumerate(ims): sheet.paste(im, (640 * (j % 3), 360 * (j // 3)))
            sheet.save(f"test/{key}.jpg", quality=85)
        print("ok")
    elif mode == "all":
        from multiprocessing import Pool
        keys = sorted(SHOTFN, key=lambda k: -SH[k]["dur"])
        with Pool(4) as pool:
            for out, n in pool.imap_unordered(render_shot, keys): print(out, n, flush=True)
        with open("clips/list.txt", "w") as f:
            for i, s in enumerate(P["shots"]): f.write(f"file '{i:02d}_{s['key']}.mp4'\n")

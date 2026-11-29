import sys, os, subprocess
from engine import *
from characters import *
from timing import P, SH, LINES, line_local
from content import VOICES

SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
_ff = {}
def FF(path, px):
    if (path, px) not in _ff: _ff[(path, px)] = ImageFont.truetype(path, px)
    return _ff[(path, px)]

def put_serif(a, t, px, cx, cy, fill=(240, 236, 228), alpha=1.0, spacing=0, path=SERIF, glow=0.0):
    f = FF(path, px); d0 = ImageDraw.Draw(Image.new("L", (4, 4)))
    ws = [d0.textlength(ch, font=f) for ch in t]; tw = sum(ws) + spacing * (len(t) - 1)
    pad = 40; im = Image.new("L", (int(tw) + pad * 2, int(px * 1.5) + pad * 2), 0); d = ImageDraw.Draw(im)
    x = pad
    for ch, w in zip(t, ws): d.text((x, pad), ch, font=f, fill=255); x += w + spacing
    m = np.asarray(im, np.float32)[..., None] / 255
    L = np.concatenate([m * np.array(fill, np.float32) / 255, m], 2) * alpha
    if glow:
        g = cv2.GaussianBlur(m, (0, 0), px * .25)[..., None] * glow * alpha
        L[..., :3] += g * np.array(fill, np.float32) / 255
    h, w = L.shape[:2]; comp(a, L, int(cx - w / 2), int(cy - h / 2 + px * .1))

# ---------------- konuşma / yüz durumu ----------------
def face(key, t, spoken, inner=None, default="neutral", seed=0, mouth_k=1.0):
    m = 0.0; emo = default
    for i in SH[key]["lines"]:
        l = LINES[i]
        if l["spk"] not in (spoken, inner): continue
        if l["local"] <= t + 0.05: emo = l["emo"]
        if l["spk"] == spoken and l["local"] <= t < l["local"] + l["dur"]:
            e = l["env"]; k = int((t - l["local"]) * FPS)
            m = 0.6 * e[min(k, len(e) - 1)] + 0.4 * e[max(0, min(k - 1, len(e) - 1))]
    st = dict(EMO[emo]); st["mouth"] = min(1, m * mouth_k); st["bob"] = -0.02 * m + 0.012 * math.sin(t * 1.6 + seed)
    st["blink"] = blink(t, seed); return st

def seg(t, a, d): return clamp((t - a) / d)

# ---------------- iç mekân: tek nokta perspektif ----------------
FOC, VX, VY, CAMY = 1000.0, 960.0, 470.0, 1.3
def proj(X, Y, Z): return (VX + FOC * X / Z, VY + FOC * (CAMY - Y) / Z)
ROWS = [2.4 + 0.75 * k for k in range(9)]
BLOCKS = [(-2.45, -0.55), (0.55, 2.45)]
_bg = {}

def quad(d, pts, c, ss=1): d.polygon([(x * ss, y * ss) for x, y in pts], fill=c)

def bg_interior():
    if "int" in _bg: return _bg["int"]
    ss = 2; im = Image.new("RGB", (W * ss, H * ss), (20, 22, 28)); d = ImageDraw.Draw(im)
    Zn, Zf, XL, XR, YT = 1.0, 9.0, -2.6, 2.6, 2.4
    P_ = lambda X, Y, Z: proj(X, Y, Z)
    quad(d, [P_(XL, YT, Zn), P_(XR, YT, Zn), P_(XR, YT, Zf), P_(XL, YT, Zf)], (150, 148, 142), ss)
    quad(d, [P_(XL, 0, Zn), P_(XR, 0, Zn), P_(XR, 0, Zf), P_(XL, 0, Zf)], (92, 74, 62), ss)
    for k in range(-6, 7):  # zemin çizgileri
        X = k * 0.42; d.line([tuple(v * ss for v in P_(X, 0, Zn)), tuple(v * ss for v in P_(X, 0, Zf))], fill=(84, 67, 56), width=2 * ss)
    for s, XW in ((-1, XL), (1, XR)):
        quad(d, [P_(XW, 0, Zn), P_(XW, 1.0, Zn), P_(XW, 1.0, Zf), P_(XW, 0, Zf)], (128, 92, 64) if s < 0 else (120, 86, 60), ss)
        quad(d, [P_(XW, 1.0, Zn), P_(XW, YT, Zn), P_(XW, YT, Zf), P_(XW, 1.0, Zf)], (196, 188, 170) if s < 0 else (186, 178, 162), ss)
        quad(d, [P_(XW, 0.98, Zn), P_(XW, 1.04, Zn), P_(XW, 1.04, Zf), P_(XW, 0.98, Zf)], (164, 124, 86), ss)
    # arka duvar + kapı
    a0 = P_(XL, YT, Zf); a1 = P_(XR, 0, Zf)
    d.rectangle([a0[0] * ss, a0[1] * ss, a1[0] * ss, a1[1] * ss], fill=(190, 182, 166))
    b0 = P_(XL, 1.0, Zf); d.rectangle([a0[0] * ss, b0[1] * ss, a1[0] * ss, a1[1] * ss], fill=(124, 90, 62))
    c0 = P_(-0.5, 2.05, Zf); c1 = P_(0.5, 0, Zf)
    d.rectangle([(c0[0] - 6) * ss, (c0[1] - 6) * ss, (c1[0] + 6) * ss, c1[1] * ss], fill=(150, 140, 120))
    g0 = P_(-0.32, 1.85, Zf); g1 = P_(-0.03, 1.1, Zf); g2 = P_(0.03, 1.85, Zf); g3 = P_(0.32, 1.1, Zf)
    d.rectangle([c0[0] * ss, c0[1] * ss, c1[0] * ss, c1[1] * ss], fill=(168, 158, 138))
    d.rectangle([g0[0] * ss, g0[1] * ss, g1[0] * ss, g1[1] * ss], fill=(26, 34, 54)); d.rectangle([g2[0] * ss, g0[1] * ss, g3[0] * ss, g1[1] * ss], fill=(26, 34, 54))
    e0 = P_(-0.28, 2.3, Zf); e1 = P_(0.28, 2.12, Zf); d.rectangle([e0[0] * ss, e0[1] * ss, e1[0] * ss, e1[1] * ss], fill=(40, 160, 90))
    lr = P_(1.4, 1.55, Zf); rr = FOC * 0.32 / Zf
    d.ellipse([(lr[0] - rr) * ss, (lr[1] - rr) * ss, (lr[0] + rr) * ss, (lr[1] + rr) * ss], fill=(226, 96, 40))
    d.ellipse([(lr[0] - rr * .55) * ss, (lr[1] - rr * .55) * ss, (lr[0] + rr * .55) * ss, (lr[1] + rr * .55) * ss], fill=(214, 206, 188))
    # pencereler (maske ayrı)
    mask = Image.new("L", (W * ss, H * ss), 0); dm = ImageDraw.Draw(mask)
    z = 1.3
    while z < 8.6:
        for XW in (XL, XR):
            pts = [P_(XW, 1.12, z), P_(XW, 1.9, z), P_(XW, 1.9, z + 0.95), P_(XW, 1.12, z + 0.95)]
            fr = [P_(XW, 1.08, z - .05), P_(XW, 1.94, z - .05), P_(XW, 1.94, z + 1.0), P_(XW, 1.08, z + 1.0)]
            quad(d, fr, (150, 146, 136), ss); quad(d, pts, (12, 18, 34), ss); quad(dm, pts, 255, ss)
        z += 1.15
    # tavan ışıkları
    for X in (-0.95, 0.95):
        quad(d, [P_(X - .04, YT - .01, 1.2), P_(X + .04, YT - .01, 1.2), P_(X + .04, YT - .01, 8.9), P_(X - .04, YT - .01, 8.9)], (236, 232, 214), ss)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8)); a = to_f(im)
    for X in (-0.95, 0.95):
        for z in np.linspace(1.6, 8.6, 9):
            x, y = proj(X, 2.35, z); a = radial(a, x, y + 40 / z * 2, 260 / z * 1.6, (255, 240, 214), .07)
    a = radial(a, 960, 470, 700, (255, 240, 210), .03)
    m = cv2.resize(np.asarray(mask, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)[..., None]
    _bg["int"] = np.clip(a * np.array((.84, .82, .8), np.float32), 0, 1); _bg["winmask"] = m; return _bg["int"]

def row_layers(Z):
    k = ("row", Z)
    if k in _bg: return _bg[k]
    SEAT = (46, 70, 118); sb, cu = [], []
    for xa, xb in BLOCKS:
        Zb = Z + 0.22
        x0, y0 = proj(xa, 1.08, Zb); x1, y1 = proj(xb, 0.42, Zb)
        p = Pen(x0 - 4, y0 - 4, x1 + 4, y1 + 4); r = (x1 - x0) / 3
        for i in range(3):
            sx0 = x0 + i * r + r * .03; sx1 = x0 + (i + 1) * r - r * .03
            p.rrect(sx0, y0, sx1, y1, r * .22, SEAT)
            p.rrect(sx0 + r * .08, y0 + (y1 - y0) * .05, sx1 - r * .08, y0 + (y1 - y0) * .3, r * .16, (196, 202, 210))
            p.line([(sx0 + r * .2, y0 + (y1 - y0) * .02), (sx1 - r * .2, y0 + (y1 - y0) * .02)], shade(SEAT, 1.35), max(1, 3 * 2.4 / Z))
        sb.append(p)
        Zc = Z - 0.12
        c0 = proj(xa, 0.52, Zc); c1 = proj(xb, 0.38, Zc); c2 = proj(xb, 0.0, Zc)
        q = Pen(c0[0] - 4, c0[1] - 4, c1[0] + 4, c2[1] + 2)
        q.rrect(c0[0], c0[1], c1[0], c1[1], (c1[1] - c0[1]) * .4, shade(SEAT, .8))
        for xx in (xa + .1, xb - .1):
            l0 = proj(xx, 0.38, Zc); l1 = proj(xx, 0.0, Zc); q.line([l0, l1], (90, 90, 96), max(2, 10 / Z))
        cu.append(q)
    _bg[k] = ([(p.layer(), p.x0, p.y0) for p in sb], [(q.layer(), q.x0, q.y0) for q in cu]); return _bg[k]

def draw_layers(a, Ls):
    for L, x, y in Ls: comp(a, L, x, y)

HEADW = 0.12
def draw_person(a, X, Yh, Z, C, st, back=False, legs=False, walk=0.0, prop=None):
    r = FOC * HEADW / Z; x, y = proj(X, Yh, Z)
    yb = proj(X, 0, Z)[1] if legs else y + 5.6 * r
    p = Pen(x - 2.4 * r, y - 1.4 * r, x + 2.4 * r, yb + 2)
    if legs:
        pc = (40, 40, 46) if C is not ISMAIL else (40, 36, 34)
        top = y + 4.6 * r
        for s in (-1, 1):
            sw = math.sin(walk * math.pi * 2) * s * 0.18 * r
            p.rrect(x + s * 0.62 * r - 0.62 * r + sw * .3, top, x + s * 0.62 * r + 0.62 * r + sw * .3, yb - 0.25 * r - max(0, s * math.sin(walk * math.pi * 2)) * .15 * r, .3 * r, pc)
            p.ellipse(x + s * 0.62 * r - 0.7 * r + sw, yb - 0.55 * r, x + s * 0.62 * r + 0.75 * r + sw, yb, (24, 22, 22))
    (person_back if back else person)(p, x, y, r, C, st)
    if prop == "book" and not back:
        bx, by = x, y + 3.25 * r
        p.rrect(bx - 0.75 * r, by - 0.55 * r, bx + 0.75 * r, by + 0.55 * r, .06 * r, (40, 92, 96))
        p.rect(bx - 0.75 * r, by - 0.55 * r, bx - 0.6 * r, by + 0.55 * r, (30, 70, 74))
        p.text(bx + .07 * r, by - .15 * r, "KIYIDA", max(4, .22 * r), (232, 220, 190), anchor="mm")
        for s in (-1, 1): p.ellipse(bx + s * .8 * r - .28 * r, by - .05 * r, bx + s * .8 * r + .28 * r, by + .45 * r, shade(C["skin"], .9))
    elif prop == "tea" and not back:
        bx, by = x + .3 * r, y + 3.1 * r
        p.poly([(bx - .2 * r, by - .45 * r), (bx + .2 * r, by - .45 * r), (bx + .12 * r, by), (bx + .2 * r, by + .4 * r), (bx - .2 * r, by + .4 * r), (bx - .12 * r, by)], (196, 70, 30))
        p.ellipse(bx - .3 * r, by + .35 * r, bx + .3 * r, by + .5 * r, (230, 230, 226))
        p.ellipse(bx - .1 * r - .3 * r, by + .1 * r, bx + .2 * r, by + .55 * r, shade(C["skin"], .92))
    elif prop == "tray" and not back:
        tx, ty = x + 1.6 * r, y + 2.6 * r
        p.line([(x + 1.4 * r, y + 1.8 * r), (tx, ty + .2 * r)], C["shirt"], .45 * r)
        p.ellipse(tx - 1.2 * r, ty - .25 * r, tx + 1.2 * r, ty + .25 * r, (196, 198, 204))
        for k in (-.7, -.25, .2, .65):
            gx = tx + k * r; p.poly([(gx - .13 * r, ty - .75 * r), (gx + .13 * r, ty - .75 * r), (gx + .08 * r, ty - .45 * r), (gx + .13 * r, ty - .1 * r), (gx - .13 * r, ty - .1 * r), (gx - .08 * r, ty - .45 * r)], (190, 72, 30))
    p.onto(a)

def outside_lights(a, t, seed=11, n=70, speed=18.0, mask=None):
    r = random.Random(seed); buf = np.zeros_like(a)
    for i in range(n):
        x0 = r.uniform(-200, W + 200); y = r.uniform(300, 760); sp = speed * r.uniform(.5, 1.5) * (1 if x0 < W / 2 else -1)
        x = (x0 - sp * t) % (W + 400) - 200
        c = r.choice([(255, 190, 110), (255, 220, 160), (150, 190, 255), (255, 160, 90)])
        glow_dot(buf, x, y, r.uniform(3, 9), c, r.uniform(.3, .9) * (0.8 + 0.2 * math.sin(t * 3 + i)))
    a += buf * (mask if mask is not None else 1.0)

PASSENGERS = [
    (-1.2, 5.4, dict(ADA, hair=(200, 196, 190), shirt=(120, 70, 80), collar=(150, 90, 100), lashes=True), "neutral", 3),
    (-2.0, 6.15, dict(SELIM, hair=(60, 44, 30), shirt=(170, 120, 50), collar=(140, 96, 40), stubble=None, hood=True), "neutral", 5),
    (1.9, 6.9, dict(SELIM, hair=(90, 84, 80), shirt=(80, 90, 70), collar=(60, 70, 50), stubble=(190, 160, 140)), "sleep", 7),
    (1.2, 7.65, dict(ADA, hstyle="long", hair=(30, 24, 22), shirt=(150, 40, 50), collar=(120, 30, 40)), "neutral", 9),
]

def interior_frame(t, people, passengers=True, stand=0.0):
    """people: (X, Yh, Z, C, st, opts) listesi. stand: yolcuların ayağa kalkma oranı."""
    a = bg_interior().copy(); outside_lights(a, t, mask=_bg["winmask"])
    items = []
    for Z in ROWS:
        sb, cu = row_layers(Z); items.append((Z + 0.22, "L", sb)); items.append((Z - 0.12, "L", cu))
    if passengers:
        for i, (X, Z, C, e, sd) in enumerate(PASSENGERS):
            st = dict(EMO["neutral"]); st["blink"] = 1.0 if e == "sleep" else blink(t, sd)
            st["look"] = (0, .8) if i == 1 else (0, 0); st["bob"] = 0.01 * math.sin(t + sd)
            u = ease(clamp(stand * 1.4 - i * .12))
            items.append((Z, "P", (X, lerp(1.22, 1.66, u), Z, C, st, {})))
    for pp in people: items.append((pp[2], "P", pp))
    items.sort(key=lambda it: -it[0])
    for z, kind, obj in items:
        if kind == "L": draw_layers(a, obj)
        else:
            X, Yh, Z, C, st, o = obj; draw_person(a, X, Yh, Z, C, st, **o)
    return a

def bloom(a, k=0.35, th=0.72):
    s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = np.clip(s - th, 0, 1); s = cv2.GaussianBlur(s, (0, 0), 9)
    return a + cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * k

def grade_now(a, fi, vig=.6):
    a = bloom(a, .3)
    a = a * np.array((.86, .95, 1.1), np.float32); a = (a - .5) * 1.06 + .5 - .01
    return finish(a, fi, vig=vig, gr=.022)

def grade_past(a, fi, vig=.7):
    a = bloom(a, .45, .65)
    l = a.mean(2, keepdims=True); sep = l * np.array((1.12, .96, .74), np.float32)
    a = a * .45 + sep * .55; a = a * np.array((1.06, 1.0, .9), np.float32) + .03
    return finish(a, fi, vig=vig, gr=.045)

# ---------------- yağmurlu cam ----------------
def rain_glass(a, t, x0, y0, x1, y1, seed=3, n=90, k=1.0, big=1.0):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(x0, x1); ys = r.uniform(y0, y1); sp = r.choice([0, 0, 0, r.uniform(20, 70)])
        y = y0 + (ys - y0 + sp * t) % (y1 - y0); s = r.uniform(1.5, 4.5) * big
        glow_dot(a, x, y, s, (190, 205, 230), .35 * k)
        glow_dot(a, x - s * .3, y - s * .4, s * .35, (255, 255, 255), .5 * k)
        if sp:
            for j in range(1, 6): glow_dot(a, x, y - j * s * 2.2, s * .5, (170, 190, 220), .12 * k * (1 - j / 6))

_rain = []
def rain_streaks(a, t, amt=.12):
    if not _rain:
        rr = np.random.default_rng(4)
        for k in range(2):
            im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
            for _ in range(900):
                x = rr.uniform(0, W + 200); y = rr.uniform(0, H); L = rr.uniform(18, 46)
                d.line([(x, y), (x - L * .25, y + L)], fill=int(rr.uniform(60, 200)), width=1)
            _rain.append(cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), .7)[..., None])
    for k, L in enumerate(_rain):
        sp = (900, 1300)[k]; dy = int(t * sp) % H; dx = int(-t * sp * .25) % W
        a += np.roll(np.roll(L, dy, 0), dx, 1) * amt * (0.7, 1.0)[k] * np.array((.8, .86, 1.0), np.float32)

# ---------------- dış çekim: İstanbul gecesi ----------------
def bg_city():
    if "city" in _bg: return _bg["city"]
    a = grad((6, 9, 22), (30, 36, 62))
    a = radial(a, 700, 560, 600, (60, 50, 70), .35)
    r = random.Random(21); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    HOR = 600; sil = (12, 14, 24, 255)
    pts = [(0, HOR)]; x = 0
    while x <= W:
        pts.append((x, HOR - 40 - 60 * math.sin(x / 300) ** 2 - r.uniform(0, 20))); x += 40
    pts += [(W, HOR)]; d.polygon(pts, fill=sil)
    for cx, s in [(520, 1.0), (1240, 0.8), (1580, 0.6)]:
        base = HOR - 80 * s - 30
        d.rectangle([cx - 120 * s, base, cx + 120 * s, HOR], fill=sil)
        d.chord([cx - 85 * s, base - 85 * s, cx + 85 * s, base + 85 * s], 180, 360, fill=sil)
        for k in (-1, 1):
            d.chord([cx + k * 120 * s - 34 * s, base - 30 * s, cx + k * 120 * s + 34 * s, base + 30 * s], 180, 360, fill=sil)
        for k in (-1, 1):
            mx = cx + k * 175 * s; d.rectangle([mx - 7 * s, base - 170 * s, mx + 7 * s, HOR], fill=sil)
            d.polygon([(mx - 8 * s, base - 170 * s), (mx + 8 * s, base - 170 * s), (mx, base - 215 * s)], fill=sil)
            d.rectangle([mx - 11 * s, base - 120 * s, mx + 11 * s, base - 114 * s], fill=sil)
    tx = 900; d.rectangle([tx - 34, HOR - 260, tx + 34, HOR], fill=sil); d.polygon([(tx - 42, HOR - 258), (tx + 42, HOR - 258), (tx, HOR - 350)], fill=sil)
    d.rectangle([tx - 40, HOR - 268, tx + 40, HOR - 254], fill=sil)
    im = im.filter(ImageFilter.GaussianBlur(1.2)); L = np.asarray(im, np.float32) / 255; L[..., :3] *= L[..., 3:4]
    comp(a, L, 0, 0)
    lights = np.zeros_like(a)
    for _ in range(420):
        x = r.uniform(0, W); y = r.uniform(HOR - 110, HOR - 4)
        glow_dot(lights, x, y, r.uniform(1.2, 3.2), r.choice([(255, 196, 120), (255, 226, 170), (180, 200, 255)]), r.uniform(.4, 1))
    glow_dot(lights, tx, HOR - 240, 4, (255, 210, 150), 1.2)
    for k in range(6): glow_dot(lights, tx - 25 + k * 10, HOR - 200, 2.5, (255, 214, 150), .9)
    a += lights
    sea = grad((10, 14, 30), (4, 6, 14), W, H - HOR); a[HOR:] = sea
    refl = cv2.GaussianBlur(np.flipud(lights[HOR - 140:HOR]), (0, 0), 2)
    refl = cv2.resize(refl, (W, 420)); refl = cv2.GaussianBlur(refl, (0, 0), sigmaX=5, sigmaY=22) * 1.6
    _bg["city"] = np.clip(a, 0, 1.5); _bg["refl"] = refl; _bg["hor"] = HOR; return _bg["city"]

def ferry_layer():
    if "ferry" in _bg: return _bg["ferry"]
    p = Pen(0, 0, 1000, 300); cream = (226, 222, 210)
    p.poly([(30, 170), (980, 170), (940, 262), (80, 262)], (24, 30, 48))
    p.poly([(20, 120), (990, 120), (980, 175), (30, 175)], cream)
    p.rect(120, 62, 880, 122, cream); p.rect(200, 20, 800, 64, shade(cream, .95))
    p.rect(470, -40, 530, 30, (226, 186, 60)); p.rect(470, -40, 530, -20, (30, 30, 34))
    for k in range(17): p.rrect(140 + k * 44, 78, 140 + k * 44 + 30, 108, 5, (255, 206, 130))
    for k in range(11): p.rrect(220 + k * 52, 30, 220 + k * 52 + 30, 54, 4, (255, 214, 150))
    for k in range(20): p.ellipse(60 + k * 46, 134, 76 + k * 46, 150, (255, 200, 120))
    p.text(800, 182, "VAPUR", 16, (180, 180, 170), bold=True, anchor="la")
    L = p.layer(); _bg["ferry"] = L; return L

# ---------------- yakın plan arka planları ----------------
def bg_ada_cu():
    if "acu" in _bg: return _bg["acu"]
    a = grad((160, 152, 140), (126, 118, 106))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([-60, 90, 800, 760], 70, fill=(150, 146, 136)); d.rounded_rectangle([-40, 112, 778, 738], 58, fill=(10, 16, 32))
    d.rectangle([0, 820, W, H], fill=(124, 90, 62)); d.rectangle([0, 806, W, 822], fill=(164, 124, 86))
    d.rounded_rectangle([860, 160, 1440, 1180], 120, fill=(46, 70, 118)); d.rounded_rectangle([900, 180, 1400, 330], 60, fill=(120, 128, 142))
    im = im.filter(ImageFilter.GaussianBlur(5)); a = to_f(im)
    a = radial(a, 1150, -50, 600, (255, 246, 226), .25)
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (0, 118), (772, 732), 1, -1); m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    _bg["acu"] = a; _bg["acu_m"] = m; return a

def bg_selim_cu():
    if "scu" in _bg: return _bg["scu"]
    a = camera(bg_interior(), 2.2, 640, 400)
    a = cv2.GaussianBlur(a, (0, 0), 16) * .9
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([880, 150, 1500, 1200], 130, fill=(46, 70, 118, 255)); d.rounded_rectangle([920, 170, 1460, 330], 64, fill=(120, 128, 142, 255))
    im = im.filter(ImageFilter.GaussianBlur(4)); L = np.asarray(im, np.float32) / 255; L[..., :3] *= L[..., 3:4]; comp(a, L, 0, 0)
    a = radial(a, 1300, -80, 650, (255, 246, 226), .22)
    _bg["scu"] = a; return a

def bg_book():
    if "book" in _bg: return _bg["book"]
    a = grad((70, 64, 48), (40, 36, 28))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = a * (1 + (0.05 * np.sin(xx / 3.0) * np.sin(yy / 3.3))[..., None])
    a = radial(a, 960, 540, 700, (0, 0, 0), .0)
    cov = Image.new("RGBA", (760, 1060), (0, 0, 0, 0)); d = ImageDraw.Draw(cov)
    d.rounded_rectangle([0, 0, 759, 1059], 14, fill=(36, 84, 90, 255)); d.rectangle([0, 0, 44, 1059], fill=(26, 62, 68, 255))
    for k in range(9):
        y = 640 + k * 30; d.line([(x, y + 10 * math.sin(x / 40 + k)) for x in range(60, 720, 8)], fill=(120, 170, 170, 255), width=3)
    d.rectangle([420, 520, 700, 640], fill=(90, 70, 50, 255)); d.rectangle([440, 640, 456, 760], fill=(90, 70, 50, 255)); d.rectangle([664, 640, 680, 760], fill=(90, 70, 50, 255))
    d.rounded_rectangle([540, 430, 570, 520], 12, fill=(232, 220, 190, 255)); d.ellipse([538, 395, 572, 430], fill=(232, 220, 190, 255))
    d.ellipse([140, 120, 240, 220], fill=(232, 220, 190, 255))
    f1 = FF(SERIF, 74); f2 = FF(SERIF_I, 34)
    for i, w in enumerate(["KIYIDA", "BEKLEYENLER"]):
        tw = d.textlength(w, font=f1); d.text(((760 - tw) / 2 + 20, 250 + i * 92), w, font=f1, fill=(236, 224, 192, 255))
    tw = d.textlength("roman", font=f2); d.text(((760 - tw) / 2 + 20, 450), "roman", font=f2, fill=(200, 210, 200, 255))
    note = Image.new("RGBA", (360, 160), (238, 232, 214, 255)); dn = ImageDraw.Draw(note)
    for k in range(4): dn.line([(20, 40 + k * 30), (330, 40 + k * 30)], fill=(200, 196, 180, 255), width=2)
    dn.text((30, 14), "Selim'e —", font=FF(SERIF_I, 40), fill=(40, 50, 90, 255))
    note = note.rotate(8, expand=True, resample=Image.BICUBIC)
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); base.alpha_composite(note, (1130, 300))
    base.alpha_composite(cov.rotate(-6, expand=True, resample=Image.BICUBIC), (560, 30))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.alpha_composite(cov.rotate(-6, expand=True, resample=Image.BICUBIC), (585, 60))
    S = np.asarray(sh.filter(ImageFilter.GaussianBlur(30)), np.float32)[..., 3:4] / 255
    a = a * (1 - .7 * S)
    L = np.asarray(base, np.float32) / 255; L[..., :3] *= L[..., 3:4]; comp(a, L, 0, 0)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (W, 0), (W, 180), (1500, 120), (900, 200), (300, 110), (0, 160)], fill=(28, 26, 20, 255))
    d.polygon([(0, H), (W, H), (W, 960), (1400, 1010), (700, 940), (0, 1000)], fill=(30, 28, 22, 255))
    im = im.filter(ImageFilter.GaussianBlur(14)); L = np.asarray(im, np.float32) / 255; L[..., :3] *= L[..., 3:4]; comp(a, L, 0, 0)
    a = radial(a, 900, 500, 500, (255, 236, 200), .18)
    _bg["book"] = a; _bg["book_b"] = cv2.GaussianBlur(a, (0, 0), 14); return a

# ================= SHOTLAR =================
def shot_cold(t, fi):
    s = SH["cold"]; mk = s["marks"]; d = s["dur"]
    a = np.zeros((H, W, 3), np.float32) + np.array((4, 6, 12), np.float32) / 255
    r = random.Random(2)
    for i in range(26):
        x = (r.uniform(-100, W + 100) - t * r.uniform(6, 16)) % (W + 200) - 100; y = r.uniform(380, 720)
        glow_dot(a, x, y, r.uniform(14, 40), r.choice([(255, 180, 100), (255, 210, 150), (140, 170, 255)]), r.uniform(.05, .16))
    rain_glass(a, t, 0, 0, W, H, seed=8, n=70, k=.8, big=2.2)
    a *= ease(t / 2.5)
    if t >= mk["title"]:
        u = ease((t - mk["title"]) / 2.0); sp = lerp(40, 22, eout((t - mk["title"]) / 4))
        put_serif(a, "SÖYLENMEYEN", 150, W // 2, 470, alpha=u, spacing=sp, glow=.5)
        put_serif(a, "Bölüm 1  ·  Son Vapur", 44, W // 2, 610, (200, 196, 186), alpha=ease((t - mk["title"] - 1.2) / 1.5), path=SERIF_I, spacing=2)
    a *= 1 - ease((t - (d - 1.0)) / 1.0)
    return finish(bloom(a, .3), fi, vig=.6, gr=.03)

def shot_ext(t, fi):
    s = SH["ext"]; d = s["dur"]; mk = s["marks"]
    a = bg_city().copy(); HOR = _bg["hor"]
    ys = np.arange(H - HOR, dtype=np.float32)[:, None]; xs = np.arange(W, dtype=np.float32)[None, :]
    dx = 5 * np.sin(ys * .09 + t * 2.1) + 3 * np.sin(ys * .31 - t * 3.3) + 1.5 * np.sin(xs * .02 + t)
    mx = (xs + dx).astype(np.float32); my = np.repeat(ys, W, 1).astype(np.float32)
    rf = _bg["refl"]; rr = np.zeros((H - HOR, W, 3), np.float32); rr[:rf.shape[0]] = rf
    a[HOR:] += cv2.remap(rr, mx, my, cv2.INTER_LINEAR) * (0.75 + 0.25 * np.sin(ys * .5 + t * 4))[..., None] ** 2
    F_ = ferry_layer(); fx = lerp(1500, 520, t / d); fy = HOR - 70 + 3 * math.sin(t * 1.3)
    sc = 0.8; Fs = cv2.resize(F_, (int(F_.shape[1] * sc), int(F_.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    rfl = cv2.GaussianBlur(np.flipud(Fs), (0, 0), sigmaX=3, sigmaY=8) * .35
    comp(a, rfl, int(fx), int(fy + Fs.shape[0] * .86))
    comp(a, Fs, int(fx), int(fy))
    for k in range(17): glow_dot(a, fx + (155 + k * 44) * sc, fy + 93 * sc, 9, (255, 190, 110), .25)
    rain_streaks(a, t, .1)
    a = camera(a, 1.04 + .04 * t / d, 960, 560)
    a *= ease(t / 1.0)
    if t >= mk["cap"]:
        u = ease((t - mk["cap"]) / 1.2) * (1 - ease((t - (d - 1.8)) / 1.2))
        put_serif(a, "Kasım 2026", 52, 230, 900, alpha=u, spacing=2)
        put_serif(a, "Karaköy – Kadıköy  ·  son sefer, 23.15", 34, 330, 960, (200, 200, 210), alpha=u, path=SERIF_I)
    return grade_now(a, fi, .65)

# --- iç mekân koreografisi ---
ADA_SEAT = (-1.9, 1.22, ROWS[0])
SEL_SEAT = (0.95, 1.22, ROWS[2])

def selim_inside(t):
    mk = SH["inside"]["marks"]; e, s_, w2, si = mk["enter"], mk["stop"], mk["walk2"], mk["sit"]
    if t < e: return None
    if t < s_:
        u = (t - e) / (s_ - e); Z = lerp(8.9, 5.0, eout(u) * .3 + u * .7); return (0, 1.68, Z, True, (t - e) * 1.7)
    if t < w2: return (0, 1.68, 5.0, False, 0)
    u1 = clamp((t - w2) / 1.3); u2 = clamp((t - w2 - 1.3) / (si - w2 - 1.3))
    Z = lerp(5.0, SEL_SEAT[2], ease(u1)); X = lerp(0, SEL_SEAT[0], ease(u2)); Y = lerp(1.68, 1.22, ease(u2))
    return (X, Y, Z, u2 < .3, (t - w2) * 1.7 if u1 < 1 else 0)

def shot_inside(t, fi):
    s = SH["inside"]; mk = s["marks"]
    st = face("inside", t, "A", "AI", seed=1)
    gl = seg(t, mk["enter"] + .7, .3) * (1 - seg(t, mk["enter"] + 1.9, .4))
    st["look"] = (lerp(-1, .7, gl), lerp(0, -.3, gl)); st["wide"] = st.get("wide", 0) + .3 * gl
    people = [(ADA_SEAT[0], ADA_SEAT[1], ADA_SEAT[2], ADA, st, {})]
    sp = selim_inside(t)
    if sp:
        X, Y, Z, walking, ph = sp; ss = face("inside", t, "S", "SI", seed=2)
        ss["look"] = (-.6, .1) if t > mk["stop"] else (0, .2)
        people.append((X, Y, Z, SELIM, ss, dict(legs=Y > 1.4, walk=ph)))
    a = interior_frame(t, people)
    a = camera(a, 1.0 + .1 * ease(t / s["dur"]), 820, 470)
    a *= ease(t / .6)
    return grade_now(a, fi)

def window_reflection(a, t, alpha, X=440, Y=430, r=46, leave=0.0):
    st = dict(EMO["sad"]); st["look"] = (0, .7); st["blink"] = blink(t, 4)
    p = Pen(X - 160, Y - 80, X + 160, Y + 330)
    if leave > 0: person_back(p, X + 120 * leave, Y - 10 * leave, r * (1 - .35 * leave), SELIM, st)
    else: person(p, X, Y, r, SELIM, st)
    L = p.layer(); L = cv2.GaussianBlur(L, (0, 0), 2.2) * alpha * (1 - leave)
    L[..., :3] = L[..., :3] * np.array((.7, .85, 1.1), np.float32)
    h, w = L.shape[:2]; sub = a[p.y0:p.y0 + h, p.x0:p.x0 + w]; sub += L[..., :3] * _bg["acu_m"][p.y0:p.y0 + h, p.x0:p.x0 + w]

def ada_cu_frame(key, t, look_win=True, refl=.3, leave=0.0):
    a = bg_ada_cu().copy(); m = _bg["acu_m"]
    buf = np.zeros_like(a); outside_lights(buf, t, seed=31, n=40, speed=30); a += buf * m
    window_reflection(a, t, refl, leave=leave)
    rain_glass(a, t, 0, 118, 772, 732, seed=12, n=70, k=.9)
    st = face(key, t, "A", "AI", seed=5)
    st["look"] = (-.95, -.05) if look_win else (0, .1)
    p = Pen(800, 230, 1500, H); person(p, 1150, 470, 150, ADA, st); p.onto(a)
    a = radial(a, 1020, 470, 170, (110, 150, 230), .16)
    a = radial(a, 1330, 560, 260, (0, 0, 0), .28, mode='mix')
    return a

def shot_ada_cu(t, fi):
    s = SH["ada_cu"]
    a = ada_cu_frame("ada_cu", t)
    a = camera(a, 1.0 + .06 * ease(t / s["dur"]), 900, 480)
    return grade_now(a, fi, .7)

def shot_selim_cu(t, fi):
    s = SH["selim_cu"]; a = bg_selim_cu().copy()
    st = face("selim_cu", t, "S", "SI", seed=6)
    l0, d0 = line_local("selim_cu", 0)
    up = seg(t, l0 - .6, .4) * (1 - seg(t, l0 + d0 + .2, .5))
    st["look"] = (lerp(.1, -.9, up), lerp(.85, -.05, up)); st["tilt"] = lerp(.05, -.04, up)
    p = Pen(800, 240, 1600, H); person(p, 1190, 480, 150, SELIM, st); p.onto(a)
    a = radial(a, 1060, 380, 220, (255, 236, 200), .1)
    a = radial(a, 1360, 600, 280, (0, 0, 0), .3, mode='mix')
    a = camera(a, 1.0 + .07 * ease(t / s["dur"]), 1150, 480)
    return grade_now(a, fi, .72)

def ismail_pos(t):
    mk = SH["tea"]["marks"]; u = clamp((t - mk["cin"] + 1.2) / (mk["stopc"] - mk["cin"] + 1.2))
    Z = lerp(6.8, 3.15, eout(u) * .4 + u * .6); return (0.0, 1.66, Z, u < 1, t * 1.6)

def shot_tea(t, fi):
    s = SH["tea"]; mk = s["marks"]
    sa = face("tea", t, "A", "AI", seed=1); ss = face("tea", t, "S", "SI", seed=2)
    sc = face("tea", t, "C", None, seed=3, default="happy")
    lk = seg(t, mk["look"], .4)
    sc["look"] = (lerp(0, -1, lk) if t < mk["look"] + 2.2 else lerp(-1, .9, seg(t, mk["look"] + 2.2, .4)), 0)
    sa["look"] = (.8, -.2) if mk["stopc"] - .3 < t < mk["silence"] else (-1, .05)
    ss["look"] = (-.3, .9) if t < mk["stopc"] else ((-.5, -.2) if t < mk["silence"] else (0, .9))
    has_tea = t > mk["look"] - .6
    X, Y, Z, walking, ph = ismail_pos(t)
    people = [(ADA_SEAT[0], ADA_SEAT[1], ADA_SEAT[2], ADA, sa, dict(prop="tea" if has_tea else None)),
              (SEL_SEAT[0], SEL_SEAT[1], SEL_SEAT[2], SELIM, ss, dict(prop="tea" if has_tea else None)),
              (X, Y, Z, ISMAIL, sc, dict(legs=True, walk=ph if walking else 0, prop="tray"))]
    a = interior_frame(t, people)
    z = 1.08 + .14 * ease(seg(t, mk["look"], 3)) + .14 * ease(seg(t, mk["silence"] - 1.5, 5))
    a = camera(a, z, lerp(760, 720, seg(t, mk["silence"], 4)), 470)
    return grade_now(a, fi)

def shot_flash(t, fi):
    s = SH["flash"]; mk = s["marks"]; d = s["dur"]
    sa = face("flash", t, "AF", None, seed=1, default="neutral"); ss = face("flash", t, "SF", None, seed=2, default="neutral")
    l27 = line_local("flash", 7)[0]; l28e = sum(line_local("flash", 8))
    day = 1 + int(41 * clamp((t - l27) / (l28e - l27 + .3))) if t > l27 else 0
    A2 = dict(ADA21); S2 = dict(SELIM21)
    awake = t > mk["wake"]
    if not awake: ss["blink"] = 1.0; ss["tilt"] = .14; ss["bob"] = .06
    bob_pick = math.sin(math.pi * seg(t, mk["pick"] - .9, 1.0)) * .5
    if mk["pick"] - .9 < t < mk["pick"] + .1: ss["bob"] = bob_pick; ss["look"] = (-.5, 1)
    elif awake: ss["look"] = (-.9, 0) if t < mk["read"] else ((0, .9) if t < mk["read"] + 1.8 else (-.9, 0))
    sa["look"] = (.9, 0) if t > mk["fall"] + .2 else (0, .9)
    if mk["fall"] < t < mk["fall"] + 1.0: sa["look"] = (.2, 1); sa["wide"] = .5
    a_prop = "book" if t < mk["fall"] else None
    s_prop = "book" if mk["pick"] < t < l27 else None
    if day:
        v = day % 3
        a_prop = "book" if v == 0 else None; s_prop = "book" if v == 1 else None
        if v == 2: ss["blink"] = 1.0; ss["tilt"] = .14
        sa["look"] = (.9, 0) if v != 0 else (0, .9); ss["look"] = (-.9, 0) if v == 0 else (0, .9)
    people = [(-0.95, 1.22, ROWS[0], A2, sa, dict(prop=a_prop)), (0.95, 1.22, ROWS[0], S2, ss, dict(prop=s_prop))]
    a = interior_frame(t, people, passengers=False)
    if mk["fall"] <= t < mk["fall"] + .8:
        u = (t - mk["fall"]) / .8; x, y = proj(-0.95, 1.22, ROWS[0]); r = FOC * HEADW / ROWS[0]
        p = Pen(0, 0, W, H); bx = x + 40 * u; by = y + 3.25 * r + 900 * u * u
        p.rrect(bx - .75 * r, by - .55 * r, bx + .75 * r, by + .55 * r, 3, (40, 92, 96)); p.onto(a)
    a = camera(a, 1.42 + .08 * ease(t / d), 960, 520)
    if day:
        put_serif(a, f"{day}. gün", 46, 1700, 960, (240, 226, 200), alpha=ease(seg(t, l27, .6)) * (1 - seg(t, l28e + .3, .6)), path=SERIF_I)
        fl = 1 - .18 * (math.sin((t - l27) * 18) ** 8)
        a *= fl
    cap = ease(seg(t, .5, 1)) * (1 - seg(t, 4.0, 1))
    if cap > 0: put_serif(a, "Nisan 2021", 56, 960, 930, (246, 232, 206), alpha=cap, spacing=3)
    f = grade_past(a, fi)
    wi = 1 - ease(t / 1.0); wo = ease(seg(t, d - .9, .9))
    return f * (1 - max(wi, wo)) + max(wi, wo) * np.float32(1.0)

def shot_arrive(t, fi):
    s = SH["arrive"]; mk = s["marks"]
    sa = face("arrive", t, "A", "AI", seed=1); ss = face("arrive", t, "S", "SI", seed=2)
    stand = seg(t, mk["stand"], 1.4)
    u = seg(t, mk["stand"] + .4, 1.0); g = seg(t, mk["bag"], 1.6)
    X = lerp(SEL_SEAT[0], 0, ease(seg(t, mk["stand"] + 1.0, .8))); Y = lerp(1.22, 1.68, ease(u)); Z = lerp(SEL_SEAT[2], 6.2, ease(g))
    sa["look"] = (.7, -.25) if t > mk["stand"] + .5 else (-1, 0)
    ss["look"] = (0, .9)
    people = [(ADA_SEAT[0], ADA_SEAT[1], ADA_SEAT[2], ADA, sa, {}),
              (X, Y, Z, SELIM, ss, dict(back=t > mk["bag"], legs=Y > 1.4, walk=(t - mk["bag"]) * 1.7 if t > mk["bag"] else 0))]
    a = interior_frame(t, people, stand=stand)
    sh_ = shake(t, 5 * math.exp(-max(0, t - mk["dock"]) * 3) * (t > mk["dock"]), 3, 6)
    a = camera(a, 1.12, 820, 470, *sh_)
    a *= ease(t / .3)
    return grade_now(a, fi)

def shot_book(t, fi):
    s = SH["book"]; d = s["dur"]
    a0 = bg_book(); u = ease(seg(t, .2, 1.6))
    a = a0 * u + _bg["book_b"] * (1 - u)
    a = a * (1 + .06 * math.sin(t * 2.3))
    a = camera(a, 1.0 + .12 * ease(t / d), 900, 470, *shake(t, 3, 9, .6))
    a *= ease(t / .4)
    return grade_now(a, fi, .8)

def shot_ada_end(t, fi):
    s = SH["ada_end"]; mk = s["marks"]
    if t >= mk["black"]: return np.zeros((H, W, 3), np.float32)
    a = ada_cu_frame("ada_end", t, look_win=t < 1.2 or t > mk["last"] - 1.2, refl=.32, leave=ease(seg(t, .2, 4.5)))
    z = 1.04 + .08 * ease(t / mk["last"]) + .12 * ease(seg(t, mk["last"], 2.5))
    a = camera(a, z, 1100, 470)
    return grade_now(a, fi, .78)

def shot_end(t, fi):
    s = SH["end"]; mk = s["marks"]; d = s["dur"]
    a = np.zeros((H, W, 3), np.float32) + np.array((4, 5, 10), np.float32) / 255
    rain_glass(a, t, 0, 0, W, H, seed=8, n=40, k=.35, big=2.2)
    u = ease(seg(t, mk["t1"], 1.2))
    put_serif(a, "SÖYLENMEYEN", 96, W // 2, 330, alpha=u * .9, spacing=18)
    if t > mk["t2"]:
        v = ease(seg(t, mk["t2"], 1))
        put_serif(a, "Sonraki bölüm", 36, W // 2, 500, (190, 170, 150), alpha=v, path=SERIF_I)
        put_serif(a, "EMANET", 110, W // 2, 590, (246, 236, 220), alpha=v, spacing=10, glow=.3)
    if t > mk["t3"]:
        v = ease(seg(t, mk["t3"], 1))
        put_serif(a, "Kitap Selim'e nasıl ulaştı?  Yorumlara yazın.", 40, W // 2, 790, (220, 216, 208), alpha=v, path=SERIF_I)
        put_text(a, "ABONE OL  ·  BİLDİRİMLERİ AÇ", 28, W // 2, 870, (140, 140, 156), alpha=v, bold=False)
    a *= 1 - ease(seg(t, d - 1.2, 1.2))
    return finish(bloom(a, .25), fi, vig=.5, gr=.03)

SHOTFN = dict(cold=shot_cold, ext=shot_ext, inside=shot_inside, ada_cu=shot_ada_cu, selim_cu=shot_selim_cu, tea=shot_tea,
              flash=shot_flash, arrive=shot_arrive, book=shot_book, ada_end=shot_ada_end, end=shot_end)

def u8(f): return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def render_range(job):
    key, i0, i1, part = job
    s = SH[key]; idx = [x["key"] for x in P["shots"]].index(key)
    out = f"clips/{idx:02d}_{key}_{part}.mp4"; os.makedirs("clips", exist_ok=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    gi = int(round(s["start"] * FPS))
    for i in range(i0, i1): pr.stdin.write(u8(SHOTFN[key](i / FPS, gi + i)).tobytes())
    pr.stdin.close(); pr.wait(); return out, i1 - i0

def nframes(key):
    s = SH[key]; a = int(round(s["start"] * FPS)); b = int(round((s["start"] + s["dur"]) * FPS)); return b - a

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "test":
        os.makedirs("test", exist_ok=True)
        for key in sys.argv[2:] or list(SHOTFN):
            s = SH[key]; ts = [s["dur"] * k for k in (.1, .5, .9)] + [m + .4 for m in s["marks"].values()]
            ims = [Image.fromarray(u8(SHOTFN[key](min(t, s["dur"] - .05), 1))).resize((640, 360)) for t in ts[:9]]
            sheet = Image.new("RGB", (640 * 3, 360 * ((len(ims) + 2) // 3)))
            for j, im in enumerate(ims): sheet.paste(im, (640 * (j % 3), 360 * (j // 3)))
            sheet.save(f"test/{key}.jpg", quality=85)
        print("ok")
    elif mode == "all":
        from multiprocessing import Pool
        jobs = []
        for key in SHOTFN:
            n = nframes(key); k = max(1, n // 120)
            for j in range(k): jobs.append((key, n * j // k, n * (j + 1) // k, j))
        jobs = [j for j in jobs if not os.path.exists(f"clips/{[x['key'] for x in P['shots']].index(j[0]):02d}_{j[0]}_{j[3]}.mp4")]
        print('kalan', len(jobs), flush=True)
        with Pool(4) as pool:
            for out, n in pool.imap_unordered(render_range, jobs): print(out, n, flush=True)
        with open("clips/list.txt", "w") as f:
            for key in SHOTFN:
                idx = [x["key"] for x in P["shots"]].index(key); n = nframes(key); k = max(1, n // 120)
                for j in range(k): f.write(f"file '{idx:02d}_{key}_{j}.mp4'\n")

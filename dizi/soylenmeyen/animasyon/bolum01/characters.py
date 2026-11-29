from engine import *

ADA = dict(skin=(240, 204, 178), hair=(86, 44, 36), shirt=(58, 92, 84), collar=(212, 196, 170),
           eye=(92, 64, 44), hstyle="bob", lashes=True, scar=False, lip=(186, 96, 96), hood=False)
ADA21 = dict(ADA, hstyle="long", shirt=(236, 232, 226), collar=(214, 210, 204), mask=(176, 206, 226))
SELIM = dict(skin=(222, 178, 146), hair=(30, 26, 24), shirt=(46, 50, 62), collar=(150, 120, 92),
             eye=(58, 42, 32), hstyle="short", lashes=False, scar=False, lip=(166, 100, 90), hood=False,
             stubble=(206, 164, 134))
SELIM21 = dict(SELIM, shirt=(64, 140, 140), collar=(52, 120, 120), mask=(176, 206, 226), stubble=None, vneck=True)
ISMAIL = dict(skin=(214, 168, 136), hair=(196, 196, 192), shirt=(242, 240, 234), collar=(120, 40, 40),
              eye=(60, 44, 34), hstyle="short", lashes=False, scar=False, lip=(150, 90, 84), hood=False,
              stubble=None, mustache=(176, 176, 172), vest=(120, 40, 40))

EMO = {
    "happy":   dict(smile=0.9, brow=0.0, wide=0.0),
    "neutral": dict(smile=0.1, brow=0.1, wide=0.0),
    "worried": dict(smile=-0.4, brow=0.6, wide=0.15),
    "scared":  dict(smile=-0.7, brow=1.0, wide=0.6),
    "nervous": dict(smile=0.25, brow=0.55, wide=0.2),
    "shout":   dict(smile=-0.5, brow=0.9, wide=1.0),
    "sad":     dict(smile=-0.25, brow=0.75, wide=0.0),
}

def person(p, x, y, r, C, st):
    """Önden görünüm. (x,y)=baş merkezi, r=baş yarıçapı."""
    sk = C["skin"]; hc = C["hair"]; sh = C["shirt"]
    skd = shade(sk, .88); skdd = shade(sk, .72)
    y = y + st.get("bob", 0) * r
    hx = x + st.get("tilt", 0) * r
    hy = y
    # arka saç
    if C["hstyle"] == "long":
        p.ellipse(hx - 1.0 * r, hy - 1.13 * r, hx + 1.0 * r, hy + 0.8 * r, shade(hc, .85))
        p.rrect(hx - 1.04 * r, hy - 0.2 * r, hx + 1.04 * r, hy + 2.5 * r, 0.45 * r, shade(hc, .85))
    elif C["hstyle"] == "bob":
        p.ellipse(hx - 1.0 * r, hy - 1.13 * r, hx + 1.0 * r, hy + 0.6 * r, shade(hc, .85))
        p.rrect(hx - 1.0 * r, hy - 0.3 * r, hx + 1.0 * r, hy + 0.74 * r, 0.12 * r, shade(hc, .85))
    # gövde
    p.rrect(x - 1.8 * r, y + 1.2 * r, x + 1.8 * r, y + 5.5 * r, 0.8 * r, sh)
    p.rrect(x - 1.8 * r, y + 2.9 * r, x - 1.35 * r, y + 5.5 * r, 0.2 * r, shade(sh, .9))
    p.rrect(x + 1.35 * r, y + 2.9 * r, x + 1.8 * r, y + 5.5 * r, 0.2 * r, shade(sh, .9))
    if C.get("vest"):
        p.rrect(x - 1.8 * r, y + 1.3 * r, x - 0.45 * r, y + 5.5 * r, 0.6 * r, C["vest"])
        p.rrect(x + 0.45 * r, y + 1.3 * r, x + 1.8 * r, y + 5.5 * r, 0.6 * r, C["vest"])
    if C.get("vneck"):
        p.poly([(x - 0.55 * r, y + 1.2 * r), (x + 0.55 * r, y + 1.2 * r), (x, y + 2.1 * r)], shade(C["skin"], .88))
        p.line([(x - 0.55 * r, y + 1.2 * r), (x, y + 2.1 * r), (x + 0.55 * r, y + 1.2 * r)], shade(sh, .8), .07 * r)
    elif C.get("hood"):
        p.ellipse(x - 0.95 * r, y + 0.95 * r, x + 0.95 * r, y + 1.75 * r, C["collar"])
    else:
        p.ellipse(x - 0.62 * r, y + 1.02 * r, x + 0.62 * r, y + 1.58 * r, C["collar"])
    p.rect(x - 0.28 * r, y + 0.55 * r, x + 0.28 * r, y + 1.32 * r, skd)
    p.ellipse(x - 0.45 * r, y + 1.05 * r, x + 0.45 * r, y + 1.42 * r, skd)
    if C.get("hood"):
        for s in (-1, 1):
            p.line([(x + s * 0.3 * r, y + 1.45 * r), (x + s * 0.34 * r, y + 2.3 * r)], (235, 235, 228), 0.05 * r)
            p.ellipse(x + s * 0.34 * r - .05 * r, y + 2.28 * r, x + s * 0.34 * r + .05 * r, y + 2.38 * r, (235, 235, 228))
    # kulaklar + baş
    for s in (-1, 1):
        p.ellipse(hx + s * 0.8 * r - 0.13 * r, hy - 0.14 * r, hx + s * 0.8 * r + 0.13 * r, hy + 0.26 * r, skd)
    p.ellipse(hx - 0.82 * r, hy - 1.0 * r, hx + 0.82 * r, hy + 0.95 * r, sk)
    if C.get("stubble"):
        p.chord(hx - 0.82 * r, hy - 1.0 * r, hx + 0.82 * r, hy + 0.95 * r, 32, 148, C["stubble"])
    # ön saç
    if C["hstyle"] == "long":
        p.chord(hx - 0.9 * r, hy - 1.14 * r, hx + 0.9 * r, hy + 0.1 * r, 180, 360, hc)
        p.poly([(hx - 0.88 * r, hy - 0.45 * r), (hx - 0.3 * r, hy - 1.0 * r), (hx + 0.5 * r, hy - 0.95 * r),
                (hx + 0.88 * r, hy - 0.35 * r), (hx + 0.52 * r, hy - 0.62 * r), (hx - 0.05 * r, hy - 0.56 * r),
                (hx - 0.62 * r, hy - 0.22 * r)], hc)
        p.rrect(hx - 1.02 * r, hy - 0.55 * r, hx - 0.68 * r, hy + 2.2 * r, .17 * r, hc)
        p.rrect(hx + 0.68 * r, hy - 0.55 * r, hx + 1.02 * r, hy + 2.2 * r, .17 * r, hc)
    elif C["hstyle"] == "bob":
        p.chord(hx - 0.9 * r, hy - 1.14 * r, hx + 0.9 * r, hy + 0.1 * r, 180, 360, hc)
        p.rrect(hx - 0.84 * r, hy - 0.9 * r, hx + 0.84 * r, hy - 0.48 * r, 0.1 * r, hc)
        p.rrect(hx - 1.0 * r, hy - 0.62 * r, hx - 0.66 * r, hy + 0.7 * r, .1 * r, hc)
        p.rrect(hx + 0.66 * r, hy - 0.62 * r, hx + 1.0 * r, hy + 0.7 * r, .1 * r, hc)
    else:
        p.chord(hx - 0.9 * r, hy - 1.2 * r, hx + 0.9 * r, hy + 0.1 * r, 180, 360, hc)
        p.poly([(hx - 0.84 * r, hy - 0.45 * r), (hx - 0.55 * r, hy - 0.78 * r), (hx + 0.1 * r, hy - 0.64 * r),
                (hx + 0.62 * r, hy - 0.82 * r), (hx + 0.86 * r, hy - 0.42 * r), (hx + 0.8 * r, hy - 0.95 * r),
                (hx, hy - 1.2 * r), (hx - 0.82 * r, hy - 0.92 * r)], hc)
        for s in (-1, 1):
            p.rect(hx + s * 0.76 * r - 0.08 * r, hy - 0.6 * r, hx + s * 0.76 * r + 0.06 * r, hy - 0.05 * r, hc) if s < 0 else p.rect(hx + s * 0.76 * r - 0.06 * r, hy - 0.6 * r, hx + s * 0.76 * r + 0.08 * r, hy - 0.05 * r, hc)
    # gözler
    wide = st.get("wide", 0); op = (1 - st.get("blink", 0)) * (1 + 0.28 * wide)
    lx, ly = st.get("look", (0, 0)); dark = (40, 28, 26)
    for s in (-1, 1):
        ex = hx + s * 0.33 * r; ey = hy - 0.04 * r
        if op < 0.2:
            p.arc(ex - .17 * r, ey - .1 * r, ex + .17 * r, ey + .08 * r, 20, 160, dark, .045 * r)
            continue
        eh = 0.2 * r * op
        p.ellipse(ex - .18 * r, ey - eh, ex + .18 * r, ey + eh, (252, 250, 246))
        ir = min(.115 * r * (1 - 0.18 * wide), eh * 0.95); ix = ex + lx * .06 * r; iy = ey + ly * .06 * r
        p.ellipse(ix - ir, iy - ir, ix + ir, iy + ir, C["eye"])
        pr = ir * 0.52; p.ellipse(ix - pr, iy - pr, ix + pr, iy + pr, (18, 14, 14))
        hr = ir * 0.3; p.ellipse(ix + ir * .25 - hr, iy - ir * .45 - hr, ix + ir * .25 + hr, iy - ir * .45 + hr, (255, 255, 255))
        p.arc(ex - .19 * r, ey - eh - .01 * r, ex + .19 * r, ey + eh, 195, 345, dark, (.05 if C.get("lashes") else .03) * r)
    # kaşlar
    b = st.get("brow", 0); bc = shade(hc, .7)
    for s in (-1, 1):
        inner = (hx + s * 0.14 * r, hy - 0.36 * r - b * 0.1 * r - wide * 0.05 * r)
        outer = (hx + s * 0.52 * r, hy - 0.37 * r + b * 0.05 * r - wide * 0.04 * r)
        p.line([inner, outer], bc, (.06 if C.get("lashes") else .075) * r)
    # burun, yanak
    p.arc(hx - .09 * r, hy + .08 * r, hx + .09 * r, hy + .27 * r, 25, 155, skdd, .035 * r)
    if C.get("lashes"):
        for s in (-1, 1):
            p.ellipse(hx + s * 0.5 * r - .13 * r, hy + .2 * r, hx + s * 0.5 * r + .13 * r, hy + .32 * r, mix(sk, (240, 140, 140), .35))
    # ağız
    m = st.get("mouth", 0); sm = st.get("smile", 0); mx, my = hx, hy + 0.5 * r
    if m > 0.08:
        mh = .05 * r + .2 * r * min(1, m); mw = .17 * r + .05 * r * max(0, sm) + .03 * r * min(1, m)
        p.ellipse(mx - mw, my - mh * .45, mx + mw, my + mh, (110, 36, 42))
        p.chord(mx - mw * .82, my - mh * .45, mx + mw * .82, my + mh * .35, 180, 360, (250, 248, 244))
        if m > 0.4: p.ellipse(mx - mw * .5, my + mh * .35, mx + mw * .5, my + mh * .95, (206, 98, 104))
    elif sm > 0.3:
        p.arc(mx - .21 * r, my - .2 * r, mx + .21 * r, my + .1 * r, 25, 155, C["lip"], .045 * r)
    elif sm < -0.3:
        p.arc(mx - .15 * r, my + .02 * r, mx + .15 * r, my + .22 * r, 205, 335, C["lip"], .04 * r)
    else:
        p.line([(mx - .13 * r, my + .02 * r), (mx + .13 * r, my + .02 * r)], C["lip"], .04 * r)
    if C.get("mustache"):
        p.chord(mx - .3 * r, my - .2 * r, mx + .3 * r, my + .12 * r, 180, 360, C["mustache"])
    if C.get("mask"):
        mk = C["mask"]; mo = st.get("mouth", 0); mh = 0.02 * r * mo
        for sg in (-1, 1):
            p.line([(hx + sg * 0.5 * r, hy + 0.08 * r), (hx + sg * 0.8 * r, hy + 0.0 * r)], shade(mk, .85), .03 * r)
            p.line([(hx + sg * 0.5 * r, hy + 0.62 * r), (hx + sg * 0.8 * r, hy + 0.16 * r)], shade(mk, .85), .03 * r)
        p.rrect(hx - 0.56 * r, hy + 0.06 * r, hx + 0.56 * r, hy + 0.76 * r + mh, 0.16 * r, mk)
        for k in (0.28, 0.46, 0.64):
            p.line([(hx - 0.5 * r, hy + k * r + mh * k), (hx + 0.5 * r, hy + k * r + mh * k)], shade(mk, .9), .02 * r)
        p.line([(hx - 0.18 * r, hy + 0.08 * r), (hx + 0.18 * r, hy + 0.08 * r)], (240, 244, 248), .03 * r)
    if C.get("scar"):
        sc = mix(sk, (170, 90, 90), .55)
        p.line([(hx + 0.4 * r, hy + 0.1 * r), (hx + 0.62 * r, hy + 0.33 * r)], sc, .035 * r)
        for k in (0.3, 0.6):
            cx_, cy_ = hx + lerp(.4, .62, k) * r, hy + lerp(.1, .33, k) * r
            p.line([(cx_ - .04 * r, cy_ + .04 * r), (cx_ + .04 * r, cy_ - .04 * r)], sc, .022 * r)

def person_back(p, x, y, r, C, st):
    sk = C["skin"]; hc = C["hair"]; sh = C["shirt"]
    y = y + st.get("bob", 0) * r; hx = x + st.get("tilt", 0) * r
    p.rrect(x - 1.85 * r, y + 1.15 * r, x + 1.85 * r, y + 6 * r, 0.85 * r, sh)
    if C.get("hood"):
        p.rrect(x - 1.0 * r, y + 0.9 * r, x + 1.0 * r, y + 2.4 * r, 0.6 * r, C["collar"])
    p.rect(x - 0.3 * r, y + 0.5 * r, x + 0.3 * r, y + 1.2 * r, shade(sk, .8))
    for s in (-1, 1):
        p.ellipse(hx + s * 0.8 * r - 0.13 * r, y - 0.14 * r, hx + s * 0.8 * r + 0.13 * r, y + 0.26 * r, shade(sk, .85))
    p.ellipse(hx - 0.84 * r, y - 1.0 * r, hx + 0.84 * r, y + 0.95 * r, shade(sk, .9))
    if C["hstyle"] == "long":
        p.ellipse(hx - 0.98 * r, y - 1.12 * r, hx + 0.98 * r, y + 0.9 * r, hc)
        p.rrect(hx - 1.0 * r, y - 0.1 * r, hx + 1.0 * r, y + 2.7 * r, 0.5 * r, hc)
        p.line([(hx, y - 1.05 * r), (hx + .05 * r, y + 0.4 * r)], shade(hc, .8), .03 * r)
    else:
        p.ellipse(hx - 0.86 * r, y - 1.12 * r, hx + 0.86 * r, y + 0.62 * r, hc)

def hand(p, x, y, r, skin, ang=0.0):
    """Basit el (avuç + parmaklar), r ölçek, ang derece."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def R(dx, dy): return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    p.poly([R(-.5 * r, -.6 * r), R(.5 * r, -.6 * r), R(.55 * r, .5 * r), R(-.55 * r, .55 * r)], skin)
    for i, fx in enumerate((-.38, -.13, .12, .37)):
        L = (.75, .85, .8, .62)[i] * r
        a = R(fx * r, -.5 * r); b = R(fx * r, -.5 * r - L)
        p.line([a, b], skin, .23 * r)
        p.ellipse(b[0] - .115 * r, b[1] - .115 * r, b[0] + .115 * r, b[1] + .115 * r, skin)

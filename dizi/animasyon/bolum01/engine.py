import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FD = "/usr/share/fonts/truetype/dejavu/"
_fc = {}
def F(sz, b=True, mono=False):
    k = (sz, b, mono)
    if k not in _fc:
        n = ("DejaVuSansMono" if mono else "DejaVuSans") + ("-Bold" if b else "") + ".ttf"
        _fc[k] = ImageFont.truetype(FD + n, sz)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c[:3])

def to_f(im): return np.asarray(im.convert("RGB"), np.float32) / 255.0
def grad(top, bot, w=W, h=H):
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32) / 255 * (1 - ys) + np.array(bot, np.float32) / 255 * ys
    return np.repeat(a, w, 1)
def radial(a, cx, cy, r, color, alpha=1.0, mode="add"):
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None] * alpha
    c = np.array(color, np.float32) / 255
    if mode == "add": return a + g * c
    return a * (1 - g) + g * c
def glow_dot(a, x, y, r, color, k=1.0):
    x0, x1 = int(max(0, x - 4 * r)), int(min(a.shape[1], x + 4 * r)); y0, y1 = int(max(0, y - 4 * r)), int(min(a.shape[0], y + 4 * r))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None] * k
    a[y0:y1, x0:x1] += g * (np.array(color, np.float32) / 255)

class Pen:
    """1x koordinatla çizip 2x süper örnekleme ile yumuşatılmış katman üretir."""
    def __init__(s, x0, y0, x1, y1, ss=2):
        s.x0, s.y0, s.ss = int(x0), int(y0), ss
        s.w, s.h = int(x1) - int(x0), int(y1) - int(y0)
        s.im = Image.new("RGBA", (s.w * ss, s.h * ss), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, x, y): return ((x - s.x0) * s.ss, (y - s.y0) * s.ss)
    def B(s, a, b, c, d):
        x0, y0 = s.P(a, b); x1, y1 = s.P(c, d); return [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
    def ellipse(s, a, b, c, d, f, outline=None, width=0):
        s.d.ellipse(s.B(a, b, c, d), fill=f, outline=outline, width=int(width * s.ss))
    def rect(s, a, b, c, d, f): s.d.rectangle(s.B(a, b, c, d), fill=f)
    def rrect(s, a, b, c, d, r, f, outline=None, width=0):
        bb = s.B(a, b, c, d); r = min(r * s.ss, (bb[2] - bb[0]) / 2 - 0.5, (bb[3] - bb[1]) / 2 - 0.5)
        s.d.rounded_rectangle(bb, radius=max(0, r), fill=f, outline=outline, width=int(width * s.ss))
    def poly(s, pts, f): s.d.polygon([s.P(*q) for q in pts], fill=f)
    def line(s, pts, f, w): s.d.line([s.P(*q) for q in pts], fill=f, width=max(1, int(w * s.ss)), joint="curve")
    def chord(s, a, b, c, d, st, en, f): s.d.chord(s.B(a, b, c, d), st, en, fill=f)
    def pie(s, a, b, c, d, st, en, f): s.d.pieslice(s.B(a, b, c, d), st, en, fill=f)
    def arc(s, a, b, c, d, st, en, f, w): s.d.arc(s.B(a, b, c, d), st, en, fill=f, width=max(1, int(w * s.ss)))
    def text(s, x, y, t, font_px, f, bold=True, anchor="la", mono=False):
        s.d.text(s.P(x, y), t, font=F(int(font_px * s.ss), bold, mono), fill=f, anchor=anchor)
    def layer(s, tint=(1, 1, 1), alpha=1.0):
        a = np.asarray(s.im, np.float32) / 255.0
        a[..., :3] *= a[..., 3:4]
        a = cv2.resize(a, (s.w, s.h), interpolation=cv2.INTER_AREA)
        a[..., :3] *= np.array(tint, np.float32); a *= alpha
        return a
    def onto(s, frame, tint=(1, 1, 1), alpha=1.0, dx=0, dy=0):
        comp(frame, s.layer(tint, alpha), s.x0 + int(dx), s.y0 + int(dy))

def comp(frame, pm, x, y):
    h, w = pm.shape[:2]; H_, W_ = frame.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0: return
    src = pm[y0 - y:y1 - y, x0 - x:x1 - x]
    dst = frame[y0:y1, x0:x1]
    dst *= (1 - src[..., 3:4]); dst += src[..., :3]

def text_layer(t, px, fill=(255, 255, 255), bold=True, mono=False, shadow=True):
    f = F(px, bold, mono); d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    bb = d0.textbbox((0, 0), t, font=f); pad = 30
    im = Image.new("RGBA", (bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((pad - bb[0] + 3, pad - bb[1] + 4), t, font=f, fill=(0, 0, 0, 190))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), t, font=f, fill=fill + (255,) if len(fill) == 3 else fill)
    a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:4]; return a

def put_text(frame, t, px, cx, cy, fill=(255, 255, 255), alpha=1.0, bold=True, mono=False, shadow=True, anchor="c"):
    L = text_layer(t, px, fill, bold, mono, shadow) * alpha
    h, w = L.shape[:2]
    x = cx - w // 2 if anchor == "c" else (cx - 30 if anchor == "l" else cx - w + 30)
    comp(frame, L, int(x), int(cy - h // 2))

# --- kamera ve son işlem ---
_vig = {}
def vignette(k):
    if k not in _vig:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig[k] = (1 - k * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _vig[k]
_grain = []
def grain(i, amt):
    if not _grain:
        rng = np.random.default_rng(7)
        for _ in range(6): _grain.append(cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None])
    return _grain[i % 6] * amt

def camera(a, z=1.0, cx=W / 2, cy=H / 2, dx=0, dy=0, rot=0.0):
    if z == 1 and dx == 0 and dy == 0 and rot == 0: return a
    M = cv2.getRotationMatrix2D((cx, cy), rot, z)
    M[0, 2] += W / 2 - cx + dx; M[1, 2] += H / 2 - cy + dy
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def shake(t, amp, seed=0, speed=1.0):
    r = random.Random(seed); ph = [r.random() * 6.28 for _ in range(6)]
    x = amp * (math.sin(t * 1.3 * speed + ph[0]) * .6 + math.sin(t * 3.7 * speed + ph[1]) * .3 + math.sin(t * 7.9 * speed + ph[2]) * .1)
    y = amp * (math.sin(t * 1.1 * speed + ph[3]) * .6 + math.sin(t * 4.3 * speed + ph[4]) * .3 + math.sin(t * 8.3 * speed + ph[5]) * .1)
    return x, y

def letterbox(a, h=90):
    a[:h] = 0; a[H - h:] = 0

def finish(a, fi, grade=(1, 1, 1), vig=0.55, gr=0.025, lift=0.0, contrast=1.0):
    a = a * np.array(grade, np.float32)
    if contrast != 1: a = (a - 0.5) * contrast + 0.5
    if lift: a = a + lift
    a = a * vignette(round(vig, 2)) + grain(fi, gr)
    return a

def blink(t, seed=0):
    r = random.Random(seed); tt = r.random() * 2
    while tt < t + 1:
        if tt <= t < tt + 0.16: return 1 - abs((t - tt) / 0.08 - 1)
        tt += 2.4 + r.random() * 2.6
    return 0.0

import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #04 — BYD × Tesla, 1995–2026. Renders scenes to scenes/NN.mp4.
Usage: python3 render.py [stills|all|N ...]"""
import sys, os, math, random, subprocess, re, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
RED = (187, 26, 18); BG = (11, 11, 11); DG = (32, 32, 32); MG = (138, 138, 138)
LG = (214, 214, 214); WHITE = (255, 255, 255); DARKRED = (90, 14, 10)
FONTS = {'black': '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',
         'xb': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
         'bold': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
         'med': '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
         'reg': '/usr/share/fonts/opentype/inter/Inter-Regular.otf'}
_fc = {}
def F(k, s):
    s = int(s)
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FONTS[k], s)
    return _fc[(k, s)]

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def prog(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def mix(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

# ---------- background ----------
random.seed(3)
GRAINS = []
for k in range(3):
    g = Image.new('L', (W, H), 11)
    px = g.load()
    for _ in range(26000):
        x, y = random.randrange(W), random.randrange(H)
        px[x, y] = random.randint(15, 26)
    GRAINS.append(Image.merge('RGB', (g, g, g)))

def base(fi):
    im = GRAINS[(fi // 3) % 3].copy()
    d = ImageDraw.Draw(im)
    d.rectangle((72, 238, 84, 284), fill=RED)
    d.text((104, 236), "CASE #04", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "BYD × Tesla, 1995–2026", font=F('med', 30), fill=MG)
    return im, d

def txt(d, x, y, s, font, col, a=1., anchor='mm', rise=26):
    if a <= 0: return
    d.text((x, y + (1 - eo(a)) * rise), s, font=font, fill=mix(BG, col, eo(a)), anchor=anchor)

def fit(d, s, kind, maxsize, maxw):
    sz = maxsize
    while sz > 20 and d.textlength(s, font=F(kind, sz)) > maxw: sz -= 2
    return F(kind, sz)

def foot(d, s, a=1.):
    txt(d, W / 2, 1218, s, F('reg', 24), MG, a, rise=0)

def stamp(d, cx, cy, s, size, a, fg=WHITE, bg=RED):
    """Red block label that punches in (scale from 1.25 → 1)."""
    if a <= 0: return
    k = eo(a); sz = size * (1.25 - 0.25 * k)
    f = F('black', sz)
    w = d.textlength(s, font=f); h = sz * 1.25
    d.rectangle((cx - w / 2 - 28, cy - h / 2, cx + w / 2 + 28, cy + h / 2), fill=mix(BG, bg, k))
    d.text((cx, cy), s, font=f, fill=mix(BG, fg, k), anchor='mm')

# ---------- subtitles ----------
def parse(s):
    segs, red = [], False
    for part in re.split(r'(\*)', s):
        if part == '*': red = not red
        elif part: segs.append((part, red))
    return segs

def wrap_segments(d, segs, font, maxw):
    words = []
    for t, r in segs:
        for w in t.split(' '):
            if not w: continue
            if words and w[0] in ',.:;?!' and t.startswith(w): words[-1] = (words[-1][0] + w, words[-1][1])
            else: words.append((w, r))
    lines, cur = [], []
    for w in words:
        trial = ' '.join(x for x, _ in cur + [w])
        if cur and d.textlength(trial, font=font) > maxw:
            lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

def draw_sub(d, s, a):
    if a <= 0: return
    segs = parse(s)
    for size in (54, 50, 46, 42):
        f = F('xb', size)
        lines = wrap_segments(d, segs, f, 860)
        if len(lines) <= 2: break
    lh = size * 1.42
    y0 = 1300 if len(lines) == 2 else 1300 + lh / 2
    for i, ln in enumerate(lines):
        tot = d.textlength(' '.join(w for w, _ in ln), font=f)
        x = (W - tot) / 2; y = y0 + i * lh + (1 - eo(a)) * 14
        for j, (w, r) in enumerate(ln):
            piece = w + (' ' if j < len(ln) - 1 else '')
            d.text((x, y), piece, font=f, fill=mix(BG, RED if r else WHITE, eo(a)), anchor='lm')
            x += d.textlength(piece, font=f)

def syl(s):
    n = 0
    for w in re.sub(r'[*—:,.?]', ' ', s).split():
        n += 3 if re.search(r'\d', w) else 1
    return n

# ---------- scenes ----------
def block(d, cx, cy, s, size, fg=BG, bg=WHITE, a=1.):
    if a <= 0: return
    k = eo(a); f = F('black', size); w = d.textlength(s, font=f); h = size * 1.3
    d.rectangle((cx - w / 2 - 26, cy - h / 2, cx + w / 2 + 26, cy + h / 2), fill=mix(BG, bg, k))
    d.text((cx, cy), s, font=f, fill=mix(BG, fg, k), anchor='mm')

def rich(d, cx, cy, s, kind, size, maxw, a=1., base_col=WHITE):
    """One centred line; *word* parts in red."""
    if a <= 0: return
    segs = parse(s); plain = ''.join(t for t, _ in segs)
    f = fit(d, plain, kind, size, maxw)
    x = cx - d.textlength(plain, font=f) / 2; y = cy + (1 - eo(a)) * 20
    for t_, r in segs:
        d.text((x, y), t_, font=f, fill=mix(BG, RED if r else base_col, eo(a)), anchor='lm')
        x += d.textlength(t_, font=f)

def mark(d, cx, cy, ok, k):
    if k <= 0: return
    col = mix(BG, WHITE if ok else RED, eo(k))
    if ok:
        d.line((cx - 22, cy, cx - 6, cy + 18), fill=col, width=10); d.line((cx - 6, cy + 18, cx + 24, cy - 20), fill=col, width=10)
    else:
        d.line((cx - 20, cy - 20, cx + 20, cy + 20), fill=col, width=10); d.line((cx - 20, cy + 20, cx + 20, cy - 20), fill=col, width=10)



def fmt(v): return f"{v:,.0f}".replace(",", ".")

def bars(d, t, items, y_base, hmax, vmax, t0, t1, a=1., unit=""):
    """Vertical bars. items: (label, value, colour, valtext_fn)."""
    if a <= 0: return
    n = len(items); bw = 250; gap = 140; x0 = W / 2 - (n * bw + (n - 1) * gap) / 2
    p = eo(prog(t, t0, t1)); k = eo(a)
    d.line((x0 - 40, y_base, x0 + n * bw + (n - 1) * gap + 40, y_base), fill=mix(BG, MG, k), width=3)
    for i, (lab, v, col, vt) in enumerate(items):
        x = x0 + i * (bw + gap); h = hmax * v / vmax * p
        if h > 1: d.rectangle((x, y_base - h, x + bw, y_base), fill=mix(BG, col, k))
        d.text((x + bw / 2, y_base + 44), lab, font=F('black', 46), fill=mix(BG, WHITE, k), anchor='mm')
        if p > 0.02: d.text((x + bw / 2, y_base - h - 46), vt(v * p), font=fit(d, vt(v), 'black', 62, bw + 120), fill=mix(BG, WHITE, k), anchor='mm')

def quote(d, cx, cy, lines, a, who=None):
    if a <= 0: return
    k = eo(a); w = 900; h = 90 + 78 * len(lines)
    x0, y0 = cx - w / 2, cy - h / 2 + (1 - k) * 24
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 34, fill=mix(BG, WHITE, k))
    d.polygon([(x0 + 120, y0 + h - 2), (x0 + 190, y0 + h - 2), (x0 + 96, y0 + h + 60)], fill=mix(BG, WHITE, k))
    for i, ln in enumerate(lines):
        d.text((cx, y0 + 84 + i * 78), ln, font=fit(d, ln, 'black', 62, w - 80), fill=mix(WHITE, BG, k), anchor='mm')
    if who: d.text((x0 + 230, y0 + h + 40), who, font=F('xb', 34), fill=mix(BG, LG, k), anchor='lm')

def battery(d, cx, cy, w, h, lvl, a=1., col=RED):
    if a <= 0: return
    k = eo(a)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 18, outline=mix(BG, WHITE, k), width=8)
    d.rectangle((cx + w / 2, cy - h / 5, cx + w / 2 + 22, cy + h / 5), fill=mix(BG, WHITE, k))
    iw = (w - 36) * clamp(lvl)
    if iw > 2: d.rectangle((cx - w / 2 + 18, cy - h / 2 + 18, cx - w / 2 + 18 + iw, cy + h / 2 - 18), fill=mix(BG, col, k))

def person(d, cx, cy, s, col):
    d.ellipse((cx - s * .32, cy - s, cx + s * .32, cy - s * .36), fill=col)
    d.rounded_rectangle((cx - s * .5, cy - s * .28, cx + s * .5, cy + s * .55), int(s * .3), fill=col)

def strike(d, x0, x1, y, p, col=RED, wdt=14):
    if p > 0: d.line((x0, y, x0 + (x1 - x0) * eo(p), y), fill=col, width=wdt)

# 1 — Hook (fully visible on frame 0: this is the cover)
def s1(d, t, D, fi):
    block(d, W / 2, 420, "BYD", 120)
    rich(d, W / 2, 570, "TỪ XƯỞNG PIN *20 NGƯỜI*", 'black', 84, 960)
    rich(d, W / 2, 675, "ĐÃ VƯỢT TESLA", 'black', 92, 960, base_col=LG)
    stamp(d, W / 2, 805, "THẾ NÀO?", 112, 1.0)
    d.text((W / 2, 915), "Chuyện bắt đầu từ năm 1995", font=F('med', 36), fill=LG, anchor='mm')
    battery(d, W / 2 - 20, 1080, 420, 150, 0.35 + 0.6 * eo(prog(t, 0.6, 5.5)))

# 2 — Musk laughs, 2011
def s2(d, t, D, fi):
    txt(d, W / 2, 420, "BLOOMBERG TV · 10/2011", F('bold', 34), MG, prog(t, 0, .3))
    txt(d, W / 2, 500, "Elon Musk được hỏi về BYD", F('black', 58), WHITE, prog(t, .3, .6))
    txt(d, W / 2, 610, "(bật cười)", F('med', 40), LG, prog(t, 3.4, 3.7))
    quote(d, W / 2, 820, ["“Anh đã thấy", "xe của họ chưa?”"], prog(t, 4.0, 4.4), "— Elon Musk, 2011")
    foot(d, "Nguồn: Bloomberg TV, phỏng vấn tháng 10/2011", prog(t, 0.5, 1.0))

# 3 — 2025: BYD 2.26M vs Tesla 1.64M
def s3(d, t, D, fi):
    txt(d, W / 2, 420, "XE THUẦN ĐIỆN BÁN RA, 2025", F('black', 56), WHITE, prog(t, 0, .3))
    vt = lambda v: f"{v:.2f}".replace(".", ",") + " tr"
    bars(d, t, [("BYD", 2.26, RED, vt), ("TESLA", 1.64, MG, vt)], 1120, 520, 2.26, 1.6, 4.8, prog(t, .2, .5))
    foot(d, "Nguồn: số liệu bán hàng BYD và Tesla công bố 01/2026", prog(t, 0.5, 1.0))

# 4 — Not the car: the battery shop
def s4(d, t, D, fi):
    a = prog(t, 0, .3)
    txt(d, W / 2, 470, "BÍ QUYẾT KHÔNG NẰM Ở", F('xb', 46), MG, a)
    txt(d, W / 2, 600, "CHIẾC XE", F('black', 140), WHITE, prog(t, .2, .5))
    strike(d, 230, 850, 600, prog(t, 1.6, 2.1))
    txt(d, W / 2, 790, "MÀ Ở CÁCH LÀM CỦA", F('xb', 46), LG, prog(t, 2.4, 2.7))
    stamp(d, W / 2, 920, "XƯỞNG PIN · 1995", 84, prog(t, 3.1, 3.4))

# 5 — 1995 Shenzhen, Japanese own the market
def s5(d, t, D, fi):
    txt(d, W / 2, 420, "1995 · THÂM QUYẾN", F('black', 64), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 495, "Vương Truyền Phúc lập xưởng pin sạc", F('med', 36), LG, prog(t, .4, .7))
    a = prog(t, 1.6, 1.9)
    if a > 0:
        k = eo(a); d.rectangle((150, 560, 930, 700), fill=mix(BG, RED, k))
        d.text((W / 2, 630), "BYD", font=F('black', 70), fill=mix(BG, WHITE, k), anchor='mm')
        for i in range(20):
            cx = 190 + (i % 10) * 78; cy = 790 + (i // 10) * 92
            person(d, cx + 30, cy, 34 * k, mix(BG, WHITE, k))
        txt(d, W / 2, 965, "khoảng 20 người", F('xb', 38), WHITE, prog(t, 2.6, 2.9), rise=10)
    txt(d, W / 2, 1050, "THỊ TRƯỜNG PIN SẠC: NGƯỜI NHẬT", F('xb', 36), MG, prog(t, 5.2, 5.5))
    for i, (s, cx) in enumerate([("SONY", 240), ("SANYO", 540), ("PANASONIC", 840)]):
        block(d, cx, 1130, s, 40, a=prog(t, 5.6 + i * .25, 5.9 + i * .25))
    foot(d, "Nguồn: BYD (lịch sử công ty)", prog(t, 0.5, 1.0))

# 6 — Expensive automated lines, can't afford
def machine(d, cx, cy, w, h, k, split=0.0):
    """Big automated line; split>0 breaks it into 6 pieces."""
    n = 6; pw = w / n
    for i in range(n):
        off = (i - (n - 1) / 2) * 36 * split; dy = ((-1) ** i) * 50 * split
        x0 = cx - w / 2 + i * pw + off; col = mix(BG, (70, 70, 70), k)
        d.rectangle((x0, cy - h / 2 + dy, x0 + pw - 4 * split, cy + h / 2 + dy), fill=col, outline=mix(BG, LG, k), width=3)
        for g in range(2):
            gx = x0 + pw / 2; gy = cy - h / 6 + g * h / 3 + dy
            d.ellipse((gx - 18, gy - 18, gx + 18, gy + 18), outline=mix(BG, MG, k), width=5)
    d.line((cx - w / 2, cy + h / 2 + 30, cx + w / 2, cy + h / 2 + 30), fill=mix(BG, MG, k * (1 - split)), width=8)

def s6(d, t, D, fi):
    txt(d, W / 2, 440, "DÂY CHUYỀN TỰ ĐỘNG CỦA NHẬT", F('black', 52), WHITE, prog(t, 0, .3))
    a = prog(t, .3, .6)
    if a > 0: machine(d, W / 2, 700, 800, 260, eo(a))
    txt(d, W / 2, 940, "RẤT ĐẮT", F('black', 70), LG, prog(t, 1.4, 1.7))
    stamp(d, W / 2, 1080, "KHÔNG MUA NỔI", 80, prog(t, 2.8, 3.1))

# 7 — Break the machine into manual steps + jigs
def s7(d, t, D, fi):
    sp = eo(prog(t, 0.4, 1.6)); fade = 1 - eo(prog(t, 2.2, 2.7))
    if fade > 0: machine(d, W / 2, 620, 800, 260, fade, sp)
    if t > 2.2:
        txt(d, W / 2, 410, "TÁCH THÀNH THAO TÁC TAY", F('black', 56), WHITE, prog(t, 2.2, 2.5))
        for i in range(6):
            a = prog(t, 2.5 + i * .3, 2.8 + i * .3)
            if a <= 0: continue
            k = eo(a); cx = 210 + (i % 3) * 330; cy = 560 + (i // 3) * 200
            d.rectangle((cx - 140, cy - 70, cx + 140, cy + 70), outline=mix(BG, LG, k), width=3)
            person(d, cx - 70, cy + 6, 44 * k, mix(BG, WHITE, k))
            d.rectangle((cx - 10, cy + 20, cx + 100, cy + 44), fill=mix(BG, RED, k))
            d.text((cx + 25, cy - 30), "đồ gá", font=F('bold', 26), fill=mix(BG, LG, k), anchor='mm')
            mark(d, cx + 100, cy - 38, True, prog(t, 3.0 + i * .3, 3.3 + i * .3))
    a = prog(t, 5.6, 5.9)
    if a > 0:
        k = eo(a); x0 = 300; y1, y2 = 950, 1060
        d.text((x0 - 24, y1), "HÀNG NHẬT", font=F('xb', 32), fill=mix(BG, LG, k), anchor='rm')
        d.text((x0 - 24, y2), "BYD", font=F('black', 40), fill=mix(BG, WHITE, k), anchor='rm')
        p = eo(prog(t, 5.8, 7.0))
        d.rectangle((x0, y1 - 32, x0 + 680 * p, y1 + 32), fill=mix(BG, MG, k))
        d.rectangle((x0, y2 - 32, x0 + 150 * p, y2 + 32), fill=mix(BG, RED, k))
        txt(d, x0 + 175, y2, "giá thành thấp hơn nhiều lần", F('xb', 32), WHITE, prog(t, 6.8, 7.1), anchor='lm', rise=0)
        txt(d, W / 2, 1140, "minh họa, không theo tỷ lệ", F('reg', 22), MG, prog(t, 6.8, 7.1), rise=0)

# 8 — 2003 car maker; make the expensive parts in-house; policy support
def s8(d, t, D, fi):
    stamp(d, W / 2, 430, "2003", 90, prog(t, 0, .3))
    txt(d, W / 2, 545, "MUA HÃNG Ô TÔ SẮP PHÁ SẢN", F('black', 54), WHITE, prog(t, .6, .9))
    txt(d, W / 2, 640, "PHẦN NÀO ĐẮT NHẤT → TỰ LÀM", F('xb', 44), RED, prog(t, 6.0, 6.3))
    for i, (s, t0) in enumerate([("Pin", 7.6), ("Chip", 8.2), ("Động cơ", 8.8)]):
        y = 750 + i * 100; a = prog(t, t0, t0 + .3)
        if a <= 0: continue
        k = eo(a)
        d.rectangle((330, y - 32, 394, y + 32), outline=mix(BG, WHITE, k), width=4)
        mark(d, 362, y, True, prog(t, t0 + .2, t0 + .45))
        d.text((430 + (1 - k) * 30, y), s, font=F('black', 58), fill=mix(BG, WHITE, k), anchor='lm')
    txt(d, W / 2, 1100, "+ chính sách hỗ trợ xe điện của Trung Quốc", F('xb', 36), LG, prog(t, 10.3, 10.7))
    foot(d, "Nguồn: BYD; Quartz (thương vụ Qinchuan, 2003)", prog(t, 0.5, 1.0))

# 9 — Musk concedes (2023), BYD overtakes in Q4 2023
def s9(d, t, D, fi):
    o = prog(t, 4.3, 4.6)
    if o < 1:
        a = prog(t, 0, .3) * (1 - o)
        txt(d, W / 2, 430, "2023 · ELON MUSK VIẾT TRÊN X", F('bold', 34), MG, a)
        quote(d, W / 2, 680, ["“Xe của họ giờ", "rất cạnh tranh.”"], prog(t, 1.6, 2.0) * (1 - o), "— Elon Musk, 05/2023")
    else:
        txt(d, W / 2, 420, "QUÝ 4/2023 · XE THUẦN ĐIỆN", F('black', 52), WHITE, prog(t, 4.6, 4.9))
        p = eo(prog(t, 5.0, 7.0))
        for i, (lab, v, col, y) in enumerate([("BYD", 526409, RED, 600), ("TESLA", 484507, MG, 800)]):
            a = prog(t, 4.8 + i * .2, 5.1 + i * .2)
            if a <= 0: continue
            k = eo(a)
            d.rectangle((150, y - 70, 930, y + 70), fill=mix(BG, col if col == RED else (55, 55, 55), k))
            d.text((190, y), lab, font=F('black', 54), fill=mix(BG, WHITE, k), anchor='lm')
            d.text((890, y), fmt(v * p), font=F('black', 72), fill=mix(BG, WHITE, k), anchor='rm')
        stamp(d, W / 2, 990, "LẦN ĐẦU VƯỢT TESLA", 64, prog(t, 7.2, 7.5))
        foot(d, "Nguồn: BYD, Tesla (công bố 01/2024)", prog(t, 4.8, 5.2))

# 10 — 2026 comparison + lesson
def s10(d, t, D, fi):
    o = prog(t, 8.2, 8.5)
    if o < 1:
        a = prog(t, 0, .3) * (1 - o)
        txt(d, W / 2, 420, "XE THUẦN ĐIỆN, 9 THÁNG ĐẦU 2026", F('black', 50), WHITE, a)
        vt = lambda v: fmt(v)
        bars(d, t, [("BYD", 1629957, RED, vt), ("TESLA", 1324681, MG, vt)], 1000, 400, 1629957, 0.6, 3.6, a)
        stamp(d, W / 2, 1135, "+305.276 XE", 54, prog(t, 5.9, 6.2) * (1 - o))
        foot(d, "Nguồn: BYD, Tesla; CnEVPost (01–09/2026)", a)
    else:
        a = prog(t, 8.5, 8.8)
        txt(d, W / 2, 470, "BÀI HỌC", F('black', 52), RED, a)
        txt(d, W / 2, 600, "KHÔNG MUA NỔI", F('black', 92), WHITE, prog(t, 8.8, 9.1))
        txt(d, W / 2, 710, "CỖ MÁY,", F('black', 92), WHITE, prog(t, 9.0, 9.3))
        stamp(d, W / 2, 850, "THIẾT KẾ LẠI", 100, prog(t, 10.0, 10.3))
        txt(d, W / 2, 990, "QUY TRÌNH", F('black', 92), WHITE, prog(t, 10.4, 10.8))

SCENES = [
 (s1, 6.9, ["Hãng *BYD*, từ một xưởng pin *20 người*, đã vượt *Tesla* thế nào?", "Chuyện bắt đầu từ năm *1995.*"]),
 (s2, 7.1, ["Năm 2011, trên truyền hình Bloomberg,", "Elon Musk được hỏi về BYD. Ông *bật cười:*", "“Anh đã thấy *xe của họ* chưa?”"]),
 (s3, 7.3, ["Năm 2025, BYD bán *2,26 triệu* xe chạy hoàn toàn bằng điện.", "Tesla bán *1,64 triệu.*"]),
 (s4, 5.6, ["Bí quyết không nằm ở *chiếc xe,*", "mà ở cách *xưởng pin* ấy làm ra sản phẩm, từ 30 năm trước."]),
 (s5, 8.4, ["Năm 1995, kỹ sư *Vương Truyền Phúc* lập xưởng pin sạc ở Thâm Quyến,", "với khoảng *20 người.*", "Thị trường pin khi đó nằm trong tay *người Nhật.*"]),
 (s6, 4.5, ["Người Nhật làm pin bằng dây chuyền tự động *rất đắt.*", "Ông Vương *không đủ tiền mua.*"]),
 (s7, 8.2, ["Ông tách từng việc của máy thành *thao tác tay* đơn giản,", "kèm *đồ gá* rẻ tiền để công nhân làm chuẩn như máy.", "Giá thành chỉ bằng *một phần nhỏ* hàng Nhật."]),
 (s8, 13.6, ["Năm 2003, BYD mua lại một hãng ô tô quốc doanh *sắp phá sản,*", "và mang theo đúng cách làm đó:", "phần nào *đắt nhất* thì *tự làm,*", "từ *pin, chip* cho tới *động cơ.*", "Họ còn được tiếp sức bởi *chính sách hỗ trợ xe điện* của Trung Quốc."]),
 (s9, 8.8, ["Năm 2023, chính Musk thừa nhận:", "“Xe của họ giờ *rất cạnh tranh.*”", "Cuối năm đó, BYD *lần đầu* bán nhiều xe thuần điện hơn Tesla trong một quý."]),
 (s10, 11.9, ["9 tháng đầu năm 2026, BYD bán hơn *1,6 triệu* xe thuần điện,", "Tesla khoảng *1,3 triệu.*", "Khoảng cách đã lên hơn *300 nghìn* xe.", "*Bài học:* không mua nổi cỗ máy, thì *thiết kế lại quy trình.*"]),
]

def cue_times(cues, D, tail=0.4):
    n = [syl(c) for c in cues]; tot = sum(n); span = D - tail; out = []; t = 0
    for k in n:
        out.append((t, t + span * k / tot)); t += span * k / tot
    out[-1] = (out[-1][0], D)
    return out

TIMING = json.load(open('timing.json')) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timing.json')) else None
def dur(si): return TIMING[si]['D'] if TIMING else SCENES[si][1]
def frame(si, t, fi):
    fn, D0, cues = SCENES[si]
    D = dur(si)
    im, d = base(fi)
    fn(d, t * D0 / D, D0, fi)  # stretch the scene's animation to the voice length
    ct = [tuple(x) for x in TIMING[si]['cues']] if TIMING else cue_times(cues, D)
    for (a, b), c in zip(ct, cues):
        if a <= t < b: draw_sub(d, c, prog(t, a, a + 0.12))
    return im

def render_scene(si):
    D = dur(si)
    n = int(round(D * FPS))
    os.makedirs('scenes', exist_ok=True)
    tmp, out = f'scenes/{si+1:02d}.tmp.mp4', f'scenes/{si+1:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-g', '60', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(si, i / FPS, i).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit(f'scene {si+1} failed')

if __name__ == '__main__':
    arg = sys.argv[1:] or ['all']
    if arg[0] == 'stills':
        os.makedirs('stills', exist_ok=True)
        picks = [(0, 0.0), (1, 6.5), (2, 6.8), (4, 7.8), (6, 7.6), (7, 12.5), (8, 8.0), (9, 7.0), (9, 11.8)]
        ims = []
        for si, t in picks:
            im = frame(si, t, int(t * FPS)); im.save(f'stills/s{si+1:02d}_{t}.png'); ims.append(im)
        sheet = Image.new('RGB', (W * 5 + 120, H * 2 + 60), (40, 40, 40))
        for k, im in enumerate(ims):
            sheet.paste(im, (20 + (k % 5) * (W + 20), 20 + (k // 5) * (H + 20)))
        sheet.resize((sheet.width // 3, sheet.height // 3)).save('stills/sheet.png')
    else:
        ids = range(len(SCENES)) if arg[0] == 'all' else [int(x) - 1 for x in arg]
        for si in ids:
            render_scene(si); print('scene', si + 1, 'ok', flush=True)
        json.dump([dur(i) for i in range(len(SCENES))], open('durations.json', 'w'))

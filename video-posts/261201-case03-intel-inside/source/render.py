import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #03 — Intel × AMD, 1991. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE #03", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Intel × AMD, 1991", font=F('med', 30), fill=MG)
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

def chip(d, cx, cy, sz, label, sub, a=1., hot=False):
    if a <= 0: return
    k = eo(a); body = mix(BG, (44, 44, 44), k); edge = mix(BG, RED if hot else LG, k)
    for i in range(6):
        o = -sz / 2 + sz * (i + .5) / 6
        for (x0, y0, x1, y1) in [(cx + o - 6, cy - sz / 2 - 22, cx + o + 6, cy - sz / 2),
                                 (cx + o - 6, cy + sz / 2, cx + o + 6, cy + sz / 2 + 22),
                                 (cx - sz / 2 - 22, cy + o - 6, cx - sz / 2, cy + o + 6),
                                 (cx + sz / 2, cy + o - 6, cx + sz / 2 + 22, cy + o + 6)]:
            d.rectangle((x0, y0, x1, y1), fill=mix(BG, MG, k))
    d.rectangle((cx - sz / 2, cy - sz / 2, cx + sz / 2, cy + sz / 2), fill=body, outline=edge, width=5)
    d.text((cx, cy - 10), label, font=F('black', sz * 0.34), fill=mix(BG, WHITE, k), anchor='mm')
    if sub: d.text((cx, cy + sz * 0.26), sub, font=F('xb', sz * 0.12), fill=mix(BG, RED if hot else LG, k), anchor='mm')

def mark(d, cx, cy, ok, k):
    if k <= 0: return
    col = mix(BG, WHITE if ok else RED, eo(k))
    if ok:
        d.line((cx - 22, cy, cx - 6, cy + 18), fill=col, width=10); d.line((cx - 6, cy + 18, cx + 24, cy - 20), fill=col, width=10)
    else:
        d.line((cx - 20, cy - 20, cx + 20, cy + 20), fill=col, width=10); d.line((cx - 20, cy + 20, cx + 20, cy - 20), fill=col, width=10)

def adcard(d, cx, cy, w, h, p, t, a=1., left="HÃNG MÁY TÍNH TRẢ", right="INTEL TRẢ"):
    """Ad budget card; red share fills to p (0..0.5)."""
    if a <= 0: return
    k = eo(a); x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    d.rectangle((x0, y0, x1, y1), fill=mix(BG, (52, 52, 52), k))
    d.text((x0 + 26, y0 + 24), "NGÂN SÁCH QUẢNG CÁO", font=F('bold', 24), fill=mix(BG, LG, k), anchor='lt')
    xr = x1 - w * p
    if p > 0: d.rectangle((xr, y0, x1, y1), fill=mix(BG, RED, k))
    d.line((x1 - w * .5, y0 - 12, x1 - w * .5, y1 + 12), fill=mix(BG, WHITE, k), width=3)
    d.text(((x0 + x1 - w * .5) / 2, cy + 22), left, font=fit(d, left, 'xb', 34, w * .5 - 40), fill=mix(BG, WHITE, k), anchor='mm')
    if p > .2:
        pa = eo(prog(p, .2, .45))
        d.text(((xr + x1) / 2, cy - 4), f"{100 * p:.0f}%", font=F('black', 70), fill=mix(RED, WHITE, pa), anchor='mm')
        d.text(((xr + x1) / 2, cy + 52), right, font=F('xb', 30), fill=mix(RED, WHITE, pa), anchor='mm')

# 1 — Hook (fully visible on frame 0: this is the cover)
def s1(d, t, D, fi):
    block(d, W / 2, 420, "INTEL", 104)
    rich(d, W / 2, 560, "TRẢ *1 NỬA* TIỀN QUẢNG CÁO", 'black', 84, 960)
    rich(d, W / 2, 665, "CHO CÁC HÃNG MÁY TÍNH", 'black', 84, 960, base_col=LG)
    stamp(d, W / 2, 795, "LÀM GÌ?", 112, 1.0)
    d.text((W / 2, 905), "Chuyện bắt đầu từ năm 1991", font=F('med', 36), fill=LG, anchor='mm')
    wob = 0.5 + 0.02 * math.sin(t * 5)
    adcard(d, W / 2, 1080, 760, 200, wob, t)

# 2 — Chips were named by numbers
def s2(d, t, D, fi):
    txt(d, W / 2, 420, "HỒI ĐÓ, CHIP INTEL MANG TÊN SỐ", F('black', 54), WHITE, prog(t, 0, .3))
    for i, (n, t0) in enumerate([("286", 0.9), ("386", 1.5), ("486", 2.1)]):
        hot = n == "386" and t > 3.2
        chip(d, 250 + i * 290, 620, 190, n, "INTEL", prog(t, t0, t0 + .35), hot)
    a = prog(t, 3.0, 3.35)
    if a > 0:
        k = eo(a); bx0, by0, bx1, by1 = 230, 800, 850, 900
        d.rounded_rectangle((bx0, by0, bx1, by1), 30, fill=mix(BG, WHITE, k))
        d.polygon([(bx0 + 90, by1), (bx0 + 150, by1), (bx0 + 70, by1 + 50)], fill=mix(BG, WHITE, k))
        d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "“Cho tôi máy 386”", font=F('xb', 46), fill=mix(WHITE, BG, k), anchor='mm')
    rows = [("NHỚ: 386", True, 4.8), ("NHỚ: INTEL", False, 5.6)]
    for i, (s, ok, t0) in enumerate(rows):
        y = 1020 + i * 90
        txt(d, 470, y, s, F('black', 50), WHITE if ok else MG, prog(t, t0, t0 + .3), anchor='mm', rise=10)
        mark(d, 720, y, ok, prog(t, t0 + .2, t0 + .45))

# 3 — AMD uses the same name; Intel sues and loses
def s3(d, t, D, fi):
    chip(d, 300, 560, 230, "386", "INTEL", prog(t, 0.2, .55))
    chip(d, 780, 560, 230, "386", "AMD", prog(t, 0.9, 1.25), hot=True)
    txt(d, W / 2, 560, "=", F('black', 90), MG, prog(t, 1.4, 1.7), rise=0)
    txt(d, W / 2, 790, "INTEL KIỆN…", F('black', 64), WHITE, prog(t, 2.6, 2.9))
    stamp(d, W / 2, 900, "VÀ THUA", 84, prog(t, 3.6, 3.9))
    a = prog(t, 5.0, 5.35)
    if a > 0:
        k = eo(a)
        d.rectangle((110, 1000, 970, 1170), outline=mix(BG, (90, 90, 90), k), width=3)
        d.text((W / 2, 1045), "TÒA ÁN MỸ, 1991", font=F('bold', 30), fill=mix(BG, MG, k), anchor='mm')
        d.text((W / 2, 1100), "Một con số quá chung chung", font=F('xb', 40), fill=mix(BG, WHITE, k), anchor='mm')
        d.text((W / 2, 1146), "→ không giữ làm nhãn hiệu riêng được", font=F('med', 32), fill=mix(BG, LG, k), anchor='mm')
    else:
        foot(d, "Nguồn: vụ Intel kiện AMD về nhãn hiệu, phán quyết năm 1991", prog(t, 2.6, 3.0))

# 4 — The name everyone can use → Intel needs its own name
def s4(d, t, D, fi):
    brk = eo(prog(t, 0.6, 2.4))
    f = F('black', 300)
    for i, ch in enumerate("386"):
        dx = (i - 1) * 190 + (i - 1) * 160 * brk; dy = (i - 1) * (-1) ** i * 120 * brk + 90 * brk
        txt(d, W / 2 + dx, 600 + dy - 80 * brk, ch, f, mix(WHITE, (48, 48, 48), brk), prog(t, 0, .25) * (1 - 0.9 * brk), rise=0)
    txt(d, W / 2, 420, "AI CŨNG DÙNG ĐƯỢC", F('black', 58), MG, prog(t, 0.4, .7))
    a = prog(t, 2.8, 3.1)
    if a > 0:
        txt(d, W / 2, 860, "CẦN MỘT CÁI TÊN KHÔNG AI LẤY ĐƯỢC", F('xb', 42), WHITE, a)
        stamp(d, W / 2, 1010, "INTEL", 150, prog(t, 3.6, 3.95))

# 5 — Dennis Carter: bypass the PC makers
def s5(d, t, D, fi):
    txt(d, W / 2, 410, "DENNIS CARTER", F('black', 70), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 485, "trợ lý của CEO Andy Grove", F('med', 34), LG, prog(t, .3, .6))
    boxes = [("INTEL", 190), ("HÃNG MÁY TÍNH", 540), ("NGƯỜI MUA", 890)]
    y = 800; grey = eo(prog(t, 3.0, 3.6))
    for i, (s, cx) in enumerate(boxes):
        a = prog(t, 0.8 + i * .5, 1.1 + i * .5)
        if a <= 0: continue
        k = eo(a); mid = i == 1
        col = mix(WHITE, (95, 95, 95), grey) if mid else WHITE
        d.rectangle((cx - 150, y - 60, cx + 150, y + 60), fill=mix(BG, col, k))
        d.text((cx, y), s, font=fit(d, s, 'black', 40, 270), fill=mix(BG, mix(BG, (25, 25, 25), grey) if mid else BG, k), anchor='mm')
        if i > 0:
            d.line((cx - 200, y, cx - 158, y), fill=mix(BG, MG, k), width=6)
            d.polygon([(cx - 166, y - 12), (cx - 166, y + 12), (cx - 150, y)], fill=mix(BG, MG, k))
    p = eo(prog(t, 3.6, 5.0))
    if p > 0:
        pts = []
        for j in range(int(40 * p) + 1):
            u = j / 40
            x = 190 + (890 - 190) * u; yy = y - 70 - 190 * math.sin(math.pi * u)
            pts.append((x, yy))
        if len(pts) > 1: d.line(pts, fill=RED, width=12)
        if p > .97: d.polygon([(870, y - 100), (910, y - 100), (890, y - 64)], fill=RED)
    a = prog(t, 5.6, 5.9)
    if a > 0:
        txt(d, W / 2, 990, "ĐỂ CHÍNH NGƯỜI MUA", F('black', 56), WHITE, a)
        stamp(d, W / 2, 1100, "ĐÒI CHIP INTEL", 66, prog(t, 6.2, 6.5))

# 6 — The mechanism
def s6(d, t, D, fi):
    txt(d, W / 2, 410, "CÁCH LÀM", F('black', 70), WHITE, prog(t, 0, .3))
    rows = [("In “Intel Inside” trong quảng cáo", 0.6), ("Intel trả tới 50% chi phí", 2.6)]
    for i, (s, t0) in enumerate(rows):
        y = 540 + i * 115; a = prog(t, t0, t0 + .3)
        if a <= 0: continue
        k = eo(a)
        d.rectangle((110, y - 30, 170, y + 30), outline=mix(BG, WHITE, k), width=4)
        tk = eo(prog(t, t0 + .3, t0 + .55))
        if tk > 0:
            d.line((122, y, 138, y + 16), fill=RED, width=9)
            d.line((138, y + 16, 138 + 22 * tk, y + 16 - 40 * tk), fill=RED, width=9)
        f = fit(d, s, 'xb', 46, 780)
        d.text((200 + (1 - k) * 30, y), s, font=f, fill=mix(BG, RED if i == 1 else WHITE, k), anchor='lm')
    adcard(d, W / 2, 940, 860, 230, 0.5 * eo(prog(t, 2.8, 4.4)), t, prog(t, 2.4, 2.8))
    foot(d, "Nguồn: Fast Company; case INSEAD về Intel (2001)", prog(t, 2.6, 3.0))

# 7 — Both sides win
def s7(d, t, D, fi):
    cols = [(70, 520, "HÃNG MÁY TÍNH", ["Quảng cáo", "với nửa giá"], 0.0, False),
            (560, 1010, "INTEL", ["Có tên trong quảng cáo", "của cả ngành"], 2.2, True)]
    for x0, x1, head, lines, t0, hot in cols:
        a = prog(t, t0, t0 + .4)
        if a <= 0: continue
        k = eo(a); off = (1 - k) * (200 if hot else -200)
        d.rectangle((x0 + off, 440, x1 + off, 540), fill=mix(BG, RED if hot else WHITE, k))
        d.text(((x0 + x1) / 2 + off, 490), head, font=fit(d, head, 'black', 46, 410), fill=mix(BG, WHITE if hot else BG, k), anchor='mm')
        d.text(((x0 + x1) / 2 + off, 590), "ĐƯỢC", font=F('bold', 30), fill=mix(BG, MG, k), anchor='mm')
        d.rectangle((x0 + off, 540, x1 + off, 1000), outline=mix(BG, (70, 70, 70), k), width=3)
        for i, ln in enumerate(lines):
            txt(d, (x0 + x1) / 2 + off, 720 + i * 70, ln, fit(d, ln, 'xb', 44, 410), WHITE, prog(t, t0 + .5 + i * .2, t0 + .8 + i * .2), rise=10)
        mark(d, (x0 + x1) / 2 + off, 900, True, prog(t, t0 + 1.0, t0 + 1.3))

# 8 — Skeptics + numbers
def s8(d, t, D, fi):
    txt(d, W / 2, 420, "“Ném tiền qua cửa sổ”", F('xb', 54), MG, prog(t, 0, .3))
    txt(d, W / 2, 478, "— một nhà phân tích, 1991", F('med', 28), MG, prog(t, .3, .6))
    a = prog(t, 2.6, 2.9)
    if a > 0:
        v = 250 * eo(prog(t, 2.6, 4.2))
        txt(d, W / 2, 600, f"{v:.0f} TRIỆU USD", F('black', 104), WHITE, a)
        txt(d, W / 2, 680, "đầu tư ban đầu", F('med', 32), LG, prog(t, 3.2, 3.5))
    a = prog(t, 5.2, 5.5)
    if a > 0:
        v = 500 * eo(prog(t, 5.2, 6.8))
        txt(d, W / 2, 800, f"{v:.0f}+ HÃNG", F('black', 104), WHITE, a)
        txt(d, W / 2, 880, "tham gia, tính tới hết năm 1992", F('med', 32), LG, prog(t, 5.8, 6.1))
    a = prog(t, 8.0, 8.3)
    if a > 0:
        p = eo(prog(t, 8.2, 9.6)); x0, x1, y = 140, 940, 1010
        d.rectangle((x0, y - 46, x1, y + 46), fill=mix(BG, DG, eo(a)))
        d.rectangle((x0, y - 46, x0 + (x1 - x0) * 0.70 * p, y + 46), fill=RED)
        txt(d, x0 + (x1 - x0) * 0.70 * p - 20, y, f"{70 * p:.0f}%", F('black', 60), WHITE, prog(t, 8.4, 8.7), anchor='rm', rise=0)
        txt(d, W / 2, 1100, "quảng cáo đủ điều kiện có logo Intel", F('med', 30), LG, prog(t, 8.8, 9.2))
    foot(d, "Nguồn: Intel (lịch sử chương trình Intel Inside); LA Times 1991 qua WARC", prog(t, 0.5, 1))

# 9 — The sticker stays for years
def s9(d, t, D, fi):
    a = prog(t, 0, .3)
    if a > 0:
        k = eo(a)
        d.rectangle((250, 420, 830, 760), outline=mix(BG, LG, k), width=8)
        d.rectangle((272, 442, 808, 738), fill=mix(BG, (30, 30, 30), k))
        d.polygon([(200, 770), (880, 770), (950, 870), (130, 870)], fill=mix(BG, (60, 60, 60), k))
        for r_ in range(3):
            for c in range(12):
                x = 250 + c * 50 + r_ * 6; yy = 784 + r_ * 22
                d.rectangle((x, yy, x + 38, yy + 14), fill=mix(BG, (40, 40, 40), k))
    s = prog(t, 0.9, 1.2)
    if s > 0:
        k = eo(s); sc = 1.3 - .3 * k
        cx, cy = 760, 838
        d.rectangle((cx - 100 * sc, cy - 24 * sc, cx + 100 * sc, cy + 24 * sc), fill=mix(BG, RED, k))
        d.text((cx, cy), "INTEL INSIDE", font=F('black', int(28 * sc)), fill=mix(BG, WHITE, k), anchor='mm')
    a = prog(t, 2.6, 2.9)
    if a > 0:
        k = eo(a); gx0, gx1, gy = 160, 920, 1170
        d.line((gx0, gy, gx1, gy), fill=mix(BG, LG, k), width=3)
        txt(d, gx1, gy + 30, "năm", F('med', 26), LG, a, anchor='rm', rise=0)
        p = eo(prog(t, 2.9, 5.2))
        tv = []; st = []
        for j in range(int(60 * p) + 1):
            u = j / 60; x = gx0 + (gx1 - gx0) * u
            tv.append((x, gy - 200 * math.exp(-((u - .08) / .05) ** 2)))
            st.append((x, gy - 210 * u))
        if len(tv) > 1:
            d.line(tv, fill=MG, width=6); d.line(st, fill=RED, width=9)
        txt(d, 330, 960, "Quảng cáo TV", F('xb', 34), MG, prog(t, 3.0, 3.3), anchor='lm', rise=0)
        txt(d, 920, 940, "Miếng tem", F('xb', 34), RED, prog(t, 4.6, 4.9), anchor='rm', rise=0)

# 10 — Recognition + lesson
def s10(d, t, D, fi):
    o1 = prog(t, 4.2, 4.5); o2 = prog(t, 8.2, 8.5)
    if o1 < 1:
        a = prog(t, 0, .3) * (1 - o1)
        txt(d, W / 2, 440, "ADVERTISING AGE, CUỐI THẬP NIÊN 90", F('bold', 32), MG, a)
        txt(d, W / 2, 560, "CHƯƠNG TRÌNH", F('black', 80), WHITE, a)
        txt(d, W / 2, 660, "QUẢNG CÁO HỢP TÁC", F('black', 80), WHITE, prog(t, .2, .5) * (1 - o1))
        stamp(d, W / 2, 790, "HIỆU QUẢ NHẤT LỊCH SỬ", 70, prog(t, 1.4, 1.7) * (1 - o1))
        foot(d, "Nguồn: Intel dẫn Advertising Age", a)
    elif o2 < 1:
        a = prog(t, 4.5, 4.8) * (1 - o2)
        txt(d, W / 2, 470, "NGƯỜI MUA GỌI TÊN", F('black', 72), WHITE, a)
        stamp(d, W / 2, 610, "INTEL", 120, prog(t, 5.0, 5.3) * (1 - o2))
        txt(d, W / 2, 750, "TRƯỚC TÊN HÃNG MÁY", F('black', 72), LG, prog(t, 5.6, 5.9) * (1 - o2))
    else:
        a = prog(t, 8.5, 8.9)
        txt(d, W / 2, 440, "BÀI HỌC", F('xb', 44), MG, a)
        txt(d, W / 2, 560, "TRONG CHUỖI GIÁ TRỊ", F('black', 70), LG, a)
        txt(d, W / 2, 680, "AI ĐƯỢC KHÁCH", F('black', 92), WHITE, prog(t, 9.0, 9.4))
        stamp(d, W / 2, 810, "GỌI TÊN", 100, prog(t, 9.5, 9.8))
        txt(d, W / 2, 950, "NGƯỜI ĐÓ GIỮ GIÁ", F('black', 92), WHITE, prog(t, 10.2, 10.6))

SCENES = [
 (s1, 6.5, ["Hãng *Intel* trả tới *một nửa* tiền quảng cáo cho các hãng máy tính.", "Để làm gì? Chuyện bắt đầu từ năm *1991.*"]),
 (s2, 7.5, ["Hồi đó, Intel đặt tên chip bằng số: *286, 386, 486.*", "Người mua chỉ hỏi: *máy 386.*", "Họ nhớ con số, *không nhớ chữ Intel.*"]),
 (s3, 10.0, ["Rồi *AMD* cũng bán chip mang tên *386.*", "Intel kiện, và *thua.*", "Năm 1991, tòa án Mỹ cho rằng một con số quá chung chung,", "không thể giữ làm *nhãn hiệu riêng.*"]),
 (s4, 5.5, ["Cái tên người mua biết, giờ *ai cũng dùng được.*", "Intel cần một cái tên không ai lấy được: *chính chữ Intel.*"]),
 (s5, 8.0, ["*Dennis Carter*, trợ lý của tổng giám đốc Andy Grove, đề xuất:", "thôi thuyết phục hãng lắp máy.", "Hãy làm sao để *chính người mua đòi chip Intel.*"]),
 (s6, 6.0, ["Cách làm: hãng nào in dòng chữ *Intel Inside* trong quảng cáo,", "Intel trả *tới một nửa* chi phí quảng cáo đó."]),
 (s7, 5.0, ["Hãng máy tính được quảng cáo với *nửa giá.*", "Intel thì có tên mình trong quảng cáo của *cả ngành.*"]),
 (s8, 11.0, ["Có người gọi đây là *ném tiền qua cửa sổ.*", "Intel vẫn chi *250 triệu đô* ban đầu.", "Hết năm 1992, *hơn 500 hãng* tham gia.", "*70%* quảng cáo đủ điều kiện có logo Intel."]),
 (s9, 6.0, ["Rồi logo ấy theo lên *chính chiếc máy:*", "một miếng tem nhỏ, nằm đó *nhiều năm,*", "ngay chỗ người dùng đặt tay mỗi ngày."]),
 (s10, 12.5, ["Cuối thập niên 90, tạp chí Advertising Age gọi đây là", "chương trình quảng cáo hợp tác *hiệu quả nhất lịch sử.*", "Intel trả tiền để người mua *gọi tên Intel* trước tên hãng máy.", "Trong chuỗi giá trị, ai được khách *gọi tên*, người đó *giữ giá.*"]),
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
        picks = [(0, 0.0), (1, 6.5), (2, 7.0), (3, 5.0), (4, 7.5), (5, 5.5), (7, 10.5), (9, 12.0)]
        ims = []
        for si, t in picks:
            im = frame(si, t, int(t * FPS)); im.save(f'stills/s{si+1:02d}.png'); ims.append(im)
        sheet = Image.new('RGB', (W * 4 + 100, H * 2 + 60), (40, 40, 40))
        for k, im in enumerate(ims):
            sheet.paste(im, (20 + (k % 4) * (W + 20), 20 + (k // 4) * (H + 20)))
        sheet.resize((sheet.width // 3, sheet.height // 3)).save('stills/sheet.png')
    else:
        ids = range(len(SCENES)) if arg[0] == 'all' else [int(x) - 1 for x in arg]
        for si in ids:
            render_scene(si); print('scene', si + 1, 'ok', flush=True)
        json.dump([dur(i) for i in range(len(SCENES))], open('durations.json', 'w'))

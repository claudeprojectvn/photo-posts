import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #06 — Bảng giá iPhone 18 Pro / Pro Max (Việt Nam, 12/2026). Renders scenes to scenes/NN.mp4.
Usage: python3 render.py [stills|all|N ...]"""
import sys, os, math, random, subprocess, re, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
RED = (187, 26, 18); BG = (11, 11, 11); DG = (34, 34, 34); MG = (138, 138, 138)
LG = (214, 214, 214); WHITE = (255, 255, 255); DARKRED = (70, 12, 9); PANEL = (24, 24, 24)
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
def vnd(v): return f"{v:,.0f}".replace(",", ".") + "đ"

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

def base(fi, si):
    im = GRAINS[(fi // 3) % 3].copy()
    d = ImageDraw.Draw(im)
    d.rectangle((72, 238, 84, 284), fill=RED)
    d.text((104, 236), "CASE #06", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Apple × bảng giá iPhone, 2026", font=F('med', 30), fill=MG)
    if si > 0:  # persistent banner (from scene 2 on)
        f = F('black', 44); s1, s2 = "BẢNG GIÁ IPHONE CÓ ", "MỘT CÁI BẪY"
        w = d.textlength(s1 + s2, font=f); x = (W - w) / 2
        d.text((x, 370), s1, font=f, fill=WHITE, anchor='lm'); d.text((x + d.textlength(s1, font=f), 370), s2, font=f, fill=RED, anchor='lm')
        d.line((90, 410, 990, 410), fill=DG, width=2)
    return im, d

def txt(d, x, y, s, font, col, a=1., anchor='mm', rise=26):
    if a <= 0: return
    d.text((x, y + (1 - eo(a)) * rise), s, font=font, fill=mix(BG, col, eo(a)), anchor=anchor)

def fit(d, s, kind, maxsize, maxw):
    sz = maxsize
    while sz > 20 and d.textlength(s, font=F(kind, sz)) > maxw: sz -= 2
    return F(kind, sz)

def foot(d, s, a=1.):
    txt(d, W / 2, 1222, s, F('reg', 24), MG, a, rise=0)

def stamp(d, cx, cy, s, size, a, fg=WHITE, bg=RED):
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
            words.append((w, r))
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
    y0 = 1310 if len(lines) == 2 else 1310 + lh / 2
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

# ---------- price components ----------
PRO = 38999000
PM = {"256GB": 41999000, "512GB": 48499000, "1TB": 61499000, "2TB": 80999000}
LADDER = ["2TB", "1TB", "512GB", "256GB"]  # top → bottom

def price_row(d, y, cap, price, state, a=1., x0=110, x1=970, hide_price=False, tag=None, h=110):
    """One row of the price table. state: 'dim' | 'norm' | 'sel' | 'hot' | 'mid'."""
    if a <= 0: return
    k = eo(a); yy = y + (1 - k) * 30
    fill = {'dim': PANEL, 'norm': DG, 'sel': WHITE, 'hot': RED, 'mid': WHITE}[state]
    fg = {'dim': MG, 'norm': WHITE, 'sel': BG, 'hot': WHITE, 'mid': BG}[state]
    d.rectangle((x0, yy, x1, yy + h), fill=mix(BG, fill, k))
    if state == 'mid': d.rectangle((x0 - 14, yy, x0 - 4, yy + h), fill=mix(BG, RED, k))
    d.text((x0 + 36, yy + h / 2), cap, font=F('black', 58), fill=mix(BG, fg, k), anchor='lm')
    d.text((x1 - 36, yy + h / 2), "?" if hide_price else vnd(price), font=F('black', 60), fill=mix(BG, fg, k), anchor='rm')
    if tag:
        f = F('black', 34); tw = d.textlength(tag, font=f)
        d.rectangle((x1 - tw - 52, yy - 26, x1 - 8, yy + 20), fill=mix(BG, RED, k))
        d.text((x1 - 30 - tw / 2 - 0, yy - 3), tag, font=f, fill=mix(BG, WHITE, k), anchor='mm')

def total_box(d, value, a=1., flash=0.):
    """'ĐANG CHỌN' running total, bottom of the content area."""
    if a <= 0: return
    k = eo(a); y0 = 1100; y1 = 1190
    d.rectangle((110, y0, 970, y1), fill=mix(BG, mix(DG, RED, flash), k), outline=mix(BG, MG, k), width=2)
    d.text((146, (y0 + y1) / 2), "ĐANG CHỌN", font=F('xb', 34), fill=mix(BG, LG, k), anchor='lm')
    d.text((934, (y0 + y1) / 2), vnd(value), font=F('black', 62), fill=mix(BG, WHITE, k), anchor='rm')

def chip(d, cx, cy, s, a, size=52):
    stamp(d, cx, cy, s, size, a)

def phone(d, cx, cy, w, h, col, a=1.):
    if a <= 0: return
    k = eo(a)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(w * 0.16), outline=mix(BG, col, k), width=8)
    d.rounded_rectangle((cx - w * 0.16, cy - h / 2 + 14, cx + w * 0.16, cy - h / 2 + 34), 10, fill=mix(BG, col, k))

# 1 — Hook = THUMBNAIL. Frame 0 is the cover: one red focal (CÁI BẪY), everything inside the centre 1:1 crop.
def s1(d, t, D, fi):
    f1 = fit(d, "BẢNG GIÁ IPHONE", 'black', 124, 940)
    d.text((W / 2, 560), "BẢNG GIÁ IPHONE", font=f1, fill=WHITE, anchor='mm')
    f = F('black', 132); s = "CÓ 1 "; w1 = d.textlength(s, font=f); w2 = d.textlength("CÁI BẪY", font=f)
    while w1 + w2 + 60 > 980:
        f = F('black', f.size - 4); w1 = d.textlength(s, font=f); w2 = d.textlength("CÁI BẪY", font=f)
    x = (W - w1 - w2 - 60) / 2; y = 728; hh = f.size * 0.74
    d.text((x, y), s, font=f, fill=WHITE, anchor='lm')
    d.rectangle((x + w1, y - hh - 14, x + w1 + w2 + 60, y + hh), fill=RED)
    d.text((x + w1 + 30, y), "CÁI BẪY", font=f, fill=WHITE, anchor='lm')
    d.text((W / 2, 880), "BẠN ĐÃ TỪNG DẪM CHƯA?", font=F('black', 58), fill=LG, anchor='mm')
    blink = (math.sin((t - 1.2) * 2 * math.pi * 1.4) + 1) / 2 if t > 1.2 else 0.0
    for i, cap in enumerate(LADDER):
        st = 'hot' if (cap == "512GB" and blink > 0.5) else 'norm'
        price_row(d, 960 + i * 108, cap, PM[cap], st, h=94)
    d.text((W / 2, 1420), "iPhone 18 Pro Max · giá niêm yết Apple Việt Nam", font=F('med', 26), fill=MG, anchor='mm')

# 2 — Not the price: the order
def s2(d, t, D, fi):
    txt(d, W / 2, 520, "CÁI BẪY KHÔNG NẰM Ở GIÁ", F('black', 64), WHITE, prog(t, 0.1, 0.4))
    a = prog(t, 2.0, 2.3)
    if a > 0:
        f = F('black', 64); s1 = "MÀ Ở "; s2 = "CÁCH XẾP GIÁ"
        w = d.textlength(s1 + s2, font=f); x = (W - w) / 2; y = 620 + (1 - eo(a)) * 20
        d.text((x, y), s1, font=f, fill=mix(BG, WHITE, eo(a)), anchor='lm')
        d.text((x + d.textlength(s1, font=f), y), s2, font=f, fill=mix(BG, RED, eo(a)), anchor='lm')
    for i, cap in enumerate(LADDER):
        p = eo(prog(t, 2.4 + i * 0.25, 3.0 + i * 0.25))
        if p <= 0: continue
        x_off = (1 - p) * (W * (1 if i % 2 else -1))
        price_row(d, 730 + i * 120, cap, PM[cap], 'norm', a=1, x0=110 + x_off, x1=970 + x_off, h=104)
    txt(d, W / 2, 1238, "Giá niêm yết iPhone 18 Pro Max · Apple Việt Nam (12/2026)", F('reg', 24), MG, prog(t, 0.5, 1.0), rise=0)

# 3 — Step 1: 18 Pro → 18 Pro Max (+3 triệu)
def s3(d, t, D, fi):
    txt(d, W / 2, 470, "BƯỚC 1 · CHỌN ĐỜI MÁY", F('black', 52), WHITE, prog(t, 0, .3))
    switch = prog(t, 5.0, 5.6)
    for j, (name, size, price, cx) in enumerate([("18 PRO", "6,3 inch", PRO, 300), ("18 PRO MAX", "6,9 inch", PM["256GB"], 780)]):
        a = prog(t, 0.6 + j * 2.6, 0.9 + j * 2.6)
        if a <= 0: continue
        k = eo(a); sel = (switch < 0.5 and j == 0) or (switch >= 0.5 and j == 1)
        bx0, bx1 = cx - 220, cx + 220
        d.rectangle((bx0, 540, bx1, 1010), fill=mix(BG, WHITE if sel else DG, k))
        fg = BG if sel else WHITE
        phone(d, cx, 650, 120 if j == 0 else 140, 180 if j == 0 else 205, fg, a)
        d.text((cx, 800), name, font=fit(d, name, 'black', 56, 400), fill=mix(BG, fg, k), anchor='mm')
        d.text((cx, 858), "256GB · " + size, font=F('bold', 32), fill=mix(BG, MG if not sel else (70, 70, 70), k), anchor='mm')
        d.text((cx, 945), vnd(price), font=fit(d, vnd(price), 'black', 58, 410), fill=mix(BG, fg, k), anchor='mm')
    chip(d, 780, 545, "+3 TRIỆU", prog(t, 3.6, 3.9), size=44)
    txt(d, W / 2, 1055, "“Thêm 3 triệu thôi mà.”", F('xb', 44), LG, prog(t, 8.0, 8.3), rise=10)
    total_box(d, PM["256GB"] if switch >= 0.5 else PRO, prog(t, 0.6, 0.9), flash=1 - prog(t, 5.6, 6.4) if switch >= 0.5 else 0)

# 4 — Step 2: storage 256 → 512 (+6,5 triệu), only the difference is visible
def s4(d, t, D, fi):
    txt(d, W / 2, 470, "BƯỚC 2 · CHỌN BỘ NHỚ", F('black', 52), WHITE, prog(t, 0, .3))
    up = prog(t, 2.6, 3.2)
    for i, cap in enumerate(LADDER):
        a = prog(t, 0.3 + (3 - i) * 0.15, 0.6 + (3 - i) * 0.15)
        y = 545 + i * 122
        if cap in ("2TB", "1TB"):
            price_row(d, y, cap, PM[cap], 'dim', a, hide_price=True)
        elif cap == "512GB":
            price_row(d, y, cap, PM[cap], 'sel' if up >= 0.5 else 'norm', a, hide_price=True,
                      tag="+6,5 TRIỆU" if prog(t, 1.4, 1.7) > 0 else None)
        else:
            price_row(d, y, cap, PM[cap], 'sel' if up < 0.5 else 'norm', a, hide_price=True)
    txt(d, W / 2, 1058, "Mỗi bước chỉ thấy khoản chênh, không thấy tổng", F('xb', 34), LG, prog(t, 4.4, 4.7), rise=10)
    total_box(d, PM["512GB"] if up >= 0.5 else PM["256GB"], 1.0, flash=1 - prog(t, 3.2, 4.0) if up >= 0.5 else 0)

# 5 — The core trap: 2TB at the top makes 512GB look reasonable (compromise effect)
def s5(d, t, D, fi):
    reveal = prog(t, 0.6, 1.0)
    for i, cap in enumerate(LADDER):
        y = 470 + i * 128
        if cap == "2TB":
            price_row(d, y, cap, PM[cap], 'hot', prog(t, 0.6, 0.9), tag="ĐẦU BẢNG")
        elif cap == "512GB":
            price_row(d, y, cap, PM[cap], 'mid' if prog(t, 4.4, 4.7) > 0 else 'norm', 1.0,
                      tag="Ở GIỮA" if prog(t, 4.6, 4.9) > 0 else None)
        else:
            price_row(d, y, cap, PM[cap], 'norm', 1.0)
    a = prog(t, 7.6, 7.9)
    if a > 0:
        stamp(d, W / 2, 1010, "HIỆU ỨNG THỎA HIỆP", 62, a)
        txt(d, W / 2, 1100, "Khi phân vân: né 2 đầu, chọn ở giữa", F('xb', 38), WHITE, prog(t, 10.0, 10.3), rise=10)
    foot(d, "Simonson (1989), Journal of Consumer Research · giá: Apple Việt Nam", prog(t, 8.0, 8.5))

# 6 — Total: 38.999.000 → 48.499.000 (+9,5 triệu, +24%)
def s6(d, t, D, fi):
    txt(d, W / 2, 470, "CỘNG LẠI", F('black', 56), WHITE, prog(t, 0, .3))
    p = eo(prog(t, 0.8, 3.6)); v = PRO + (PM["512GB"] - PRO) * p
    txt(d, W / 2, 590, "DỰ ĐỊNH", F('bold', 34), MG, prog(t, .3, .6))
    txt(d, W / 2, 650, vnd(PRO), F('black', 70), LG, prog(t, .3, .6))
    d.line((W / 2, 700, W / 2, 740), fill=MG, width=4)
    txt(d, W / 2, 790, vnd(v), F('black', 120), RED if p > .99 else WHITE, prog(t, .6, .9), rise=0)
    rows = [("Đời máy: 18 Pro → Pro Max", "+3.000.000đ"), ("Bộ nhớ: 256GB → 512GB", "+6.500.000đ")]
    for i, (l, r) in enumerate(rows):
        a = prog(t, 1.4 + i * 1.2, 1.7 + i * 1.2)
        txt(d, 130, 900 + i * 62, l, F('xb', 38), LG, a, anchor='lm', rise=10)
        txt(d, 950, 900 + i * 62, r, F('black', 40), WHITE, a, anchor='rm', rise=10)
    a = prog(t, 4.6, 4.9)
    if a > 0:
        stamp(d, 390, 1070, "+9,5 TRIỆU", 62, a)
        stamp(d, 790, 1070, "+24%", 62, prog(t, 5.4, 5.7), fg=BG, bg=WHITE)
    foot(d, "Tính từ giá niêm yết Apple Việt Nam", prog(t, 0.5, 1.0))

# 7 — Self-check question + lesson card
def s7(d, t, D, fi):
    a = prog(t, 0.1, 0.4)
    if a > 0:
        k = eo(a); d.rectangle((110, 480, 970, 760), fill=mix(BG, WHITE, k))
        for i, ln in enumerate(["NẾU CHỈ CÓ 1 LỰA CHỌN,", "MÌNH CÓ TRẢ", "SỐ TIỀN NÀY KHÔNG?"]):
            d.text((W / 2, 550 + i * 78), ln, font=F('black', 58), fill=mix(BG, BG if i != 1 else BG, k), anchor='mm')
    a = prog(t, 5.8, 6.1)
    if a > 0:
        txt(d, W / 2, 850, "NGƯỜI BÁN GIỎI", F('black', 62), WHITE, a)
        txt(d, W / 2, 935, "KHÔNG ÉP BẠN MUA ĐẮT", F('black', 62), LG, prog(t, 6.2, 6.5))
        stamp(d, W / 2, 1060, "HỌ XẾP ĐỂ BẠN TỰ CHỌN", 58, prog(t, 8.0, 8.3))

SCENES = [
 (s1, 4.0, ["Trên bảng giá iPhone có *một cái bẫy.*", "Bạn đã từng *dẫm* chưa?"]),
 (s2, 5.5, ["Cái bẫy *không nằm ở giá.*", "Nó nằm ở *cách các mức giá được xếp* cạnh nhau."]),
 (s3, 11.5, ["Giả sử bạn định mua *iPhone 18 Pro,* bản 256GB, giá gần *39 triệu.*", "Ngay bên cạnh là bản *Pro Max,* màn hình to hơn, chỉ đắt hơn *3 triệu.*", "Bạn nghĩ: *thêm 3 triệu thôi mà.*"]),
 (s4, 9.0, ["Sang bước chọn bộ nhớ: lên 512GB, thêm *6,5 triệu.*", "Mỗi bước bạn chỉ nhìn *khoản chênh,* nên lần nào cũng thấy đáng."]),
 (s5, 15.0, ["Còn đây là *cái bẫy chính:* ở đầu bảng có bản 2TB, giá gần *81 triệu.*", "Đặt cạnh con số đó, bản *48 triệu* bỗng trông rất vừa phải.", "Giới nghiên cứu gọi đây là *hiệu ứng thỏa hiệp:*", "khi phân vân, người ta *né hai đầu* và chọn phương án *ở giữa.*"]),
 (s6, 8.5, ["Cộng lại: từ *39 triệu* thành *48,5 triệu.*", "Bạn đã trả thêm *9,5 triệu,* gần *một phần tư* giá ban đầu."]),
 (s7, 11.5, ["Lần sau nhìn bảng giá, hãy tự hỏi:", "nếu chỉ có *một lựa chọn,* mình có trả số tiền này không?", "Người bán giỏi *không ép bạn mua đắt.*", "Họ xếp các lựa chọn để bạn *tự chọn.*"]),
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
    im, d = base(fi, si)
    fn(d, t * D0 / D, D0, fi)
    ct = [tuple(x) for x in TIMING[si]['cues']] if TIMING else cue_times(cues, D)
    for (a, b), c in zip(ct, cues):
        if si == 0: break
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
        picks = [(0, 0.0), (1, 4.8), (2, 2.0), (2, 9.0), (3, 6.0), (4, 6.0), (4, 13.0), (5, 7.0), (6, 3.0), (6, 10.0)]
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

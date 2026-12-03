import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #05 — Temu × de minimis, 2025. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE #05", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Temu × de minimis, 2025", font=F('med', 30), fill=MG)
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
    rich(d, W / 2, 420, "*1 ĐIỀU LUẬT*", 'black', 118, 960)
    rich(d, W / 2, 545, "LÀM SỤP ĐỔ CẢ 1 ĐẾ CHẾ", 'black', 76, 960, base_col=LG)
    block(d, W / 2, 665, "TMĐT Ở MỸ", 104)
    stamp(d, W / 2, 815, "NHƯ THẾ NÀO?", 96, 1.0)
    d.text((W / 2, 915), "Chuyện xảy ra năm 2025", font=F('med', 36), fill=LG, anchor='mm')
    # crumbling tower
    k = eo(prog(t, 2.0, 6.5))
    for i in range(7):
        x = 270 + i * 80; h0 = 230 - abs(i - 3) * 22; h = h0 * (1 - 0.78 * k * (0.5 + 0.5 * ((i * 37) % 7) / 6))
        d.rectangle((x, 1190 - h, x + 62, 1190), fill=RED if i == 3 else mix(BG, MG, .9))
    d.line((230, 1192, 850, 1192), fill=MG, width=3)

# 2 — Temu + the rule: < $800 duty-free
def s2(d, t, D, fi):
    block(d, W / 2, 440, "TEMU", 120, a=prog(t, 0.9, 1.2))
    txt(d, W / 2, 570, "SÀN BÁN HÀNG GIÁ RẺ · TRUNG QUỐC", F('bold', 34), LG, prog(t, 1.3, 1.6))
    a = prog(t, 3.6, 3.9)
    if a > 0:
        txt(d, W / 2, 760, "HÀNG DƯỚI", F('xb', 44), MG, a)
        txt(d, W / 2, 890, "800$", F('black', 170), WHITE, prog(t, 3.8, 4.1))
    stamp(d, W / 2, 1040, "MIỄN THUẾ", 96, prog(t, 5.6, 5.9))

# 3 — 1.36 billion parcels in 2024
def s3(d, t, D, fi):
    txt(d, W / 2, 420, "GÓI HÀNG MIỄN THUẾ VÀO MỸ", F('black', 50), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 485, "NĂM 2024", F('bold', 36), MG, prog(t, .2, .5))
    p = eo(prog(t, 1.2, 4.6)); v = 1.36 * p
    txt(d, W / 2, 700, f"{v:.2f}".replace('.', ',') + " tỷ", F('black', 210), RED if p > .99 else WHITE, prog(t, .8, 1.1), rise=0)
    n = 10 * 6; shown = int(n * p)
    for i in range(n):
        x = 190 + (i % 10) * 74; y = 880 + (i // 10) * 52
        d.rectangle((x, y, x + 52, y + 34), fill=RED if i < shown else DG)
    foot(d, "Nguồn: Reuters, theo Nhà Trắng (07/2025)", prog(t, 0.5, 1.0))

# 4 — Each parcel straight from China to the buyer
def s4(d, t, D, fi):
    txt(d, W / 2, 430, "TỪNG GÓI NHỎ, GỬI THẲNG", F('black', 56), WHITE, prog(t, 0, .3))
    block(d, 290, 700, "TRUNG QUỐC", 44, a=prog(t, .4, .7))
    block(d, 790, 700, "NGƯỜI MUA MỸ", 38, a=prog(t, .6, .9))
    d.line((470, 700, 640, 700), fill=MG, width=5)
    for i in range(4):
        q = (t * 0.55 + i * 0.25) % 1.0
        if t > 1.0:
            x = 470 + 170 * q
            d.rectangle((x - 18, 676, x + 18, 712), fill=RED)
    txt(d, W / 2, 900, "GIỮ ĐƯỢC GIÁ RẺ", F('black', 84), LG, prog(t, 3.6, 3.9))

# 5 — The rule ends: 2 May (China), 29 Aug (everyone)
def s5(d, t, D, fi):
    txt(d, W / 2, 430, "ĐIỀU LUẬT MIỄN THUẾ < 800$", F('black', 52), WHITE, prog(t, 0, .3))
    a = prog(t, 1.4, 1.7)
    if a > 0:
        k = eo(a); d.rectangle((120, 560, 960, 740), fill=mix(BG, RED, k))
        d.text((W / 2, 625), "2/5/2025", font=F('black', 84), fill=mix(BG, WHITE, k), anchor='mm')
        d.text((W / 2, 700), "HÀNG TRUNG QUỐC", font=F('xb', 38), fill=mix(BG, WHITE, k), anchor='mm')
    a = prog(t, 4.6, 4.9)
    if a > 0:
        k = eo(a); d.rectangle((120, 820, 960, 1000), fill=mix(BG, WHITE, k))
        d.text((W / 2, 885), "29/8/2025", font=F('black', 84), fill=mix(BG, BG, k), anchor='mm')
        d.text((W / 2, 960), "CẢ THẾ GIỚI", font=F('xb', 38), fill=mix(BG, BG, k), anchor='mm')
    foot(d, "Nguồn: CBS News; EY (07/2025)", prog(t, 0.5, 1.0))

# 6 — Temu changes model: China-direct -> US warehouses
def s6(d, t, D, fi):
    txt(d, W / 2, 430, "TEMU ĐỔI CÁCH BÁN", F('black', 60), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 600, "TRUNG QUỐC → NGƯỜI MUA MỸ", F('xb', 42), MG, prog(t, .4, .7))
    strike(d, 170, 910, 600, prog(t, 1.2, 1.7))
    a = prog(t, 2.4, 2.7)
    if a > 0:
        txt(d, W / 2, 800, "KHO TRONG NƯỚC MỸ", F('black', 76), WHITE, a)
        for i in range(3):
            x = 330 + i * 160; ka = eo(prog(t, 2.8 + i * .25, 3.1 + i * .25))
            d.rectangle((x, 900, x + 120, 900 + 100 * ka), fill=mix(BG, RED, ka) if ka > 0 else BG)
    foot(d, "Nguồn: CBS News (05/2025)", prog(t, 0.5, 1.0))

# 7 — -95% ads, -52% daily users
def s7(d, t, D, fi):
    txt(d, W / 2, 420, "THÁNG 5/2025 · TẠI MỸ", F('bold', 36), MG, prog(t, 0, .3))
    p1 = eo(prog(t, .8, 2.4)); p2 = eo(prog(t, 4.2, 5.8))
    txt(d, W / 2, 590, f"-{95 * p1:.0f}%", F('black', 220), RED, prog(t, .6, .9), rise=0)
    txt(d, W / 2, 740, "TIỀN QUẢNG CÁO · SO VỚI CÙNG KỲ", F('xb', 36), LG, prog(t, 1.0, 1.3))
    txt(d, W / 2, 930, f"-{52 * p2:.0f}%", F('black', 220), WHITE, prog(t, 4.0, 4.3), rise=0)
    txt(d, W / 2, 1080, "NGƯỜI DÙNG MỖI NGÀY · SO VỚI THÁNG 3", F('xb', 34), LG, prog(t, 4.4, 4.7))
    foot(d, "Nguồn: Sensor Tower, qua CNBC", prog(t, 0.5, 1.0))

# 8 — App rank top 3 -> 132
def s8(d, t, D, fi):
    txt(d, W / 2, 430, "XẾP HẠNG ỨNG DỤNG TẠI MỸ", F('black', 52), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 560, "MỘT NĂM TRƯỚC", F('bold', 34), MG, prog(t, .4, .7))
    txt(d, W / 2, 700, "TOP 3", F('black', 170), WHITE, prog(t, .6, .9))
    a = prog(t, 4.6, 4.9)
    if a > 0:
        txt(d, W / 2, 860, "THÁNG 5/2025 · TRUNG BÌNH", F('bold', 34), MG, a)
        p = eo(prog(t, 5.0, 6.4)); v = 3 + (132 - 3) * p
        txt(d, W / 2, 1030, f"#{v:.0f}", F('black', 190), RED, prog(t, 4.8, 5.1), rise=0)
    foot(d, "Nguồn: Sensor Tower, qua CNBC", prog(t, 0.5, 1.0))

# 9 — Vietnam: 18/2/2025 VAT on < 1M VND parcels; 4-5M orders/day
def s9(d, t, D, fi):
    txt(d, W / 2, 420, "CÙNG NĂM · VIỆT NAM", F('black', 56), WHITE, prog(t, 0, .3))
    stamp(d, W / 2, 540, "18/2/2025", 100, prog(t, 4.0, 4.3))
    txt(d, W / 2, 665, "HÀNG NHẬP DƯỚI 1 TRIỆU ĐỒNG", F('black', 46), WHITE, prog(t, 5.0, 5.3))
    txt(d, W / 2, 730, "QUA CHUYỂN PHÁT NHANH", F('xb', 34), LG, prog(t, 5.3, 5.6))
    txt(d, W / 2, 815, "PHẢI CHỊU THUẾ VAT", F('black', 62), RED, prog(t, 7.4, 7.7))
    txt(d, W / 2, 925, "TRƯỚC ĐÓ, MỖI NGÀY", F('bold', 34), MG, prog(t, 9.4, 9.7))
    txt(d, W / 2, 1020, "4–5 TRIỆU ĐƠN", F('black', 110), WHITE, prog(t, 9.6, 9.9))
    txt(d, W / 2, 1105, "từ Trung Quốc về Việt Nam", F('med', 32), LG, prog(t, 10.2, 10.5))
    foot(d, "Nguồn: Quyết định 01/2025/QĐ-TTg; cơ quan chức năng (VOV)", prog(t, 0.5, 1.0))

# 10 — lesson
def s10(d, t, D, fi):
    txt(d, W / 2, 430, "MỸ  ·  VIỆT NAM  ·  2025", F('black', 54), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 530, "CÙNG THU HẸP MIỄN THUẾ CHO HÀNG NHỎ", F('xb', 34), LG, prog(t, .4, .7))
    a = prog(t, 5.6, 5.9)
    txt(d, W / 2, 700, "BÀI HỌC", F('black', 52), RED, a)
    txt(d, W / 2, 810, "MÔ HÌNH DỰA VÀO", F('black', 80), WHITE, prog(t, 5.9, 6.2))
    stamp(d, W / 2, 950, "MỘT ĐIỀU LUẬT", 100, prog(t, 6.6, 6.9))
    txt(d, W / 2, 1090, "CHỈ SỐNG ĐẾN KHI LUẬT ĐỔI", F('black', 56), WHITE, prog(t, 7.6, 7.9))

SCENES = [
 (s1, 8.6, ["*1 điều luật* làm sụp đổ cả 1 đế chế *thương mại điện tử* ở Mỹ như thế nào?", "Chuyện xảy ra năm *2025.*"]),
 (s2, 8.6, ["Đó là *Temu,* sàn bán hàng giá rẻ của Trung Quốc.", "Bao năm nay, hàng trị giá dưới *800 đô* gửi vào Mỹ được *miễn thuế.*"]),
 (s3, 7.4, ["Riêng năm 2024, có hơn *1,36 tỷ* gói hàng như vậy vào Mỹ."]),
 (s4, 6.0, ["Temu gửi *thẳng từng gói hàng* từ Trung Quốc tới tay người mua,", "nhờ vậy giữ được *giá rất rẻ.*"]),
 (s5, 8.0, ["Ngày *2 tháng 5,* điều luật ấy hết hiệu lực với *hàng Trung Quốc.*", "Ngày *29 tháng 8,* nó hết với *cả thế giới.*"]),
 (s6, 5.8, ["Temu ngừng gửi hàng thẳng từ Trung Quốc,", "chuyển sang bán từ *kho trong nước Mỹ.*"]),
 (s7, 9.2, ["Tháng 5, tiền quảng cáo của Temu ở Mỹ giảm *95%* so với cùng kỳ.", "Số người dùng mỗi ngày giảm *hơn một nửa* so với tháng 3."]),
 (s8, 9.0, ["Một năm trước, Temu thường nằm trong *top 3* bảng xếp hạng ứng dụng ở Mỹ.", "Tháng 5, hạng trung bình tụt xuống *132.*"]),
 (s9, 14.5, ["Cùng năm đó, *Việt Nam* cũng thu hẹp ưu đãi này.", "Từ ngày *18 tháng 2,* hàng nhập dưới *1 triệu đồng* gửi chuyển phát nhanh", "phải chịu *thuế giá trị gia tăng.*", "Trước đó, mỗi ngày có khoảng *4 đến 5 triệu* đơn nhỏ từ Trung Quốc về Việt Nam."]),
 (s10, 10.5, ["Hai thị trường, cùng một năm, cùng *thu hẹp miễn thuế* cho hàng nhỏ.", "*Bài học:* mô hình dựa vào một điều luật,", "chỉ sống được *đến khi điều luật đổi.*"]),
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
        picks = [(0, 0.0), (0, 6.5), (1, 6.0), (2, 6.0), (4, 6.5), (6, 7.0), (7, 8.0), (8, 9.0), (8, 13.5), (9, 9.0)]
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

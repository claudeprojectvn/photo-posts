import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #02 — Starbucks × Ngân hàng. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE #02", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Starbucks × Ngân hàng, 2026", font=F('med', 30), fill=MG)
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
            if w: words.append((w, r))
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

def cup(d, cx, cy, s, t, a=1.):
    """Simple paper cup with a symbol inside + animated steam."""
    if a <= 0: return
    k = eo(a); col = mix(BG, WHITE, k)
    top, bot, hw_t, hw_b = cy - 150 * s, cy + 150 * s, 120 * s, 88 * s
    d.polygon([(cx - hw_t, top), (cx + hw_t, top), (cx + hw_b, bot), (cx - hw_b, bot)], fill=col)
    d.rectangle((cx - hw_t - 12 * s, top - 34 * s, cx + hw_t + 12 * s, top), fill=mix(BG, LG, k))
    d.rectangle((cx - hw_t * .86, cy - 40 * s, cx + hw_t * .86, cy + 60 * s), fill=mix(BG, RED, k))
    d.text((cx, cy + 10 * s), "$", font=F('black', 96 * s), fill=col, anchor='mm')
    for j in range(3):
        x = cx - 50 * s + j * 50 * s
        pts = [(x + 14 * s * math.sin(t * 3 + j + i * .6), top - 50 * s - i * 16 * s) for i in range(7)]
        d.line(pts, fill=mix(BG, MG, k), width=max(3, int(7 * s)))

def s1(d, t, D, fi):
    block(d, W / 2, 430, "STARBUCKS", 96)
    d.text((W / 2, 580), "BÁN CÀ PHÊ", font=F('black', 104), fill=WHITE, anchor='mm')
    d.text((W / 2, 705), "HAY ĐANG LÀM", font=F('black', 84), fill=MG, anchor='mm')
    stamp(d, W / 2, 830, "NGÂN HÀNG?", 104, 1.0)
    cup(d, W / 2, 1060, 0.62, t)

def s2(d, t, D, fi):
    txt(d, W / 2, 440, "THÀNH VIÊN STARBUCKS REWARDS", F('bold', 36), MG, prog(t, 0, .3))
    v = 36_000_000 * eo(prog(t, 0.15, 1.8))
    txt(d, W / 2, 560, f"{v:,.0f}".replace(',', '.'), F('black', 140), WHITE, prog(t, 0.05, .3))
    txt(d, W / 2, 668, "người, hoạt động trong 90 ngày · Mỹ", F('med', 32), LG, prog(t, .6, 1.0))
    a = prog(t, 3.4, 3.8)
    if a > 0:
        p = eo(prog(t, 3.6, 5.2)); x0, x1, y = 140, 940, 900
        txt(d, W / 2, 790, "PHẦN HỌ CHI TRONG TỔNG TIỀN KHÁCH TRẢ", F('bold', 32), MG, a)
        d.rectangle((x0, y - 46, x1, y + 46), fill=mix(BG, DG, eo(a)))
        d.rectangle((x0, y - 46, x0 + (x1 - x0) * 0.59 * p, y + 46), fill=RED)
        txt(d, x0 + (x1 - x0) * 0.59 * p - 20, y, f"{59 * p:.0f}%", F('black', 60), WHITE, prog(t, 3.8, 4.1), anchor='rm', rise=0)
        txt(d, W / 2, 990, "cửa hàng Starbucks tự vận hành ở Mỹ", F('med', 30), LG, prog(t, 4.2, 4.6))
    foot(d, "Nguồn: Starbucks Q4 FY2026 · Digital IR Dashboard Q3 FY2026", prog(t, 0.5, 1))

def s3(d, t, D, fi):
    flip = prog(t, 2.8, 3.1)
    if flip <= 0:
        txt(d, W / 2, 450, "KHÔNG PHẢI LY CÀ PHÊ", F('black', 76), WHITE, prog(t, 0, .3))
    else:
        txt(d, W / 2, 420, "MÀ LÀ", F('black', 60), MG, flip, rise=0)
        stamp(d, W / 2, 520, "TRẢ TIỀN TRƯỚC", 80, flip)
    data = [("Q4/25", 2.80), ("Q1/26", 3.56), ("Q2/26", 2.79), ("Q3/26", 3.12)]
    floor, bw, gap, x0 = 1110, 150, 52, 170
    d.line((130, floor, 950, floor), fill=mix(BG, LG, prog(t, 3.0, 3.3)), width=3)
    for i, (q, v) in enumerate(data):
        t0 = 3.2 + i * 0.5
        h = 380 * (v / 3.6) * eo(prog(t, t0, t0 + .6))
        x = x0 + i * (bw + gap); last = i == 3
        if h > 0: d.rectangle((x, floor - h, x + bw, floor), fill=RED if last else MG)
        txt(d, x + bw / 2, floor - 380 * v / 3.6 - 38, f"{v:.2f}".replace('.', ','), F('xb', 40), WHITE if last else LG, prog(t, t0 + .5, t0 + .8), rise=8)
        txt(d, x + bw / 2, floor + 36, q, F('med', 28), LG, prog(t, t0, t0 + .3), rise=0)
    txt(d, W / 2, 640, "Tiền khách nạp vào thẻ & app ở Mỹ (tỷ USD)", F('med', 30), LG, prog(t, 3.0, 3.4))
    foot(d, "Nguồn: Starbucks Digital IR Dashboard Q3 FY2026", prog(t, 3.0, 3.5))

def s4(d, t, D, fi):
    txt(d, W / 2, 520, "SỐ TIỀN ĐÓ", F('black', 110), WHITE, prog(t, 0, .3))
    txt(d, W / 2, 650, "NẰM Ở ĐÂU?", F('black', 110), RED, prog(t, .25, .55))
    cup(d, W / 2, 960, 0.55, t, prog(t, .4, .8))
    a = eo(prog(t, 1.2, 2.6))
    if a > 0:
        d.rectangle((W / 2 - 70, 925 - 55 * (1 - a), W / 2 + 70, 925 + 55 * (1 - a) + 1), fill=RED)

def s5(d, t, D, fi):
    txt(d, W / 2, 430, "27.09.2026 · STARBUCKS ĐANG GIỮ", F('bold', 34), MG, prog(t, 0, .3))
    v = 1.68 * eo(prog(t, 0.2, 2.2))
    txt(d, W / 2, 545, f"{v:.2f}".replace('.', ',') + " TỶ USD", F('black', 124), WHITE, prog(t, .05, .3))
    txt(d, W / 2, 650, "tiền nạp sẵn + điểm thưởng chưa dùng", F('med', 32), LG, prog(t, .8, 1.2))
    # stack of "deposits"
    n = int(14 * eo(prog(t, 0.3, 2.4)))
    for i in range(n):
        y = 1060 - i * 22
        d.rectangle((W / 2 - 180 + (i % 2) * 10, y - 16, W / 2 + 180 + (i % 2) * 10, y + 4), fill=RED if i == n - 1 else (70, 70, 70))
    stamp(d, W / 2, 1150, "CHƯA LY NÀO ĐƯỢC GIAO", 54, prog(t, 6.0, 6.3))
    foot(d, "Nguồn: Starbucks 10-K năm tài chính 2026 (đã trừ mảng Trung Quốc đã bán)", prog(t, 0.5, 1) * (1 - prog(t, 5.8, 6.0)))

def mark(d, cx, cy, ok, k):
    if k <= 0: return
    col = mix(BG, WHITE if ok else RED, eo(k))
    if ok:
        d.line((cx - 22, cy, cx - 6, cy + 18), fill=col, width=10); d.line((cx - 6, cy + 18, cx + 24, cy - 20), fill=col, width=10)
    else:
        d.line((cx - 20, cy - 20, cx + 20, cy + 20), fill=col, width=10); d.line((cx - 20, cy + 20, cx + 20, cy - 20), fill=col, width=10)

def s6(d, t, D, fi):
    rows = ["Trả lãi", "Bảo hiểm tiền gửi", "Rút ra tiền mặt"]
    cols = [(70, 520, "NGÂN HÀNG", True, 0.0), (560, 1010, "STARBUCKS", False, 4.6)]
    for x0, x1, head, ok, t0 in cols:
        a = prog(t, t0, t0 + .4)
        if a <= 0: continue
        k = eo(a); off = (1 - k) * (-200 if ok else 200)
        d.rectangle((x0 + off, 440, x1 + off, 532), fill=mix(BG, WHITE if ok else RED, k))
        d.text(((x0 + x1) / 2 + off, 486), head, font=F('black', 46), fill=mix(BG, BG if ok else WHITE, k), anchor='mm')
        d.rectangle((x0 + off, 532, x1 + off, 1080), outline=mix(BG, (70, 70, 70), k), width=3)
        for i, r_ in enumerate(rows):
            tt0 = t0 + (0.6 + i * 0.9 if ok else 0.3 + i * 0.6)
            y = 620 + i * 160
            txt(d, (x0 + x1) / 2 + off, y, r_, F('xb', 36), LG, prog(t, tt0, tt0 + .3), rise=10)
            mark(d, (x0 + x1) / 2 + off, y + 64, ok, prog(t, tt0 + .2, tt0 + .45))
    foot(d, "Nguồn: Điều khoản thẻ Starbucks (hiệu lực 24.07.2023)", prog(t, 4.8, 5.3))

def s7(d, t, D, fi):
    txt(d, W / 2, 430, "STARBUCKS TRẢ “LÃI” BẰNG GÌ?", F('black', 62), WHITE, prog(t, 0, .3))
    steps = [("NẠP $50", WHITE, BG, 2.6), ("+25 SAO", RED, WHITE, 3.8), ("+1 SHOT ESPRESSO", WHITE, BG, 5.0)]
    for i, (s, bg, fg, t0) in enumerate(steps):
        y = 590 + i * 200
        block(d, W / 2, y, s, 66, fg=fg, bg=bg, a=prog(t, t0, t0 + .3))
        if i > 0:
            p = eo(prog(t, t0 - .3, t0))
            if p > 0:
                d.line((W / 2, y - 152, W / 2, y - 152 + 60 * p), fill=MG, width=6)
                if p > .9: d.polygon([(W / 2 - 16, y - 100), (W / 2 + 16, y - 100), (W / 2, y - 80)], fill=MG)
    txt(d, W / 2, 1110, "giá trị tối đa 1 USD", F('med', 32), LG, prog(t, 5.4, 5.8))
    foot(d, "Nguồn: Starbucks Rewards, áp dụng từ 10.03.2026", prog(t, 2.2, 2.7))

def s8(d, t, D, fi):
    txt(d, W / 2, 430, "TIỀN KHÔNG BAO GIỜ ĐƯỢC TIÊU", F('black', 62), WHITE, prog(t, 0, .3))
    cols, rows_, sz, g = 10, 5, 62, 10
    gx = (W - cols * sz - (cols - 1) * g) / 2; gy = 520
    fall = {(r_, c) for r_, c in [(0, 2), (1, 7), (2, 4), (3, 1), (4, 8), (2, 9), (4, 5)]}
    ga = prog(t, .2, .8); drop = eo(prog(t, 2.6, 4.2))
    for r_ in range(rows_):
        for c in range(cols):
            x = gx + c * (sz + g); y = gy + r_ * (sz + g)
            if (r_, c) in fall:
                tx, ty = W / 2 - sz / 2 + (c - 5) * 9, 1000
                x += (tx - x) * drop; y += (ty - y) * drop
                d.rectangle((x, y, x + sz, y + sz), fill=mix(BG, RED, eo(ga)))
            else:
                d.rectangle((x, y, x + sz, y + sz), fill=mix(BG, (60, 60, 60), eo(ga)))
    txt(d, W / 2, 900, "thẻ quà tặng bị quên · số dư lẻ còn sót", F('med', 32), LG, prog(t, 1.0, 1.4))
    a = prog(t, 4.4, 4.8)
    if a > 0:
        k = eo(a)
        d.rectangle((150, 1000, 930, 1170), fill=mix(BG, RED, k))
        d.text((W / 2, 1056), "222,4 TRIỆU USD", font=F('black', 62), fill=mix(RED, WHITE, k), anchor='mm')
        d.text((W / 2, 1124), "→ GHI THẲNG VÀO DOANH THU", font=F('xb', 38), fill=mix(RED, WHITE, k), anchor='mm')
    else:
        foot(d, "Nguồn: Starbucks 10-K năm tài chính 2025 (breakage)", prog(t, 0.5, 1))

def s9(d, t, D, fi):
    txt(d, W / 2, 430, "CỖ MÁY", F('black', 70), WHITE, prog(t, 0, .3))
    items = [("Tiền vào trước", 0.3), ("Hàng giao sau", 1.3), ("Phần không ai dùng → doanh thu", 2.4)]
    for i, (s, t0) in enumerate(items):
        y = 570 + i * 115; a = prog(t, t0, t0 + .3)
        if a <= 0: continue
        k = eo(a)
        d.rectangle((110, y - 30, 170, y + 30), outline=mix(BG, WHITE, k), width=4)
        tk = eo(prog(t, t0 + .2, t0 + .45))
        if tk > 0:
            d.line((122, y, 138, y + 16), fill=RED, width=9)
            d.line((138, y + 16, 138 + 22 * tk, y + 16 - 40 * tk), fill=RED, width=9)
        f = fit(d, s, 'xb', 46, 780)
        d.text((200 + (1 - k) * 30, y), s, font=f, fill=mix(BG, WHITE, k), anchor='lm')
    a = prog(t, 4.0, 4.35)
    if a > 0:
        k = eo(a)
        d.rectangle((90, 950, 990, 1150), fill=mix(BG, RED, k))
        d.text((W / 2, 1010), "VỐN 0% LÃI SUẤT", font=F('black', 66), fill=mix(RED, WHITE, k), anchor='mm')
        d.text((W / 2, 1090), "nằm sẵn trong túi khách hàng", font=F('xb', 38), fill=mix(RED, WHITE, k), anchor='mm')

def s10(d, t, D, fi):
    out = prog(t, 4.9, 5.2)
    if out < 1:
        txt(d, W / 2, 480, "BÁN CÀ PHÊ", F('black', 100), mix(WHITE, (90, 90, 90), eo(prog(t, 1.4, 2.0))), prog(t, 0, .3) * (1 - out))
        txt(d, W / 2, 610, "NHƯNG CÒN ĐANG", F('xb', 46), LG, prog(t, 1.6, 2.0) * (1 - out))
        stamp(d, W / 2, 720, "GIỮ TIỀN CỦA KHÁCH", 74, prog(t, 2.4, 2.7) * (1 - out))
    a = prog(t, 5.2, 5.6)
    txt(d, W / 2, 470, "BÀI HỌC", F('xb', 44), MG, a)
    txt(d, W / 2, 580, "HÃY BIẾT MÌNH", F('black', 92), WHITE, a)
    txt(d, W / 2, 690, "THỰC SỰ ĐANG", F('black', 92), WHITE, prog(t, 5.6, 6.0))
    txt(d, W / 2, 800, "KINH DOANH", F('black', 92), WHITE, prog(t, 6.0, 6.4))
    stamp(d, W / 2, 925, "NGÀNH GÌ", 92, prog(t, 6.6, 6.9))

SCENES = [
 (s1, 3.6, ["*Starbucks* bán cà phê, hay đang làm *ngân hàng?*"]),
 (s2, 8.0, ["*36 triệu* người Mỹ dùng chương trình thành viên Starbucks Rewards.", "Họ chiếm gần *60%* số tiền khách trả", "tại các cửa hàng Starbucks tự vận hành ở Mỹ."]),
 (s3, 10.5, ["Nhưng điều đáng chú ý không phải ly cà phê,", "mà là họ *trả tiền trước.*", "Chỉ riêng quý 3/2026, khách ở Mỹ đã nạp", "hơn *3,1 tỷ đô* vào thẻ và app."]),
 (s4, 3.4, ["Vậy số tiền đó nằm ở đâu, *trước khi bạn kịp uống?*"]),
 (s5, 8.5, ["Cuối năm tài chính 2026, Starbucks đang giữ", "gần *1,7 tỷ đô* tiền nạp sẵn và điểm thưởng chưa dùng.", "Chưa *ly nào* được giao."]),
 (s6, 11.0, ["Gửi ngân hàng, bạn được trả lãi, có bảo hiểm tiền gửi,", "muốn rút lúc nào cũng được.", "Nạp vào Starbucks thì *không lãi, không bảo hiểm,*", "*không đổi lại thành tiền mặt.*", "Điều khoản thẻ ghi rõ như vậy."]),
 (s7, 7.0, ["Vậy Starbucks *trả lãi* bằng gì?", "Nạp 50 đô, bạn được tặng *25 sao*,", "đủ để thêm *một shot espresso.*"]),
 (s8, 12.0, ["Có những đồng tiền *không bao giờ được tiêu:*", "thẻ quà tặng bị quên, số dư lẻ còn sót.", "Năm tài chính 2025, phần này lên tới *222 triệu đô.*", "Starbucks ghi thẳng vào *doanh thu*, mà không phải pha ly nào."]),
 (s9, 7.5, ["Tiền vào trước. Hàng giao sau.", "Phần không ai dùng thành *doanh thu.*", "Một nguồn vốn *không lãi suất*, nằm sẵn trong túi khách hàng."]),
 (s10, 9.0, ["Starbucks bán cà phê. Nhưng họ hiểu rõ", "mình còn đang làm một việc khác: *giữ tiền của khách.*", "Bài học: hãy biết mình *thực sự đang kinh doanh ngành gì.*"]),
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
        picks = [(0, 1.0), (1, 6.0), (2, 8.5), (4, 7.0), (5, 9.5), (6, 6.0), (7, 8.5), (9, 7.5)]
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

import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""Case File #01 — Microsoft x Apple 1997. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE FILE #01", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Microsoft × Apple, 1997", font=F('med', 30), fill=MG)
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

def syl(s): return len(re.sub(r'[*—:,.?]', ' ', s).split())

# ---------- scenes ----------
def s1(d, t, D, fi):
    lines = [("MICROSOFT DÙNG", WHITE), ("150 TRIỆU ĐÔ", RED), ("CỨU APPLE NĂM 1997", WHITE)]
    y = 440
    for s, c in lines:
        f = fit(d, s, 'black', 118, 900)
        d.text((W / 2, y), s, font=f, fill=c, anchor='mm'); y += f.size * 1.2
    stamp(d, W / 2, y + 40, "NHƯ THẾ NÀO?", 70, 1.0, fg=BG, bg=WHITE)
    # inverted name blocks + money arrow
    by = 1070
    for cx, name in ((250, "MICROSOFT"), (830, "APPLE")):
        f = F('black', 44); w = d.textlength(name, font=f)
        d.rectangle((cx - w / 2 - 24, by - 42, cx + w / 2 + 24, by + 42), fill=WHITE)
        d.text((cx, by), name, font=f, fill=BG, anchor='mm')
    p = eo(prog(t, 0.15, 0.9))
    x0, x1 = 430, 680
    xe = x0 + (x1 - x0) * p
    if p > 0:
        d.line((x0, by, xe, by), fill=RED, width=10)
        if p > 0.95: d.polygon([(x1 + 30, by), (x1 - 6, by - 24), (x1 - 6, by + 24)], fill=RED)
    txt(d, 555, by - 62, "$150 TRIỆU", F('xb', 34), RED, prog(t, 0.6, 1.0), rise=10)

def s2(d, t, D, fi):
    txt(d, W / 2, 470, "NĂM TÀI CHÍNH 1997, APPLE LỖ", F('bold', 36), MG, prog(t, 0, .3))
    v = 1.04 * eo(prog(t, 0.2, 1.6))
    txt(d, W / 2, 580, f"−{v:.2f}".replace('.', ',') + " TỶ USD", F('black', 120), RED, prog(t, 0.1, .35))
    a = prog(t, 2.4, 2.9)
    if a > 0:
        cx, cy, r = W / 2, 900, 170
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=mix(BG, DG, a), width=18)
        frac = 1 - 0.35 * prog(t, 2.9, D)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=mix(BG, WHITE, a), width=18)
        txt(d, cx, cy - 10, "90", F('black', 150), WHITE, a, rise=0)
        txt(d, cx, cy + 82, "NGÀY", F('xb', 34), LG, a, rise=0)
        txt(d, W / 2, 1125, "tới lúc vỡ nợ — theo lời Steve Jobs kể lại", F('med', 32), LG, prog(t, 3.0, 3.4))
    foot(d, "Nguồn: NBC News, trích sách “Steve Jobs” (Isaacson)", prog(t, 0.5, 1))

def s3(d, t, D, fi):
    flip = prog(t, 4.7, 5.0)
    if flip <= 0:
        txt(d, W / 2, 470, "APPLE VẪN CÒN TIỀN", F('black', 84), WHITE, prog(t, 0, .3))
    else:
        txt(d, W / 2, 440, "TIỀN KHÔNG PHẢI", F('black', 88), WHITE, flip, rise=0)
        stamp(d, W / 2, 560, "THỨ CỨU APPLE", 80, flip)
    floor, bw = 1110, 230
    gh = 360 * eo(prog(t, 0.2, 1.4)); rh = 360 * (150 / 1100) * eo(prog(t, 2.6, 3.1))
    d.line((180, floor, 900, floor), fill=LG, width=3)
    if gh > 0: d.rectangle((250, floor - gh, 250 + bw, floor), fill=MG)
    if rh > 0: d.rectangle((600, floor - rh, 600 + bw, floor), fill=RED)
    txt(d, 365, floor - 400, "> 1 tỷ USD", F('xb', 46), WHITE, prog(t, 1.0, 1.4))
    txt(d, 715, floor - 92, "150 triệu", F('xb', 46), RED, prog(t, 2.9, 3.3))
    txt(d, 715, floor - 165, "< 1/6", F('black', 60), WHITE, prog(t, 3.3, 3.7))
    txt(d, 365, floor + 42, "Tiền mặt Apple có", F('med', 30), LG, prog(t, 0.5, 1))
    txt(d, 715, floor + 42, "Microsoft rót vào", F('med', 30), LG, prog(t, 2.6, 3))
    foot(d, "Nguồn: TidBITS 08/1997 (~1 tỷ) · Cult of Mac (~1,2 tỷ)", prog(t, 0.5, 1))

def s4(d, t, D, fi):
    x0, y0, x1, y1 = 290, 420, 790, 1040
    a = eo(prog(t, 0, .3))
    d.rectangle((x0, y0 + (1 - a) * 40, x1, y1 + (1 - a) * 40), fill=mix(BG, (236, 236, 236), a))
    d.text((W / 2, y0 + 60), "THỎA THUẬN", font=F('black', 40), fill=mix(BG, BG, 1), anchor='mm') if a > .9 else None
    rows = [y0 + 130 + i * 52 for i in range(9)]
    hl = {2: (0.4, 1.0), 5: (1.0, 1.6), 7: (1.6, 2.3)}
    for i, ry in enumerate(rows):
        L = 380 if i % 3 else 330
        if i in hl:
            p = eo(prog(t, *hl[i]))
            if p > 0: d.rectangle((x0 + 50, ry - 18, x0 + 50 + L * p, ry + 18), fill=RED)
        d.line((x0 + 50, ry, x0 + 50 + L, ry), fill=mix(BG, (150, 150, 150), a), width=8)
    txt(d, W / 2, 1140, "NHỮNG DÒNG KHÔNG AI ĐỌC", F('black', 52), WHITE, prog(t, 0.3, .7))

def card(d, x0, y0, x1, head, body, a, dx):
    if a <= 0: return
    k = eo(a); off = dx * (1 - k)
    x0 += off; x1 += off
    d.rectangle((x0, y0, x1, y0 + 92), fill=mix(BG, WHITE, k))
    d.text(((x0 + x1) / 2, y0 + 46), head, font=F('black', 48), fill=BG, anchor='mm')
    d.rectangle((x0, y0 + 92, x1, y0 + 520), outline=mix(BG, (70, 70, 70), k), width=3)
    y = y0 + 150
    for s, kind, sz, col in body:
        f = fit(d, s, kind, sz, x1 - x0 - 50)
        d.text(((x0 + x1) / 2, y), s, font=f, fill=mix(BG, col, k), anchor='mm'); y += f.size * 1.35

def s5(d, t, D, fi):
    card(d, 70, 470, 520, "APPLE", [("VỤ KIỆN", 'black', 52, WHITE), ("QUICKTIME", 'black', 52, WHITE),
         ("Cáo buộc mã bị dùng", 'med', 30, LG), ("trong phần mềm video", 'med', 30, LG), ("của Windows", 'med', 30, LG),
         ("Có thể đòi", 'bold', 30, MG), ("HÀNG TỶ USD", 'black', 50, RED)], prog(t, 0, .45), -300)
    card(d, 560, 470, 1010, "MICROSOFT", [("DỌA NGỪNG", 'black', 52, WHITE), ("LÀM", 'black', 52, WHITE),
         ("Bộ phần mềm văn phòng", 'med', 30, LG), ("bán chạy nhất trên Mac", 'med', 30, LG), (" ", 'med', 30, LG),
         ("Con bài:", 'bold', 30, MG), ("OFFICE CHO MAC", 'black', 50, RED)], prog(t, 4.9, 5.35), 300)
    a = prog(t, 5.2, 5.5)
    if a > 0:
        r = 46 * (1.3 - .3 * eo(a))
        d.ellipse((540 - r, 730 - r, 540 + r, 730 + r), fill=mix(BG, RED, eo(a)))
        d.text((540, 730), "VS", font=F('black', 40), fill=WHITE, anchor='mm')
    foot(d, "Nguồn: hồ sơ vụ United States v. Microsoft", prog(t, 0.5, 1))

def s6(d, t, D, fi):
    gone = prog(t, 1.3, 1.9)
    txt(d, W / 2, 610, "MAC", F('black', 250), mix(WHITE, (90, 90, 90), eo(prog(t, 1.6, 2.4))), prog(t, 0, .3))
    if gone < 1:
        k = 1 - eo(gone); yy = 860 + 160 * eo(gone)
        f = F('black', 60); w = d.textlength("+ OFFICE", font=f)
        d.rectangle((W / 2 - w / 2 - 30, yy - 50, W / 2 + w / 2 + 30, yy + 50), fill=mix(BG, WHITE, k))
        d.text((W / 2, yy), "+ OFFICE", font=f, fill=BG, anchor='mm')
    if gone > 0:
        x = eo(prog(t, 1.0, 1.35))
        if gone < 1 and x > 0:
            d.line((W / 2 - 190, 790, W / 2 - 190 + 380 * x, 930), fill=RED, width=16)
            d.line((W / 2 + 190, 790, W / 2 + 190 - 380 * x, 930), fill=RED, width=16)
    stamp(d, W / 2, 1000, "ĐIỂM YẾU CHẾT NGƯỜI", 62, prog(t, 2.5, 2.8))

def s7(d, t, D, fi):
    f = F('black', 70); w1 = d.textlength("MICROSOFT CŨNG ", font=f); w2 = d.textlength("SỢ", font=f)
    x = (W - w1 - w2) / 2
    txt(d, x, 450, "MICROSOFT CŨNG ", f, WHITE, prog(t, 0, .3), anchor='lm')
    txt(d, x + w1, 450, "SỢ", f, RED, prog(t, 0, .3), anchor='lm')
    die = eo(prog(t, 3.4, 4.2))
    cx, cy = W / 2, 640
    ang = math.radians(-12 * (1 - die) - 24 * die)  # heavy left side down
    L = 330
    lx, ly = cx - L * math.cos(ang), cy - L * math.sin(ang)
    rx, ry = cx + L * math.cos(ang), cy + L * math.sin(ang)
    a = prog(t, .2, .6)
    d.line((cx, cy, cx, 980), fill=mix(BG, LG, a), width=10)
    d.rectangle((cx - 110, 975, cx + 110, 995), fill=mix(BG, LG, a))
    d.line((lx, ly, rx, ry), fill=mix(BG, LG, a), width=10)
    for px, py, name, col in ((lx, ly, "MICROSOFT", WHITE), (rx, ry, "APPLE", mix(WHITE, (60, 60, 60), die))):
        d.line((px, py, px, py + 120), fill=mix(BG, MG, a), width=4)
        d.rectangle((px - 130, py + 120, px + 130, py + 190), fill=mix(BG, col, a))
        d.text((px, py + 155), name, font=F('black', 38), fill=BG, anchor='mm')
    stamp(d, W / 2, 1090, "ĐỘC QUYỀN?", 60, prog(t, 1.6, 1.9))
    txt(d, W / 2, 1180, "Microsoft cần Apple còn sống", F('xb', 38), LG, prog(t, 4.4, 4.8))
    foot(d, "Nguồn: Computer History Museum", prog(t, 0.5, 1) * (1 - prog(t, 4.2, 4.4)))

def s8(d, t, D, fi):
    txt(d, W / 2, 440, "THỎA THUẬN 06.08.1997", F('black', 62), WHITE, prog(t, 0, .3))
    items = [("Apple bỏ các vụ kiện", 1.3), ("IE thành trình duyệt mặc định trên Mac", 3.0),
             ("Office cho Mac ít nhất 5 năm", 5.2), ("Cấp phép chéo bằng sáng chế", 6.6)]
    for i, (s, t0) in enumerate(items):
        y = 570 + i * 105; a = prog(t, t0, t0 + .3)
        if a <= 0: continue
        k = eo(a)
        d.rectangle((110, y - 30, 170, y + 30), outline=mix(BG, WHITE, k), width=4)
        tk = eo(prog(t, t0 + .2, t0 + .45))
        if tk > 0:
            d.line((122, y, 138, y + 16), fill=RED, width=9)
            d.line((138, y + 16, 138 + 22 * tk, y + 16 - 40 * tk), fill=RED, width=9)
        f = fit(d, s, 'xb', 44, 780)
        d.text((200 + (1 - k) * 30, y), s, font=f, fill=mix(BG, WHITE, k), anchor='lm')
    a = prog(t, 7.9, 8.25)
    if a > 0:
        k = eo(a)
        d.rectangle((90, 1010, 990, 1170), fill=mix(BG, RED, k))
        d.text((W / 2, 1060), "150 TRIỆU = CỔ PHIẾU", font=F('black', 50), fill=mix(RED, WHITE, k), anchor='mm')
        d.text((W / 2, 1122), "KHÔNG CÓ QUYỀN BIỂU QUYẾT", font=F('black', 50), fill=mix(RED, WHITE, k), anchor='mm')
    else:
        foot(d, "Nguồn: thông cáo báo chí Microsoft, 06.08.1997", prog(t, 0.5, 1))

def s9(d, t, D, fi):
    txt(d, W / 2, 400, "06.08.1997 · MACWORLD BOSTON", F('bold', 34), MG, prog(t, 0, .3))
    on = prog(t, 0.1, 0.5)
    flick = 1 if on >= 1 else (on if (fi % 3) else on * .4)
    x0, y0, x1, y1 = 110, 450, 970, 900
    d.rectangle((x0, y0, x1, y1), fill=mix(BG, DG, flick), outline=mix(BG, (64, 64, 64), flick), width=4)
    for yy in range(y0 + 6, y1, 8):
        d.line((x0 + 4, yy, x1 - 4, yy), fill=mix(BG, (38, 38, 38), flick), width=2)
    d.text((W / 2, 650), "BILL GATES", font=F('black', 104), fill=mix(BG, (84, 84, 84), flick), anchor='mm')
    d.text((W / 2, 745), "TRỰC TIẾP QUA VỆ TINH", font=F('bold', 32), fill=mix(BG, (100, 100, 100), flick), anchor='mm')
    loud = prog(t, 3.0, 3.4) * (1 - 0.8 * prog(t, 5.2, 6.0))
    rnd = random.Random(fi)
    for i in range(60):
        x = 130 + i * 14
        h = 6 + (rnd.randint(8, 80) * loud)
        d.rectangle((x, 990 - h, x + 7, 990 + h), fill=RED if i % 5 == 0 else (80, 80, 80))
    txt(d, W / 2, 1110, "KHÁN GIẢ LA Ó", F('xb', 38), MG, prog(t, 3.1, 3.4) * (1 - prog(t, 5.0, 5.3)))
    txt(d, W / 2, 1110, "STEVE JOBS:", F('xb', 38), WHITE, prog(t, 5.3, 5.6))

def s10(d, t, D, fi):
    out = prog(t, 2.5, 2.8)
    if out < 1:
        v = 309 * eo(prog(t, 0.15, 1.3))
        txt(d, W / 2, 520, "NĂM TÀI CHÍNH 1998, APPLE LÃI", F('bold', 36), MG, prog(t, 0, .3) * (1 - out))
        txt(d, W / 2, 650, f"+{v:.0f} TRIỆU USD", F('black', 110), mix(WHITE, BG, out), prog(t, 0, .25))
    a1, a2 = prog(t, 2.8, 3.2), prog(t, 4.6, 5.0)
    txt(d, W / 2, 480, "ĐỪNG HỎI:", F('xb', 44), MG, a1)
    txt(d, W / 2, 570, "MÌNH CÓ GÌ?", F('black', 92), MG, a1)
    s = eo(prog(t, 3.4, 3.8))
    if s > 0: d.line((W / 2 - 300, 575, W / 2 - 300 + 600 * s, 575), fill=RED, width=12)
    txt(d, W / 2, 760, "HÃY HỎI:", F('xb', 44), WHITE, a2)
    txt(d, W / 2, 860, "VÌ SAO ĐỐI PHƯƠNG", F('black', 82), WHITE, a2)
    stamp(d, W / 2, 975, "KHÔNG THỂ BỎ ĐI?", 76, prog(t, 4.9, 5.2))
    foot(d, "Nguồn: NBC News, trích sách “Steve Jobs” (Isaacson)", prog(t, 0.3, .7) * (1 - out))

SCENES = [
 (s1, 6.5, ["Năm 1997, Microsoft bỏ *150 triệu đô* cứu Apple — đối thủ lớn nhất của mình.", "Họ đã làm điều đó *như thế nào?*"]),
 (s2, 6.5, ["Lúc đó Apple vừa lỗ *hơn một tỷ đô.*", "Steve Jobs sau này kể: công ty chỉ còn cách vỡ nợ *chừng 90 ngày.*"]),
 (s3, 7.0, ["Nhưng Apple vẫn còn *hơn một tỷ đô* tiền mặt.", "150 triệu chưa bằng *một phần sáu.*", "Tiền *không phải* thứ cứu Apple."]),
 (s4, 3.2, ["Thứ cứu Apple nằm ở *mấy dòng điều khoản* không ai đọc."]),
 (s5, 9.0, ["Apple đang cầm một vụ kiện: cáo buộc mã QuickTime", "bị dùng trong phần mềm video của Windows,", "có thể đòi *hàng tỷ đô.*", "Bill Gates đáp trả: dọa ngừng làm *Office cho Mac.*"]),
 (s6, 5.0, ["Mất Office, máy Mac mất lý do để dân văn phòng mua.", "Đó là *điểm yếu chết người* của Apple."]),
 (s7, 8.0, ["Nhưng Microsoft cũng sợ. Họ đang bị soi về *độc quyền.*", "Apple mà chết, Microsoft mất luôn đối thủ duy nhất", "để chỉ vào và nói: *thị trường vẫn còn cạnh tranh.*"]),
 (s8, 11.0, ["Thế là hai bên đổi chác.", "Apple bỏ các vụ kiện, đặt Internet Explorer làm trình duyệt mặc định.", "Microsoft cam kết làm Office cho Mac *ít nhất 5 năm.*", "Còn 150 triệu? Chỉ là cổ phiếu *không có quyền biểu quyết.*"]),
 (s9, 10.0, ["Ngày 6 tháng 8 năm 1997, gương mặt Bill Gates hiện lên màn hình khổng lồ.", "Khán giả *la ó.*", "Jobs nói: “Chúng ta phải bỏ ý nghĩ rằng", "Apple muốn thắng thì *Microsoft phải thua.*”"]),
 (s10, 8.5, ["Một năm sau, Apple lãi *309 triệu đô.*", "Bài học: khi đàm phán, đừng hỏi mình có gì.", "Hãy hỏi: *vì sao đối phương không thể bỏ đi.*"]),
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
        picks = [(0, 1.5), (1, 4.5), (2, 6.0), (4, 7.0), (6, 5.0), (7, 9.5), (8, 7.0), (9, 6.5)]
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

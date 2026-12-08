import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #07 — Google Maps × Garmin. Renders scenes to scenes/NN.mp4.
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
def num(v): return f"{v:.2f}".replace('.', ',')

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
    d.text((104, 236), "CASE #07", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Google × Garmin, 2009–2025", font=F('med', 30), fill=MG)
    if si > 0:  # persistent banner (from scene 2 on)
        f = F('black', 42); s1, s2 = "GOOGLE CHO KHÔNG, ", "GARMIN SỐNG SAO?"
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


import thumbhook
COVER = thumbhook.make_cover('case07')

def label(d, x, y, s, size, col, a, kind='xb', anchor='mm'):
    txt(d, x, y, s, F(kind, size), col, a, anchor=anchor, rise=12)

def s1(d, t, D, fi): pass

# 2 — Garmin 2008
def s2(d, t, D, fi):
    stamp(d, W / 2, 500, "GARMIN", 84, prog(t, 0.2, 0.5), fg=BG, bg=WHITE)
    label(d, W / 2, 610, "DOANH THU 2008", 38, MG, prog(t, 1.4, 1.7))
    v = 3.49 * eo(prog(t, 1.8, 4.0))
    label(d, W / 2, 720, num(v) + " TỶ USD", 120, WHITE, prog(t, 1.6, 1.9), 'black')
    a = prog(t, 5.0, 5.4)
    if a > 0:
        x0, x1, y0, y1 = 110, 970, 860, 970
        d.rectangle((x0, y0, x1, y1), fill=DG)
        w = (x1 - x0) * 0.726 * eo(prog(t, 5.4, 6.6))
        d.rectangle((x0, y0, x0 + w, y1), fill=RED)
        label(d, x0 + 30, (y0 + y1) / 2, "72,6%", 62, WHITE, prog(t, 6.0, 6.3), 'black', 'lm')
        label(d, W / 2, 1040, "thiết bị cho ô tô và di động", 40, LG, prog(t, 6.2, 6.6))
    foot(d, "Garmin, báo cáo thường niên 10-K năm 2008", prog(t, 1.0, 1.5))

# 3 — 28/10/2009
def s3(d, t, D, fi):
    label(d, W / 2, 485, "28.10.2009", 92, WHITE, prog(t, 0.1, 0.4), 'black')
    d.rounded_rectangle((330, 575, 750, 1150), 56, outline=WHITE, width=8)
    pts = [(420, 1080), (420, 930), (600, 930), (600, 760), (500, 760), (500, 660), (660, 660)]
    p = prog(t, 1.2, 5.0)
    d.line(pts, fill=DG, width=22, joint='curve')
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    left = sum(seg) * p; path = [pts[0]]
    for i, L in enumerate(seg):
        if left <= 0: break
        k = min(1, left / L)
        path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)); left -= L
    if len(path) > 1: d.line(path, fill=WHITE, width=22, joint='curve')
    x, y = path[-1]; d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=RED, outline=WHITE, width=6)
    stamp(d, W / 2, 855, "0 ĐỒNG", 120, prog(t, 4.6, 4.9))
    foot(d, "Google công bố Google Maps Navigation cho Android 2.0", prog(t, 1.0, 1.5))

# 4 — share drop (schematic)
def s4(d, t, D, fi):
    label(d, W / 2, 500, "CỔ PHIẾU GARMIN", 58, WHITE, prog(t, 0.1, 0.4), 'black')
    for i in range(4): d.line((110, 600 + i * 130, 970, 600 + i * 130), fill=DG, width=2)
    pts = [(120, 690), (230, 660), (340, 700), (450, 665), (560, 690), (640, 680), (700, 940), (790, 920), (880, 975), (960, 960)]
    n = max(2, int(len(pts) * prog(t, 0.4, 2.2)))
    d.line(pts[:n], fill=WHITE, width=10, joint='curve')
    if n > 6: d.line(pts[5:7], fill=RED, width=16)
    stamp(d, W / 2, 1085, "HƠN −15% / 1 NGÀY", 70, prog(t, 2.2, 2.5))
    foot(d, "Phiên 28.10.2009 · WSJ, AOL · đồ thị minh họa", prog(t, 0.8, 1.2))

REV = [3.49, 2.95, 2.69, 2.76, 2.72, 2.63, 2.87, 2.82, 3.02, 3.09, 3.35, 3.76]
# 5 — 11 years
def s5(d, t, D, fi):
    label(d, W / 2, 480, "DOANH THU GARMIN (TỶ USD)", 40, LG, prog(t, 0.1, 0.4))
    base_y, bw, gap, x0 = 1110, 58, 16, 98
    for i, v in enumerate(REV):
        p = eo(prog(t, 0.4 + i * 0.4, 0.8 + i * 0.4))
        if p <= 0: continue
        x = x0 + i * (bw + gap); h = v * 135 * p
        col = WHITE if i == 0 else (RED if i == 11 else MG)
        d.rectangle((x, base_y - h, x + bw, base_y), fill=col)
        d.text((x + bw / 2, base_y + 28), f"{(2008 + i) % 100:02d}", font=F('bold', 28), fill=LG, anchor='mm')
        if i in (0, 5, 11): d.text((x + bw / 2, base_y - h - 30), num(v), font=F('black', 32), fill=col if i != 5 else LG, anchor='mm')
    ly = base_y - 3.49 * 135
    for x in range(98, 990, 28): d.line((x, ly, x + 14, ly), fill=WHITE, width=3)
    stamp(d, W / 2, 575, "11 NĂM", 72, prog(t, 5.4, 5.7))
    foot(d, "Garmin 10-K các năm 2008–2019", prog(t, 0.8, 1.2))

def grid(d):
    for x in range(110, 971, 107): d.line((x, 700, x, 1180), fill=DG, width=3)
    for y in range(700, 1181, 96): d.line((110, y, 970, y), fill=DG, width=3)

# 6 — move the capability
def s6(d, t, D, fi):
    label(d, W / 2, 490, "KHÔNG ĐẤU VỚI", 66, WHITE, prog(t, 0.1, 0.4), 'black')
    stamp(d, W / 2, 595, "GIÁ 0 ĐỒNG", 78, prog(t, 0.8, 1.1))
    a = prog(t, 2.6, 3.0)
    if a > 0:
        grid(d)
        p = eo(prog(t, 3.0, 6.4))
        x = 217 + 642 * p; y = 1084 - 288 * p
        d.line((217, 1084, x, y), fill=WHITE, width=10)
        r = 34 + 18 * ((t * 1.3) % 1)
        d.ellipse((x - r, y - r, x + r, y + r), outline=RED, width=5)
        d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=RED, outline=WHITE, width=5)
        stamp(d, W / 2, 1180, "MANG ĐỊNH VỊ ĐI NƠI KHÁC", 46, prog(t, 4.2, 4.5), fg=BG, bg=WHITE)

# 7 — where
def s7(d, t, D, fi):
    rows = [("CỔ TAY", "người chạy bộ, người leo núi", 0.2), ("TÀU THUYỀN", "thiết bị hàng hải", 3.4), ("BUỒNG LÁI", "máy bay", 4.8)]
    for i, (h, s, at) in enumerate(rows):
        a = prog(t, at, at + 0.35)
        if a <= 0: continue
        k = eo(a); y = 500 + i * 225; off = (1 - k) * 60
        d.rectangle((110 + off, y, 970 + off, y + 195), fill=DG)
        d.rectangle((110 + off, y, 126 + off, y + 195), fill=RED)
        d.text((170 + off, y + 72), h, font=F('black', 80), fill=WHITE, anchor='lm')
        d.text((170 + off, y + 146), s, font=F('bold', 38), fill=LG, anchor='lm')

def column(d, cx, v, p, col, top, bottom):
    h = v * 170 * p
    d.rectangle((cx - 150, 1040 - h, cx + 150, 1040), fill=col)
    if p > 0:
        d.text((cx, 1040 - h - 50), num(v * p) + " tỷ", font=F('black', 66), fill=WHITE, anchor='mm')
        d.text((cx, 1090), top, font=F('black', 40), fill=WHITE, anchor='mm')
        d.text((cx, 1140), bottom, font=F('bold', 32), fill=LG, anchor='mm')

# 8 — fitness 2025 vs auto/mobile 2008
def s8(d, t, D, fi):
    label(d, W / 2, 485, "1 MẢNG HÔM NAY", 56, WHITE, prog(t, 0.1, 0.4), 'black')
    column(d, 310, 2.36, eo(prog(t, 0.4, 2.4)), RED, "THỂ THAO", "năm 2025")
    column(d, 770, 2.54, eo(prog(t, 5.4, 7.0)), MG, "Ô TÔ + DI ĐỘNG", "năm 2008")
    foot(d, "USD · Garmin 10-K năm 2008 và 2025", prog(t, 0.8, 1.2))

# 9 — record
def s9(d, t, D, fi):
    label(d, W / 2, 500, "CẢ CÔNG TY", 60, WHITE, prog(t, 0.1, 0.4), 'black')
    label(d, W / 2, 630, "2008: 3,49 tỷ USD", 52, LG, prog(t, 0.2, 0.5))
    v = 3.49 + (7.25 - 3.49) * eo(prog(t, 0.6, 2.4))
    label(d, W / 2, 810, num(v), 230, WHITE, prog(t, 0.5, 0.8), 'black')
    label(d, W / 2, 965, "TỶ USD · NĂM 2025", 54, LG, prog(t, 0.8, 1.1), 'black')
    stamp(d, W / 2, 1095, "KỶ LỤC MỚI", 76, prog(t, 3.0, 3.3))
    foot(d, "Garmin, báo cáo thường niên 2025", prog(t, 0.8, 1.2))

# 10 — lesson
def s10(d, t, D, fi):
    label(d, W / 2, 520, "KHI THỨ BẠN BÁN", 70, WHITE, prog(t, 0.1, 0.4), 'black')
    stamp(d, W / 2, 635, "THÀNH MIỄN PHÍ", 80, prog(t, 1.0, 1.3))
    a = prog(t, 3.2, 3.5)
    if a > 0:
        k = eo(a); d.rectangle((110, 770, 970, 1150), fill=mix(BG, WHITE, k))
        for i, ln in enumerate(["MÌNH CÒN GIỎI GÌ", "MÀ NGƯỜI TA", "VẪN CHỊU TRẢ TIỀN?"]):
            d.text((W / 2, 860 + i * 100), ln, font=F('black', 70), fill=mix(WHITE, BG, k), anchor='mm')

SCENES = [
 (s1, 6.0, ["Hãng Google cho chỉ đường miễn phí.", "Vậy sao hãng bán máy chỉ đường lại thu gấp đôi?"]),
 (s2, 10.0, ["Đó là hãng *Garmin.*", "Năm 2008, họ thu *3,49 tỷ đô,*", "hơn *7 phần 10* đến từ thiết bị cho ô tô và di động."]),
 (s3, 8.5, ["Ngày *28/10/2009,* Google công bố", "chỉ đường theo từng ngã rẽ, *miễn phí,* trên điện thoại Android."]),
 (s4, 5.0, ["Cổ phiếu Garmin mất *hơn 15%* chỉ trong một ngày."]),
 (s5, 8.5, ["Doanh thu cũng đi xuống.", "Phải *11 năm,* tới 2019, Garmin mới vượt lại mốc cũ."]),
 (s6, 7.0, ["Họ không đấu với *giá 0 đồng.*", "Họ mang công nghệ định vị tới nơi *điện thoại chưa làm tốt.*"]),
 (s7, 7.0, ["Lên *cổ tay* người chạy bộ, người leo núi.", "Lên *tàu thuyền.*", "Vào *buồng lái* máy bay."]),
 (s8, 10.5, ["Năm 2025, riêng mảng thể thao thu *2,36 tỷ đô,*", "gần bằng cả mảng ô tô và di động năm 2008."]),
 (s9, 5.0, ["Cả công ty đạt *7,25 tỷ đô,* một kỷ lục mới."]),
 (s10, 8.0, ["Khi thứ bạn bán bỗng thành *miễn phí,*", "câu cần hỏi là: mình còn giỏi gì", "mà người ta vẫn chịu *trả tiền?*"]),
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
    if si == 0:
        z = 1 + 0.03 * min(1.0, t / D); cw, ch = W / z, H / z
        return COVER.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    im, d = base(fi, si)
    fn(d, t * D0 / D, D0, fi)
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
        picks = [(0, 0.0), (1, 8.0), (2, 7.5), (3, 4.5), (4, 7.5), (5, 5.5), (6, 6.5), (7, 9.5), (8, 5.0), (9, 7.5)]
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

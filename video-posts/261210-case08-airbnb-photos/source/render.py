import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #08 — Google Maps × Garmin. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE #08", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Airbnb, 2009–2011", font=F('med', 30), fill=MG)
    if si > 0:  # persistent banner (from scene 2 on)
        f = F('black', 42); s1, s2 = "GẤP ĐÔI DOANH THU, ", "NHỜ 1 MÁY ẢNH"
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
        if len(lines) <= 2 and not (len(lines) == 2 and len(lines[-1]) == 1): break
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
COVER = thumbhook.make_cover('case08')

def label(d, x, y, s, size, col, a, kind='xb', anchor='mm'):
    txt(d, x, y, s, F(kind, size), col, a, anchor=anchor, rise=12)

def s1(d, t, D, fi): pass

def photo(d, x, y, w, h, bad=True, a=1.):
    # schematic "photo" tile: grey, noisy, crossed when bad
    d.rectangle((x, y, x + w, y + h), fill=mix(BG, MG if bad else LG, 0.55 * eo(a)))
    if bad:
        d.line((x, y, x + w, y + h), fill=mix(BG, DG, eo(a)), width=5)
        d.line((x + w, y, x, y + h), fill=mix(BG, DG, eo(a)), width=5)

# 2 — 200 USD/week for 8 months
def s2(d, t, D, fi):
    label(d, W / 2, 485, "NĂM 2009", 44, MG, prog(t, 0.1, 0.4))
    v = 200 * eo(prog(t, 0.6, 2.6))
    label(d, W / 2, 640, f"{int(v)} ĐÔ", 150, WHITE, prog(t, 0.5, 0.8), 'black')
    label(d, W / 2, 760, "DOANH THU MỖI TUẦN", 46, LG, prog(t, 0.8, 1.1), 'black')
    for i in range(8):
        a = prog(t, 3.0 + i * 0.35, 3.3 + i * 0.35)
        if a <= 0: continue
        x = 110 + i * 108
        d.rectangle((x, 1010 - 90 * eo(a), x + 92, 1010), fill=WHITE if i == 0 else MG)
        d.text((x + 46, 1048), f"T{i + 1}", font=F('bold', 28), fill=LG, anchor='mm')
    stamp(d, W / 2, 1140, "8 THÁNG ĐỨNG YÊN", 62, prog(t, 6.4, 6.7))
    foot(d, "Gebbia, First Round Review · Vator", prog(t, 1.0, 1.5))

# 3 — the photos were bad
def s3(d, t, D, fi):
    label(d, W / 2, 485, "TIN ĐĂNG Ở NEW YORK", 46, WHITE, prog(t, 0.1, 0.4), 'black')
    k = 0
    for r in range(2):
        for c in range(3):
            a = prog(t, 0.5 + k * 0.25, 0.8 + k * 0.25); k += 1
            if a > 0: photo(d, 110 + c * 292, 545 + r * 240, 276, 210, True, a)
    stamp(d, W / 2, 1075, "ẢNH QUÁ TỆ", 88, prog(t, 3.0, 3.3))
    foot(d, "Joe Gebbia kể lại · Vator", prog(t, 1.0, 1.5))

# 4 — why it matters
def s4(d, t, D, fi):
    label(d, W / 2, 520, "TRẢ TIỀN ĐỂ NGỦ", 64, WHITE, prog(t, 0.1, 0.4), 'black')
    label(d, W / 2, 610, "NHÀ NGƯỜI LẠ", 64, WHITE, prog(t, 0.4, 0.7), 'black')
    for c in range(3):
        a = prog(t, 1.4 + c * 0.2, 1.7 + c * 0.2)
        if a > 0: photo(d, 130 + c * 280, 760, 250, 210, True, a)
    stamp(d, W / 2, 1110, "TIN VÀO ĐÂU?", 96, prog(t, 3.2, 3.5))

# 5 — Graham's suggestion
def s5(d, t, D, fi):
    label(d, W / 2, 485, "Y COMBINATOR · PAUL GRAHAM", 38, MG, prog(t, 0.1, 0.4))
    rows = [("TỚI NEW YORK", 0.6), ("THUÊ MÁY ẢNH", 4.0), ("CHỤP LẠI TỪNG CĂN", 6.4)]
    for i, (h, at) in enumerate(rows):
        a = prog(t, at, at + 0.35)
        if a <= 0: continue
        k = eo(a); y = 580 + i * 200; off = (1 - k) * 60
        d.rectangle((110 + off, y, 970 + off, y + 165), fill=DG)
        d.rectangle((110 + off, y, 126 + off, y + 165), fill=RED)
        d.text((170 + off, y + 83), h, font=fit(d, h, 'black', 72, 760), fill=WHITE, anchor='lm')
    foot(d, "Gợi ý của Paul Graham · First Round Review", prog(t, 1.0, 1.5))

# 6 — flight to New York
def s6(d, t, D, fi):
    label(d, W / 2, 485, "BRIAN CHESKY + JOE GEBBIA", 44, WHITE, prog(t, 0.1, 0.4), 'black')
    p = eo(prog(t, 0.8, 4.2))
    x0, y0, x1, y1 = 170, 1000, 910, 800
    pts = []
    for i in range(41):
        u = i / 40; pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 230 * math.sin(math.pi * u)))
    n = max(2, int(len(pts) * p))
    d.line(pts[:n], fill=WHITE, width=8, joint='curve')
    d.ellipse((x0 - 20, y0 - 20, x0 + 20, y0 + 20), fill=MG)
    px, py = pts[n - 1]
    d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=RED, outline=WHITE, width=5)
    if p >= 1:
        d.ellipse((x1 - 30, y1 - 30, x1 + 30, y1 + 30), fill=RED, outline=WHITE, width=6)
    label(d, x1, y1 + 70, "NEW YORK", 44, WHITE, prog(t, 4.0, 4.3), 'black')
    stamp(d, W / 2, 1115, "TỰ TAY CHỤP", 80, prog(t, 5.0, 5.3))
    foot(d, "Paul Graham, The Airbnbs · TechCrunch", prog(t, 1.0, 1.5))

# 7 — 200 -> 400
def s7(d, t, D, fi):
    label(d, W / 2, 485, "DOANH THU MỖI TUẦN", 46, WHITE, prog(t, 0.1, 0.4), 'black')
    def col(cx, v, p, c, cap):
        h = v * 0.85 * p
        d.rectangle((cx - 130, 1080 - h, cx + 130, 1080), fill=c)
        if p > 0:
            d.text((cx, 1080 - h - 44), f"{int(v * p)} đô", font=F('black', 64), fill=WHITE, anchor='mm')
            d.text((cx, 1130), cap, font=F('bold', 34), fill=LG, anchor='mm')
    col(310, 200, eo(prog(t, 0.3, 1.2)), MG, "trước")
    col(770, 400, eo(prog(t, 3.2, 4.6)), RED, "1 tuần sau")
    stamp(d, W / 2, 592, "GẤP ĐÔI", 76, prog(t, 4.8, 5.1))
    foot(d, "First Round Review · mẫu rất nhỏ, đừng suy rộng", prog(t, 1.0, 1.5))

# 8 — the program
def s8(d, t, D, fi):
    label(d, W / 2, 485, "NĂM 2011", 54, MG, prog(t, 0.1, 0.4), 'black')
    label(d, W / 2, 590, "CHỤP ẢNH MIỄN PHÍ", 70, WHITE, prog(t, 0.6, 0.9), 'black')
    label(d, W / 2, 680, "CHO CHỦ NHÀ", 70, WHITE, prog(t, 1.0, 1.3), 'black')
    v = 1000 * eo(prog(t, 3.2, 6.4))
    label(d, W / 2, 880, f"{int(v):,}".replace(',', '.') + "+", 190, WHITE, prog(t, 3.0, 3.3), 'black')
    label(d, W / 2, 1010, "NHIẾP ẢNH GIA TỰ DO", 52, LG, prog(t, 3.4, 3.7), 'black')
    stamp(d, W / 2, 1140, "TỪ 1 NGƯỜI → CẢ HỆ THỐNG", 52, prog(t, 7.0, 7.3), fg=BG, bg=WHITE)
    foot(d, "The Next Web, 10/2011", prog(t, 1.0, 1.5))

# 9 — 2.5x
def s9(d, t, D, fi):
    label(d, W / 2, 485, "SỐ LẦN ĐƯỢC ĐẶT", 46, WHITE, prog(t, 0.1, 0.4), 'black')
    def col(cx, v, p, c, cap, vs):
        h = v * 160 * p
        d.rectangle((cx - 130, 1050 - h, cx + 130, 1050), fill=c)
        if p > 0:
            d.text((cx, 1050 - h - 46), vs, font=F('black', 72), fill=WHITE, anchor='mm')
            d.text((cx, 1100), cap, font=F('bold', 32), fill=LG, anchor='mm')
    col(310, 1.0, eo(prog(t, 0.3, 1.1)), MG, "ảnh thường", "1×")
    col(770, 2.5, eo(prog(t, 1.4, 3.0)), RED, "ảnh chuyên nghiệp", "2,5×")
    label(d, W / 2, 1165, "số do chính Airbnb công bố", 36, LG, prog(t, 3.2, 3.6), 'bold')
    foot(d, "Airbnb qua The Next Web, 10/2011", prog(t, 1.0, 1.5))

# 10 — lesson
def s10(d, t, D, fi):
    label(d, W / 2, 500, "KHÁCH KHÔNG KIỂM CHỨNG ĐƯỢC?", 46, WHITE, prog(t, 0.1, 0.4), 'black')
    stamp(d, W / 2, 625, "ĐỪNG THÊM TÍNH NĂNG", 64, prog(t, 1.2, 1.5))
    a = prog(t, 3.6, 3.9)
    if a > 0:
        k = eo(a); d.rectangle((110, 770, 970, 1100), fill=mix(BG, WHITE, k))
        for i, ln in enumerate(["HÃY THÊM", "BẰNG CHỨNG."]):
            d.text((W / 2, 870 + i * 130), ln, font=F('black', 100), fill=mix(WHITE, BG, k), anchor='mm')

SCENES = [
 (s1, 6.0, ["Hãng Airbnb tăng gấp đôi doanh thu chỉ sau một tuần.", "Nhờ một cái máy ảnh thuê."]),
 (s2, 9.0, ["Năm *2009,* doanh thu Airbnb chỉ khoảng *200 đô một tuần.*", "Và nó đứng yên suốt *8 tháng.*"]),
 (s3, 11.0, ["Nhìn kỹ các tin đăng ở New York, một thứ lộ ra.", "*Ảnh quá tệ.*", "Joe Gebbia sau này kể: toàn ảnh chụp bằng điện thoại,", "trông như ảnh rao vặt."]),
 (s4, 6.0, ["Khách phải trả tiền để ngủ nhà người lạ.", "Mà chỉ có vài tấm *ảnh mờ* để tin."]),
 (s5, 10.0, ["Họ vào Y Combinator.", "Paul Graham gợi ý một cách chẳng giống công nghệ chút nào:", "tới New York, *thuê máy ảnh,* chụp lại cho từng chủ nhà."]),
 (s6, 8.0, ["Brian Chesky và Joe Gebbia bay tới New York.", "Gặp từng chủ nhà, và *tự tay chụp* lại căn hộ."]),
 (s7, 8.0, ["Một tuần sau, doanh thu lên *400 đô một tuần.*", "Con số nhỏ.", "Nhưng là lần tăng đầu tiên sau hơn 8 tháng."]),
 (s8, 10.0, ["Họ không dừng ở đó.", "Năm *2011,* Airbnb ra chương trình chụp ảnh chuyên nghiệp *miễn phí* cho chủ nhà,", "với hơn *1000* nhiếp ảnh gia tự do."]),
 (s9, 6.0, ["Theo Airbnb công bố, căn có ảnh chuyên nghiệp", "được đặt nhiều gấp *2,5 lần.*"]),
 (s10, 9.0, ["Khi khách không kiểm chứng được thứ sắp mua,", "đừng thêm tính năng.", "Hãy thêm *bằng chứng.*", "Và bắt đầu bằng việc *tự tay làm.*"]),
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
        picks = [(0, 0.0), (1, 7.5), (2, 9.0), (3, 4.5), (4, 9.0), (5, 6.0), (6, 7.0), (7, 8.0), (8, 4.5), (9, 6.5)]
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

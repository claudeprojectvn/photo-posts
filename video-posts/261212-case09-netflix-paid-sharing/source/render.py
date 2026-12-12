import os as _o; _o.chdir(_o.path.dirname(_o.path.abspath(__file__)))
"""CASE #09 — Netflix paid sharing. Renders scenes to scenes/NN.mp4.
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
    d.text((104, 236), "CASE #09", font=F('xb', 38), fill=WHITE)
    d.text((104, 284), "Netflix, 2022–2024", font=F('med', 30), fill=MG)
    if si > 0:  # persistent banner (from scene 2 on)
        f = F('black', 42); s1, s2 = "SIẾT XEM KÉ, ", "KHÁCH CÓ BỎ?"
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



COVER = Image.open('cover.jpg').convert('RGB')

def label(d, x, y, s, size, col, a, kind='xb', anchor='mm'):
    txt(d, x, y, s, F(kind, size), col, a, anchor=anchor, rise=12)
def P(t, at, ln=0.3): return prog(t, at, at + ln)

def s1(d, t, D, fi): pass

def s2(d, t, D, fi):
    label(d, W/2, 500, "NĂM 2017", 62, MG, P(t,0.1), 'black')
    a = P(t,0.7)
    if a > 0:
        d.rectangle((110, 640, 970, 1070), outline=mix(BG, MG, eo(a)), width=4)
    label(d, W/2, 745, "NETFLIX", 58, WHITE, P(t,1.0), 'black')
    full = ["“Love is sharing", "a password.”"]; n = int(max(0, t-1.8)*18)
    for i, ln in enumerate(full):
        s = ln[:max(0, n - i*len(full[0]))]
        if s:
            f = F('black', 80); x = W/2 - d.textlength(ln, font=f)/2
            d.text((x, 865 + i*105), s, font=f, fill=WHITE, anchor='lm')
    foot(d, "Nguồn: Netflix đăng ngày 10/3/2017", P(t,1.0,0.5))

def s3(d, t, D, fi):
    label(d, W/2, 500, "QUÝ 1/2022", 62, MG, P(t,0.1), 'black')
    v = int(200000 * eo(prog(t, 1.4, 3.0)))
    label(d, W/2, 720, "−" + f"{v:,}".replace(',', '.'), 200, RED, P(t,1.2), 'black')
    label(d, W/2, 885, "THUÊ BAO", 88, WHITE, P(t,2.0), 'black')
    stamp(d, W/2, 1060, "LẦN ĐẦU SAU HƠN 10 NĂM", 50, P(t,4.6), fg=BG, bg=WHITE)
    foot(d, "Nguồn: báo cáo Q1/2022 của Netflix", P(t,1.0,0.5))

def s4(d, t, D, fi):
    label(d, W/2, 500, "CỔ PHIẾU NETFLIX", 52, WHITE, P(t,0.1), 'black')
    pts = [(120,640),(300,605),(470,660),(560,640),(640,1010),(800,1035),(960,1055)]
    p = prog(t, 0.3, 2.8) * (len(pts)-1)
    for i in range(len(pts)-1):
        u = clamp(p - i)
        if u <= 0: break
        a, b = pts[i], pts[i+1]
        d.line((a[0], a[1], a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u), fill=RED if i == 3 else WHITE, width=20 if i == 3 else 10)
    stamp(d, W/2, 1140, "−35% TRONG 1 NGÀY", 66, P(t,2.6))
    foot(d, "Phiên 20/4/2022 · CNBC · đồ thị minh họa", P(t,0.8,0.5))

def s5(d, t, D, fi):
    label(d, W/2, 480, "NHÀ ĐANG XEM NETFLIX", 46, WHITE, P(t,0.1), 'black')
    k = eo(prog(t, 2.2, 3.4)); h = 570*k
    if k > 0:
        d.rectangle((130, 1100-h, 520, 1100), fill=LG)
        if k > 0.7:
            d.text((325, 740), str(int(222*min(1,k))), font=F('black',150), fill=BG, anchor='mm')
            d.text((325, 860), "TRIỆU NHÀ", font=F('black',48), fill=BG, anchor='mm')
            d.text((325, 935), "trả tiền", font=F('xb',42), fill=BG, anchor='mm')
    k = eo(prog(t, 5.6, 6.8)); h = 257*k
    if k > 0:
        d.rectangle((560, 1100-h, 950, 1100), fill=RED)
        if k > 0.8:
            d.text((755, 930), "100+", font=F('black',120), fill=WHITE, anchor='mm')
            d.text((755, 1030), "TRIỆU XEM KÉ", font=F('black',42), fill=WHITE, anchor='mm')
    foot(d, "Thư cổ đông Q1/2022 (ước tính của Netflix)", P(t,1.0,0.5))

def s6(d, t, D, fi):
    label(d, W/2, 540, "CÁCH GIÚP NETFLIX LAN NHANH", 52, LG, P(t,0.2), 'black')
    label(d, W/2, 650, "↓", 110, MG, P(t,1.8))
    stamp(d, W/2, 800, "CHỖ RÒ DOANH THU", 72, P(t,2.4))
    label(d, W/2, 990, "CẤM THẲNG?", 96, WHITE, P(t,5.0), 'black')
    label(d, W/2, 1100, "Dễ mất luôn khách.", 50, MG, P(t,5.8))

def s7(d, t, D, fi):
    label(d, W/2, 480, "THÁNG 5/2023", 76, WHITE, P(t,0.1), 'black')
    label(d, W/2, 570, "hơn 100 nước", 48, MG, P(t,1.6))
    for i, (h, b, at) in enumerate([("Cùng nhà","dùng như cũ",3.6),("Khác nhà","tự mua gói riêng",4.8),("Hoặc","chủ trả thêm (tùy nước)",7.0)]):
        a = P(t, at, 0.35)
        if a <= 0: continue
        y = 660 + i*135; off = (1-eo(a))*60
        d.rectangle((110+off, y, 970+off, y+110), fill=DG)
        d.rectangle((110+off, y, 126+off, y+110), fill=RED)
        d.text((165+off, y+55), h, font=F('xb',44), fill=WHITE, anchor='lm')
        d.text((940+off, y+55), b, font=F('med',40), fill=LG, anchor='rm')
    stamp(d, W/2, 1130, "VIỆT NAM: CUỐI THÁNG 7/2023", 48, P(t,9.6))
    foot(d, "Thư cổ đông Q2/2023 · MoMo", P(t,1.0,0.5))

def s8(d, t, D, fi):
    label(d, W/2, 500, "KẾT QUẢ ĐỢT ĐẦU", 58, MG, P(t,0.1), 'black')
    label(d, W/2, 670, "ĐĂNG KÝ MỚI", 92, WHITE, P(t,1.0), 'black')
    label(d, W/2, 800, ">", 180, RED, P(t,2.0), 'black')
    label(d, W/2, 935, "HỦY GÓI", 92, MG, P(t,2.6), 'black')
    stamp(d, W/2, 1100, "DOANH THU TĂNG Ở MỌI KHU VỰC", 44, P(t,4.6))
    foot(d, "Theo thư cổ đông Q2/2023 của Netflix", P(t,1.0,0.5))

def s9(d, t, D, fi):
    label(d, W/2, 480, "THUÊ BAO (TRIỆU)", 50, WHITE, P(t,0.1), 'black')
    for i, (y, v, l, at) in enumerate([("2022",230.75,"231",0.5),("2023",260.28,"260",3.0),("2024",301.63,"302",5.2)]):
        k = eo(prog(t, at, at+0.9))
        if k <= 0: continue
        x = 170 + i*270; h = v*1.5*k
        d.rectangle((x, 1065-h, x+200, 1065), fill=RED if i == 2 else MG)
        d.text((x+100, 1065-h-45), l, font=F('black',74), fill=WHITE, anchor='mm')
        d.text((x+100, 1105), "cuối "+y, font=F('xb',36), fill=LG, anchor='mm')
    label(d, W/2, 1165, "Không chỉ nhờ siết: còn gói quảng cáo, phim mới", 34, LG, P(t,6.4))
    foot(d, "Thư cổ đông Q4/2023, Q4/2024", P(t,1.0,0.5))

def s10(d, t, D, fi):
    label(d, W/2, 560, "NGƯỜI XEM KÉ", 100, MG, P(t,0.1), 'black')
    label(d, W/2, 700, "chưa chắc là", 58, LG, P(t,0.8))
    label(d, W/2, 815, "KHÁCH ĐÃ MẤT", 100, WHITE, P(t,1.3), 'black')
    a = P(t,3.4)
    if a > 0:
        k = eo(a); d.rectangle((110, 930, 970, 1180), fill=mix(BG, RED, k))
        for i, ln in enumerate(["CHƯA ĐƯỢC MỜI", "TRẢ TIỀN"]):
            d.text((W/2, 1005 + i*105), ln, font=F('black', 84), fill=mix(RED, WHITE, k), anchor='mm')

SCENES = [
 (s1, 6.0, ["Hãng Netflix siết 100 triệu nhà đang xem ké.", "Khách có bỏ đi không?"]),
 (s2, 6.5, ["Năm *2017,* chính Netflix từng viết:", "*yêu là chia sẻ mật khẩu.*"]),
 (s3, 7.5, ["5 năm sau, họ mất *200.000 thuê bao.*", "Lần giảm đầu tiên sau hơn 10 năm."]),
 (s4, 5.0, ["Tin vừa công bố,", "ngay hôm sau cổ phiếu *rơi 35%.*"]),
 (s5, 9.0, ["Netflix nói ra một chuyện:", "*222 triệu nhà* đang trả tiền,", "nhưng hơn *100 triệu nhà* khác đang xem ké."]),
 (s6, 7.5, ["Thứ từng giúp họ lan nhanh,", "giờ thành *chỗ rò tiền.*", "Mà cấm thẳng thì dễ mất luôn khách."]),
 (s7, 12.0, ["Tháng 5/2023, họ ra tay ở hơn 100 nước.", "Ai không ở cùng nhà thì *tự mua gói,*", "hoặc chủ tài khoản *trả thêm.*", "Cuối tháng 7, đến lượt Việt Nam."]),
 (s8, 7.0, ["Nhiều người đoán khách sẽ bỏ.", "Nhưng ở đợt đầu,", "người đăng ký mới đã *nhiều hơn* người hủy."]),
 (s9, 8.5, ["Từ 231 triệu cuối 2022,", "Netflix lên *hơn 300 triệu* cuối 2024."]),
 (s10, 6.5, ["Người xem ké chưa chắc là khách đã mất.", "Có khi họ chỉ là khách *chưa được mời trả tiền.*"]),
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
        picks = [(i, 0.0 if i == 0 else dur(i)*0.9) for i in range(10)]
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

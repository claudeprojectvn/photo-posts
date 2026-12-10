"""Thumbnail = khung mở đầu (cảnh 1) cho kênh Câu chuyện Kinh doanh.

Nguyên tắc: 1 điểm đỏ duy nhất đặt vào cụm gây tò mò; chữ to, ít; toàn bộ nằm trong vùng giữa
(y 440–1480, an toàn cho lưới 1:1 và 3:4, tránh UI phía dưới); không phụ đề trùng lời hook.

Dùng: python3 thumbhook.py <case_id> <video_vào.mp4> <D1_giây> <thư_mục_ra>
→ <ra>/cover.jpg, <ra>/post.mp4 (cảnh 1 thay bằng ảnh bìa, zoom nhẹ; phần còn lại và âm thanh giữ nguyên).
"""
import random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
RED = (187, 26, 18); WHITE = (255, 255, 255); MG = (138, 138, 138); LG = (214, 214, 214)
DG = (34, 34, 34); BG = (11, 11, 11)
FONTS = {'black': '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',
         'xb': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
         'med': '/usr/share/fonts/opentype/inter/Inter-Medium.otf'}
def F(k, s): return ImageFont.truetype(FONTS[k], int(s))

# Mỗi dòng: (chữ, kiểu, cỡ tối đa). Kiểu: brand (khối trắng chữ đen), white, red (khối đỏ chữ trắng),
# q (câu hỏi xám), when (mốc thời gian nhỏ). Đúng 1 dòng 'red'.
SPECS = {
 'case03': dict(label="CASE #03", sub="Intel × AMD, 1991", lines=[
     ("INTEL", 'brand', 104), ("TRẢ TỚI 1 NỬA", 'red', 140), ("TIỀN QUẢNG CÁO", 'white', 116),
     ("CHO CÁC HÃNG MÁY TÍNH", 'white', 72), ("ĐỂ LÀM GÌ?", 'q', 66), ("Chuyện bắt đầu từ năm 1991", 'when', 34)]),
 'case04': dict(label="CASE #04", sub="BYD × Tesla, 1995–2026", lines=[
     ("BYD", 'brand', 110), ("XƯỞNG PIN", 'white', 112), ("20 NGƯỜI", 'red', 160), ("ĐÃ VƯỢT TESLA", 'white', 112),
     ("BẰNG CÁCH NÀO?", 'q', 66), ("Chuyện bắt đầu từ năm 1995", 'when', 34)]),
 'case07': dict(label="CASE #07", sub="Google × Garmin, 2009–2025", lines=[
     ("GOOGLE CHO KHÔNG", 'white', 112), ("GARMIN", 'brand', 140), ("THU GẤP ĐÔI", 'red', 160),
     ("Chuyện bắt đầu từ năm 2009", 'when', 34)]),
 'case08': dict(label="CASE #08", sub="Airbnb, 2009–2011", lines=[
     ("AIRBNB", 'brand', 110), ("GẤP ĐÔI", 'red', 190), ("DOANH THU", 'white', 120), ("CHỈ SAU 1 TUẦN", 'white', 96),
     ("NHỜ 1 CÁI MÁY ẢNH THUÊ", 'q', 60), ("Chuyện bắt đầu từ năm 2009", 'when', 34)]),
 'case05': dict(label="CASE #05", sub="Temu × de minimis, 2025", lines=[
     ("1 ĐIỀU LUẬT", 'red', 140), ("LÀM SỤP ĐỔ", 'white', 120), ("ĐẾ CHẾ TEMU Ở MỸ", 'white', 100),
     ("NHƯ THẾ NÀO?", 'q', 66), ("Chuyện xảy ra năm 2025", 'when', 34)]),
}


def background(label, sub):
    random.seed(3)
    g = Image.new('L', (W, H), 11); px = g.load()
    for _ in range(26000):
        px[random.randrange(W), random.randrange(H)] = random.randint(15, 26)
    im = Image.merge('RGB', (g, g, g)); d = ImageDraw.Draw(im)
    d.rectangle((72, 238, 84, 284), fill=RED)
    d.text((104, 236), label, font=F('xb', 38), fill=WHITE)
    d.text((104, 284), sub, font=F('med', 30), fill=MG)
    return im, d


def fitf(d, s, kind, size, maxw):
    while size > 24 and d.textlength(s, font=F(kind, size)) > maxw: size -= 2
    return F(kind, size)


def draw_lines(d, lines, top=None, maxw=960, gap=26):
    assert sum(1 for l in lines if l[1] == 'red') == 1, "đúng 1 điểm đỏ"
    blocks = []
    for s, kind, size in lines:
        boxed = kind in ('brand', 'red')
        f = fitf(d, s, 'med' if kind == 'when' else 'black', size, maxw - (64 if boxed else 0))
        h = f.size * (1.34 if boxed else 1.08)
        blocks.append((s, kind, f, h))
    total = sum(b[3] for b in blocks) + gap * (len(blocks) - 1)
    y = top if top is not None else (440 + 1480 - total) / 2
    for s, kind, f, h in blocks:
        cy = y + h / 2; w = d.textlength(s, font=f)
        if kind in ('brand', 'red'):
            bg, fg = (WHITE, BG) if kind == 'brand' else (RED, WHITE)
            d.rectangle(((W - w) / 2 - 32, y, (W + w) / 2 + 32, y + h), fill=bg)
            d.text((W / 2, cy + f.size * 0.04), s, font=f, fill=fg, anchor='mm')
        else:
            col = {'white': WHITE, 'q': LG, 'when': MG}[kind]
            d.text((W / 2, cy), s, font=f, fill=col, anchor='mm')
        y += h + gap
    return y


def cover06():
    """#06: chữ trên + bảng giá xám (hình ảnh câu chuyện) bên dưới."""
    im, d = background("CASE #06", "Apple × bảng giá iPhone, 2026")
    y = draw_lines(d, [("BẢNG GIÁ BẪY", 'red', 132), ("CỦA IPHONE", 'white', 132),
                       ("BẠN CÓ MẮC PHẢI KHÔNG?", 'q', 60)], top=470, gap=22)
    PM = [("2TB", "80.999.000đ"), ("1TB", "61.499.000đ"), ("512GB", "48.499.000đ"), ("256GB", "41.999.000đ")]
    y += 18
    for cap, price in PM:
        d.rectangle((110, y, 970, y + 92), fill=DG)
        d.text((146, y + 46), cap, font=F('black', 56), fill=WHITE, anchor='lm')
        d.text((934, y + 46), price, font=F('black', 58), fill=WHITE, anchor='rm')
        y += 104
    d.text((W / 2, y + 24), "iPhone 18 Pro Max · giá niêm yết Apple Việt Nam", font=F('med', 26), fill=MG, anchor='mm')
    assert y + 40 < 1500, y
    return im


def make_cover(cid):
    if cid == 'case06':
        return cover06()
    sp = SPECS[cid]
    im, d = background(sp['label'], sp['sub'])
    end = draw_lines(d, sp['lines'])
    assert end < 1500, end
    return im


def splice(cover, src, d1, out_dir):
    """Thay cảnh 1 (0..d1 s) của video bằng ảnh bìa (zoom 1.00→1.03), giữ phần sau + toàn bộ âm thanh."""
    os.makedirs(out_dir, exist_ok=True)
    cpath = os.path.join(out_dir, 'cover.jpg'); cover.save(cpath, quality=92)
    n = int(round(d1 * 30))
    flt = (f"[0:v]scale=2160:3840,zoompan=z='1+0.03*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
           f":d={n}:s={W}x{H}:fps=30,trim=end_frame={n},setsar=1,format=yuv420p[a];"
           f"[1:v]trim=start_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]")
    out = os.path.join(out_dir, 'post.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', cpath, '-i', src,
                    '-filter_complex', flt, '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '25', '-maxrate', '2800k', '-bufsize', '5600k', '-profile:v', 'high', '-r', '30',
                    '-c:a', 'copy', '-shortest', '-movflags', '+faststart', out], check=True)
    return out


if __name__ == '__main__':
    cid, src, d1, out_dir = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    print(splice(make_cover(cid), src, d1, out_dir))

# Case #03 — Intel Inside (Intel × AMD, 1991)

Short video dọc 1080×1920 cho kênh "Câu chuyện Kinh doanh" (FB + IG). Dựng ngày 01.12.2026. Case thư viện: pb-case-studies #13 ("The best 'sticker marketing' strategy in history", Strategy Breakdowns).

| File | Giọng | Độ dài | Ghi chú |
|---|---|---|---|
| `261201-case03-intel-inside_MienNam.mp4` | Thái Sơn (miền Nam), ×1,08 | 94 s | **Bản đăng** (v2, 02.12.2026) |
| `261201-case03-intel-inside_MienBac.mp4` | Anh Khôi (miền Bắc), tốc độ gốc | 87 s | Bản lưu (v2) |

Thông số: H.264 High, 30 fps, yuv420p. Render CRF 18, sau đó nén lại CRF 21 (video > 90 s) để nhẹ khi push; AAC 48 kHz 192 kbps; −14 LUFS; `+faststart`. Ảnh bìa: `frames/cover.jpg` (giây thứ 1).

## v2 (02.12.2026) — sửa hook theo feedback của Long
- v1: chữ "Intel" ở đầu câu hook bị nuốt (file TTS bắt đầu ngay giữa âm, không có khoảng lặng; tiếng "hit" mở đầu volume 0,55 đè lên chữ đầu).
- v2: lời đọc cảnh 1 đổi thành "Hãng Intel trả tới…" (chữ quan trọng không đứng ở âm tiết đầu tiên), tạo lại giọng cảnh 1 (`source/colab_cell_hookfix.py`); `timing.py` cho cảnh 1 lead 0,40 s; `audio.py` hạ tiếng hit mở đầu xuống 0,30. Hook trên hình giữ nguyên.
- Caption: câu hook in hoa; hashtag mở đầu `#cauchuyenkinhdoanh #business #strategy`.

## Góc kể
Tưởng miếng tem "Intel Inside" là hãng máy tính tự dán → thật ra Intel trả tới một nửa chi phí quảng cáo của hãng máy tính, và chương trình ra đời sau khi Intel thua kiện, không giữ được cái tên "386". Bài học: trong chuỗi giá trị, ai được khách gọi tên, người đó giữ giá.

Hook do Long chốt: "INTEL TRẢ 1 NỬA TIỀN QUẢNG CÁO CHO CÁC HÃNG MÁY TÍNH LÀM GÌ?" + dòng "Chuyện bắt đầu từ năm 1991" (để không bị hiểu là Intel tới giờ vẫn làm y như vậy).

## Kịch bản (10 cảnh) — lời đọc đầy đủ: `source/LoiDoc_Case03_vieneu.txt`
1. Hook: Intel trả tới một nửa tiền quảng cáo cho các hãng máy tính. Để làm gì? (1991)
2. Chip Intel mang tên số 286/386/486; người mua nhớ con số, không nhớ chữ Intel
3. AMD cũng bán chip tên 386; Intel kiện và thua (1991): con số quá chung chung để làm nhãn hiệu
4. Cái tên ai cũng dùng được → Intel cần cái tên không ai lấy được: chữ Intel
5. Dennis Carter (trợ lý của Andy Grove): đi vòng qua hãng lắp máy, để người mua tự đòi chip Intel
6. Cơ chế: in "Intel Inside" trong quảng cáo → Intel trả tới 50% chi phí
7. Hãng máy tính: quảng cáo nửa giá. Intel: có tên trong quảng cáo của cả ngành
8. "Ném tiền qua cửa sổ" → 250 triệu USD ban đầu → hết 1992: 500+ hãng, 70% quảng cáo đủ điều kiện có logo
9. Logo theo lên chính chiếc máy (tem), nằm đó nhiều năm
10. Advertising Age: chương trình quảng cáo hợp tác hiệu quả nhất lịch sử → bài học

## Nguồn đã kiểm chứng
- Intel, lịch sử chương trình Intel Inside (ra mắt 1991; 250 triệu USD ban đầu; hết 1992 hơn 500 OEM, 70% quảng cáo đủ điều kiện có logo; Dennis Carter; câu "money down the drain"; Advertising Age): https://intel.com/content/www/us/en/history/virtual-vault/articles/end-user-marketing-intel-inside.html
- Fast Company (quỹ co-op trả tới một nửa chi phí quảng cáo; quảng cáo phải làm nổi "Intel Inside"; Dell, HP, IBM… tham gia): https://www.fastcompany.com/91393051/intel-history-trump-deal
- Case INSEAD về Intel, 2001 (hoàn tới 50% chi phí quảng cáo OEM): https://www.scribd.com/doc/66906887/Intel
- Encyclopedia of Major Marketing Campaigns qua WARC (quảng cáo Intel Inside đầu tiên 4/1991; câu "money down the drain" nói với Los Angeles Times): https://www.warc.com/en/article/intel-corporation:-intel-inside-campaign-aecf2bece5fd4e91a2cd1e06293bb8df
- Intel kiện AMD về nhãn hiệu (10/1990): https://www.vice.com/en/article/why-intel-couldnt-trademark-numbers-anymore
- Phán quyết "386" quá chung chung (01.03.1991, thẩm phán William Ingram — nguồn thứ cấp, nên lời đọc chỉ nói "năm 1991"): https://www.abortretry.fail/p/intel-inside
- Điều kiện dán tem (Intel mô tả MDF tích luỹ khi licensee dán nhãn logo lên máy — mô tả giai đoạn sau, nên lời đọc không nói tem là điều kiện từ 1991): https://groups.google.com/g/intel.corporate_information/c/TtXj1S5JoIw
- Case gốc: https://strategybreakdowns.com/p/intel-sticker

Đã loại: % doanh thu đưa vào quỹ co-op (nguồn lệch 3% vs 6%); nhận biết thương hiệu châu Âu 24% → 94% (không truy được gốc); "tiếng nhạc Intel vang lên mỗi 5 phút" (không truy được gốc); Compaq/IBM ghét chiến dịch rồi rời mảng PC (thứ cấp, dễ thành nhân quả); "AMD bán rẻ hơn" (chưa có nguồn gốc); doanh thu Intel 5,8 → 20 tỷ USD 1992–1996 (không tách được đóng góp chiến dịch). Không mô phỏng nhạc hiệu 5 nốt của Intel (âm thanh đã đăng ký nhãn hiệu); không vẽ logo Intel (chỉ chữ Inter).

## Giọng đọc
VieNeu-TTS v3 Turbo trên Google Colab (`source/colab_cell.py`), watermark mặc định bật. `voice/mien-nam_Thai-Son/`, `voice/mien-bac_Anh-Khoi/`: 10 file/cảnh, audio gốc chưa tăng tốc.

## Dựng lại
Chép `source/` ra thư mục làm việc, rồi: `./build.sh ../voice/mien-nam_Thai-Son 1.08 out_MienNam.mp4` (miền Bắc: tempo 1.0). Cần font Inter trong `/usr/share/fonts/opentype/inter/`, Python (Pillow, numpy, scipy), ffmpeg. `python3 render.py stills` để xem khung mẫu.

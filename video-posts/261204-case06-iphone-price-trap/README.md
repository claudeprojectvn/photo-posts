# CASE #06 — Bảng giá iPhone có một cái bẫy (Apple × hiệu ứng thỏa hiệp), 2026

Kênh "Câu chuyện Kinh doanh" · làm ngày 04.12.2026 · case thư viện: pb-case-studies #101 ("How Apple makes you spend more", Strategy Breakdowns) — số liệu thay bằng giá iPhone 18 Pro/Pro Max tại Việt Nam.

**Hook (chữ trên hình):** BẢNG GIÁ IPHONE CÓ MỘT CÁI BẪY. BẠN ĐÃ TỪNG DẪM CHƯA?
**Góc kể:** người xem đóng vai người đi mua máy: 18 Pro (+3 triệu lên Pro Max) → bộ nhớ (+6,5 triệu) → bản 2TB đứng đầu bảng làm bản giữa trông vừa phải.
**Bài học:** Người bán giỏi không ép bạn mua đắt. Họ xếp các lựa chọn để bạn tự chọn.

Điều chỉnh từ benchmark + số liệu kênh (04/12): rút còn 58 giây / 7 cảnh; giọng vào ở 0,1 s; banner cố định; ô "ĐANG CHỌN" luôn hiện tổng tiền; cảnh 2 vào thẳng căng thẳng.

## Phiên bản
| File | Giọng | Tempo | Thời lượng |
|---|---|---|---|
| `261204-case06-iphone-price-trap_MienBac.mp4` | Anh Khôi (miền Bắc) | ×1,0 | 58,2 s · CRF 25 (~3 MB) |

## Nguồn đã kiểm chứng
- Giá niêm yết Apple Việt Nam (truy cập 04/12/2026), https://www.apple.com/vn/shop/buy-iphone/iphone-18-pro : iPhone 18 Pro 256GB 38.999.000đ; 18 Pro Max 256GB 41.999.000đ, 512GB 48.499.000đ, 1TB 61.499.000đ, 2TB 80.999.000đ. Màn hình 6,27" / 6,86" (làm tròn 6,3 / 6,9).
- Hiệu ứng thỏa hiệp: Itamar Simonson (1989), "Choice Based on Reasons: The Case of Attraction and Compromise Effects", Journal of Consumer Research 16(2): 158–174.
- Phép tính: +3.000.000đ; +6.500.000đ; tổng +9.500.000đ = 24,4% của 38.999.000đ.

**Đã loại:** "+82% chi vượt", "60% khách sở hữu 3–4 thiết bị" (số thứ cấp, Strategy Breakdowns); "ít người mua bản 2TB" (Apple không công bố); "pin trâu hơn" (chưa kiểm trên trang Apple); khẳng định Apple *cố ý* dẫn dắt (không chứng minh được ý định).

## Dựng lại
`source/`: `render.py`, `audio.py`, `timing.py`, `build.sh`, `tts_scenes.py` (lời đọc cho TTS), `colab_cell.py`, `timing.json`.
`./build.sh ../voice/mien-bac_Anh-Khoi 1.0 out.mp4` rồi nén CRF 25, maxrate 2800k.

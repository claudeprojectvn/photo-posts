# Case #02 — Starbucks × Ngân hàng

Short video dọc 1080×1920 cho kênh "Câu chuyện Kinh doanh" (FB + IG). Dựng ngày 30.11.2026. Case thư viện: pb-case-studies #131 ("Is Starbucks secretly a bank?", Strategy Breakdowns).

| File | Giọng | Độ dài | Ghi chú |
|---|---|---|---|
| `261130-case02-starbucks-bank_MienNam.mp4` | Thái Sơn (miền Nam), ×1,08 | 86 s | **Bản đăng** |
| `261130-case02-starbucks-bank_MienBac.mp4` | Anh Khôi (miền Bắc), tốc độ gốc | 81 s | Bản lưu |

Thông số: H.264 High, 30 fps, yuv420p, CRF 18; AAC 48 kHz 192 kbps; −14 LUFS; `+faststart`. Ảnh bìa: `frames/cover.jpg` (giây thứ 1).

## Góc kể
Tưởng Starbucks sống nhờ cà phê → thật ra họ đang giữ tiền khách nạp trước với lãi suất 0%, và ghi phần không bao giờ được tiêu vào doanh thu. Bài học: biết mình thực sự đang kinh doanh ngành gì.

## Kịch bản (10 cảnh) — lời đọc đầy đủ: `source/LoiDoc_Case02_vieneu.txt`
1. Hook: Starbucks bán cà phê hay đang làm ngân hàng?
2. 36 triệu thành viên Rewards hoạt động 90 ngày (Mỹ); ~59% số tiền thanh toán tại cửa hàng tự vận hành ở Mỹ
3. Twist: họ trả tiền trước — tiền nạp theo quý Q4/25→Q3/26: 2,80 / 3,56 / 2,79 / 3,12 tỷ USD
4. Số tiền đó nằm ở đâu?
5. 27.09.2026: 1,68 tỷ USD tiền nạp sẵn + điểm thưởng chưa dùng
6. Ngân hàng vs Starbucks: lãi / bảo hiểm tiền gửi / rút tiền mặt
7. "Lãi" trả bằng điểm: nạp 50 USD → 25 sao → thêm 1 shot espresso (≤ 1 USD)
8. Breakage FY2025: 222,4 triệu USD ghi thẳng vào doanh thu
9. Cơ chế: tiền vào trước, hàng giao sau, phần không ai dùng thành doanh thu → vốn 0% lãi suất
10. Bài học

## Nguồn đã kiểm chứng
- 10-K FY2025 (breakage 200,4 + 22,0 triệu USD): https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm
- 10-K FY2026 (số dư 1.678,7 triệu USD tại 27.09.2026, giảm 199,7 triệu do bán mảng bán lẻ Trung Quốc): https://www.sec.gov/Archives/edgar/data/0000829224/000082922426000162/sbux-20260927.htm · tổng hợp: https://www.crowdfundedwealth.com/articles/starbucks-stored-value-cards-customer-money-10-k-2026
- 36 triệu thành viên 90 ngày (Q4 FY2026): https://about.starbucks.com/uploads/2026/10/GC007-FY26-Q4-Earnings_Growth-Infographic_Q4-YE-2.pdf
- Tiền nạp theo quý + 59% tender (Digital IR Dashboard Q3 FY2026): https://s203.q4cdn.com/326826266/files/doc_financials/2026/q3/Q3-FY26-Digital-IR-Dashboard.pdf
- Điều khoản thẻ (không FDIC, không lãi, không đổi tiền mặt; hiệu lực 24.07.2023): https://www.starbucks.com/terms/manage-gift-cards/
- Rewards mới từ 10.03.2026 (nạp ≥50 USD = 25 sao; 25 sao = 1 tùy chỉnh đồ uống ≤ 1 USD): https://about.starbucks.com/press/2026/starbucks-unveils-reimagined-loyalty-program-to-deliver-more-meaningful-value-personalization-and-engagement-to-members/ · https://stories.starbucks.ca/stories/2026/starbucks-unveils-reimagined-loyalty-program-to-deliver-more-meaningful-value-personalization-and-engagement-for-members/
- Case gốc: https://strategybreakdowns.com/p/starbucks-bank

Đã loại: "lớn hơn tiền gửi ~86% ngân hàng Mỹ" (chưa truy được FDIC gốc); lãi suất âm −10%/−13% của JP Koning (ước tính); "1.200 cửa hàng nhờ float" (suy diễn nhân quả); SEC từng được yêu cầu điều tra và ngoại lệ California < 10 USD (chưa truy được gốc); "57% doanh số Mỹ" (thay bằng 59% theo dashboard mới hơn).

## Giọng đọc
VieNeu-TTS v3 Turbo trên Google Colab (`source/colab_cell.py`), watermark mặc định bật. `voice/mien-nam_Thai-Son/`, `voice/mien-bac_Anh-Khoi/`: 10 file/cảnh, audio gốc chưa tăng tốc.

## Dựng lại
Đặt `source/*` vào một thư mục → `./build.sh <thư_mục_wav> <tempo> <file_ra.mp4>` (miền Nam 1.08, miền Bắc 1.0). Nhạc nền + SFX tự soạn bằng code (`audio.py`).

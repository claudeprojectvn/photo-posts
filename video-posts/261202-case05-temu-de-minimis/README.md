# CASE #05 — Temu × de minimis, 2025

Kênh "Câu chuyện Kinh doanh" · làm ngày 02.12.2026 · case thư viện: pb-case-studies #18 ("How Temu Hacked US customs to sell you $4 T-Shirts", Strategy Breakdowns)

**Hook (chữ trên hình, Long chốt):** 1 ĐIỀU LUẬT LÀM SỤP ĐỔ CẢ 1 ĐẾ CHẾ TMĐT Ở MỸ NHƯ THẾ NÀO? · dòng phụ "Chuyện xảy ra năm 2025". Giọng đọc "thương mại điện tử", không đọc tắt.
**Góc kể:** mô hình của Temu dựa vào miễn thuế hàng dưới 800 đô; điều luật đổi thì mô hình đổi. Không nói Temu đã sụp: chỉ nêu số liệu (quảng cáo -95%, người dùng/ngày -52%).
**Bài học:** Mô hình dựa vào một điều luật chỉ sống được đến khi điều luật đổi.

## Phiên bản

| File | Giọng | Tempo | Thời lượng | Ghi chú |
|---|---|---|---|---|
| `261202-case05-temu-de-minimis_MienBac.mp4` | Anh Khôi (nam miền Bắc) | ×1,0 | 72,1 s | **Bản đăng** (từ CASE #05 đổi sang giọng nam miền Bắc 35–40 tuổi). CRF 25, ~3,5 MB |

Chưa nghe lại audio: cần kiểm chữ "Một" đầu hook và cách đọc "Tê Mu". Lời đọc viết "Temu" thành "Tê Mu" cho máy đọc.

## Số liệu đã kiểm

| Số liệu | Nguồn |
|---|---|
| Hàng ≤ 800 đô miễn thuế; hết hiệu lực với hàng Trung Quốc 2/5/2025 | CBS News, CNBC (05/2025) |
| Hết với mọi nước 29/8/2025 | EY (30/07/2025), CBS News (29/08/2025) |
| Hơn 1,36 tỷ gói de minimis vào Mỹ năm 2024 | Reuters, theo Nhà Trắng (07/2025) |
| Chi quảng cáo Temu tại Mỹ -95% so với cùng kỳ (tháng 5/2025); người dùng/ngày -52% so với tháng 3 | Sensor Tower, qua CNBC |
| Hạng ứng dụng trung bình tháng 5/2025: 132, một năm trước top 3 | Sensor Tower, qua CNBC |
| Temu ngừng gửi hàng thẳng từ Trung Quốc sang Mỹ, chuyển sang kho trong nước | CBS News, CNBC (05/2025) |
| VN: từ 18/2/2025 hàng nhập < 1 triệu đồng qua chuyển phát nhanh không còn miễn VAT | Quyết định 01/2025/QĐ-TTg (Hà Tĩnh gov, DTiNews, Người Quan Sát) |
| VN: trước đó ~4–5 triệu đơn nhỏ/ngày từ Trung Quốc về VN | Cơ quan chức năng, qua VOV/Báo Lào Cai |

Đã loại: "Temu dựng kho Mỹ trước khi luật đổi" (chỉ có trong bài gốc), "áo thun 4 đô", "88 chiếc Boeing 777/ngày" (không kiểm được). Không dùng chuyện Temu tạm dừng ở VN vì chưa rõ tình trạng hiện tại. Thuế nhập khẩu hàng < 1 triệu đồng ở VN: nguồn VCCI nói vẫn miễn; không có dữ liệu cập nhật 2026 nên video chỉ nói VAT.

## Kịch bản 10 cảnh

Xem `261202-case05-temu-de-minimis_transcript.txt` (lời đọc, chữ số) và `source/tts_scenes.py` (lời đọc cho máy). Hình: `frames/strip.png`.

## Dựng lại

`source/` chép từ CASE #04. Giọng: chạy `source/colab_cell.py` trên Colab (VieNeu-TTS, voice "Anh Khôi") → `./build.sh <thư_mục_wav> 1.0 out.mp4`.

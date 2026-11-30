# Case #01 — Microsoft "cứu" Apple năm 1997

Short video dọc 1080×1920 cho kênh faceless FB (giọng Việt, phong cách nghiêm túc). Dựng ngày 30.11.2026.

| File | Giọng | Độ dài | Ghi chú |
|---|---|---|---|
| `261130-case01-microsoft-apple_MienNam.mp4` | Thái Sơn (miền Nam), tốc độ ×1,08 | 89 s | **Bản đăng thử** |
| `261130-case01-microsoft-apple_MienBac.mp4` | Anh Khôi (miền Bắc), tốc độ gốc | 82 s | Bản lưu |

Nhãn series trên video: "CASE #01" (đổi từ "CASE FILE #01" ngày 30.11.2026; bản đã hẹn giờ đăng trên FB/IG vẫn mang nhãn cũ).

Thông số xuất: H.264 High, 30 fps, yuv420p, AAC 48 kHz 192 kbps, loudness −14 LUFS, `+faststart`.

## Hook
"Microsoft dùng 150 triệu đô cứu Apple năm 1997 như thế nào?" — tên hai hãng là khối chữ âm bản (không dùng logo), mũi tên đỏ "$150 TRIỆU". Chọn ảnh bìa ở khoảng giây thứ 1.

## Kịch bản (10 cảnh)
Lời đọc đầy đủ: `source/LoiDoc_Case01_vieneu.txt`.
1. Hook — 150 triệu đô, đối thủ lớn nhất, "như thế nào?"
2. Apple lỗ 1,04 tỷ USD (năm TC 1997); "90 ngày tới lúc vỡ nợ" — lời Jobs kể lại
3. Twist: Apple còn hơn 1 tỷ tiền mặt → 150 triệu < 1/6 → tiền không phải thứ cứu Apple
4. "Những dòng điều khoản không ai đọc"
5. Vụ kiện QuickTime vs lời dọa ngừng Office cho Mac
6. Mất Office = điểm yếu chết người của Mac
7. Microsoft cũng sợ: rủi ro độc quyền
8. Thỏa thuận 06.08.1997: bỏ kiện, IE mặc định, Office ≥ 5 năm, cấp phép chéo; 150 triệu = cổ phiếu không quyền biểu quyết
9. Macworld Boston: Gates trên màn hình lớn, khán giả la ó, câu nói của Jobs
10. Apple lãi 309 triệu USD năm sau → bài học đàm phán

## Nguồn đã kiểm chứng
- Thông cáo Microsoft 06.08.1997 (các điều khoản): https://news.microsoft.com/1997/08/06/microsoft-and-apple-affirm-commitment-to-build-next-generation-software-for-macintosh/
- Vụ QuickTime & lời dọa bỏ Office (hồ sơ US v. Microsoft): https://en.wikipedia.org/wiki/San_Francisco_Canyon_Company
- Tiền mặt Apple ~1 tỷ (TidBITS 08/1997): https://tidbits.com/1997/08/11/microsoft-is-jobs-1/ · ~1,2 tỷ (Cult of Mac): https://www.cultofmac.com/apple-history/microsoft-investment-saves-apple
- Lỗ 1,04 tỷ / lãi 309 triệu / "90 ngày" (NBC, trích Isaacson): https://www.nbcnews.com/news/amp/wbna45095399
- Động cơ chống độc quyền (Computer History Museum): https://www.computerhistory.org/tdih/august/6/
- Gates trên màn hình, khán giả la ó: https://www.neowin.net/news/a-quick-look-back-at-when-microsoft-invested-150-million-in-apple-46-years-ago-today/
- Case gốc trong thư viện: Strategy Breakdowns — https://strategybreakdowns.com/p/how-microsoft-saved-apple

Đã loại vì là ước tính/không truy được gốc: khoản dàn xếp "500 triệu–2 tỷ", thị phần 95%, khoản bán cổ phần ~550 triệu, câu Gates hối hận.

## Giọng đọc
VieNeu-TTS v3 Turbo (code + model Apache-2.0; model card cho phép dùng audio trong nội dung thương mại/kiếm tiền). Chạy trên Google Colab vì máy dựng không truy cập được Hugging Face.
- `voice/mien-nam_Thai-Son/`, `voice/mien-bac_Anh-Khoi/`, `voice/mien-bac_Minh-Duc/` — 10 file/cảnh, audio gốc (chưa tăng tốc)
- `voice/samples/` — câu mở đầu đọc bằng 6 giọng khác

## Dựng lại
Trong `source/`: `build.sh` (dựng trọn một bản giọng), `render.py` (hình + phụ đề, mỗi cảnh một file), `audio.py` (nhạc nền + SFX tự soạn, không dùng nhạc bên thứ ba), `timing.py` (khớp độ dài cảnh/phụ đề theo giọng). Đặt 10 file giọng vào `voice/` cạnh script → `python3 timing.py && python3 render.py all && python3 audio.py` → ghép (concat) và trộn nhạc ducking dưới giọng, loudnorm −14 LUFS.

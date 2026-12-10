# CASE #08 — Airbnb chụp ảnh căn hộ (2009–2011)

pb-case-studies #24. Giọng nam miền Bắc "Anh Khôi" ×1,0 (VieNeu-TTS, Colab). Dựng ngày 10/12/2026.

## Kịch bản 10 cảnh
Xem `source/render.py` (SCENES) và `source/tts_scenes.py` (lời đọc phiên âm cho TTS).

## Nguồn đã kiểm chứng
- 200 → 400 USD/tuần, 8 tháng không tăng, Paul Graham gợi ý thuê máy ảnh: First Round Review (Gebbia), https://review.firstround.com/how-design-thinking-transformed-airbnb-from-failing-startup-to-billion-dollar-business.md ; Vator (200 USD/tuần, Gebbia nói ảnh "camera phone / Craigslist-quality").
- Hai nhà sáng lập tự đi chụp ở New York: Paul Graham "The Airbnbs" https://paulgraham.com/airbnbs.html ; TechCrunch https://techcrunch.com/?p=901918
- Chương trình ảnh 2011 (hơn 1000 nhiếp ảnh gia, miễn phí, đặt nhiều gấp 2,5 lần): The Next Web 06/10/2011 https://thenextweb.com/apps/2011/10/06/airbnb-launches-its-photography-program-with-13000-verified-properties/ — số do Airbnb công bố.

## Số liệu đã loại
- "24 căn hộ" (thư viện): không truy được nguồn gốc.
- 2.000 nhiếp ảnh gia / 35.000 căn (2012, thư viện): chưa kiểm chứng; dùng số 2011.
- "1.025 USD/tháng": số công ty công bố, không đưa vào video.
- Mốc 200 → 400 USD là mẫu rất nhỏ; video nói rõ "con số nhỏ".

## Dựng lại
`source/build.sh <thư_mục_wav> 1.0 <ra.mp4>` rồi `python3 thumbhook.py case08 <ra.mp4> <D cảnh 1 từ timing.json> <thư mục ra>`.

## Bản giọng v2 (10/12/2026)
Lời đọc chia thành cụm ngắn (`source/tts_scenes.py`, PHRASES), mỗi cụm tạo giọng riêng rồi nối bằng khoảng lặng 0,15–0,6 s (`source/colab_cell.py`). Bản v1 (đọc nguyên câu) bị đều giọng nên bỏ.

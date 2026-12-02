# Đăng tự động FB / IG / YouTube bằng API

Luồng: skill tạo video → lưu `video-posts/<tập>/` → thêm 1 mục vào `queue.json` → GitHub Actions (`publish.yml`, chạy mỗi 30 phút) đăng các mục đã đến giờ → ghi kết quả lại `queue.json`. TikTok + Substack đi qua Buffer.

Mục mẫu trong `items`:
```json
{"id":"case05","video":"video-posts/261203-case05-xxx/xxx_MienNam.mp4",
 "caption_file":"video-posts/261203-case05-xxx/caption.txt",
 "yt_title":"Tiêu đề Shorts #Shorts","publish_at":"2026-12-03T20:00:00+07:00",
 "targets":["facebook","instagram","youtube"],"status":"scheduled"}
```

## Secrets cần thêm (Settings → Secrets and variables → Actions)
| Secret | Lấy từ đâu |
|---|---|
| FB_PAGE_ID, FB_PAGE_TOKEN | Meta app (Development mode), Page access token dài hạn của Page |
| IG_USER_ID, IG_TOKEN | Cùng Meta app; IG Professional nối với Page |
| YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN | Google Cloud project, OAuth Desktop client, scope youtube.upload |

Lưu ý: repo phải public để Meta tải được video qua raw.githubusercontent.com. Refresh token YouTube hết hạn sau 7 ngày nếu OAuth consent ở trạng thái Testing → chuyển "In production" trước khi tạo token. Token IG/FB dài hạn ~60 ngày, cần gia hạn.

> **Ghi chú (02/12/2026):** YouTube Shorts tạm dừng. Mặc định `targets` chỉ gồm facebook + instagram. Khi nào bật lại YouTube: thêm 3 secret YT_* và đặt `"targets": ["facebook","instagram","youtube"]` cho từng bài.

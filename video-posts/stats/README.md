# Số liệu kênh "Câu chuyện Kinh doanh"

Dashboard: https://claude.ai/artifact/56sadERk9qjKJTzad72WGR (slug `213671c1-8ee0-4b65-bada-458c5231445a`)

Luồng cập nhật mỗi sáng (scheduled task của Claude, ~07:10 GMT+7):
1. Dispatch workflow `collect-stats.yml` → `scripts/collect_stats.py` đọc FB/IG qua Graph API (chỉ đọc) → `stats/meta/YYYY-MM-DD.json`, `stats/meta/latest.json`.
2. Buffer `list_posts` (YouTube + TikTok, `includeMetrics: true`) → lưu `/tmp/buffer.json`.
3. `scripts/stats_merge.py --buffer /tmp/buffer.json` → `stats/daily/YYYY-MM-DD.json` (snapshot ngày, có cảnh báo hàng đợi trễ).
4. `scripts/stats_history.py` → `stats/history.json` (mọi ngày, bảng dài, cột `kind` = post|channel|case|alert).
5. Upload `history.json` lên dashboard (upload_asset) rồi trỏ dataset `datasets/history` vào file mới.

Tập được gắn vào bài bằng tên công ty ở cột "Công ty" trong `video-posts/INDEX.md` → tập mới tự có mặt, không cần sửa code.

Token: secret `META_USER_TOKEN` (token user dài hạn của app CCKD Publisher, có `read_insights` + `instagram_manage_insights`, tạo 04/12/2026); script đổi ra page token khi chạy. Không có secret này thì quay về FB_PAGE_TOKEN/IG_TOKEN (không có lượt xem). Lượt xem FB = fb_reels_total_plays (gồm xem lại). Buffer không trả follower YouTube/TikTok.

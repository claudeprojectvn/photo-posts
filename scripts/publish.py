#!/usr/bin/env python3
"""Đăng video dọc lên Facebook Reels, Instagram Reels, YouTube Shorts bằng API chính thức.
Chạy trong GitHub Actions (secrets lấy từ biến môi trường). TikTok + Substack đi qua Buffer, không nằm ở đây.

Dùng: publish.py --queue video-posts/queue.json [--dry-run]
"""
import argparse, json, os, sys, time, datetime as dt
import urllib.request, urllib.parse, urllib.error

GRAPH = "https://graph.facebook.com/v25.0"
RAW = "https://raw.githubusercontent.com/{repo}/{branch}/{path}"


def http(method, url, data=None, headers=None, form=False, timeout=120):
    headers = dict(headers or {})
    body = None
    if data is not None:
        if form:
            body = urllib.parse.urlencode(data).encode()
            headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
        elif isinstance(data, (bytes, bytearray)):
            body = data
        else:
            body = json.dumps(data).encode()
            headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw[:1] in b"{[" else raw), r.headers
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw), e.headers
        except Exception:
            return e.code, raw, e.headers


def need(*names):
    miss = [n for n in names if not os.environ.get(n)]
    if miss:
        raise RuntimeError("Thiếu secret: " + ", ".join(miss))
    return [os.environ[n] for n in names]


# ---------- Facebook Reels (Page) ----------
def fb_set_thumbnail(vid, token, cover_path):
    """Đặt ảnh bìa riêng cho reel FB (POST /{video_id}/thumbnails, is_preferred). Lỗi không làm hỏng lượt đăng."""
    import uuid
    b = uuid.uuid4().hex
    img = open(cover_path, "rb").read()
    parts = [
        f"--{b}\r\nContent-Disposition: form-data; name=\"access_token\"\r\n\r\n{token}\r\n".encode(),
        f"--{b}\r\nContent-Disposition: form-data; name=\"is_preferred\"\r\n\r\ntrue\r\n".encode(),
        f"--{b}\r\nContent-Disposition: form-data; name=\"source\"; filename=\"cover.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode(),
        img, f"\r\n--{b}--\r\n".encode()]
    for _ in range(6):  # video có thể chưa xử lý xong
        s, r, _ = http("POST", f"{GRAPH}/{vid}/thumbnails", b"".join(parts),
                       headers={"Content-Type": f"multipart/form-data; boundary={b}"})
        if s == 200:
            return True
        time.sleep(20)
    print(f"  cảnh báo: FB thumbnail chưa đặt được: {s} {r}", file=sys.stderr)
    return False


def post_facebook(video_url, caption, cover_path=None, schedule_ts=None):
    page_id, token = need("FB_PAGE_ID", "FB_PAGE_TOKEN")
    s, r, _ = http("POST", f"{GRAPH}/{page_id}/video_reels",
                   {"upload_phase": "start", "access_token": token}, form=True)
    if s != 200:
        raise RuntimeError(f"FB start: {s} {r}")
    vid = r["video_id"]
    # Meta tải video từ URL công khai
    s, r, _ = http("POST", f"https://rupload.facebook.com/video-upload/v25.0/{vid}",
                   headers={"Authorization": f"OAuth {token}", "file_url": video_url})
    if s != 200:
        raise RuntimeError(f"FB upload: {s} {r}")
    s, r, _ = http("POST", f"{GRAPH}/{page_id}/video_reels",
                   dict({"upload_phase": "finish", "video_id": vid,
                         "video_state": "SCHEDULED" if schedule_ts else "PUBLISHED",
                         "description": caption, "access_token": token},
                        **({"scheduled_publish_time": str(schedule_ts)} if schedule_ts else {})), form=True)
    if s != 200:
        raise RuntimeError(f"FB finish: {s} {r}")
    if cover_path:
        ok = fb_set_thumbnail(vid, token, cover_path)
        print(f"  facebook cover: {'OK' if ok else 'không đặt được (giữ ảnh FB tự chọn)'}")
    return vid


# ---------- Instagram Reels ----------
def post_instagram(video_url, caption, cover_url=None):
    ig_id, token = need("IG_USER_ID", "IG_TOKEN")
    params = {"media_type": "REELS", "video_url": video_url, "caption": caption,
              "share_to_feed": "true", "is_ai_generated": "true", "access_token": token}
    if cover_url:
        params["cover_url"] = cover_url  # ảnh bìa riêng (JPEG); IG bỏ qua thumb_offset khi có cover_url
    s, r, _ = http("POST", f"{GRAPH}/{ig_id}/media", params, form=True)
    if s != 200:
        raise RuntimeError(f"IG container: {s} {r}")
    cid = r["id"]
    for _ in range(40):  # tối đa ~10 phút
        time.sleep(15)
        s, r, _ = http("GET", f"{GRAPH}/{cid}?fields=status_code&access_token={token}")
        code = r.get("status_code") if isinstance(r, dict) else None
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"IG container {code}: {r}")
    else:
        raise RuntimeError("IG: hết thời gian chờ xử lý video")
    s, r, _ = http("POST", f"{GRAPH}/{ig_id}/media_publish",
                   {"creation_id": cid, "access_token": token}, form=True)
    if s != 200:
        raise RuntimeError(f"IG publish: {s} {r}")
    return r["id"]


# ---------- YouTube Shorts ----------
def yt_access_token():
    cid, secret, refresh = need("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    s, r, _ = http("POST", "https://oauth2.googleapis.com/token",
                   {"client_id": cid, "client_secret": secret,
                    "refresh_token": refresh, "grant_type": "refresh_token"}, form=True)
    if s != 200:
        raise RuntimeError(f"YT token: {s} {r} (refresh token hết hạn? xem README-publish.md)")
    return r["access_token"]


def post_youtube(video_path, title, description, tags):
    at = yt_access_token()
    meta = {"snippet": {"title": title[:100], "description": description, "tags": tags,
                        "categoryId": "27", "defaultLanguage": "vi"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    size = os.path.getsize(video_path)
    s, r, h = http("POST",
                   "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                   meta, headers={"Authorization": f"Bearer {at}",
                                  "X-Upload-Content-Length": str(size),
                                  "X-Upload-Content-Type": "video/mp4"})
    if s != 200:
        raise RuntimeError(f"YT init: {s} {r}")
    loc = h["Location"]
    with open(video_path, "rb") as f:
        data = f.read()
    s, r, _ = http("PUT", loc, data, headers={"Content-Type": "video/mp4"}, timeout=600)
    if s not in (200, 201):
        raise RuntimeError(f"YT upload: {s} {r}")
    return r["id"]


def check_secrets():
    """Dry-run: báo secret nào có/thiếu (không in giá trị) và thử gọi Graph API chỉ-đọc."""
    for n in ["FB_PAGE_ID", "FB_PAGE_TOKEN", "IG_USER_ID", "IG_TOKEN"]:
        print(f"secret {n}: {'CÓ' if os.environ.get(n) else 'THIẾU'}")
    for label, uid, tok in [("facebook", "FB_PAGE_ID", "FB_PAGE_TOKEN"), ("instagram", "IG_USER_ID", "IG_TOKEN")]:
        if os.environ.get(uid) and os.environ.get(tok):
            try:
                s, r, _ = http("GET", f"{GRAPH}/{os.environ[uid]}?fields=id,name,username&access_token={os.environ[tok]}")
                ok = isinstance(r, dict) and "id" in r
                print(f"check {label}: {'OK' if ok else 'LỖI'} (HTTP {s}) {'' if ok else str(r)[:200]}")
            except Exception as e:
                print(f"check {label}: LỖI {str(e)[:200]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    repo = os.environ.get("GITHUB_REPOSITORY", "claudeprojectvn/photo-posts")
    branch = os.environ.get("PUBLISH_BRANCH", "main")
    root = os.path.dirname(os.path.dirname(os.path.abspath(a.queue)))
    q = json.load(open(a.queue, encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc)
    failed = False
    if a.dry_run:
        check_secrets()
    for item in q["items"]:
        if item.get("status") != "scheduled":
            continue
        due = dt.datetime.fromisoformat(item["publish_at"])
        native = bool(item.get("fb_native_schedule")) and (due - now) > dt.timedelta(minutes=11)
        if due > now and not native:
            continue
        vpath = os.path.join(root, item["video"])
        caption = open(os.path.join(root, item["caption_file"]), encoding="utf-8").read().strip()
        url = RAW.format(repo=repo, branch=branch, path=urllib.parse.quote(item["video"]))
        cover = item.get("cover")
        cover_path = os.path.join(root, cover) if cover else None
        cover_url = RAW.format(repo=repo, branch=branch, path=urllib.parse.quote(cover)) if cover else None
        if cover_path and not os.path.exists(cover_path):
            print(f"  cảnh báo: không thấy ảnh bìa {cover}", file=sys.stderr); cover_path = cover_url = None
        print(f"== {item['id']} ({item['video']}) due {item['publish_at']}")
        if a.dry_run:
            print("dry-run:", url, "| cover:", cover_url, "|", caption[:80])
            continue
        res = item.setdefault("results", {})
        for plat in item.get("targets", ["facebook", "instagram"]):
            if plat in res:  # đã đăng nền tảng này rồi → không đăng lại
                continue
            try:
                if plat == "facebook":
                    res[plat] = post_facebook(url, caption, cover_path, int(due.timestamp()) if native else None)
                elif plat == "instagram":
                    res[plat] = post_instagram(url, caption, cover_url)
                elif plat == "youtube":
                    tags = [w.lstrip("#") for w in caption.split() if w.startswith("#")][:15]
                    res[plat] = post_youtube(vpath, item["yt_title"], caption, tags)
                print(f"  OK {plat}: {res[plat]}")
            except Exception as e:  # lỗi 1 nền tảng không chặn nền tảng khác
                failed = True
                item.setdefault("errors", {})[plat] = str(e)[:500]
                print(f"  LỖI {plat}: {e}", file=sys.stderr)
        if all(p in res for p in item.get("targets", ["facebook", "instagram"])):
            item["status"] = "posted"
            item.pop("errors", None)
    json.dump(q, open(a.queue, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

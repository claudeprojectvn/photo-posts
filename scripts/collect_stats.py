#!/usr/bin/env python3
"""Thu số liệu Facebook Reels + Instagram Reels của kênh "Câu chuyện Kinh doanh" qua Graph API.
Chạy trong GitHub Actions (dùng cùng secrets với publish.py). Chỉ ĐỌC, không đăng gì.

Ghi: video-posts/stats/meta/YYYY-MM-DD.json và video-posts/stats/meta/latest.json
Mỗi bài được gắn mã tập (case01…) bằng cách dò tên công ty trong cột "Công ty" của INDEX.md.
"""
import json, os, re, sys, datetime as dt
import urllib.request, urllib.parse, urllib.error

GRAPH = "https://graph.facebook.com/v25.0"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VN = dt.timezone(dt.timedelta(hours=7))


def get(path, token, **params):
    params["access_token"] = token
    url = f"{GRAPH}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get("error", {})
            return {"_error": f"{e.code} {err.get('type','')} {err.get('code','')}: {err.get('message','')[:200]}"}
        except Exception:
            return {"_error": f"HTTP {e.code}"}
    except Exception as e:
        return {"_error": str(e)[:200]}


def load_cases():
    """Đọc bảng 'Đã làm' trong INDEX.md → [(case_id, label, [công ty viết hoa])]."""
    cases = []
    txt = open(os.path.join(ROOT, "video-posts", "INDEX.md"), encoding="utf-8").read()
    for line in txt.splitlines():
        m = re.match(r"\|\s*CASE #(\d+)\s*\|[^|]*\|[^|]*\|([^|]+)\|", line)
        if m:
            comps = [c.strip().upper() for c in m.group(2).split(",") if c.strip()]
            cases.append((f"case{int(m.group(1)):02d}", f"CASE #{int(m.group(1)):02d}", comps))
    return cases


def match_case(text, cases):
    t = (text or "").upper()
    best, score = None, 0
    for cid, _, comps in cases:
        s = sum(2 if i == 0 else 1 for i, c in enumerate(comps) if c and c in t)
        if s > score:
            best, score = cid, s
    return best


def flat_insights(resp):
    out = {}
    for m in resp.get("data", []) if isinstance(resp, dict) else []:
        vals = m.get("values") or []
        v = vals[0].get("value") if vals else m.get("total_value", {}).get("value")
        out[m.get("name")] = v
    return out


def page_token(pid):
    """Ưu tiên token user dài hạn có quyền insights (META_USER_TOKEN) → đổi ra page token; không có thì dùng FB_PAGE_TOKEN."""
    ut = os.environ.get("META_USER_TOKEN")
    if ut:
        r = get(pid, ut, fields="access_token")
        if isinstance(r, dict) and r.get("access_token"):
            return r["access_token"], "META_USER_TOKEN"
    return os.environ.get("FB_PAGE_TOKEN"), "FB_PAGE_TOKEN"


def facebook(cases):
    pid = os.environ.get("FB_PAGE_ID")
    tok, src = page_token(pid) if pid else (None, None)
    if not (pid and tok):
        return {"error": "thiếu secret FB"}
    print("FB token:", src)
    res = {"page": get(pid, tok, fields="id,name,followers_count,fan_count"), "posts": []}
    reels = get(f"{pid}/video_reels", tok, fields="id,description,created_time,length,permalink_url,post_id", limit=50)
    if "_error" in reels:
        res["error"] = reels["_error"]
        return res
    for v in reels.get("data", []):
        ins = get(f"{v['id']}/video_insights", tok)
        metrics = flat_insights(ins)
        eng = get(v["id"], tok, fields="likes.summary(true).limit(0),comments.summary(true).limit(0)")
        res["posts"].append({
            "id": v["id"], "created_time": v.get("created_time"),
            "caption": (v.get("description") or "")[:160],
            "url": ("https://www.facebook.com" + v["permalink_url"]) if str(v.get("permalink_url", "")).startswith("/") else v.get("permalink_url"),
            "length_s": v.get("length"), "case": match_case(v.get("description"), cases),
            "insights": metrics, "insights_error": ins.get("_error"),
            "likes": (eng.get("likes") or {}).get("summary", {}).get("total_count"),
            "comments": (eng.get("comments") or {}).get("summary", {}).get("total_count"),
        })
    return res


def instagram(cases):
    uid, tok = os.environ.get("IG_USER_ID"), os.environ.get("META_USER_TOKEN") or os.environ.get("IG_TOKEN")
    print("IG token:", "META_USER_TOKEN" if os.environ.get("META_USER_TOKEN") else "IG_TOKEN")
    if not (uid and tok):
        return {"error": "thiếu secret IG"}
    res = {"account": get(uid, tok, fields="id,username,followers_count,media_count"), "posts": []}
    media = get(f"{uid}/media", tok, fields="id,caption,media_product_type,timestamp,permalink,like_count,comments_count", limit=50)
    if "_error" in media:
        res["error"] = media["_error"]
        return res
    for m in media.get("data", []):
        ins = get(f"{m['id']}/insights", tok,
                  metric="views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time")
        res["posts"].append({
            "id": m["id"], "created_time": m.get("timestamp"), "type": m.get("media_product_type"),
            "caption": (m.get("caption") or "")[:160], "url": m.get("permalink"),
            "case": match_case(m.get("caption"), cases),
            "likes": m.get("like_count"), "comments": m.get("comments_count"),
            "insights": flat_insights(ins), "insights_error": ins.get("_error"),
        })
    return res


def main():
    cases = load_cases()
    now = dt.datetime.now(VN)
    out = {"collected_at": now.isoformat(timespec="seconds"), "facebook": facebook(cases), "instagram": instagram(cases)}
    d = os.path.join(ROOT, "video-posts", "stats", "meta")
    os.makedirs(d, exist_ok=True)
    for name in (now.strftime("%Y-%m-%d") + ".json", "latest.json"):
        json.dump(out, open(os.path.join(d, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fb, ig = out["facebook"], out["instagram"]
    print("FB:", fb.get("error") or f"{len(fb.get('posts', []))} reels")
    print("IG:", ig.get("error") or f"{len(ig.get('posts', []))} media")
    for p in fb.get("posts", []) + ig.get("posts", []):
        if p.get("insights_error"):
            print("  insights lỗi", p["id"], p["insights_error"])


if __name__ == "__main__":
    main()

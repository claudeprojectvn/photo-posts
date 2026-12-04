#!/usr/bin/env python3
"""Gộp số liệu FB/IG (meta/latest.json từ collect_stats.py) + YouTube/TikTok (kết quả Buffer list_posts
includeMetrics=true, lưu thành JSON) thành 1 snapshot ngày: video-posts/stats/daily/YYYY-MM-DD.json.
Snapshot này là thứ được ghi vào db của dashboard (doc snapshots/YYYY-MM-DD).

Dùng: stats_merge.py --buffer /tmp/buffer.json [--meta video-posts/stats/meta/latest.json] [--date YYYY-MM-DD]
"""
import argparse, json, os, re, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from collect_stats import load_cases, match_case  # noqa: E402

VN = dt.timezone(dt.timedelta(hours=7))
BUFFER_CHANNELS = {"youtube": "https://www.youtube.com/@cauchuyenkinhdoanhvn/shorts",
                   "tiktok": "https://www.tiktok.com/@cauchuyenkinhdoanhvn"}


def iso_vn(s):
    if not s:
        return None
    s = s.replace("Z", "+00:00")
    if re.search(r"[+-]\d{4}$", s):
        s = s[:-2] + ":" + s[-2:]
    return dt.datetime.fromisoformat(s).astimezone(VN).isoformat(timespec="minutes")


def num(v):
    return v if isinstance(v, (int, float)) else None


def index_titles():
    rows = {}
    txt = open(os.path.join(ROOT, "video-posts", "INDEX.md"), encoding="utf-8").read()
    for line in txt.splitlines():
        m = re.match(r"\|\s*CASE #(\d+)\s*\|\s*([^|]+)\|\s*`?([^|`]+)`?\s*\|([^|]+)\|([^|]+)\|", line)
        if m:
            cid = f"case{int(m.group(1)):02d}"
            rows[cid] = {"case": cid, "label": f"CASE #{int(m.group(1)):02d}", "made": m.group(2).strip(),
                         "folder": m.group(3).strip(), "companies": m.group(4).strip()}
    for cid, r in rows.items():
        cap = os.path.join(ROOT, "video-posts", r["folder"], "caption.txt")
        if not os.path.exists(cap):
            cands = [f for f in os.listdir(os.path.join(ROOT, "video-posts", r["folder"])) if f.endswith("caption.txt")]
            cap = os.path.join(ROOT, "video-posts", r["folder"], cands[0]) if cands else None
        lines = [l.strip() for l in open(cap, encoding="utf-8").read().splitlines()] if cap else []
        r["hook"] = next((l for l in lines if l and not l.startswith(("=", "#", "-")) and len(l) > 15), "")[:140]
        r.pop("folder")
    return rows


def meta_rows(meta):
    rows = []
    for p in meta.get("facebook", {}).get("posts", []):
        i = p.get("insights") or {}
        rows.append({"platform": "facebook", "case": p.get("case"), "post_id": p["id"],
                     "published_at": iso_vn(p.get("created_time")), "url": p.get("url"),
                     "views": num(i.get("fb_reels_total_plays") or i.get("blue_reels_play_count")),
                     "reach": num(i.get("post_impressions_unique")),
                     "likes": num(p.get("likes")), "comments": num(p.get("comments")),
                     "shares": num((i.get("post_video_social_actions") or {}).get("SHARE", 0)) if i else None, "saves": None,
                     "ret3": num((i.get("post_video_retention_graph") or {}).get("3")),
                     "avg_watch_s": (i["post_video_avg_time_watched"] / 1000) if num(i.get("post_video_avg_time_watched")) else None,
                     "watch_min": (i["post_video_view_time"] / 60000) if num(i.get("post_video_view_time")) else None,
                     "metrics_note": "thiếu quyền read_insights" if p.get("insights_error") else None})
    for p in meta.get("instagram", {}).get("posts", []):
        i = p.get("insights") or {}
        rows.append({"platform": "instagram", "case": p.get("case"), "post_id": p["id"],
                     "published_at": iso_vn(p.get("created_time")), "url": p.get("url"),
                     "views": num(i.get("views")), "reach": num(i.get("reach")),
                     "likes": num(p.get("likes")), "comments": num(p.get("comments")),
                     "shares": num(i.get("shares")), "saves": num(i.get("saved")), "ret3": None,
                     "avg_watch_s": (i["ig_reels_avg_watch_time"] / 1000) if num(i.get("ig_reels_avg_watch_time")) else None,
                     "watch_min": (i["ig_reels_video_view_total_time"] / 60000) if num(i.get("ig_reels_video_view_total_time")) else None,
                     "metrics_note": "thiếu quyền instagram_manage_insights" if p.get("insights_error") else None})
    return rows


def buffer_schedule(buf, cases):
    nodes = buf.get("edges", buf) if isinstance(buf, dict) else buf
    out = []
    for n in [x.get("node", x) for x in nodes]:
        if n.get("status") == "scheduled" and n.get("channelService") in BUFFER_CHANNELS:
            out.append({"case": match_case(n.get("text"), cases), "platform": n["channelService"],
                        "due": iso_vn(n.get("dueAt")), "via": "Buffer"})
    return out


def queue_schedule(cases):
    out = []
    q = json.load(open(os.path.join(ROOT, "video-posts", "queue.json"), encoding="utf-8"))
    for it in q.get("items", []):
        if it.get("status") != "scheduled":
            continue
        m = re.match(r"case(\d+)", it["id"])
        for p in it.get("targets", []):
            if p not in (it.get("results") or {}):
                out.append({"case": f"case{int(m.group(1)):02d}" if m else None, "platform": p,
                            "due": iso_vn(it["publish_at"]), "via": "API (GitHub)"})
    return out


def buffer_rows(buf, cases):
    lp = os.path.join(ROOT, "video-posts", "stats", "links.json")
    links = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    nodes = buf.get("edges", buf) if isinstance(buf, dict) else buf
    nodes = [n.get("node", n) for n in nodes]
    rows = []
    for n in nodes:
        plat = n.get("channelService")
        if plat not in BUFFER_CHANNELS or n.get("status") != "sent":
            continue
        m = {x["type"]: x.get("value") for x in n.get("metrics") or []}
        rows.append({"platform": plat, "case": match_case(n.get("text"), cases), "post_id": n["id"],
                     "published_at": iso_vn(n.get("sentAt") or n.get("dueAt")),
                     "url": n.get("externalLink") or links.get(n["id"]) or BUFFER_CHANNELS[plat],
                     "views": num(m.get("views")), "reach": num(m.get("reach")),
                     "likes": num(m.get("reactions")), "comments": num(m.get("comments")),
                     "shares": num(m.get("shares")), "saves": None, "ret3": None,
                     "avg_watch_s": num(m.get("averageTimeWatched")), "watch_min": num(m.get("totalTimeWatched")),
                     "metrics_at": iso_vn(n.get("metricsUpdatedAt")), "metrics_note": None})
    return rows


def queue_alerts(now):
    out = []
    q = json.load(open(os.path.join(ROOT, "video-posts", "queue.json"), encoding="utf-8"))
    for it in q.get("items", []):
        due = dt.datetime.fromisoformat(it["publish_at"])
        if it.get("status") == "scheduled" and due < now - dt.timedelta(hours=1):
            out.append(f"{it['id'].upper().replace('CASE','CASE #')}: hẹn {', '.join(it.get('targets', []))} lúc "
                       f"{due.astimezone(VN):%H:%M %d/%m} nhưng hàng đợi GitHub chưa đăng")
        for p, e in (it.get("errors") or {}).items():
            out.append(f"{it['id']}: lỗi đăng {p}: {e[:120]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--buffer", required=True)
    ap.add_argument("--meta", default=os.path.join(ROOT, "video-posts", "stats", "meta", "latest.json"))
    ap.add_argument("--date")
    a = ap.parse_args()
    now = dt.datetime.now(VN)
    date = a.date or now.strftime("%Y-%m-%d")
    cases = load_cases()
    meta = json.load(open(a.meta, encoding="utf-8"))
    buf = json.load(open(a.buffer, encoding="utf-8"))
    rows = meta_rows(meta) + buffer_rows(buf, cases)
    rows.sort(key=lambda r: (r["case"] or "zz", r["platform"]))
    fb, ig = meta.get("facebook", {}), meta.get("instagram", {})
    titles = index_titles()
    for p in fb.get("posts", []) + ig.get("posts", []):  # tập không có caption.txt: lấy dòng đầu caption đã đăng
        t = titles.get(p.get("case"))
        if t and not t["hook"] and p.get("caption"):
            t["hook"] = p["caption"].strip().splitlines()[0][:140]
    snap = {
        "date": date, "collected_at": now.isoformat(timespec="minutes"), "meta_collected_at": meta.get("collected_at"),
        "channels": {
            "facebook": {"followers": num((fb.get("page") or {}).get("followers_count")),
                         "url": "https://www.facebook.com/profile.php?id=61597324310068"},
            "instagram": {"followers": num((ig.get("account") or {}).get("followers_count")),
                          "url": "https://www.instagram.com/cauchuyenkinhdoanh/"},
            "youtube": {"followers": None, "url": BUFFER_CHANNELS["youtube"]},
            "tiktok": {"followers": None, "url": BUFFER_CHANNELS["tiktok"]},
        },
        "cases": list(titles.values()),
        "posts": rows,
        "alerts": queue_alerts(now),
        "schedule": sorted(queue_schedule(cases) + buffer_schedule(buf, cases), key=lambda r: r["due"] or ""),
    }
    d = os.path.join(ROOT, "video-posts", "stats", "daily")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{date}.json")
    json.dump(snap, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path)
    for r in rows:
        print(r["case"], r["platform"], r["published_at"], "views", r["views"], "likes", r["likes"], r["metrics_note"] or "")
    for x in snap["alerts"]:
        print("ALERT", x)


if __name__ == "__main__":
    main()

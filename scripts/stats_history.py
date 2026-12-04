#!/usr/bin/env python3
"""Gộp mọi snapshot video-posts/stats/daily/*.json thành 1 file dạng bảng dài cho dashboard:
video-posts/stats/history.json — một mảng dòng, cột `kind` = post | channel | case | alert.
"""
import glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ["kind", "date", "case", "label", "platform", "published_at", "views", "reach", "likes", "comments",
        "shares", "saves", "avg_watch_s", "watch_min", "ret3", "followers", "note", "hook", "companies", "url"]


def row(**kw):
    return {c: kw.get(c) for c in COLS}


def main():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "video-posts", "stats", "daily", "*.json"))):
        s = json.load(open(path, encoding="utf-8"))
        d = s["date"]
        labels = {c["case"]: c["label"] for c in s.get("cases", [])}
        for c in s.get("cases", []):
            out.append(row(kind="case", date=d, case=c["case"], label=c["label"], hook=c.get("hook"),
                           companies=c.get("companies"), note=c.get("made")))
        for plat, ch in s.get("channels", {}).items():
            out.append(row(kind="channel", date=d, platform=plat, followers=ch.get("followers"), url=ch.get("url")))
        for p in s.get("posts", []):
            out.append(row(kind="post", date=d, case=p.get("case"), label=labels.get(p.get("case"), "Khác"),
                           platform=p["platform"], published_at=p.get("published_at"), views=p.get("views"),
                           reach=p.get("reach"), likes=p.get("likes"), comments=p.get("comments"),
                           shares=p.get("shares"), saves=p.get("saves"), avg_watch_s=p.get("avg_watch_s"),
                           watch_min=p.get("watch_min"), ret3=p.get("ret3"), note=p.get("metrics_note"), url=p.get("url")))
        for r in s.get("schedule", []):
            out.append(row(kind="schedule", date=d, case=r.get("case"), label=labels.get(r.get("case"), "Khác"),
                           platform=r["platform"], published_at=r.get("due"), note=r.get("via")))
        for a in s.get("alerts", []):
            out.append(row(kind="alert", date=d, note=a))
    dst = os.path.join(ROOT, "video-posts", "stats", "history.json")
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(dst, len(out), "dòng")


if __name__ == "__main__":
    main()

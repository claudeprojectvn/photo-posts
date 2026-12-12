#!/usr/bin/env python3
"""Dời giờ một reel Facebook đã hẹn (không tạo bài mới). Dùng: fb_reschedule.py <video_id> <ISO8601>"""
import sys, json, datetime as dt, urllib.parse
from publish import http, need, GRAPH

vid, when = sys.argv[1], sys.argv[2]
ts = int(dt.datetime.fromisoformat(when).timestamp())
_, token = need("FB_PAGE_ID", "FB_PAGE_TOKEN")


def show(tag):
    q = urllib.parse.urlencode({"fields": "published,scheduled_publish_time,status", "access_token": token})
    s, r, _ = http("GET", f"{GRAPH}/{vid}?{q}")
    print(tag, s, json.dumps(r, ensure_ascii=False))
    return r


show("BEFORE")
s, r, _ = http("POST", f"{GRAPH}/{vid}", {"scheduled_publish_time": str(ts), "access_token": token}, form=True)
print("UPDATE", s, json.dumps(r, ensure_ascii=False) if isinstance(r, dict) else r)
show("AFTER")
print("TARGET", ts)
sys.exit(0 if s == 200 else 1)

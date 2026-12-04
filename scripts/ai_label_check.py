#!/usr/bin/env python3
"""Kiểm nhãn AI trên các reel FB + IG của kênh (chỉ đọc). In kết quả, không sửa gì.
FB: thử đọc các trường nhãn trên video; IG: GET /{media}?fields=is_ai_generated."""
import json, os, urllib.request, urllib.parse, urllib.error
G = "https://graph.facebook.com/v25.0"

def get(path, tok, **p):
    p["access_token"] = tok
    try:
        with urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}", timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try: return {"_err": json.load(e)}
        except Exception: return {"_err": e.code}

pid = os.environ["FB_PAGE_ID"]; ut = os.environ.get("META_USER_TOKEN")
ptok = (get(pid, ut, fields="access_token").get("access_token") if ut else None) or os.environ["FB_PAGE_TOKEN"]

print("== Facebook reels")
reels = get(f"{pid}/video_reels", ptok, fields="id,description,created_time", limit=25).get("data", [])
if reels:
    meta = get(reels[0]["id"], ptok, metadata=1)
    flds = [f["name"] for f in meta.get("metadata", {}).get("fields", [])]
    print("video fields chứa 'label'/'ai':", [f for f in flds if "label" in f or f.startswith("ai") or "_ai" in f or "generat" in f])
for v in reels:
    r = get(v["id"], ptok, fields="id,created_time,video_labels")
    hook = (v.get("description") or "").split("\n")[0][:60]
    print(v["created_time"][:16], v["id"], "video_labels=", r.get("video_labels", r.get("_err")), "|", hook)

print("== Instagram reels")
ig = os.environ["IG_USER_ID"]; itok = ut or os.environ["IG_TOKEN"]
media = get(f"{ig}/media", itok, fields="id,timestamp,media_product_type,caption,is_ai_generated", limit=25)
if "_err" in media:
    print("lỗi:", media["_err"]); media = get(f"{ig}/media", itok, fields="id,timestamp,media_product_type,caption", limit=25)
for m in media.get("data", []):
    a = m.get("is_ai_generated")
    if a is None:
        a = get(m["id"], itok, fields="is_ai_generated"); a = a.get("is_ai_generated", a.get("_err"))
    print(m["timestamp"][:16], m["id"], m.get("media_product_type"), "is_ai_generated=", a, "|", (m.get("caption") or "").split("\n")[0][:60])

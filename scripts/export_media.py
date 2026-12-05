"""Export every post already on the Instagram account (read-only) into archive/old-posts/.
Run by .github/workflows/export-media.yml. Writes media.json (id, date, type, caption, link)
and the images, so the old content is kept before anything is removed from Instagram.
"""
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "archive" / "old-posts"
HOST = os.environ.get("IG_API_HOST", "graph.facebook.com")
VER = os.environ.get("IG_API_VERSION", "v25.0")
USER, TOKEN = os.environ.get("IG_USER_ID"), os.environ.get("IG_ACCESS_TOKEN")
if not (USER and TOKEN):
    sys.exit("IG_USER_ID / IG_ACCESS_TOKEN missing")

FIELDS = "id,caption,media_type,media_url,permalink,timestamp,children{id,media_type,media_url}"


def get(url, **params):
    params["access_token"] = TOKEN
    r = requests.get(url, params=params, timeout=60)
    if r.status_code >= 400:
        sys.exit(f"{r.status_code}: {r.text[:300]}")
    return r.json()


published = {v["media_id"] for v in json.loads((ROOT / "state/published.json").read_text()).values()} \
    if (ROOT / "state/published.json").exists() else set()
items, page = [], get(f"https://{HOST}/{VER}/{USER}/media", fields=FIELDS, limit=50)
while True:
    items += page.get("data", [])
    nxt = page.get("paging", {}).get("next")
    if not nxt:
        break
    page = requests.get(nxt, timeout=60).json()

OUT.mkdir(parents=True, exist_ok=True)
out = []
for m in items:
    if m["id"] in published:  # skip anything the new system posted
        continue
    files = []
    parts = m.get("children", {}).get("data") or [m]
    for i, part in enumerate(parts):
        if part.get("media_type") != "IMAGE" or not part.get("media_url"):
            continue
        f = OUT / f"{m['timestamp'][:10]}_{m['id']}_{i + 1}.jpg"
        try:
            f.write_bytes(requests.get(part["media_url"], timeout=60).content)
            files.append(str(f.relative_to(ROOT)))
        except Exception as e:
            print(f"could not download {m['id']}/{i}: {e}")
    out.append({"id": m["id"], "date": m["timestamp"], "type": m["media_type"], "caption": m.get("caption", ""),
                "permalink": m.get("permalink"), "images": files})

out.sort(key=lambda x: x["date"])
(OUT / "media.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(f"Exported {len(out)} old posts, {sum(len(x['images']) for x in out)} images")

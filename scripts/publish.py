"""Publish every queued post that is due. Run by .github/workflows/publish.yml every hour.

Reads posts/*/queue.json, skips ids already in state/published.json, publishes through the
Instagram API with Unified login (graph.facebook.com, system-user token) and records each result.

Environment:
  IG_USER_ID        Instagram professional account id
  IG_ACCESS_TOKEN   system-user access token from "API setup with Unified login" (set to never expire)
  IG_API_HOST       default graph.facebook.com (graph.instagram.com for the older Instagram-login tokens)
  GITHUB_REPOSITORY owner/repo (set by GitHub Actions; images are served from raw.githubusercontent.com)
  IMAGE_BRANCH      branch the images are read from (default: main)
  IG_API_VERSION    default v25.0
  DRY_RUN=1         list what would be published, publish nothing
  MAX_LATE_HOURS    skip posts more than this many hours late (default 12) so an outage doesn't flood the feed
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state" / "published.json"
ERRORS = ROOT / "state" / "errors.json"      # last problem per post id (failed or skipped)
LAST_RUN = ROOT / "state" / "last_run.json"  # when the workflow last ran and how it went


def save(path, data):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def scrub(text):
    """Never let the token reach a log or the public status page."""
    tok = os.environ.get("IG_ACCESS_TOKEN")
    return text.replace(tok, "***") if tok else text


def load(path):
    return json.loads(path.read_text()) if path.exists() else {}


def env(name, default=None, required=False):
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"Missing {name}. See README, section 'Connect Instagram'.")
    return v


def due_items(now, state, max_late, errors=None):
    items = []
    for qf in sorted(ROOT.glob("posts/*/queue.json")):
        for item in json.loads(qf.read_text()):
            if item["id"] in state:
                continue
            when = dt.datetime.fromisoformat(item["publish_at"])
            if when > now:
                continue
            if now - when > dt.timedelta(hours=max_late):
                print(f"SKIP {item['id']}: {now - when} late (over {max_late}h)")
                if errors is not None and errors.get(item["id"], {}).get("kind") != "skipped":
                    errors[item["id"]] = {"kind": "skipped", "at": now.isoformat(),
                                          "message": f"Not published: it was more than {max_late} hours late (was the week merged in time?)"}
                continue
            items.append((when, item))
    return [i for _, i in sorted(items, key=lambda x: x[0])]


class IG:
    def __init__(self, user_id, token, version, host="graph.facebook.com"):
        import requests
        self.s = requests.Session()
        self.base = f"https://{host}/{version}"
        self.user, self.token = user_id, token

    def _call(self, method, path, **params):
        params["access_token"] = self.token
        r = self.s.request(method, f"{self.base}/{path}", data=params if method == "POST" else None,
                           params=params if method == "GET" else None, timeout=60)
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:500]}")
        return r.json()

    def container(self, **params):
        cid = self._call("POST", f"{self.user}/media", **params)["id"]
        for _ in range(30):  # Instagram downloads and processes the image first
            status = self._call("GET", cid, fields="status_code").get("status_code")
            if status == "FINISHED":
                return cid
            if status in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"container {cid} status {status}")
            time.sleep(4)
        raise RuntimeError(f"container {cid} not ready after 2 minutes")

    def publish(self, cid):
        return self._call("POST", f"{self.user}/media_publish", creation_id=cid)["id"]

    def permalink(self, media_id):
        try:
            return self._call("GET", media_id, fields="permalink").get("permalink")
        except Exception:
            return None


def main():
    dry = env("DRY_RUN") == "1"
    repo = env("GITHUB_REPOSITORY", required=not dry) or "OWNER/REPO"
    branch = env("IMAGE_BRANCH", "main")
    url = lambda p: f"https://raw.githubusercontent.com/{repo}/{branch}/{p}"  # noqa: E731
    state, errors = load(STATE), load(ERRORS)
    now = dt.datetime.now(dt.timezone.utc)
    connected = bool(env("IG_USER_ID") and env("IG_ACCESS_TOKEN"))
    todo = due_items(now, state, int(env("MAX_LATE_HOURS", "12")), None if dry else errors)

    def finish(result, failures=0):
        if not dry:
            save(ERRORS, errors)
            save(LAST_RUN, {"at": dt.datetime.now(dt.timezone.utc).isoformat(), "result": result,
                            "connected": connected, "failures": failures})

    if connected:  # cheap check that Instagram accepts the keys; posts nothing
        try:
            me = IG(env("IG_USER_ID"), env("IG_ACCESS_TOKEN"), env("IG_API_VERSION", "v25.0"),
                    env("IG_API_HOST", "graph.facebook.com"))._call("GET", env("IG_USER_ID"), fields="username")
            print(f"Connected to Instagram as @{me.get('username')}")
        except Exception as e:
            print(f"Instagram rejected the keys: {scrub(str(e))}")
            connected = False
            if dry:
                sys.exit(1)

    if not todo:
        print("Nothing due.")
        finish("nothing due")
        return
    for item in todo:
        missing = [p for p in item["images"] if not (ROOT / p).exists()]
        if missing:
            print(f"FAIL {item['id']}: missing images {missing}")
            continue
        print(f"{'WOULD PUBLISH' if dry else 'PUBLISH'} {item['id']} ({item['type']}, {len(item['images'])} image(s))")
    if dry:
        return

    if not connected:
        print("Instagram is not connected (secrets missing or rejected). Nothing published.")
        for item in todo:
            errors[item["id"]] = {"kind": "failed", "at": now.isoformat(), "message": "Instagram is not connected yet."}
        finish("not connected", len(todo))
        return
    ig = IG(env("IG_USER_ID", required=True), env("IG_ACCESS_TOKEN", required=True), env("IG_API_VERSION", "v25.0"),
            env("IG_API_HOST", "graph.facebook.com"))
    failures = 0
    for item in todo:
        try:
            if item["type"] == "carousel":
                kids = [ig.container(image_url=url(p), is_carousel_item="true") for p in item["images"]]
                cid = ig.container(media_type="CAROUSEL", children=",".join(kids), caption=item.get("caption", ""))
            elif item["type"] == "story":
                cid = ig.container(image_url=url(item["images"][0]), media_type="STORIES")
            else:
                cid = ig.container(image_url=url(item["images"][0]), caption=item.get("caption", ""))
            media_id = ig.publish(cid)
            state[item["id"]] = {"media_id": media_id, "published_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                                  "permalink": ig.permalink(media_id)}
            save(STATE, state)
            errors.pop(item["id"], None)
            print(f"OK {item['id']} -> {media_id}")
        except Exception as e:  # keep going; a failed item is retried next run
            failures += 1
            errors[item["id"]] = {"kind": "failed", "at": dt.datetime.now(dt.timezone.utc).isoformat(), "message": scrub(str(e))[:400]}
            print(f"FAIL {item['id']}: {scrub(str(e))}")
    finish("ok" if not failures else "some posts failed", failures)
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()

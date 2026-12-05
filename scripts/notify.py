"""Turn publishing problems (and, optionally, feed posts) into GitHub notifications for the owner.
Run by the publish workflow after every run. GitHub Mobile turns them into push notifications.

- A post that failed or was skipped -> one issue "Publishing problem: <id>", assigned to the owner
  (one per post, never repeated hourly). Closed automatically, with a comment, once it publishes.
- If NOTIFY_PUBLISHED=1: each new feed post (word, story, quiz) -> a comment that mentions the owner
  on the pinned issue "Publishing log". Stories are not announced.

Environment: GITHUB_TOKEN, GITHUB_REPOSITORY, OWNER (GitHub login to notify), NOTIFY_PUBLISHED.
"""
import json
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
REPO, OWNER = os.environ["GITHUB_REPOSITORY"], os.environ["OWNER"]
API = f"https://api.github.com/repos/{REPO}"
S = requests.Session()
S.headers.update({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
LABEL = "publishing-problem"


def load(p):
    p = ROOT / p
    return json.loads(p.read_text()) if p.exists() else {}


def call(method, path, **body):
    r = S.request(method, f"{API}{path}", json=body or None, timeout=30)
    if r.status_code >= 400 and not (method == "POST" and path == "/labels" and r.status_code == 422):
        print(f"GitHub {method} {path} -> {r.status_code}: {r.text[:200]}")
    return r.json() if r.content else {}


def queue_items():
    items = {}
    for qf in ROOT.glob("posts/*/queue.json"):
        for it in json.loads(qf.read_text()):
            items[it["id"]] = it
    return items


def describe(item_id, items):
    it = items.get(item_id, {})
    first_line = (it.get("caption") or "").split("\n")[0]
    return first_line or item_id


def main():
    errors, published, items = load("state/errors.json"), load("state/published.json"), queue_items()
    call("POST", "/labels", name=LABEL, color="B42318", description="A post failed or was skipped")
    open_issues = {i["title"]: i for i in call("GET", f"/issues?labels={LABEL}&state=open&per_page=100") or []}

    for pid, e in errors.items():
        title = f"Publishing problem: {pid}"
        if title in open_issues:
            continue
        verb = "was skipped" if e["kind"] == "skipped" else "failed"
        call("POST", "/issues", title=title, labels=[LABEL], assignees=[OWNER],
             body=(f"@{OWNER} The post **{describe(pid, items)}** (`{pid}`) {verb}.\n\n> {e['message']}\n\n"
                   "The publisher retries failed posts every hour. This issue closes itself once it is published."))

    for title, issue in open_issues.items():
        pid = title.split(": ", 1)[-1]
        if pid in published:
            link = published[pid].get("permalink") or ""
            call("POST", f"/issues/{issue['number']}/comments", body=f"Published now. {link}")
            call("PATCH", f"/issues/{issue['number']}", state="closed")

    if os.environ.get("NOTIFY_PUBLISHED") != "1":
        return
    announced = load("state/announced.json")
    new = [pid for pid, it in items.items() if it["type"] == "carousel" and pid in published and pid not in announced]
    if not new:
        return
    log = [i for i in call("GET", "/issues?state=open&per_page=100&creator=github-actions%5Bbot%5D") or []
           if i.get("title") == "Publishing log"]
    number = log[0]["number"] if log else call(
        "POST", "/issues", title="Publishing log", assignees=[OWNER],
        body="Every feed post is announced here, so GitHub Mobile sends a push notification.")["number"]
    for pid in new:
        link = published[pid].get("permalink") or ""
        call("POST", f"/issues/{number}/comments", body=f"@{OWNER} Published: **{describe(pid, items)}** {link}")
        announced[pid] = True
    (ROOT / "state/announced.json").write_text(json.dumps(announced, indent=2) + "\n")


if __name__ == "__main__":
    main()

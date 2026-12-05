"""Build the publishing dashboard (site/index.html), served by GitHub Pages.
Rebuilt by the publish workflow on every run and every merge. Usage: python scripts/status.py
"""
import datetime as dt
import html
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
TZ = ZoneInfo("Europe/Madrid")
REPO = os.environ.get("GITHUB_REPOSITORY", "javifdezsainz/nextstopc1-content")
RAW = f"https://raw.githubusercontent.com/{REPO}/main"


def load(p):
    p = ROOT / p
    return json.loads(p.read_text()) if p.exists() else {}


def esc(x):
    return html.escape(str(x))


def label(item, lines):
    if item["id"].startswith("hl-"):
        return "Highlight Story", "How it works, frame " + item["id"].rsplit("-", 1)[-1]
    m = re.match(r"l(\d+)-(word|recall)(\d+)(?:-([qa]))?$", item["id"])
    n = int(item["id"][1:3])
    words = [w["word"] for w in lines.get(n, {}).get("words", [])]
    if m:
        w = words[int(m.group(3)) - 1] if int(m.group(3)) <= len(words) else "?"
        if m.group(2) == "word":
            return "Word", w
        return "Recall Story", f"{w} ({'question' if m.group(4) == 'q' else 'answer'})"
    if item["id"].endswith("-story"):
        return "Sunday story", lines.get(n, {}).get("theme", "")
    if item["id"].endswith("-quiz"):
        return ("Super quiz" if "super-quiz" in item["images"][0] else "Weekly quiz"), ""
    return item["type"], ""


def build():
    now = dt.datetime.now(dt.timezone.utc)
    lines = {}
    for lf in sorted(ROOT.glob("content/lines/line-*.json")):
        d = json.loads(lf.read_text())
        lines[d["line"]] = d
    published, errors, last = load("state/published.json"), load("state/errors.json"), load("state/last_run.json")

    rows = []
    for qf in sorted(ROOT.glob("posts/*/queue.json")):
        for item in json.loads(qf.read_text()):
            when = dt.datetime.fromisoformat(item["publish_at"])
            kind, what = label(item, lines)
            if item["id"] in published:
                st, note, link = "published", "", published[item["id"]].get("permalink")
            elif item["id"] in errors:
                e = errors[item["id"]]
                st, note, link = e["kind"], e["message"], None
            elif when <= now:
                st, note, link = "due", "Waiting for the next hourly run", None
            else:
                st, note, link = "scheduled", "", None
            ln = re.match(r"l(\d+)-", item["id"])
            rows.append({"when": when, "line": int(ln.group(1)) if ln else 0, "kind": kind, "what": what, "status": st,
                         "note": note, "link": link, "images": [f"{RAW}/{p}" for p in item["images"]],
                         "caption": item.get("caption", "").split("\n\n#")[0], "type": item["type"], "id": item["id"]})
    rows.sort(key=lambda r: r["when"])

    count = lambda s: sum(r["status"] == s for r in rows)  # noqa: E731
    problems = count("failed") + count("skipped")
    upcoming = [r for r in rows if r["status"] == "scheduled"]
    nxt = upcoming[0] if upcoming else None
    week_end = now + dt.timedelta(days=7)
    next7 = sum(1 for r in upcoming if r["when"] <= week_end)

    def fmt(t):
        return t.astimezone(TZ).strftime("%a %d %b · %H:%M")

    if last:
        lr = dt.datetime.fromisoformat(last["at"])
        run_txt = f"{fmt(lr)} · {last['result']}"
        connected = last.get("connected")
    else:
        run_txt, connected = "No run yet", False

    last_line = max(lines) if lines else 0
    last_week = dt.date.fromisoformat(lines[last_line]["week_start"]) if lines else None
    runway = ""
    if last_week:
        ends = last_week + dt.timedelta(days=6)
        days = (ends - now.astimezone(TZ).date()).days
        runway = f"Content until {ends.strftime('%a %d %b')}" + (f" ({days} days)" if days >= 0 else " (ran out)")

    cards = [
        ("Instagram", "Connected" if connected else "Not connected", "ok" if connected else "bad"),
        ("Next post", f"{fmt(nxt['when'])}<br><small>{esc(nxt['kind'])}: {esc(nxt['what'])}</small>" if nxt else "Nothing scheduled", "ok" if nxt else "bad"),
        ("Published", str(count("published")), ""),
        ("Scheduled, next 7 days", str(next7), ""),
        ("Problems", str(problems), "bad" if problems else "ok"),
        ("Last run", esc(run_txt), "bad" if last.get("failures") else ""),
    ]
    card_html = "".join(f'<div class="card {c}"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v, c in cards)

    line_rows = ""
    for n, d in sorted(lines.items(), reverse=True):
        ids = [r for r in rows if r["line"] == n]  # highlight Stories (line 0) aren't part of a week
        done = sum(r["status"] == "published" for r in ids)
        bad = sum(r["status"] in ("failed", "skipped") for r in ids)
        line_rows += (f'<tr><td class="num">{n:02d}</td><td>{esc(d["theme"])}</td><td>{esc(d["week_start"])}</td>'
                      f'<td>{esc(", ".join(w["word"] for w in d["words"]))}</td>'
                      f'<td>{done}/{len(ids)} published{f" · <b class=bad-t>{bad} problem{'s' if bad > 1 else ''}</b>" if bad else ""}</td></tr>')

    badge = {"published": "Published", "scheduled": "Scheduled", "due": "Due", "failed": "Failed", "skipped": "Skipped"}
    days, post_html = {}, ""
    for r in rows:
        days.setdefault(r["when"].astimezone(TZ).date(), []).append(r)
    for day, items in days.items():
        cards_html = ""
        for r in items:
            what = esc(r["what"])
            if r["link"] and r["link"].startswith("https://"):
                what = f'<a href="{esc(r["link"])}">{what} ↗</a>'
            story = " story" if r["type"] == "story" else ""
            imgs = "".join(f'<img loading="lazy" class="slide{story}" src="{esc(u)}" alt="">' for u in r["images"])
            cap = f'<div class="cap">{esc(r["caption"])}</div>' if r["caption"] else ""
            note = f'<div class="note">{esc(r["note"])}</div>' if r["note"] else ""
            cards_html += (f'<div class="post" data-s="{r["status"]}"><div class="ph"><span class="time">'
                           f'{r["when"].astimezone(TZ).strftime("%H:%M")}</span><span class="kind">{esc(r["kind"])}</span>'
                           f'<span class="what">{what}</span><span class="b {r["status"]}">{badge[r["status"]]}</span></div>'
                           f'{note}<div class="strip">{imgs}</div>{cap}</div>')
        post_html += (f'<section class="day" data-day><h3>{day.strftime("%A %d %B")}</h3>{cards_html}</section>')

    built = fmt(now)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Next Stop C1 · Publishing</title>
<style>
:root{{--blue:#1F45E0;--amber:#FFB21E;--ink:#14161B;--paper:#F6F4EF;--mute:#5A5F6B;--rule:#E4E0D6;--bad:#B42318}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 Inter,system-ui,-apple-system,sans-serif}}
.wrap{{max-width:1100px;margin:0 auto;padding:28px 20px 60px}}
h1{{font-size:28px;margin:0 0 2px;letter-spacing:-.5px}}h1 span{{color:var(--blue)}}
.sub{{color:var(--mute);margin-bottom:22px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:28px}}
.card{{background:#fff;border-radius:14px;padding:14px 16px;border-top:4px solid var(--rule)}}
.card.ok{{border-top-color:var(--blue)}}.card.bad{{border-top-color:var(--bad)}}
.k{{color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:1px;font-weight:600}}
.v{{font-size:20px;font-weight:700;margin-top:4px}}.v small{{font-size:13px;font-weight:500;color:var(--mute)}}
h2{{font-size:18px;margin:30px 0 10px}}
.box{{background:#fff;border-radius:14px;overflow-x:auto}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--rule);vertical-align:middle}}
th{{font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:1px;font-weight:600}}
td img{{width:44px;height:55px;object-fit:cover;object-position:top;border-radius:6px;background:var(--paper)}}
.when{{white-space:nowrap}}.num{{font-variant-numeric:tabular-nums;color:var(--mute)}}
.b{{display:inline-block;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:600;white-space:nowrap}}
.b.published{{background:#E3E9FF;color:#1736B8}}.b.scheduled{{background:#EEECE6;color:#45474D}}.b.due{{background:#FFF1D1;color:#7A4E00}}
.b.failed,.b.skipped{{background:#FDE3E1;color:var(--bad)}}.bad-t{{color:var(--bad)}}
.note{{font-size:12px;color:var(--mute);margin-top:4px;max-width:420px}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}}
.filters button{{border:1px solid var(--rule);background:#fff;border-radius:999px;padding:6px 14px;font:inherit;cursor:pointer}}
.filters button[aria-pressed=true]{{background:var(--ink);color:#fff;border-color:var(--ink)}}
a{{color:var(--blue)}}
.day h3{{font-size:15px;margin:26px 0 10px;color:var(--mute);text-transform:uppercase;letter-spacing:1px}}
.post{{background:#fff;border-radius:14px;padding:14px 16px;margin-bottom:12px}}
.ph{{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin-bottom:10px}}
.time{{font-weight:700;font-variant-numeric:tabular-nums}}.kind{{color:var(--mute)}}.what{{font-weight:600}}
.strip{{display:flex;gap:10px;overflow-x:auto;padding-bottom:6px;scroll-snap-type:x mandatory}}
.slide{{height:340px;width:auto;aspect-ratio:4/5;border-radius:10px;flex-shrink:0;scroll-snap-align:start;background:var(--paper)}}
.slide.story{{aspect-ratio:9/16}}
@media (max-width:600px){{.slide{{height:300px}}}}
.cap{{white-space:pre-wrap;color:var(--mute);font-size:14px;margin-top:8px;max-width:640px}}
</style></head><body><div class="wrap">
<h1>Next Stop <span>C1</span> · Publishing</h1>
<div class="sub">Updated {built} (Madrid time) · {esc(runway)}</div>
<div class="cards">{card_html}</div>
<h2>Weeks</h2>
<div class="box"><table><thead><tr><th>Line</th><th>Theme</th><th>Week of</th><th>Words</th><th>Progress</th></tr></thead><tbody>{line_rows or '<tr><td colspan=5>No weeks merged yet.</td></tr>'}</tbody></table></div>
<h2>Posts</h2>
<div class="filters" role="group" aria-label="Filter posts">
<button type="button" data-f="all" aria-pressed="false">All</button>
<button type="button" data-f="upcoming" aria-pressed="true">Upcoming</button>
<button type="button" data-f="published" aria-pressed="false">Published</button>
<button type="button" data-f="problems" aria-pressed="false">Problems ({problems})</button></div>
<div id="posts">{post_html or '<p>Nothing in the queue.</p>'}</div>
</div>
<script>
const groups={{all:null,upcoming:['scheduled','due'],published:['published'],problems:['failed','skipped']}};
function show(f){{document.querySelectorAll('#posts .post').forEach(p=>{{p.hidden=!!groups[f]&&!groups[f].includes(p.dataset.s)}});
document.querySelectorAll('#posts .day').forEach(d=>{{d.hidden=![...d.querySelectorAll('.post')].some(p=>!p.hidden)}});
document.querySelectorAll('.filters button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===f))}}
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>show(b.dataset.f)));show('upcoming');
</script></body></html>"""


if __name__ == "__main__":
    out = ROOT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}")

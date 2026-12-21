"""Render one line (one week) of Next Stop C1 content into JPEGs plus a publishing queue.

Usage:
  python scripts/render.py content/lines/line-01.json            # render + write queue
  python scripts/render.py content/lines/line-01.json --check     # only check that text fits

Output: posts/line-NN/<item>/<card>.jpg and posts/line-NN/queue.json
Fails (exit 1) if any card overflows, so content can be shortened before publishing.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards  # noqa: E402

ROOT = cards.ROOT
TZ = ZoneInfo("Europe/Madrid")
HASHTAGS = "#englishvocabulary #C1english #advancedenglish #learnenglish #englishwords"

TIMES = {"word": "08:00", "recall": "13:00", "story": "09:00", "quiz": "19:00", "departs": "13:00"}


def at(day, hhmm):
    h, m = map(int, hhmm.split(":"))
    return dt.datetime.combine(day, dt.time(h, m), TZ).isoformat()


def build(line):
    """Return (renders, queue). renders = list of (relative_dir, name, html, size)."""
    n = line["line"]
    base = f"posts/line-{n:02d}"
    start = dt.date.fromisoformat(line["week_start"])
    if start.weekday() != 0:
        raise SystemExit(f"week_start {start} is not a Monday")
    renders, queue = [], []

    d = f"{base}/0-departs"
    renders.append((d, "story", cards.departure_frame(line), (1080, 1920)))
    queue.append({"id": f"l{n:02d}-departs", "type": "story", "publish_at": at(start, TIMES["departs"]),
                  "images": [f"{d}/story.jpg"]})

    for i, w in enumerate(line["words"]):
        slug = f"{i + 1}-{w['word'].replace(' ', '-').lower()}"
        d = f"{base}/{slug}"
        files = []
        for name, body in cards.word_cards(w, n, i):
            renders.append((d, name, body, (1080, 1350)))
            files.append(f"{d}/{name}.jpg")
        queue.append({"id": f"l{n:02d}-word{i + 1}", "type": "carousel", "publish_at": at(start + dt.timedelta(days=i), TIMES["word"]),
                      "images": files, "caption": f"{w['caption'].strip()}\n\n{HASHTAGS}"})
        rd = f"{d}/recall"
        rfiles = []
        for name, body in cards.recall_frames(w, i):
            renders.append((rd, name, body, (1080, 1920)))
            rfiles.append(f"{rd}/{name}.jpg")
        day = start + dt.timedelta(days=i + 1)
        hh, mm = map(int, TIMES["recall"].split(":"))
        for k, f in enumerate(rfiles):  # question first, answer right after (same run)
            queue.append({"id": f"l{n:02d}-recall{i + 1}-{'qa'[k]}", "type": "story",
                          "publish_at": dt.datetime.combine(day, dt.time(hh, mm, k), TZ).isoformat(), "images": [f]})

    sunday = start + dt.timedelta(days=6)
    d = f"{base}/7-story"
    files = []
    for name, body in cards.story_cards(line):
        renders.append((d, name, body, (1080, 1350)))
        files.append(f"{d}/{name}.jpg")
    words = ", ".join(w["word"] for w in line["words"])
    queue.append({"id": f"l{n:02d}-story", "type": "carousel", "publish_at": at(sunday, TIMES["story"]), "images": files,
                  "caption": (f"Line {n:02d} complete: {line['theme']}. One short story with all six words: {words}.\n\n"
                              f"Which one was hardest for you? Tell us below. Tomorrow, Line {n + 1:02d} departs.\n\n{HASHTAGS}")})

    quiz = line.get("quiz")
    if quiz:
        sup = len(quiz["lines"]) > 1
        d = f"{base}/8-{'super-quiz' if sup else 'quiz'}"
        files = []
        for name, body in cards.quiz_cards(quiz, super_quiz=sup):
            renders.append((d, name, body, (1080, 1350)))
            files.append(f"{d}/{name}.jpg")
        if sup:
            cap = (f"Super quiz: the last {len(quiz['lines'])} lines, {len(quiz['questions'])} questions. "
                   "Answers on the last card. Comment your score.")
        else:
            cap = (f"Weekly quiz on last week's words (Line {quiz['lines'][0]:02d}). {len(quiz['questions'])} questions, "
                   "answers on the last card. How many did you get?")
        queue.append({"id": f"l{n:02d}-quiz", "type": "carousel", "publish_at": at(sunday, TIMES["quiz"]), "images": files,
                      "caption": f"{cap}\n\n{HASHTAGS}"})
    return renders, queue


def render_all(renders, check_only=False):
    from playwright.sync_api import sync_playwright
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=_chrome())
        pg = browser.new_page(viewport={"width": 1080, "height": 1920})
        for d, name, body, (w, h) in renders:
            pg.set_viewport_size({"width": w, "height": h})
            tmp = ROOT / ".render" / "page.html"  # a file:// page so the bundled fonts load
            tmp.parent.mkdir(exist_ok=True)
            tmp.write_text(cards.page(body), encoding="utf-8")
            pg.goto(tmp.as_uri(), wait_until="load")
            pg.evaluate("document.fonts.ready.then(() => true)")
            missing = pg.evaluate("() => ['Display','Body'].filter(f => !document.fonts.check(`${f === 'Body' ? 500 : 700} 40px '${f}'`))")
            if missing:
                raise SystemExit(f"Fonts failed to load: {missing}")
            pg.evaluate(cards.FIT_JS)
            over = pg.evaluate("""() => { const r = document.getElementById('root');
                const s = getComputedStyle(r); const inner = r.clientHeight - parseFloat(s.paddingTop) - parseFloat(s.paddingBottom);
                let used = 0; for (const c of r.children) used += c.getBoundingClientRect().height;
                return Math.round(used - inner); }""")
            wide = pg.evaluate("() => [...document.querySelectorAll('#root *')].some(e => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow !== 'visible')")
            if over > -24:  # less than 24px breathing room counts as too tight
                problems.append(f"{d}/{name}: content too tall by {over + 24}px")
            if wide:
                problems.append(f"{d}/{name}: text wider than its box")
            if not check_only:
                out = ROOT / d / f"{name}.jpg"
                out.parent.mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(out), type="jpeg", quality=92, clip={"x": 0, "y": 0, "width": w, "height": h})
        browser.close()
    return problems


def preview(queue, out, w=216, gap=8):
    """One contact sheet per week: a row per post, in publishing order."""
    from PIL import Image, ImageDraw
    rows = [[ROOT / p for p in item["images"]] for item in queue if item["type"] == "carousel"]
    rows.append([ROOT / item["images"][0] for item in queue if item["type"] == "story"])
    h = int(w * 1350 / 1080)
    sheet = Image.new("RGB", (max(len(r) for r in rows) * (w + gap) + gap, len(rows) * (h + gap) + gap), "white")
    for y, r in enumerate(rows):
        for x, path in enumerate(r):
            im = Image.open(path)
            im = im.resize((w, int(im.height * w / im.width)))
            sheet.paste(im.crop((0, 0, w, h)), (gap + x * (w + gap), gap + y * (h + gap)))
    sheet.save(out, quality=80)


def _chrome():
    for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(c).exists():
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("line_file")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    line = json.loads(Path(a.line_file).read_text())
    renders, queue = build(line)
    problems = render_all(renders, check_only=a.check)
    if problems:
        print("Cards that need shorter text:\n  " + "\n  ".join(problems))
        sys.exit(1)
    if not a.check:
        qf = ROOT / f"posts/line-{line['line']:02d}/queue.json"
        qf.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n")
        preview(queue, ROOT / f"posts/line-{line['line']:02d}/preview.jpg")
        print(f"Rendered {len(renders)} images, {len(queue)} queue entries -> {qf.relative_to(ROOT)}")
    else:
        print(f"All {len(renders)} cards fit.")


if __name__ == "__main__":
    main()

"""Checks a week's content before it is merged: every queued image exists, dates are sane, no duplicate
ids, no word already used in an earlier line. Run on every pull request by .github/workflows/check.yml.
Usage: python scripts/validate.py
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors, seen_ids, seen_words = [], set(), {}

for lf in sorted(ROOT.glob("content/lines/line-*.json")):
    line = json.loads(lf.read_text())
    n = line["line"]
    if len(line["words"]) != 6:
        errors.append(f"{lf.name}: needs exactly 6 words")
    for w in line["words"]:
        key = w["word"].lower()
        if key in seen_words:
            errors.append(f"{lf.name}: '{w['word']}' was already taught in line {seen_words[key]}")
        seen_words[key] = n
        for f in ("hook", "sentences", "meanings", "nuance", "collocations", "your_turn", "recall", "caption"):
            if f not in w:
                errors.append(f"{lf.name}: '{w['word']}' is missing '{f}'")
    if dt.date.fromisoformat(line["week_start"]).weekday() != 0:
        errors.append(f"{lf.name}: week_start must be a Monday")
    qf = ROOT / f"posts/line-{n:02d}/queue.json"
    if not qf.exists():
        errors.append(f"{lf.name}: not rendered yet (no {qf.relative_to(ROOT)})")
        continue
    for item in json.loads(qf.read_text()):
        if item["id"] in seen_ids:
            errors.append(f"duplicate queue id {item['id']}")
        seen_ids.add(item["id"])
        for p in item["images"]:
            if not (ROOT / p).exists():
                errors.append(f"{item['id']}: missing {p}")
        if item["type"] == "carousel" and not 2 <= len(item["images"]) <= 10:
            errors.append(f"{item['id']}: a carousel needs 2-10 images")
        if len(item.get("caption", "")) > 2200:
            errors.append(f"{item['id']}: caption over 2,200 characters")

print("\n".join(errors) if errors else f"OK: {len(seen_words)} words, {len(seen_ids)} queued posts.")
sys.exit(1 if errors else 0)

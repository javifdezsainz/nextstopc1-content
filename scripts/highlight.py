"""Render the 'How it works' profile highlight (cover + 6 Story frames) into highlight/.
Run once, or again after changing the copy: python scripts/highlight.py
Highlights can't be created through the API: post these as Stories and add them to a highlight by hand.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards  # noqa: E402
from cards import AMBER, BLUE, INK, MUTE, PAPER, md  # noqa: E402
from render import render_all  # noqa: E402


def kicker(t):
    return f'<div class="kicker" style="font-size:30px">{t}</div>'


def big(t, size=150):
    return f'<h1 class="d" style="font-size:{size}px;line-height:0.95;letter-spacing:-2px">{t}</h1>'


def body(t, size=46, color=INK):
    return f'<div style="font:500 {size}px/1.4 \'Body\';color:{color}">{t}</div>'


def step(n, title, text):
    return (f'<div style="display:flex;gap:28px;align-items:flex-start"><span class="badge" style="background:{BLUE}">{n}</span>'
            f'<div class="stack" style="gap:4px"><div class="d" style="font-size:44px;line-height:1.2">{title}</div>'
            f'<div style="font:500 34px/1.35 \'Body\';color:{MUTE}">{text}</div></div></div>')


HANDLE = f'<div style="font:600 32px \'Body\';color:{MUTE}">@nextstopc1 · How it works</div>'


def frame(inner):
    return f'<div class="card frame" id="root">{inner}</div>'


week = "".join(
    f'<div class="stack" style="align-items:center;gap:16px"><div style="width:40px;height:40px;border-radius:50%;background:{PAPER};border:8px solid {BLUE}"></div>'
    f'<span class="d" style="font-size:32px">{d}</span></div>' for d in "MTWTFS") + (
    f'<div class="stack" style="align-items:center;gap:16px"><div style="width:56px;height:56px;border-radius:50%;background:{AMBER};border:8px solid {BLUE}"></div>'
    f'<span class="d" style="font-size:32px;color:{BLUE}">S</span></div>')

FRAMES = {
    "1-welcome": f"""<div class="stack" style="gap:36px">{kicker("Welcome aboard")}{big("Next Stop<br>C1.", 170)}
      {body(md("You can already get by in English. This is for the next step: saying things with more [[precision]] and [[nuance]]."))}</div>
      {body("One useful word a day. A word you can use the same day: at work, in a message, in a conversation.", 42, MUTE)}{HANDLE}""",
    "2-your-week": f"""<div class="stack" style="gap:36px">{kicker("Your week on the line")}{big("6 stops,<br>1 review.")}</div>
      <div class="panel" style="position:relative;padding:48px 44px">
        <div style="position:absolute;left:64px;right:64px;top:72px;height:6px;background:{BLUE}"></div>
        <div style="position:relative;display:flex;justify-content:space-between;align-items:flex-start">{week}</div></div>
      <div class="stack" style="gap:20px">{body("<strong>Monday to Saturday:</strong> a new word every morning.", 42)}
        {body("<strong>Sunday:</strong> review day. No new words.", 42)}</div>{HANDLE}""",
    "3-how-to-ride": f"""<div class="stack" style="gap:36px">{kicker("How to ride a stop")}{big("Swipe.<br>Guess. Use.", 130)}</div>
      <div class="stack" style="gap:36px">{step(1, "Meet the word", "The cover shows the word and how to say it.")}
        {step(2, "See it in context", "Three real sentences. Don&#39;t look it up yet.")}
        {step(3, "Guess", "Write your guess in the comments.")}
        {step(4, "Check the nuance", "The meaning, similar words, and what to say instead of the B2 version.")}
        {step(5, "Use it today", "Write one sentence of your own.")}</div>{HANDLE}""",
    "4-sunday": f"""<div class="stack" style="gap:36px">{kicker("Sunday · review day")}{big("Read it.<br>Then test it.", 120)}</div>
      <div class="stack" style="gap:24px">
        <div class="panel stack" style="gap:10px"><div class="d" style="font-size:48px">The story</div>
          {body("A short story that uses this week&#39;s six words together.", 38, MUTE)}</div>
        <div class="panel stack" style="gap:10px"><div class="d" style="font-size:48px">The weekly quiz</div>
          {body(f"Questions on <strong style='color:{INK}'>last week&#39;s</strong> words. Meeting a word again after a week is what makes it stick.", 38, MUTE)}</div>
      </div>{HANDLE}""",
    "5-monthly": f"""<div class="stack" style="gap:36px">{kicker("Every 4 weeks")}{big("Super<br>quiz.", 190)}
        {body("All 24 words from the last four lines. See how far you&#39;ve come.")}</div>
      <div class="panel ink-bg stack" style="gap:10px"><div class="d" style="font-size:44px;color:{AMBER}">Plus: daily recall</div>
        {body("Every day in Stories, a 10-second question on yesterday&#39;s word.", 38, "#FFFFFF")}</div>{HANDLE}""",
    "6-get-the-most": f"""<div class="stack" style="gap:36px">{kicker("Get the most out of it")}{big("Ride every<br>day.")}</div>
      <div class="stack" style="gap:36px">{step(1, "Save each post", "Your own personal vocabulary list.")}
        {step(2, "Comment your sentence", "The best ones get pinned.")}
        {step(3, "Turn on notifications", "A new stop every morning.")}</div>
      <div class="panel blue-bg d" style="font-size:64px;text-align:center">Next stop: C1.</div>""",
}

COVER = f"""<div class="card frame" id="root" style="background:{BLUE};padding:0;justify-content:center;align-items:center">
  <div></div><div class="stack" style="align-items:center;gap:40px">
  <svg width="360" height="360" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5" fill="{AMBER}" stroke="{AMBER}"/><path d="M8.5 19H15a3.5 3.5 0 0 0 0-7H9a3.5 3.5 0 0 1 0-7h6.5"/></svg>
  <div class="d" style="font-size:72px;color:#fff">How it works</div></div><div></div></div>"""

if __name__ == "__main__":
    renders = [("highlight/how-it-works", "0-cover", COVER, (1080, 1920))]
    renders += [("highlight/how-it-works", k, frame(v), (1080, 1920)) for k, v in FRAMES.items()]
    problems = render_all(renders)
    print("\n".join(problems) or f"Rendered {len(renders)} highlight frames into highlight/how-it-works/")

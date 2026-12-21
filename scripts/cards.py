"""HTML templates for every Next Stop C1 card (Metro Line design).

Text markup accepted in content fields:
  [[text]]  -> yellow highlight (the target word)
  ~~text~~  -> struck-through (the plain B2 word being replaced)
  {text}    -> line-blue text (the key part of a collocation)
  **text**  -> bold
Everything else is HTML-escaped.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

BLUE, AMBER, INK, PAPER, MUTE, HL, RULE = "#1F45E0", "#FFB21E", "#14161B", "#F6F4EF", "#5A5F6B", "#FFD877", "#D9D5CC"
HANDLE = "@nextstopc1"


def _display_font_face():
    """Space Grotesk if someone added it to assets/fonts, else DM Sans."""
    sg = sorted(FONTS.glob("SpaceGrotesk*.ttf"))
    src = sg[0] if sg else FONTS / "DMSans-Variable.ttf"
    return f"@font-face{{font-family:'Display';src:url('{src.as_uri()}');font-weight:100 900}}"


def _inter_faces():
    out = []
    for name, weight, style in [("Regular", 400, "normal"), ("Italic", 400, "italic"), ("Medium", 500, "normal"),
                                ("SemiBold", 600, "normal"), ("Bold", 700, "normal")]:
        out.append(f"@font-face{{font-family:'Body';src:url('{(FONTS / f'Inter-{name}.otf').as_uri()}');"
                   f"font-weight:{weight};font-style:{style}}}")
    return "".join(out)


CSS = f"""
{_display_font_face()}{_inter_faces()}
*{{box-sizing:border-box}}
body{{margin:0;background:{PAPER}}}
.card{{width:1080px;height:1350px;padding:72px 80px;background:{PAPER};color:{INK};font-family:'Body';
  display:flex;flex-direction:column;justify-content:space-between;overflow:hidden}}
.frame{{width:1080px;height:1920px;padding:260px 80px 300px}}
.d{{font-family:'Display';font-weight:700}}
.kicker{{font:600 28px/1.2 'Body';letter-spacing:4px;text-transform:uppercase;color:{BLUE}}}
.muted{{color:{MUTE}}}
.stack{{display:flex;flex-direction:column}}
mark{{background:{HL};color:{INK};padding:0 6px}}
.blue{{color:{BLUE}}}
s{{color:{MUTE}}}
h1,p{{margin:0}}
.line{{display:flex;align-items:center;gap:20px}}
.line .term{{font:700 28px 'Display'}}
.track{{flex:1;position:relative;height:40px;display:flex;justify-content:space-between;align-items:center}}
.track::before{{content:'';position:absolute;left:0;right:0;top:17px;height:6px;background:{BLUE};border-radius:3px}}
.dot{{position:relative;width:26px;height:26px;border-radius:50%;background:{PAPER};border:6px solid {BLUE}}}
.dot.done{{background:{BLUE};border:none}}
.dot.cur{{width:40px;height:40px;background:{BLUE};border:8px solid {AMBER}}}
.c1-arrived{{background:{AMBER};color:{INK};padding:6px 14px;border-radius:10px}}
.foot{{display:flex;justify-content:space-between;align-items:center;font:600 30px 'Body';color:{MUTE}}}
.panel{{background:#FFFFFF;border-radius:28px;padding:40px 48px}}
.panel.blue-bg{{background:{BLUE};color:#FFFFFF}}
.panel.ink-bg{{background:{INK};color:#FFFFFF}}
.h2{{font:700 84px/1 'Display';letter-spacing:-1px}}
.sub{{font:500 34px/1.35 'Body';color:{MUTE}}}
.num{{font:700 36px 'Display';color:{BLUE};flex-shrink:0}}
.sent{{display:flex;gap:28px;align-items:baseline}}
.sent p{{font:500 46px/1.35 'Body'}}
.badge{{width:72px;height:72px;border-radius:50%;background:{INK};color:#fff;display:flex;align-items:center;
  justify-content:center;font:700 36px 'Display';flex-shrink:0}}
.arrow{{display:inline-flex;align-items:center;gap:14px}}
"""

ARROW = ('<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
BOOKMARK = (f'<svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="{BLUE}" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>')

# Shrinks any .fit element until it fits its box (long words, long titles).
FIT_JS = """
for (const el of document.querySelectorAll('.fit')) {
  let size = parseFloat(getComputedStyle(el).fontSize);
  while ((el.scrollWidth > el.clientWidth + 1) && size > 40) { size -= 4; el.style.fontSize = size + 'px'; }
}
"""


def md(text):
    t = html.escape(str(text), quote=False)
    t = re.sub(r"\[\[(.+?)\]\]", r"<mark>\1</mark>", t)
    t = re.sub(r"~~(.+?)~~", r"<s>\1</s>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\{(.+?)\}", r'<span class="blue">\1</span>', t)
    return t.replace("\n", "<br>")


# Invisible sample of both fonts, so they always load (and the renderer can check they did).
PRELOAD = ('<div aria-hidden="true" style="position:absolute;left:-9999px;top:0">'
           "<span style=\"font:500 10px 'Body'\">a</span><span style=\"font:700 10px 'Display'\">a</span></div>")


def page(body, title="Next Stop C1"):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f"<style>{CSS}</style></head><body>{body}{PRELOAD}</body></html>")


def line_bar(stop, arrived=False):
    """stop: 0-5 = current word index; None = all done."""
    dots = []
    for i in range(6):
        if stop is None or i < stop:
            dots.append('<div class="dot done"></div>')
        elif i == stop:
            dots.append('<div class="dot cur"></div>')
        else:
            dots.append('<div class="dot"></div>')
    c1 = '<span class="term c1-arrived">C1</span>' if arrived else f'<span class="term" style="color:{BLUE}">C1</span>'
    return (f'<div class="line"><span class="term" style="color:{MUTE}">B2</span>'
            f'<div class="track">{"".join(dots)}</div>{c1}</div>')


def foot(right):
    return f'<div class="foot"><span>{HANDLE}</span><span>{right}</span></div>'


def card(inner, top, bottom, cls="card"):
    return f'<div class="{cls}" id="root">{top}{inner}{bottom}</div>'


# ---------------------------------------------------------------- word carousel (6 cards)

def word_cards(w, line_no, stop):
    """Return list of (filename, html) for one word."""
    top = line_bar(stop)
    total = 6
    out = []

    pos_label = f"Line {line_no:02d} · Stop {stop + 1} · {w['pos']}"
    ipa = "".join(f"<span>{k} {html.escape(v)}</span>" for k, v in (("UK", w.get("ipa_uk")), ("US", w.get("ipa_us"))) if v)
    cover = f"""
    <div class="stack" style="gap:28px">
      <div class="kicker">{html.escape(pos_label)}</div>
      <h1 class="d fit" style="font-size:{w.get('cover_size', 260)}px;line-height:1.12;padding-bottom:0.06em;letter-spacing:-0.02em;white-space:nowrap;overflow:hidden">{html.escape(w['word'])}</h1>
      <div style="display:flex;gap:40px;font:500 40px 'Body';color:{MUTE}">{ipa}</div>
    </div>
    <div class="panel" style="font:500 46px/1.3 'Body'">{md(w['hook'])}</div>"""
    swipe = (f'<div class="foot"><span>{HANDLE}</span><span class="arrow" style="color:{BLUE}">Swipe {ARROW}</span></div>')
    out.append(("01-cover", card(cover, top, swipe)))

    sents = "".join(
        f'<div class="sent"><span class="num">{i + 1:02d}</span><p>{md(s)}</p></div>' for i, s in enumerate(w["sentences"]))
    context = f"""
    <div class="stack" style="gap:12px"><h1 class="h2 d">In context</h1>
      <div class="sub">Read all three. What do they have in common?</div></div>
    <div class="stack" style="gap:36px">{sents}</div>
    <div class="panel blue-bg stack" style="gap:10px">
      <div class="d" style="font-size:44px;line-height:1.2">Guess before you swipe.</div>
      <div style="font:500 32px/1.35 'Body'">Write your guess in the comments. The answer is on the next card.</div>
    </div>"""
    out.append(("02-context", card(context, top, foot(f"2 / {total}"))))

    senses = "".join(
        f'<div class="panel stack" style="gap:14px;padding:36px 44px"><div class="kicker" style="font-size:24px">{html.escape(m["label"])}</div>'
        f'<div style="font:500 42px/1.35 \'Body\'">{md(m["text"])}</div></div>' for m in w["meanings"])
    meaning = f"""<h1 class="h2 d">What it means</h1><div class="stack" style="gap:24px">{senses}</div>"""
    out.append(("03-meaning", card(meaning, top, foot(f"3 / {total}"))))

    n = w["nuance"]
    rows = ""
    for r in n["rows"]:
        lvl = int(r.get("level", 0))  # 0 = no intensity bars
        bars = "".join(f'<div style="width:22px;height:44px;border-radius:6px;background:{AMBER if i < lvl else "#E4E0D6"}"></div>'
                       for i in range(3)) if lvl else ""
        rows += f"""
      <div style="display:flex;gap:32px;align-items:flex-start;border-top:2px solid {RULE};padding-top:20px">
        <div class="stack" style="gap:14px;width:240px;flex-shrink:0">
          <div class="d fit" style="font-size:52px;line-height:1.05;letter-spacing:-1px">{html.escape(r['word'])}</div>
          <div style="display:flex;gap:6px" aria-hidden="true">{bars}</div>
        </div>
        <div class="stack" style="gap:8px">
          <div style="font:500 32px/1.35 'Body'">{md(r['desc'])}</div>
          <div style="font:italic 400 30px/1.35 'Body';color:{MUTE}">{md(r['example'])}</div>
        </div>
      </div>"""
    up = n["upgrade"]
    nuance = f"""
    <div class="stack" style="gap:12px"><h1 class="h2 d fit" style="white-space:nowrap">{html.escape(n['title'])}</h1>
      <div class="sub">{md(n['subtitle'])}</div></div>
    <div class="stack" style="gap:20px">{rows}</div>
    <div class="panel ink-bg stack" style="gap:10px;padding:32px 44px;font:500 34px/1.35 'Body'">
      <div><span style="color:#B9BCC4">B2 ·</span> {md(up['b2'])}</div>
      <div><span style="color:{AMBER}">C1 ·</span> {md(up['c1'])}</div>
    </div>"""
    out.append(("04-nuance", card(nuance, top, foot(f"4 / {total}"))))

    colls = "".join(
        f'<div class="stack" style="gap:6px;background:#fff;border-radius:24px;padding:22px 40px">'
        f'<div class="d" style="font-size:46px;line-height:1.2;letter-spacing:-1px">{md(c["main"])}</div>'
        f'<div style="font:500 30px/1.35 \'Body\';color:{MUTE}">{md(c["rest"])}</div></div>' for c in w["collocations"])
    coll = f"""
    <div class="stack" style="gap:12px"><h1 class="h2 d">Words that travel with it</h1>
      <div class="sub">Learn the pair, not the word alone.</div></div>
    <div class="stack" style="gap:18px">{colls}</div>"""
    out.append(("05-collocations", card(coll, top, foot(f"5 / {total}"))))

    last = "Next stop: tomorrow." if stop < 5 else "Tomorrow: Sunday review."
    turn = f"""
    <div class="stack" style="gap:32px">
      <h1 class="d" style="font-size:150px;line-height:0.95;letter-spacing:-2px">Your<br>turn.</h1>
      <div style="font:500 46px/1.35 'Body'">{md(w['your_turn'])}</div>
      <div style="font:500 34px/1.4 'Body';color:{MUTE}">The best answers get pinned to the top.</div>
    </div>
    <div class="stack" style="gap:18px">
      <div style="display:flex;align-items:center;gap:24px;background:#fff;border-radius:24px;padding:30px 40px">{BOOKMARK}
        <div style="font:500 34px/1.35 'Body'">Save it. Sunday&#39;s story uses all six words of this line.</div></div>
      <div style="display:flex;align-items:center;gap:24px;background:{BLUE};color:#fff;border-radius:24px;padding:30px 40px">{ARROW}
        <div style="font:600 34px/1.35 'Body'">{last}</div></div>
    </div>"""
    out.append(("06-your-turn", card(turn, top, foot(f"6 / {total}"))))
    return out


# ---------------------------------------------------------------- Sunday story (2 cards)

def story_cards(line):
    top = line_bar(None, arrived=True)
    pills = "".join(f'<span class="d" style="font-size:38px;background:#fff;border-radius:999px;padding:14px 30px">{html.escape(w["word"])}</span>'
                    for w in line["words"])
    st = line["story"]
    cover = f"""
    <div class="stack" style="gap:28px">
      <div class="kicker">Line {line['line']:02d} complete · Sunday story</div>
      <h1 class="d" style="font-size:190px;line-height:0.9;letter-spacing:-3px">Arrival.</h1>
      <div style="font:500 44px/1.35 'Body'">Six stops this week. One short story uses every one of them.</div>
    </div>
    <div class="stack" style="gap:20px">
      <div class="kicker" style="color:{MUTE};font-size:26px">Theme · {html.escape(line['theme'])}</div>
      <div style="display:flex;flex-wrap:wrap;gap:16px">{pills}</div>
    </div>"""
    read = f'<div class="foot"><span>{HANDLE}</span><span class="arrow" style="color:{BLUE}">Read the story {ARROW}</span></div>'
    text = f"""
    <div class="stack" style="gap:36px">
      <h1 class="h2 d">{html.escape(st['title'])}</h1>
      <p style="font:500 {st.get('size', 42)}px/1.5 'Body'">{md(st['text'])}</p>
    </div>
    <div class="panel blue-bg stack" style="gap:8px;padding:36px 44px">
      <div class="d" style="font-size:42px;line-height:1.2">Which stop was hardest?</div>
      <div style="font:500 32px/1.35 'Body'">Tell us in the comments. Tomorrow, Line {line['line'] + 1:02d} departs.</div>
    </div>"""
    return [("01-cover", card(cover, top, read)), ("02-story", card(text, top, foot("2 / 2")))]


# ---------------------------------------------------------------- quizzes

def quiz_cards(quiz, super_quiz=False):
    """quiz = {"lines": [1] or [1,2,3,4], "questions": [{"prompt","hint","options":[a,b,c],"answer":"A","why"}]}"""
    top = line_bar(None, arrived=True)
    qs = quiz["questions"]
    total = len(qs) + 2
    out = []
    lines = quiz["lines"]
    if super_quiz:
        minis = ""
        for ln in lines:
            dots = "".join(f'<div style="position:relative;width:22px;height:22px;border-radius:50%;background:{BLUE}"></div>' for _ in range(6))
            minis += (f'<div style="display:flex;align-items:center;gap:24px"><span class="d" style="font-size:26px;color:{MUTE};width:120px">Line {ln:02d}</span>'
                      f'<div style="flex:1;position:relative;height:22px;display:flex;justify-content:space-between;align-items:center">'
                      f'<div style="position:absolute;left:0;right:0;top:8px;height:6px;background:{BLUE};border-radius:3px"></div>{dots}</div></div>')
        cover = f"""
        <div class="stack" style="gap:28px">
          <div class="kicker">Monthly · the last {len(lines)} lines</div>
          <h1 class="d" style="font-size:200px;line-height:0.9;letter-spacing:-3px">Super<br>quiz.</h1>
          <div style="font:500 44px/1.35 'Body'">{len(lines)} lines · {len(lines) * 6} words · {len(qs)} questions.<br>Answers on the last card. No peeking.</div>
        </div>
        <div class="panel stack" style="gap:22px">{minis}</div>"""
    else:
        ln = lines[0]
        dots = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px;position:relative">'
                       f'<div style="width:34px;height:34px;border-radius:50%;background:{BLUE}"></div>'
                       f'<span class="d" style="font-size:26px;color:{MUTE}">{i}</span></div>' for i in range(1, 7))
        cover = f"""
        <div class="stack" style="gap:28px">
          <div class="kicker">Weekly quiz · last week&#39;s line</div>
          <h1 class="d" style="font-size:200px;line-height:0.9;letter-spacing:-3px">Line {ln:02d}<br>check.</h1>
          <div style="font:500 44px/1.35 'Body'">Six words from last week. {len(qs)} questions.<br>How many can you still use?</div>
        </div>
        <div class="panel" style="position:relative;padding:44px 48px">
          <div style="position:absolute;left:64px;right:64px;top:58px;height:6px;background:{BLUE}"></div>
          <div style="display:flex;justify-content:space-between">{dots}</div>
        </div>"""
    out.append(("01-cover", card(cover, top, foot(f"1 / {total}"))))

    label = "Super quiz" if super_quiz else "Weekly quiz"
    for i, q in enumerate(qs):
        opts = "".join(
            f'<div style="display:flex;align-items:center;gap:32px;background:#fff;border:3px solid {RULE};border-radius:24px;padding:24px 36px">'
            f'<span class="badge">{"ABC"[j]}</span><span class="d" style="font-size:{q.get("option_size", 50)}px;line-height:1.15;letter-spacing:-1px">{md(o)}</span></div>'
            for j, o in enumerate(q["options"]))
        hint = f'<div class="sub">{md(q["hint"])}</div>' if q.get("hint") else ""
        body = f"""
        <div class="stack" style="gap:28px">
          <div class="kicker">{label} · Question {i + 1} of {len(qs)}</div>
          <h1 style="font:600 54px/1.35 'Body'">{md(q['prompt'])}</h1>
          {hint}
        </div>
        <div class="stack" style="gap:20px">{opts}</div>"""
        out.append((f"{i + 2:02d}-q{i + 1}", card(body, top, foot(f"{i + 2} / {total}"))))

    size = 34 if len(qs) <= 6 else 28
    rows = "".join(
        f'<div style="display:flex;gap:24px;align-items:baseline;border-top:2px solid {RULE};padding-top:{14 if len(qs) > 6 else 18}px">'
        f'<span class="num" style="width:56px">{i + 1:02d}</span>'
        f'<span class="d" style="font-size:{size + 4}px;width:70px;flex-shrink:0">{q["answer"]}</span>'
        f'<span style="font:500 {size}px/1.35 \'Body\'">{md(q["why"])}</span></div>' for i, q in enumerate(qs))
    answers = f"""
    <div class="stack" style="gap:12px"><h1 class="h2 d">Answers</h1>
      <div class="sub">Count your points. Comment your score.</div></div>
    <div class="stack" style="gap:{14 if len(qs) > 6 else 18}px">{rows}</div>"""
    out.append((f"{total:02d}-answers", card(answers, top, foot(f"{total} / {total}"))))
    return out


# ---------------------------------------------------------------- daily recall Story (2 frames, 9:16)

def recall_frames(w, stop):
    r = w["recall"]
    top = line_bar(stop)
    opts = "".join(
        f'<div class="panel" style="padding:32px 40px;font:500 40px/1.35 \'Body\'"><strong class="d" style="color:{BLUE}">{k}</strong>&nbsp;&nbsp;{md(r[k.lower()])}</div>'
        for k in ("A", "B"))
    q = f"""
    <div class="stack" style="gap:28px">
      <div class="kicker" style="font-size:30px">Yesterday&#39;s stop</div>
      <h1 class="d fit" style="font-size:220px;line-height:1.12;padding-bottom:0.06em;letter-spacing:-0.02em;white-space:nowrap;overflow:hidden">{html.escape(w['word'])}</h1>
      <div style="font:500 50px/1.35 'Body'">{md(r['question'])}</div>
    </div>
    <div class="stack" style="gap:20px">{opts}</div>
    <div class="panel blue-bg d" style="display:flex;align-items:center;justify-content:center;gap:18px;font-size:40px">Answer in the next frame {ARROW}</div>"""
    ans_key = r["answer"].upper()
    a = f"""
    <div class="stack" style="gap:28px">
      <div class="kicker" style="font-size:30px">The answer</div>
      <h1 class="d" style="font-size:300px;line-height:0.9;color:{BLUE}">{ans_key}</h1>
      <div class="panel" style="font:500 44px/1.4 'Body'">{md(r[ans_key.lower()])}</div>
      <div style="font:500 40px/1.4 'Body';color:{MUTE}">{md(r['why'])}</div>
    </div>
    <div class="panel ink-bg d" style="font-size:44px;text-align:center">Missed it? The post is on our profile.</div>"""
    return [("q", card(q, top, "", "card frame")), ("a", card(a, top, "", "card frame"))]


# ---------------------------------------------------------------- Monday "Line NN departs" Story (9:16)

def departure_frame(line):
    """Teaser for the new line: theme + the 6 days, each with the B2 phrase it will upgrade (word not revealed)."""
    top = line_bar(0)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    rows = "".join(
        f'<div style="display:flex;gap:24px;align-items:baseline;border-top:2px solid {RULE};padding-top:18px">'
        f'<span class="d" style="font-size:34px;color:{BLUE};width:84px;flex-shrink:0">{d}</span>'
        f'<span style="font:500 36px/1.3 \'Body\'">instead of <s>{html.escape(w.get("replaces", ""))}</s></span></div>'
        for d, w in zip(days, line["words"]))
    body = f"""
    <div class="stack" style="gap:24px">
      <div class="kicker" style="font-size:30px">Monday · new line</div>
      <h1 class="d" style="font-size:150px;line-height:1;letter-spacing:-3px">Line {line['line']:02d}<br>departs.</h1>
      <div style="font:500 46px/1.35 'Body'">This week: <mark>{html.escape(line['theme'])}</mark></div>
    </div>
    <div class="stack" style="gap:18px">{rows}</div>
    <div class="panel blue-bg d" style="font-size:40px;text-align:center">Six upgrades. One a day at 08:00.</div>"""
    return card(body, top, "", "card frame")

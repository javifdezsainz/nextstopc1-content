# Next Stop C1 · Content guide

This is the source of truth for writing a line (one week of content). Every weekly run follows it.

## The promise
B2 learners can get by. C1 means saying things with **more precision and nuance**. Each word must be one the follower can **use the same day**: at work, in a message, in a conversation.

## The week
| Day | Feed (08:00 Madrid) | Stories (13:00) |
|---|---|---|
| Mon–Sat | Word carousel, 6 cards | Mon: "Line NN departs" (theme + the 6 B2 phrases, words not revealed). Tue–Sun: recall of yesterday's word |
| Sunday 09:00 | Story carousel using this line's 6 words | |
| Sunday 19:00 | Weekly quiz on **last week's** line (6 questions) | |
| Sunday of lines 5, 9, 13… 19:00 | **Super quiz** on the previous 4 lines (12 questions) instead of the weekly quiz | |

Line 1 has no quiz. For line N: if N > 1 and (N − 1) % 4 == 0 → super quiz on lines N−4…N−1; otherwise weekly quiz on line N−1.

## Choosing the 6 words: every word must pass all five tests
1. **C1 band.** It appears at B2+/C1 in learner vocabulary lists (English Vocabulary Profile, Oxford 5000), or it is a high-frequency phrasal verb or fixed expression at that level.
2. **It upgrades a B2 default.** You can name the plain thing a B2 speaker says instead (`replaces` field): *very busy → swamped*.
3. **Usable today.** It fits a meeting, an email, a chat or small talk. Picture three real situations where it's used this week.
4. **Not literary, rare, technical or slang that dates.** No *sear, etch, poignant, ephemeral*. No exam-only words.
5. **Not used before.** `scripts/validate.py` fails if a word is already in an earlier line.

Group the six around one **theme** people live: busy weeks, disagreeing politely, giving feedback, making plans, small talk, complaining politely, money, feelings at work, hedging, agreeing, apologising, travel problems… Mix parts of speech (adjectives, verbs, phrasal verbs, a noun or expression).

## The word list (Claude Sheet)
Javi manages words in the Claude Sheet **Next Stop C1 — Word list**: https://claude.ai/artifact/QKNrjMWpUwiVxcixpKa316 (Sheet id `bcd30c12-291d-4856-aba8-8a911973f435`, sheet `Words`, columns: Word · Status · Type · Instead of (B2) · Theme · Line · Week of · Notes). Read and write it with the Claude Docs connector (its guide, `topic.sheets`).

| Status | Set by | Meaning |
|---|---|---|
| Proposed | Claude | A suggestion waiting for Javi |
| Accepted | Javi | Use it in an upcoming line |
| Rejected | Javi | Never use it. Read the Notes and avoid similar words |
| Scheduled | Claude | In a line's PR: fill Line and Week of |
| Published | Claude | Its week has gone out |

Each weekly run:
1. Build the line from **Accepted** words first, grouped by theme. Only if fewer than 6 fit one theme, fill the gap with new words that pass the tests below, and say so in the PR.
2. Never use a Rejected word.
3. Set the chosen words to Scheduled with Line and Week of (add rows for any new words).
4. Set Scheduled words whose week has fully passed and whose line is on `main` to Published.
5. Add about 6 new **Proposed** words (with Type, Instead of and Theme), ideally a full theme for a future line.
6. Add rows at the bottom of the table and only change the cells above. Never delete or reorder Javi's rows.

## Fields for each word (see content/lines/line-01.json)
Markup: `[[target]]` yellow highlight · `~~plain B2 word~~` struck through · `{key part}` blue · `**bold**`.

- `word`, `pos`, `ipa_uk`, `ipa_us`, `replaces` (short, under 30 characters: it also appears on the Monday "departs" Story), optional `cover_size` (px, default 260; use ~190 for 3-word items).
- `hook`: one sentence, about 15–20 words. Strike through the B2 default and point to the new word without defining it.
- `sentences`: 3 sentences, each 6–14 words, natural and from daily life or work. Highlight the target. At least two different contexts. They must let a reader **guess** the meaning.
- `meanings`: 3 panels, each label 1–3 words, text under 20 words. Usually: Meaning · Pattern (grammar it takes) · Where to use it, Opposite or a second sense.
- `nuance`: `title` = three related words joined by ` · `, `subtitle` under 10 words, 3 `rows` (word, desc under 12 words, example under 8 words, `level` 1–3 for intensity or length, or 0 when there is no scale), `upgrade` = a B2 sentence and its C1 version.
- `collocations`: 4 items. `main` with the partner word in `{}`, `rest` under 8 words.
- `your_turn`: a prompt that asks for a sentence about the follower's own life.
- `recall`: one A/B question testing **usage** (preposition, pattern, register), not the definition. `answer` "A" or "B", `why` under 18 words.
- `caption`: `Stop N: word 🚇`, one line of context, one line asking for a guess, one question to comment on. No hashtags (the renderer adds them). Under 400 characters.

## Story
`title` 1–2 words, `text` 70–90 words, all six words highlighted (inflected forms are fine), a small real-life scene with a light ending. No names of real people or brands.

## Quizzes
Each question has `prompt` (with `______` for a gap), optional `hint`, 3 `options`, `answer` A/B/C, `why` under 12 words. Use `option_size: 38` when options are full sentences.
Mix question types: gap fill, choose the natural sentence, pick the stronger or softer word, fix the preposition. Every distractor must be a real word or a plausible learner mistake. Spread the correct answers across A, B and C.

## Language
British spelling. Plain, warm, a little playful. Never invent statistics or quotes. Examples must sound like something a real person says.

## Before opening the pull request
1. `python scripts/render.py content/lines/line-NN.json`. If a card is too tall, shorten that text and render again. Never shrink fonts.
2. `python scripts/validate.py` must print OK.
3. Look at the contact sheet (`posts/line-NN/preview.jpg`) and check every card.

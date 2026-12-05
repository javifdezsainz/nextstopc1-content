# Next Stop C1 content repo

Instagram account @nextstopc1: one useful C1 word a day for B2 learners.

- Write content by following `docs/content-guide.md`. It is the source of truth.
- One line (week) = `content/lines/line-NN.json` → `python scripts/render.py content/lines/line-NN.json` → JPEGs and `posts/line-NN/queue.json`.
- `python scripts/validate.py` must pass before a pull request.
- Every new week goes on its own branch `line-NN` as a pull request. Merging it is the owner's approval. Never push content straight to `main`.
- Never edit `state/published.json` by hand: the publish workflow owns it.
- Don't change the design (`scripts/cards.py`) as part of a weekly content run.

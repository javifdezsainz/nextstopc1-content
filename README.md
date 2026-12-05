# Next Stop C1 · content and publishing

Everything behind [@nextstopc1](https://www.instagram.com/nextstopc1/): one useful C1 word a day for B2 learners.

## How it runs
1. **Every Wednesday** a scheduled Claude task picks next week's words from the **word list** (Accepted first), writes the line (6 words, story, quiz, recall Stories), renders all the images and opens a **pull request** called `Line NN · <theme>`.
2. **You review the PR** (the preview image shows every card) and **merge it**. Merging is the approval. Comment on the PR if you want changes.
3. **GitHub Actions publishes** every post at its time (`Publish due posts` workflow, runs hourly) and records it in `state/published.json`.

| Day | Feed | Stories |
|---|---|---|
| Mon–Sat 08:00 | Word carousel (6 cards) | 13:00 recall of yesterday's word |
| Sun 09:00 | Story with the week's 6 words | 13:00 recall of Saturday's word |
| Sun 19:00 | Weekly quiz on last week's line, or the super quiz every 4th week | |

Times are Madrid time. If a PR isn't merged by Monday morning, that week's posts are skipped after 12 hours, never published late in a burst.

## Dashboards
- **Publishing dashboard:** `https://javifdezsainz.github.io/nextstopc1-content/`. Published, scheduled and failed posts with the error, the next post, whether Instagram is connected, and the last run. Rebuilt every hour and after every merge. It's public, like the posts themselves; it never shows keys or tokens.
  One-time setup: **Settings › Pages › Build and deployment › Source: GitHub Actions**.
- **Word list:** the Claude Sheet [Next Stop C1 — Word list](https://claude.ai/artifact/QKNrjMWpUwiVxcixpKa316). Mark words Accepted or Rejected, or add your own as Accepted. The weekly run builds each week from Accepted words and adds new Proposed ones.

## Folders
| Path | What |
|---|---|
| `content/lines/line-NN.json` | The text of each week |
| `posts/line-NN/` | Rendered images + `queue.json` (what goes out when) |
| `highlight/how-it-works/` | The 7 "How it works" Story frames for the profile highlight |
| `docs/content-guide.md` | Rules for choosing words and writing content |
| `scripts/` | `render.py` (images), `publish.py` (Instagram), `status.py` (dashboard), `validate.py` (checks), `highlight.py` |
| `state/` | What has been published, errors, last run (written by the workflow) |

## Connect Instagram (one time)
Automatic **Stories** only work on a **Business** account (Creator accounts can't publish Stories through the API).

1. In the Instagram app: **Settings › Account type and tools › Switch to professional account › Business**.
2. Go to [developers.facebook.com](https://developers.facebook.com/apps) › **Create app**. Pick the use case **Manage messaging & content on Instagram**.
3. In the app: **Instagram › API setup with Instagram login**.
   - Under **App roles › Roles**, add @nextstopc1 as an **Instagram tester**, then accept the invite in Instagram (**Settings › Website permissions › Apps and websites › Tester invites**).
   - Back in **API setup**, section **Generate access tokens**: add the account and click **Generate token**. Log in, allow the permissions, and copy the token. It also shows the account's **Instagram user ID**.
   - The app can stay in development mode: it only publishes to your own account.
4. In this repo: **Settings › Secrets and variables › Actions › New repository secret**:
   - `IG_USER_ID`: the Instagram user ID
   - `IG_ACCESS_TOKEN`: the token
   - `GH_PAT` (for the automatic monthly token refresh): a [fine-grained personal access token](https://github.com/settings/personal-access-tokens/new) for this repository only, with **Secrets: Read and write**.
5. Test: **Actions › Publish due posts › Run workflow** with *dry run* ticked. The log lists what would be published.

The Instagram token lasts 60 days. `Refresh Instagram token` renews it on the 1st of every month. If it ever fails, generate a new token (step 3) and update `IG_ACCESS_TOKEN`.

## Things the API can't do (manual, once)
- **The highlight:** post the 7 images in `highlight/how-it-works/` as Stories, then add them to a highlight called "How it works" with `0-cover.jpg` as its cover.
- **Interactive stickers** (polls, quiz stickers) can't be added through the API. The recall Stories show the answer in a second frame instead.

## Pause or change things
- **Pause publishing:** Actions › Publish due posts › ⋯ › Disable workflow.
- **Change times:** `TIMES` in `scripts/render.py` (applies to newly rendered weeks).
- **Fonts:** headings use DM Sans. To use Space Grotesk, add `SpaceGrotesk[wght].ttf` (from Google Fonts) to `assets/fonts/` and the renderer uses it automatically. Both fonts are under the SIL Open Font License.

## Run it yourself
```bash
pip install playwright requests && playwright install chromium
python scripts/render.py content/lines/line-01.json
python scripts/validate.py
DRY_RUN=1 python scripts/publish.py
```

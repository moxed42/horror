---
name: fgbc-monthly-update
description: Run the Final Girls Book Club monthly website update — research the month's poll options (novels and short stories), write the data/months JSON (pages, avg rating, series, screen adaptations, warnings, origin, debut status), rebuild the site and subpages (home, archive, stats, polls), set the month tagline / social-card image / meeting date, create next month's placeholder, then follow up with poll results, winners and club ratings after the meet. Can also output Discord-ready markdown blocks when asked. Use this whenever the user gives a new month's theme or poll options for the book club, pastes poll screenshots or results, says which books won, gives club ratings or a meeting date, asks for a tagline or link-preview change, or asks to update the Final Girls Book Club site — even if they don't say "skill" or name this file.
---

# FGBC monthly update

The site is generated from JSON by `scripts/build.py` (see `README.md`). A month
goes through four stages; the user usually arrives at each one separately:

1. **Picks** — poll options arrive (screenshots or text) → research → page live.
2. **Results** — poll vote counts → winners + poll breakdown.
3. **After the meet** — club ratings for the winners.
4. **Next month** — theme arrives → placeholder + "coming soon" banner.

Reference example for every field: `data/months/2026-11-scifi-horror.json` and
`data/months/2026-12-dark-fantasy.json`.

## Stage 1: picks

### Inputs to get from the user
- Theme and month label (e.g. "December 2026" / "Dark Fantasy").
- The novel poll and short-story poll options. They come as screenshots or pasted
  text from poll-maker.com / quiz-maker.com (those sites aren't fetchable). Read the
  titles and authors exactly, then **verify author names and titles against the
  books' own listings** — users mistype (e.g. "John" Edward Durham is actually
  Jonathan). Use the corrected form and tell the user.
- Optional: meeting date, tagline choice, which edition (e.g. "the 2025 version").
- Treat every poll option as a pick to write up. Both polls may arrive in separate
  messages; build once you have both (or build novels first and add short works).
- Discord blocks are only written if the user asks (they declined for Dec).

### Research each title (never guess)
Per book: author, original year, pages, avg rating, series, screen adaptations,
debut status, origin country, content warnings, vibe, summary, theme fit.

**Where to look, in order of reliability**
1. **Goodreads and Amazon directly** — `curl --compressed -A "Mozilla/5.0" -L`
   works when the session's network allows those hosts. Goodreads pages carry JSON-LD
   (`ratingValue`, `ratingCount`, `numberOfPages`) — parse it with `python3 -I`.
   Goodreads author pages give birthplace/bio. Amazon gives "Print length".
2. **WebSearch** (works regardless of the allowlist; results are snippets only).
   Use `allowed_domains` to bias toward goodreads/storygraph/amazon/fable/B&N.
3. StoryGraph (`app.thestorygraph.com`) and Barnes & Noble return 403 to scripts;
   Reddit is refused by the tools. Wikipedia works via search snippets. If a source
   is blocked, say so — don't pretend you read it.
4. If WebFetch/curl fail with `ENOTFOUND` or the proxy 403s, the session's network
   allowlist is missing the host. Propose adding the exact hosts with
   `update_environment` (the user approves). Don't work around a denied action.
5. If something is still unfindable, ask for a screenshot or the number (the user
   has copies of the books and will give page counts).

**Field rules**
- `pages`: round to nearest 10 (`~390 pages`). When editions differ, prefer the
  edition the user names; otherwise the common trade edition, and say which.
- `avg_rating`: Goodreads average to one decimal with a star (`4.1★`). For a short
  story with no rating of its own, the *collection's* rating is an accepted stand-in
  (the user chose this for The Autopsy, Worms of the Earth, Cursed Bunny) — but
  first look for the story's own page, and tell the user it's a collection figure.
  Use `N/A` only when nothing credible exists.
- `debut_label`: "Debut novel: Yes/No" (short works: "Debut book: ..."). Verify from
  the author's bibliography; `N/A` if unverifiable.
- `origin`: country the work was originally written in / author's country.
- `cw_tier`/`cw_label`: `mild`/Mild, `moderate`/Heavy, `extreme`/Extreme. Base the
  warnings on sourced reviews / StoryGraph warnings; **say which are drafts**. A wrong
  or invented warning is worse than none — flag uncertainty, and ask for the user's
  help (members read these to opt out).
- `theme_fit`: 1–5, explain the reasoning to the user (a poor fit like The Last
  Question at 2 is fine; say so).
- `vibe` one sentence; `summary` 2–4 spoiler-free sentences. Keep to what's verified.
- `series`: `{"name": ..., "books": [...]}` only for real series; include the book's
  own title in `books`. Flag partial lists you wrote from memory.
- `adaptations`: list of `{"type","title","year"}` for **screen** adaptations that
  credit the work (Film, TV series, TV film, TV episode, Short film, Animated short,
  TV miniseries). Verify each; skip comics, radio, games, loose inspirations, and
  unrelated films with the same name (e.g. the 2015 *Krampus* is not Brom's book).
  Renders as a "🎬 Adapted" pill. Apply to every month a book appears in — a book can
  be picked twice, so grep other months when adding.
- Never fabricate. Follow the user's "N/A, don't explain" convention for gaps.

### Write the month file
- `data/months/YYYY-MM-slug.json`. Fields: `slug`, `theme`, `month_label`,
  `subtitle`, `vote_instructions`, `novels_subtitle`, `short_works_subtitle`,
  `meeting_date` (optional ISO date, renders "Club meeting: Sunday, December 20"),
  `novels`, `short_works`. Every book: `type` (Novel / Short story), `title`,
  `author` ("Name (year)"), `pages`, `debut_label`, `avg_rating`, `theme_fit`,
  `cw_tier`, `cw_label`, `vibe`, `summary`, `warnings`, `origin`, `age_category`,
  `is_winner: false`, plus optional `series`, `adaptations`.
- **`subtitle` is the on-page tagline** (the line under the title). The default is
  "Monthly horror picks for the mortally curious." — override it with the month's
  tagline when the user picks one. It is separate from the link-preview image.
- Write JSON with `json.dumps(..., indent=2, ensure_ascii=True)` + trailing newline
  so diffs stay small.

### Build (order matters)
`build.py <file>` writes `index.html` for *that* month, plus the archive snapshot,
archive index, stats and polls pages. So rebuild everything, **current month last**:

```
for f in $(ls data/months/*.json | grep -v "<current>\|<next-placeholder>"); do
  python3 scripts/build.py $f >/dev/null || echo FAIL $f; done
python3 scripts/build.py data/months/<current>.json
```
Then look at the result (a quick Playwright screenshot of `index.html` is enough)
and check `git status`/`git diff --stat`.

### Tagline + link-preview image
- Offer 8–10 tagline options tied to the books' themes; recommend one. Then:
  `CHROME_PATH=/opt/pw-browsers/chromium-*/chrome-linux64/chrome python3 scripts/gen_social_card.py "tagline" [--santa-hat]`
  (the `--santa-hat` flag is for December only — omit it for other months). Look at
  the PNG before committing.
- Set the same tagline as the month's `subtitle` (above) — otherwise the page still
  shows the old line.
- Discord caches previews by image URL. The build appends `?v=<hash>` to the image
  URL so a regenerated card refreshes — **rebuild after regenerating the card**.
  Tell the user to paste a fresh link (or add `?x` to an old one) to see it.

### Next month's placeholder
When the next theme is announced, create `data/months/YYYY-MM-slug.json` with the
theme, month label, standard subtitle, "Picks coming soon" instructions and empty
`novels`/`short_works`. The current page then shows a "Coming up" banner. Don't pass
the placeholder to `build.py` as the current month until it has picks.

## Stage 2: poll results and winners

When the user gives vote counts (often a screenshot/Discord message or bar-chart
images): 
1. Set `is_winner: true` on the winning novel and short work (only those two).
2. Add two entries to `data/polls.json` (`poll_type` `book` and `short_story`),
   options sorted by votes descending, `percentage` = votes / total option votes,
   rounded (check they sum to 100). Copy the shape of an existing entry.
   - Voter turnout known → `unique_voters`, `poll_submissions` (= voters), 
     `total_option_votes`, `average_votes_per_person` (1 decimal),
     `data_quality: "complete_current"`.
   - Turnout unknown → those four fields `null`, `data_quality: "partial"` (renders
     "Turnout not recorded"; excluded from turnout stats). Ask the user for voters
     and the poll date; update when they send them. `poll_date` isn't rendered.
3. Rebuild all months, commit, push.
Interpret ambiguous chat messages carefully (e.g. "9 points" = 9 votes; "one lover"
likely a typo) and state the reading back to the user.

## Stage 3: club ratings (after the meet)
The user sends each member's rating (a screenshot or a list). Compute the mean,
round to one decimal, and set `club_rating` and `club_rating_count` on that book.
Both fields are needed; it renders as `★3.4 (9)` in the archive list. If a member
rates late, recompute from all ratings and bump the count. If the club didn't rate a
pick, leave it alone. Confirm that the list is complete before publishing.

## Publishing
- The site deploys from `main` (custom domain in `CNAME`). The user normally wants
  updates pushed to `main` and says so ("push to main"). A stop hook also asks for
  commit + push when the tree is dirty.
- Commit message ends with the attribution lines from the session reminder. Verify
  with `git status -sb` that local `main` matches `origin/main`.
- If a push to `main` is denied by the permission classifier, don't work around it:
  push to a feature branch (e.g. `december-dark-fantasy`), tell the user, and merge
  only when they say so.
- Never claim the live site updated — you usually can't load it. Say "pushed; I
  haven't loaded the live site."

## Discord blocks (only if asked)
One fenced `md` block per book, under 2000 characters, no links:

```md
**Title by Author**
- *Page count*: ~XXX pages
- *Content warnings*: warning 1, warning 2.
- *Vibe*: 1-sentence tone/feel.
- *Summary*: 2–4 sentence spoiler-free premise.
```

## Month checklist
- [ ] Theme, month label, meeting date, tagline chosen
- [ ] Poll options verified (author/title spelling), all researched
- [ ] Pages, rating, series, adaptations, debut, origin filled (N/A only if truly unfindable)
- [ ] Warnings marked as drafts to the user
- [ ] All months rebuilt, current last; stats/polls/archive refreshed; looked at it
- [ ] Social card regenerated (+ `--santa-hat` in December), subtitle updated, rebuilt
- [ ] Next month's placeholder created
- [ ] After votes: winners + `polls.json` (+ turnout/date when known)
- [ ] After the meet: `club_rating` / `club_rating_count`
- [ ] Committed, pushed, `git status` clean

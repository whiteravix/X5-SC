# Brief: GUI wrapper for the three top2download scrapers

## Goal

Build one Python file that serves a local web GUI for the three existing
scraper scripts, so they can be run in sequence with live progress and a
results table instead of from the command line.

Deliverable: `overdrive-re/game-store/tools/scrape_gui.py` (single file), run as:

```
python3 tools/scrape_gui.py
```

It starts an `http.server` on 127.0.0.1, opens a browser, and serves an
embedded single-page UI + JSON API. Ctrl-C stops it.

## Why not a static HTML file

Browsers block cross-origin requests to `top2download.biz`, so all fetching
must happen server-side in Python. The HTML is served by the same process
that does the scraping. No CORS hack, no proxy extension.

## Environment (already verified on this machine)

| Component | Version |
|---|---|
| Python | 3.13.5 |
| requests | 2.32.3 |
| beautifulsoup4 | 4.13.4 |
| lxml | 5.4.0 |

Use only the standard library beyond these. No Flask, no FastAPI, no npm,
no build step, no CDN assets — the page must work offline.

## The three tools being wrapped

### 1. Grab game page URLs — `~/Downloads/11/grab_game_urls.py`

Crawl `https://top2download.biz` and collect game page URLs.

- Selector: `a.tile.top2-game-link[href]`
- Follows pagination via `<link rel="next">`
- Skips paths starting with `/game`, `/page`, `/category`, `/tag`, `/author`
- Keeps only same-domain URLs
- Writes `game_urls.txt`, one URL per line
- Current output: 311 URLs

Must be parameterized: base URL, delay, output path.

### 2. Extract metadata — `~/Downloads/11/t2d_meta.py`

Parse a game page for metadata. **Deliberately never reads part URLs** —
it only counts them.

Selectors:
- Title: `.game-title`
- Consoles: `.top2-post-platforms .sr-only`
- Spec rows: `.package-specs .spec-row` → `span` = label, `b` = value
  - Labels: `نسخهٔ بازی`→version, `حجم فایل`→size, `شناسهٔ بازی`→title_id,
    `فریمور مورد نیاز`→firmware, `ریجن`→region
- Download buttons: `button.server-download`
  - attrs: `data-platform`, `data-file-type`, `data-size-label`, `data-post`,
    `data-parts` (JSON array — read only `len()`)

Helpers worth keeping verbatim:
- `norm_size()` — `'50,34 گیگابایت'` → `'50.34 GB'`; translates Persian digits
  `۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩`, maps units GB/MB/TB/KB, comma→decimal point
- Writes `t2d_meta.json` as a list of records with keys:
  `source`, `title`, `consoles`, `title_id`, `version`, `firmware`, `region`,
  `downloads[]` (each: `console`, `format`, `size`, `parts`, `post_id`)

### 3. Extract download links — `/tmp/claude/persian/scrape_links.py`

Read `t2d_meta.json`, re-fetch each page, pull the actual part URLs.

- Reads `data-parts` (full array) and `data-download-url` from
  `button.server-download`
- `slug_of()`: last path segment, lowercased, non-alphanumerics → `_`
- Writes one JSON per game to `native/data/links/<slug>.json`:
  ```json
  {
    "slug": "...", "title": "...", "title_id": "...", "source": "...",
    "downloads": [
      {"platform": "PS5", "type": "exFAT", "size": "45,93 گیگابایت",
       "post": "...", "url": "...txt", "parts": ["...rar", "..."]}
    ]
  }
  ```
- Currently hardcodes `/home/ravix/Downloads/11/t2d_meta.json` and the output
  dir — parameterize both.

## Current data on disk

> **Warning — read before writing any output path.**
> `native/data/links/`, `native/data/urls/`, `link-index.json`,
> `download-servers.txt` and both `missing-games*.txt` are currently
> **untracked but NOT gitignored** in this repo. This repo's `CLAUDE.md`
> says catalog data and real download links must never live here — they
> belong in the private `overdrive-catalog` repo, which is not cloned on this
> machine. One `git add -A` would publish 5,592 download URLs.
>
> The new tool must not make this worse. Default all output to a path outside
> the repo, e.g. `~/xg5-scrape/`, and only write into
> `overdrive-re/game-store/native/data/` if the user explicitly picks that
> path. Do not add ignore rules silently either — report the situation to the
> user and let them decide where the data should live.

Root: `/home/ravix/Claude/overdrive-re/game-store/native/data/`

| Path | Contents |
|---|---|
| `links/` | 311 per-game JSON (tool 3 output) |
| `pages/` | 312 files, Persian `about` paragraphs (separate scraper, not in scope) |
| `urls/` | 308 game dirs, 604 `.txt`, 5,592 URLs (plain-URL export, already generated) |

`urls/` layout, for the export button:
```
urls/<slug>/<build-type>.txt     one plain URL per line
urls/_index.json                 flat list of every file with title/title_id/type/size/parts
```

## UI requirements

Single page, three numbered steps laid out vertically:

**Step 1 — Crawl**
- Input: base URL (default `https://top2download.biz`), delay seconds (default 1.0)
- Button: Start
- Live: pages crawled, URLs found, current URL
- Output: `game_urls.txt` path + count

**Step 2 — Metadata**
- Input: reads step 1's output (or a user-picked file)
- Button: Start
- Live: N/total, ok, failed, elapsed, current title
- Output: `t2d_meta.json` + a table (title, title ID, firmware, region,
  console count, build rows)
- Failed games listed with the error

**Step 3 — Links**
- Input: reads `t2d_meta.json`
- Button: Start
- Live: N/total, ok, failed, elapsed
- Output: `data/links/` + table (title, type, size, part count)
- Click a row → panel showing that build's part URLs, with a Copy button

**Global**
- A log pane at the bottom, monospace, auto-scrolling
- Each step's Run button disabled while any step is running
- All output paths editable, defaulting to the locations above

## Server API shape

```
POST /api/crawl     {base, delay}      -> starts job, returns job id
POST /api/meta      {input, output}    -> starts job
POST /api/links     {input, output}    -> starts job
GET  /api/job/<id>                     -> {state, done, total, ok, failed, log[], results[]}
POST /api/export    {slug, type}       -> plain text body of part URLs
```

Run each job in a background thread; the browser polls `/api/job/<id>` once a
second and renders progress. Concurrency 6 for steps 2 and 3 (matches the
existing `ThreadPoolExecutor` in `scrape_links.py`), 1 for step 1 (the crawler
is serial by design).

## Hard constraints — do not break these

1. **UTF-8 must be forced.** Decode with `r.content.decode('utf-8', errors='replace')`.
   Do NOT use `r.apparent_encoding` or `r.text` — chardet mis-guesses
   Windows-1254 on these pages and produces mojibake in Persian text.
   This exact bug already corrupted 8 game descriptions once.

2. **Scraped link data belongs under `native/data/`.** Never write it into
   `scripts/site/` or any directory that gets published to GitHub Pages.
   The repo must never contain real download links.

3. **Network runs in the user's terminal, not the agent sandbox.**
   The sandbox Bash tool has no direct network access. When testing live
   fetches, run the tool via the terminal tool, not Bash.

4. **No new dependencies.** If something needs a package that isn't in the
   table above, solve it with the standard library instead.

## Verification before declaring done

1. Start the server, load the page in a browser, confirm it renders.
2. Run step 2 against 2–3 known-good URLs from `game_urls.txt` and confirm
   the parsed Persian text is correct (not mojibake) and `norm_size` output
   matches the existing `t2d_meta.json` values.
3. Run step 3 for one game and diff the produced
   `data/links/<slug>.json` against the existing file — URLs must match.
4. Confirm the Stop button kills an in-flight job and the server still serves.

## Reference values for sanity checks

`dead_space`, exFAT, 8 parts. First URL:

```
https://dl3.top2download.com/Dead.Space/PS5/Dead.Space.PPSA03845.v1.000.006.FW4.xx.exFAT.Top2Download.Biz.part01.rar
```

Global totals from the last full run: 311 games, 612 download rows,
604 with parts, 5,592 URLs. Host distribution: dl4 1811, dl 1322, dl6 1122,
dl3 759, dl5 578.

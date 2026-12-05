# XG5 Project

Everything for the XG5 / Overdrive PS5 game store. Start here.

## Folders

| Folder | What it holds |
|---|---|
| `01_Tools/` | Scrapers for `top2download.biz` and their browser GUI. Start here to collect data. |
| `02_Sources/` | The two application repos (`game-store`, `ps5-react`) and the pipeline scripts that build them. |
| `03_Catalog/` | The catalog that GitHub Pages serves to the console. **Separate git repo** (`Xavirplay/xg5-catalog`). |
| `04_Releases/` | Build output (`.exfat`, `.zip`) and checkouts of published releases. |
| `05_Scraped_URLs/` | All scraped data: per-game links, plain URL lists, indexes. **Never commit.** |
| `06_Docs/` | Notes, manuals, handoff briefs. |
| `07_Reference/` | The original upstream Overdrive, frozen. Includes the 2,074-game / 35,447-URL catalog. Reference only, not a source of truth. |

## 01 Tools — scraping

Run with the system interpreter; `requests`, `bs4` and `lxml` are already installed.

```
python3 /home/ravix/Claude/XG5\ Project/01_Tools/url_tool.py --open
```

| File | Purpose |
|---|---|
| `url_tool.py` | The GUI. Three tabs: crawl → metadata → links. This is the normal entry point. |
| `scrape_gui.py` | Same idea, larger build with an export panel. Try it if `url_tool.py` falls short. |
| `grab_game_urls.py` | Tool 1 alone: crawls the site index, writes `game_urls.txt`. |
| `t2d_meta.py` | Tool 2 alone: reads game pages, writes `t2d_meta.json`. Never reads part URLs. |
| `scrape.py` | Tool 3 alone: one page, prints its part URLs to `links.txt`. |
| `probe_ajax.py` | Debugging: dumps `top2Data` and script tags for one page. |
| `ps5_probe.py` | Diagnostic: HTTP listener that logs the PS5's source IP and path. Point the console's proxy at it to see whether console traffic reaches this PC. |

Output goes to `05_Scraped_URLs/` by default — outside both git repos.

The site serves **UTF-8**. Decode with `r.content.decode('utf-8', errors='replace')`.
`r.apparent_encoding` mis-guesses Windows-1254 here and turns Persian into mojibake;
that bug has corrupted data once already. `t2d_meta.py` still uses `r.text` and is
the one file to fix if you see garbled text.

## 02 Sources

| Path | What |
|---|---|
| `game-store/` | The app. `native/` is the PS5 build; `.claude/skills/` has deploy/release/batch runbooks. |
| `ps5-react/` | The PS5 React engine the app is built with. Referenced as `PS5_REACT_DIR`. |
| `pipeline/` | Standalone build scripts: `build_store.py`, exFAT makers, ID patch/retitle, and the original catalog data. |

`build-xg5-catalog.py` and `build-xg5-site.py` (in `game-store/native/scripts/`) resolve
`python3 -m venv` their inputs relative to this folder, so `02_Sources/` must keep this
name and depth. `config.local` in the deploy skill already points at the new paths.

Deploy and release need the real `.claude/skills/overdrive-deploy/config.local`
with `PS5_ADDR` set; it is gitignored and is **not** in the repo.

## 03 Catalog

`xg5-catalog/` is a git checkout of `github.com/Xavirplay/xg5-catalog`, served by
GitHub Pages. It is what the console downloads `games.json`, `data/releases/<id>.json`
and `data/pages/<id>.json` from. It used to live nested inside the app repo; it was
pulled out so a `git add -A` in the app repo could not publish it.

`build-xg5-site.py` writes here. It clears only `games.json`, `features.json` and
`data/`, never `.git`.

## 05 Scraped URLs

| Path | Contents |
|---|---|
| `links/` | One JSON per game from the link scraper (build type, size, part URLs). |
| `urls/<slug>/<type>.txt` | Plain URL lists, one file per build. |
| `urls/_index.json` | Flat index of every file with title, title ID, type, size. |
| `link-index.json`, `download-servers.txt` | Earlier indexes. Superseded by `urls/_index.json`. |
| `missing-games*.txt` | Games with no scraped links yet. |
| `legacy/` | Older single-game output kept for reference. |

Real download links. Do not commit, do not publish. The app repo's policy is that these
live outside it; this folder is that outside.

## Known state

- The app repo (`02_Sources/game-store`) has ~57 uncommitted files — work in progress
  from before this reorganisation, not created by it.
- `03_Catalog/xg5-catalog` has 143 modified files, the regenerated catalog.
- 4 games still have no URLs: Seven Days to Die, Coral Island, Reanimal,
  Star Wars Zero Company.

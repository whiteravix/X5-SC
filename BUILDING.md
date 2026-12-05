# XG5 — build and edit

This repository is the complete source a machine needs to build the XG5 store (PPSA07070) and
edit it. It is private. Nothing here is published automatically.

## Layout

| folder | what it is |
|---|---|
| `game-store/` | the app: `native/` (JSX/JS), `scripts/build.sh`, both exFAT makers, `.claude/skills` |
| `ps5-react/` | the engine (runtime, native host, bundler, tests); `.deps/sdk` is the pinned PS5 payload SDK |
| `catalog/` | the catalogue **build inputs**: `games.json`, `features/config/notices/edits.json`, `data/catalog/part-0..3.json`, `data/catalog-version.json`, `data/releases/`, `data/pages/`, and its tools |
| `catalog-tools/` | the scrape importers (`import-scrapes.mjs`, discovery/scrape scripts) |
| `catalog-editor/` | the local catalogue editor (`catalog-editor.py` + `.html`) |
| `anyps5/` | desktop harness that runs a built exFAT image (`launch.sh`) |
| `docs/` | project notes |

Not included: `04_Releases/builds` (binaries), scraped site data, reference material, `node_modules`, `.build`, `dist`, LLVM. Art folders are included under `catalog/`.

## Build

Linux x86_64, bash, git, node ≥18, python3, zip, sudo (the exFAT step mounts a loop device), and
**LLVM/clang 18** (19 produces a SELF that crashes on the console). Network is needed on the first
build (npm packages and the pinned SDK/ports).

```sh
PS5_LLVM=$HOME/.local/llvm18/bin \
PS5_REACT_DIR="$PWD/ps5-react" \
OVERDRIVE_CATALOG_DIR="$PWD/catalog" \
./game-store/scripts/build.sh
```

`build.sh` runs the app tests, builds the engine and PS5 title, verifies it, writes the exFAT image
and zip into `04_Releases/builds` of the surrounding project (or adjust `BUILDS`), then runs
`catalog/tools/make-xg5-package.mjs` to produce `XG5-Catalog.zip` and, when the art folders are
present, `XG5-Images.zip`.

`PS5_PAYLOAD_SDK` must be a space-free path; if it is not set the script copies `ps5-react/.deps/sdk`
to `$HOME/xg5-sdk`. Versions live in `game-store/native/version.js`; the changelog beside it.

## Catalogue model (0.7.0+)

The app no longer keeps the catalogue in its data folder. It reads an `XG5` folder from Homebrew:

```
/data/homebrew/XG5/
  games.json  features.json  config.json  notices.json  edits.json
  catalog/part-0..3.json  catalog/version
  Images/covers|heroes|logos/<title-id>.(jpg|png)
```

At launch, after the video, it offers **Update from GitHub** (downloads JSON, parts and every
cover/hero/logo from https://whiteravix.github.io/XCat5 into that folder) or **Continue with Local**
(and **Later** to dismiss). No network is used at boot. The console's image loader accepts absolute
file paths for the image pack.

The GitHub catalogue host is the `whiteravix/XCat5` repository (GitHub Pages). The art folders are
not in this backup; fetch them from that repository or use a release's `XG5-Images.zip`. Arvan is no
longer used.

## Editing the catalogue

- `catalog/tools/build-catalog-parts.mjs` merges `games.json` + `data/releases|pages` into
  `data/catalog/part-N.json` and stamps `data/catalog-version.json`.
- `catalog/tools/import-scrapes.mjs --dry` parses the four site scrape folders and reports what it
  would write; without `--dry` it rewrites releases and `games.json`. Scrape roots are env overrides.
- `catalog/tools/make-xg5-package.mjs --out <dir>` builds the `XG5/` folder and the two zips.
- `catalog-editor/catalog-editor.py --catalog catalog --port 8772` is the local preview/editor
  (game pages, release sources, adding games, art uploads). It keeps its backups outside the
  catalogue folder.

## Testing

- App: every `game-store/native/**/*.test.mjs` (`build.sh` runs them).
- Engine JS: `node --test $(find ps5-react/runtime ps5-react/tools -name '*.test.mjs')`.
  `npm test` in `ps5-react` also builds the macOS-only desktop preview and fails on Linux; that is
  expected and not a build input.
- No automated test runs on a real console; testers cover that.

## Running a build locally

```sh
anyps5/launch.sh "$PWD/../04_Releases/builds/XG5-PPSA07070-0.7.0.exfat"
```

The launcher reads the bundle's `var VERSION = "x.y.z"` from eboot and converts the image into
`runs/v<version>/` before starting it. It needs an X11 display.

## Standing rules

- Do not publish a release, push the public `game-store`/`ps5-react` repositories, or upload builds
  unless the owner asks.
- Catalogue edits may be pushed to `whiteravix/XCat5` after a build.
- Keep the app and engine Apache/GPL notices: see each tree's `LICENSE`/`NOTICE` files.

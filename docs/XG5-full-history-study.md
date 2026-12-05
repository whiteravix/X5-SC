# XG5 — Full Chat History Study

Written 2026-10-27. Every Claude session that mentions XG5 was read and studied (49 sessions,
~150 MB of transcripts, Oct 12 → Oct 26). This document is the synthesized record: what
happened, in what order, why, and where everything stands now. Source digests were produced
by parallel study of the raw session JSONLs in `~/.claude/projects/-home-ravix-Claude/`.

---

## 1. How the sessions fit together (the fork map)

Claude Code sessions fork on resume-after-death; the "same chat" often exists as 2–6
byte-identical copies plus retry stubs. The real chain is:

```
ORIGINS (Oct 12–16)
  03353a13 "there is store made for jailbroken" (+7 fork copies: dde1c843, 3f663837,
    08c31a5a, 4966178f, c3898c34, 28ff413c, 88317d03, acd9bd19 — 3 dead stubs, 6 forks)
  b361384e "Reverse overdrive with rea" (Oct 18) — REA 6.7.0 + Ghidra 12.1.4 install
  (pre-history: 608ca7e1 & friends "PS5 homebrew tools & V2ray tunneling feasibility",
   Sep 30–Oct 2 — the homebrew apprenticeship; unrelated: f065d95b, d30aed88)

XG5 v1 (Oct 16–19)
  74d8492c "XG5" (root; contains replayed history back to Oct 12)
  → efba8c36 "XG5 session continuation" (Oct 17–18)
  → 8e8c5ec6 (Oct 18) → 0dc507b0 (Oct 18–19) → 26df8025 (Oct 19)
  (+ retry stubs 702eb201, 7cf21365; retry-clones bfb14932, f2df2832, 4f5723a5, 9a76078a)

XG5-2 / XG5-3 (Oct 20–21)
  06b227ac/255eb681/46ce47df — 3 failed recovery attempts
  → acf27b19 "XG5-2" (Oct 20 14:02) — THE recovery that worked
  → d29f67ff "XG5-3" (Oct 20 18:57)
  → 02a33bdb (failed retry) + 0a8b68cd "XG5-3 follow-up work" (Oct 20–21)
  (separate project, mentions XG5 only in passing: 6ca1cfd3, 71c7f4e6 "RRL Tool")

XG5-4 (Oct 20–26)  — the arc that matters most
  86046608 "XG5-4" root (Oct 20 21:35 → Oct 21 18:59, died on repeated API 400)
  → 178b6c21 (1-minute failed resume stub, Oct 21 19:00)
  → 28e3b1c7 "XG5-4" MAIN (Oct 21 19:00 → Oct 24 21:51, 36.8 MB, died on API 400
     nesting depth) — the biggest transcript of the project
  → 4ca3d21d (Oct 24 21:20 → Oct 25 09:40) — 0.3.4, 0.3.5
  → 7ddc2a07 (Oct 25 09:41 → 13:33) — 0.3.6, 0.3.7
  → 5a629f58 / 7ba85697 / 9a6e4884 (three BYTE-IDENTICAL forks of the same conversation,
     Oct 25 13:33 → 17:00; they differ only in the final "continue" retry timestamp;
     9a6e4884 died on API 400 "At most 8 image(s)"; 0.3.8 + exFAT + pic0 + Settings here)
  88cc7d2c (Oct 25 00:33–00:59) — SEPARATE side session: AnyPS5 questions, PRX libs +
     relinker download, eboot.bin identified. The relink itself never ran.
  bb4d89d1 "XG5-4 activity" (Oct 23 15:48–19:35) — side session: memory cleanup,
     /home/ravix/XG5Project symlink, dist cleanup before a rebuild that never finished.

Fix sessions (Oct 25 22:49 → Oct 26 19:56) — the last activity
  a3a483e6 / 9e47df92 / d30ee3c9 — three copies of the recovery+fix conversation;
     d30ee3c9 is the live one (furthest). Built 0.3.9 (Oct 26 00:36), then fixed the
     0.3.9 download-display regression by reverting download-queue.js to the 0.3.8
     mapping — died on 429 quota_exhausted before verification. Quota reset Oct 27 07:08.
```

---

## 2. Era-by-era history

### 2.1 Origins (Oct 12–16) — "there is store made for jailbroken"

Origin message (verbatim): *"there is store made for jailbroken ps5 that does every thing.
it install from hombrew with exfat or folder. it downloads and then extract if it compresed
even part files then install the game itself. but what we want to do is to reverse engineer
it so we can make our own. one thing i wanna change is the links it downloading… i want the
app now to download games from my website and links."* Sources given: `morluto/rea`,
`half144/overdrive-releases`.

- The inspiring store: **Overdrive (PPSA99058)** by half144, closed source.
- Dissection truth: **not React Native** — a **Lapy app** (Lua+QuickJS runtime): `eboot.bin`
  (PS5 SELF) + `lapy.elf` + `lapy-manifest.json` + helpers (`rar-extract.elf`,
  `pkg-installer.elf`, `browser-capture.elf`).
- Catalog embedded in eboot's QuickJS bundle at offset 0x1a07690: 1,856 games (1,050 PS5 /
  806 PS4). Per-game releases/pages load at runtime from `/app0/data/…`. Release entry
  fields include `format (ffpfsc/exfat/binary)`, `source`, `flow`, `archivePassword`,
  `volume`, `record` (multi-part grouping). Release IDs = `r` + 12 hex of
  sha256(url+label+platform).
- Flows: `sourceKind()` → direct/page/browser/dlc/unavailable; named provider flows
  (vikingfile/akirabox/mediafire/datanodes) go through the embedded browser + captcha +
  `browser-capture.elf`. Direct hosts/extensions get plain HTTP GET.
- Target source: **top2download.biz** (Iranian WordPress site) + `dl*.top2download.com`.
  Links are escaped JSON inside rendered HTML script tags (`\/`, `&quot;`), not in
  `content.rendered`. Site rate-limits; user's proxy must be bypassed.
- **Version Zero** (Oct 13): data-only patched PPSA99058 build (catalog 1.4 MB → 67 KB,
  148 games) — **booted on console, links worked**. First contact success.
- Failed: PPSA99058 → PPSA77077 binary rename — broke `lapy-manifest.json` hashes →
  launch-then-close. **Standing law born: never byte-patch binaries; retitle only via
  source build.**
- Downloader regression observed here first: 500 MB → 300 MB during connection drops
  (race between writer threads and `ftruncate`/committed accounting in `network.cpp`).
- exFAT image spec learned from `make-exfat.sh`: 64 KiB clusters, 512-byte sectors, app at
  image root; sizing formula pads ×1.25 + 64 MiB floor (the "increases size" script the
  user later rejected).

### 2.2 XG5 v1 (Oct 16–19) — the source build

- `build_store.py` scraper v3 (WP REST API + escaped-JSON regex) → 148 games matched.
- Toolchain stood up on Debian: **ps5-payload-sdk 0.42, LLVM pinned to 18.1.8** (clang 19
  produces SELF header flags `0x60030000` instead of known-good `0x68030000`; also needs
  lld-18 + libclang-common-18-dev). Persistent toolchain later at `/home/ravix/.local/llvm18`.
- Rebrand to **XG5 / PPSA07070**, contentId `UP9000-PPSA07070_00-XG50000000000000`.
- **Remote catalog design**: user: *"rember that i dont want cataloge in app i want it hosted
  in git hub or vercel"* → GitHub Pages + bundled catalog removed entirely. Repo
  `Xavirplay/xg5-catalog` created, Pages live; `REMOTE_BASE` re-pointed; module-load
  consumers made lazy (search haystacks, FACETS, Spotlight).
- App wouldn't launch (launch-then-close): hooks-order crash fixed, Overdrive splash removed,
  500 ms startup network delay + locale readFile try/catch applied — **console still never
  booted a source build in this era**. Era ends Oct 19 02:14 with an untested fix build.
- Docker `--privileged` exFAT flow (137 MiB image) invented; later replaced (2.5).
- Downloader counter-drop root-caused; `connections: 64 → 16` applied in source.

### 2.3 XG5-2 / XG5-3 (Oct 20–21) — the app starts working

- User provided console logs → **the real crash root cause**: six module-scope catalog
  captures (`export const FIRST_POPULAR = \`popular:${POPULAR[0].id}\`` etc. in
  PopularRail/CdnRail/TopCharts/GenreRail/Suggestions) evaluated while remote catalog was
  still empty → module-eval crash (`bundle=0` in app.log). All replaced with render-time
  computes + `fromCatalog()` memo. The clang-18/500ms/locale fixes were wrong-layer.
- **Native 4 MiB `maxBytes` cap** (`network_api.cpp:167`) vs catalog's 8 MiB request →
  synchronous TypeError hidden by bare catch. Fixed; `console.error` wired to app.log.
- **First fully working version: v0.3.0** (16:36 Oct 20 build — user downloaded and
  installed a game with it).
- Migration popup removed, updater feed repointed to user's repo, Overdrive dial removed.
- Pause/resume restart-at-zero still broken (checkpoint discards final snapshot; deeper
  cause: releases carry no `sizeBytes`/`sha256`, so checkpoint identity is fragile).
- Catalog enrichment: user's `t2d_meta.py` scraped **311 game pages**; **Persian about-text
  scrape** for all 311 into `native/data/pages/` (1,202 paragraphs); link re-scrape →
  **5,592 part URLs**; `data/urls/<slug>/<build>.txt` ×604 files (dead_space/exFAT.txt
  proven byte-identical to the user's links.txt). 172 scraped games not yet in catalog.
- "Links not downloadable" diagnosed as proxy/DNS fake-IP (198.18.x.x), not bad data.
- Hosts: dl4 (225 games), dl6 (136), dl3 (100), dl (90), dl5 (53).

### 2.4 XG5-4 root (Oct 20–21) — the project reorganizes

- **`/home/ravix/Claude/XG5 Project/` created** with 7 numbered folders (01_Tools …
  07_Reference) + README; catalog Pages repo pulled out of the app repo (link-exposure fix);
  memory files `xg5_project.md`, `xg5_launch_failures.md`, `xg5_project_layout.md`.
- User renamed the catalog repo to `Xavirplay/XG5-C`; Pages sites created for XG5-C
  (catalog) and Xavirplay/XG5 (releases, "for later").
- **Catalog v2 built**: `02_Sources/pipeline/build_catalog.py`; 364 cards (279 PS5 / 85
  PS4), 304 works (60 dual-platform), 5,592 releases, 503 sets, validated 0 errors/0
  warnings via `check2.mjs` (runs the app's own releaseSets/describeSource/workKey +
  engine downloadArtifact).
- Critical pre-ship catch: `format:"binary"` + `.binary` filenames (engine throws
  "filename and format disagree" otherwise); labels without trailing dash before "part N";
  NFKD strip-before-normalize (™ expansion bug); duplicate release IDs fixed.
- **Identity rule settled**: upstream title match first → URL-embedded ID second → page
  `title_id` last. 6 shared IDs known (CUSA23827 CoD ×3, PPSA01474, PPSA02632, PPSA03775,
  PPSA08560, PPSA27836). `ident2.py` written but not yet run at session death.
- Standing rules set here: *"from now on every work realting Xg5 is from this folder"*;
  *"in cataloge dont mention top2downad. if there is any source section just call it
  source 1"*; URLs keep real hostnames; *"abort the task with about this game just leave
  empty"* (pages ship `about: []`); *"dont translate game titles"*; Overdrive's catalog
  read-only; flag raised that XG5-C was **public** while holding real links.

### 2.5 XG5-4 main (Oct 21–24) — Persian, reporting, engine swap, 0.3.1–0.3.3

- Catalog 371 cards (284 PS5 / 87 PS4) with the identity rule applied; committed `b1ac048`
  and pushed to Xavirplay/XG5-C; REMOTE_BASE repointed.
- **Persian support built into the engine**: HarfBuzz shaper analysis showed the Farsi yeh
  (U+06CC) renders as dotted Arabic yeh with Noto Sans Arabic → **Vazirmatn v33.003** wired
  in (`text_fonts.py` persian script span, `text_shaper.cpp` per-run face choice).
- fa.json (~400 strings: buttons/errors/instructions/tabs only, per user rule); En/Fa header
  buttons replaced the language sheet; bilingual Notice popup (user's warning text later).
- **Report feature**: ReportLink.jsx + Cloudflare Worker `xg5-reports` deployed
  (xg5-reports.drivet.workers.dev) — then dropped per user: *"a cloadflare worker wont work
  for iran ips"*, later: *"only put the link of https://github.com/Xavirplay/XG5/issues in
  links not working. no log in or anything only direct them there."*
- **0.3.1** (Oct 23 22:24, user rejected "0.3.0-beta.1"): DownloadSheet ("Choose console
  version"), engine right-stick scrolling, L1/R1 reach En/Fa, link descriptors English-only
  in all locales, catalog mirror **whiteravix/XCat5** created (Pages live, REMOTE_BASE
  repointed) per user's account split: Xavirplay = releases/issues, whiteravix = catalog.
- **0.3.2** (Oct 24 16:54): real pause/resume fix attempt — 196-line `network.cpp`
  keep-partial-ranges patch (checkpoint 'P5RDL001' v2). Resumed correctly the **first**
  time; failed 2nd/3rd with "no matching checkpoint" → restart from 0.
- **0.3.3** (Oct 24 20:52): user said *"copy their engin"* → **replaced network.cpp/hpp/
  network_api.cpp wholesale with upstream MyLuxy/overdrive's** (keep-partial patch
  discarded); queue consumes `completedBytes`; `setTotal()` "X of Y" totals;
  `oneCardPerWork` (371 → 307 cards); title ID on link rows; fixed tick column; bare
  issues URL. **Introduced the regression**: `progress.completedBytes ?? progress.written ?? 0`
  keeps a real 0 → **downloaded-data stuck at 0** (user's video report 21:26). Diagnosed
  by 21:30; the fix edit was never applied — session died on API 400 nesting depth 21:51.
- Side session bb4d89d1 (Oct 23): memory cleanup, `/home/ravix/XG5Project` symlink, dist
  cleanup; its rebuild never finished. ps5upload references purged from all memory files.

### 2.6 XG5-4 tail (Oct 24–25) — the Overdrive 1.0.9 era, 0.3.4–0.3.8

- **0.3.4** (Oct 24 22:53): display fix `job.written = Math.max(...)` — insufficient.
- **0.3.5** (Oct 25 09:33): follow-engine count, zero-tick guard, pause flush — resume
  still reset. Real cause pinned: **16 MiB ranges never close on slow downloads → empty
  checkpoint → honest restart at 0**.
- Side session 88cc7d2c (Oct 25 00:33): AnyPS5 is a PS5 *emulator* for commercial games —
  XG5 (homebrew for jailbroken 12.4 Y2JB) does not run on it. Downloaded AnyPS5 v0.1.3
  PRX libs → `~/Claude/libs/`, relinker binary + USAGE.md; identified `dist/PPSA07070/`
  eboot.bin as the relink input; **the relink was never performed** (session died on
  upstream connection lost).
- **0.3.6** (11:14): user provided Overdrive 1.0.9 exFAT (*"rember that this is the newst
  build i tested"*) → engine C++ proven byte-identical to our base; ported v1.0.9 config
  exactly: 4 MiB fresh ranges (16 MiB only when resuming a checkpoint), reuse checkpoint
  size on resume, 64 connections, v1.0.9 progress rule. *"kinda fixed."*
- **0.3.7** (12:01): invented `setTotal` removed (honest totals); **stall watcher ported
  verbatim** (90 s, 10 restarts, dlproxy.uk/FileKeeper hosts only); `restarting` flag.
- Unbuilt fixes queued: ShadowMount publish-to-homebrew + launch migration (Overdrive
  issue #42 pattern), game version beside ID (`PPSA17221 · v1.044.000`), tick follows
  `viewing` not `current`.
- **0.3.8** (15:04, 17,242,655 B): PS-menu tile background (`sce_sys/pic0.png` = XG5 logo,
  1920×1080); **Settings page** (speed Unlimited/25/10/5 MB/s, Delete PKGs after install,
  Vibration, Language en/فارسی); فارسی button; startup notice Persian body + GitHub line;
  **Game Formats Help** block (FormatsHelp.jsx, Persian-mode only): "PFS - Folder - Exfat
  for All Firmwares / PS5 PKG up tp 11.60 FW / keep PKG option / report on Github".
- **exFAT**: user: *"now find the tools to make exfat. not the one that increases size."*
  → adopted Overdrive's script verbatim, only change slack 128 MiB → 8 MiB →
  **`04_Releases/builds/XG5-PPSA07070-0.3.8.exfat`, 66,060,288 B (63 MiB), fsck clean**.
- **Death**: 0.3.8 bug reports (popup Persian clip, Settings crash, remove Top Rated) were
  queued; at 16:33 the exFAT skill save started (the SKILL.md write **did complete**), then
  accumulated session images (4 video-frame batches + screenshots) hit the
  **400 "At most 8 image(s) may be provided in one prompt"** cap at 17:00. Dead.

### 2.7 Fix sessions (Oct 25 22:49 → Oct 26 19:56) — 0.3.9 and the last revert

- Recovered the cleared chat from disk (first attempt hit 400 context_length 305k/262k;
  succeeded by reading transcripts from disk). The recovery summary **conflated eras**: the
  eboot/AnyPS5/PRX work actually lives in 88cc7d2c, not in the cleared fork.
- Overnight (user's 23:27 bug list): **0.3.9 built Oct 26 00:36** — popup root cause found
  (fa body 377 bytes vs the engine's **255-byte-per-Text-node cap** → split into two Text
  nodes + wider box), Settings crash hardened (`Icon name="languages"` →
  `paths.map()` of undefined; `setRateLimit`/icon bindings landed in native.js; Icon made
  never-throw), Top Rated removed from bar and L1/R1 order, FormatsHelp moved above
  screenshots, L1/R1 step+open in one press (RTL-aware). **0.3.9 is the last build.**
- Oct 26 19:00 user report (the pasted chat): *"you changed somthing in downloading that we
  fixed before while downloading nothing shows of how much data being downloaded… progress
  bar wont progress. make it like 0.3.8"* → diagnosis: 0.3.9's queue had mapped
  `job.written` to `completedBytes` (fully-closed ranges only) instead of 0.3.8's live
  `progress.written`. Revert applied to `download-queue.js` (single path →
  `progress.written || 0`; multi-volume path → 0.3.8 inline expression; leftover `setTotal`
  helper + `checkpointRangeBytes` deletes removed; **stall watch kept but rebased on live
  bytes**). RowProgress/StatsStrip verified untouched — "UI was always correct; it was fed
  zeros". Claim: "Progress mapping is now byte-identical to 0.3.8."
- Verification never completed: the queue test was already broken pre-change (imports
  `package-cleanup.js` → pulls `react`, unresolvable from the app dir); the assistant
  stashed the file to test the baseline → **429 quota_exhausted 19:50** (reset Oct 27
  07:08) → user "continue" → same 429 → dead.
- **Live-tree state Oct 27 (corrected)**: the fix session's revert was **over-reverted** — it
  compared against the Oct-22 committed baseline (0.3.1-era), not the actual 0.3.8 tree, and
  wrongly restored plain `progress.written` display plus the baseline's hardcoded 16 MiB
  ranges. True 0.3.8 (recovered verbatim from the 0.3.6/0.3.7 transcript edits on Oct 27):
  progress rule `const completedBytes = progress.completedBytes ?? progress.written ?? 0;
  if (completedBytes > 0 || !written) written = completedBytes` in both paths, **4 MiB fresh
  ranges** (16 MiB single / 32 MiB parts on checkpoint resume, via `checkpointRangeBytes`
  plumbing, dropped on restart), stall watch counting
  `received + (completedBytes ?? written)`. All restored Oct 27; RowProgress/StatsStrip
  untouched throughout (the UI was always right — it was fed the wrong numbers). The queue
  test suite is runnable again (gitignored resolution shims for `@ps5-react/core` and
  `embedded-react` under `ps5-react/node_modules`, plus a `game-store/node_modules` symlink;
  the breakage was the uncommitted PKG-cleanup feature dragging the engine runtime into the
  test graph after a dependency reinstall wiped the old symlinks) — **137/137 queue tests,
  10/10 install-location, 5/5 errors pass**. VERSION stays 0.3.9; **still no build exists
  with the fix** — the installed 0.3.9 shows the broken counter until the next build.

---

## 3. Version history

| Ver | Built (UTC) | What changed |
|---|---|---|
| Version Zero | Oct 13 | Data-only patched Overdrive PPSA99058 — booted, links worked |
| 0.3.0 | Oct 20 ~16:36 | First source build that fully works: module-eval crash + 4 MiB cap fixed; user installed a game |
| 0.3.1 | Oct 23 22:24 | DownloadSheet, stick scroll, En/Fa buttons, XCat5 mirror, issues-only report link |
| 0.3.2 | Oct 24 16:54 | Keep-partial-ranges engine patch (1st resume OK, 2nd/3rd failed) |
| 0.3.3 | Oct 24 20:52 | Upstream Overdrive engine wholesale; completedBytes; X-of-Y; 307 cards. Broke: count stuck at 0 |
| 0.3.4 | Oct 24 22:53 | Math.max display fix. Broke: froze at pre-pause value |
| 0.3.5 | Oct 25 09:33 | Follow-engine count, zero-tick guard. Broke: resume reset (16 MiB ranges) |
| 0.3.6 | Oct 25 11:14 | Overdrive 1.0.9 config exact: 4 MiB fresh ranges, 64 conns. "kinda fixed" |
| 0.3.7 | Oct 25 12:01 | Honest totals (setTotal removed), stall watcher verbatim |
| 0.3.8 | Oct 25 15:04 | pic0 tile bg, Settings page, فارسی, notice, FormatsHelp. + 63 MiB exFAT 15:57 |
| 0.3.9 | Oct 26 00:36 | Popup 255-byte split, Settings crash hardening, Top Rated removed, L1/R1 one-press |
| 0.3.10 | Oct 28 02:41 | **True 0.3.8 queue restored** (4 MiB ranges + `completedBytes ?? written`), vibration 50%, notice rewrapped, empty `-extracted` folder cleanup, PKG folder cleanup |
| 0.3.11 | Oct 28 17:47 | **Sizes in the catalog** (per-release from the feed, summed per set), red size on link rows, set total seeded so bar + total show from first byte. Current build |

---

## 3a. The 0.3.10–0.3.11 rescue (what happened after this study was first written)

The fix session's revert was **wrong**, and this is the single most important correction in this
document. It compared against the last *commit* (Oct 22, 0.3.1-era) instead of 0.3.8, because
0.3.2→0.3.9 were never committed. Comparing to the commit threw away two things 0.3.8 had:

1. **4 MiB fresh ranges** (the 0.3.6 fix that actually made resume work) — the tree was back on
   hardcoded 16 MiB, which would have restarted downloads from zero again.
2. **`completedBytes ?? written`** with the never-take-zero guard — 0.3.8's real display rule.

Both were recovered verbatim from the 0.3.6/0.3.7 transcript edit records and restored in 0.3.10
alongside the user's three requests. The test harness was un-runnable (the PKG-cleanup feature
pulled the engine runtime into the test graph after node_modules lost its old symlinks); three
gitignored resolution shims under `ps5-react/node_modules` fix that without touching app code.

Then 0.3.11 closed the remaining display gap, whose cause was in the **data**, not the UI: the
catalog builder wrote `sizeBytes: null` on every release, so there was no total to draw a bar
against, and a set's total stayed null until *every* volume reported. Fixed at the source (per-part
sizes in `build_catalog.py`, summed in `release-sets.js`, seeded in the queue) — 5,591 of 5,592
entries now carry a size, and all 503 sets resolve to their exact page total.

**Lesson worth keeping:** in this repo a "revert to the last good version" must be done against the
transcript record, never against git — the shipped work lives in the working tree, not in commits.

---

## 4. Standing rules (project law, verbatim)

- *"now from now on every work realting Xg5 is from this folder"* — everything lives in
  `/home/ravix/Claude/XG5 Project/` (symlink `/home/ravix/XG5Project`).
- Never byte-patch compiled binaries (lapy-manifest sha256 law); retitle only via source build.
- Never commit real links/passwords to the app repo; catalog never bundled in the app —
  always fetched from the static host; scraped data lives outside the app repo.
- *"Never publish anything unless the owner asks for it. A fix ends at a merged PR."*
- *"in cataloge dont mention top2downad. if there is any source section just call it
  source 1."* — but URLs keep real hostnames (*"no leave url names"*).
- *"dont translate game titles"*; pages ship `about: []`; translations limited to
  buttons/errors/instructions/tabs; Persian-mode-only for install hint + FormatsHelp.
- One card per work (PS4+PS5 share a page); duplicates removed.
- *"im on token paln"* — minimum viable code, cost-aware.
- Builds go to `04_Releases/builds/` (*"i told you build should be in realeses folder"*).
- *"after tests dont build i got edits"* — never build until the user says.
- Copy Overdrive 1.0.9's engine rules exactly rather than inventing (*"cant you just copy
  every rule that overdrive 1.0.9 has for downloading?"*).
- Account split: Xavirplay = releases/issues (XG5), whiteravix = catalog (XCat5) + app
  repos (game-store, ps5-react).
- Report link is a bare `https://github.com/Xavirplay/XG5/issues` — no workers, no login
  (Cloudflare Workers blocked for Iranian IPs).
- Environment: no network in Bash (use terminal tool for git/gh/curl); scratch in `$TMPDIR`,
  never `/tmp`; write scripts to files and run `python3 -I` (heredocs get intercepted);
  space in "XG5 Project" path breaks venvs and prospero-clang (use the symlink or quote);
  LLVM must be 18.1.8 (`/home/ravix/.local/llvm18`); space-free SDK path mandatory
  (`$TMPDIR/ps5sdk`); desktop preview is macOS-only — **the UI is only ever seen on console**.

---

## 5. Technical map (where everything lives)

- **App**: `02_Sources/game-store` (native C++ + JS, titleId PPSA07070, v0.3.9 in tree);
  engine: `02_Sources/ps5-react`; build: `PS5_LLVM=… python3 tools/cli.py build --app-dir …
  --sdk $TMPDIR/ps5sdk` → `02_Sources/ps5-react/dist/PPSA07070.zip`.
- **Downloader**: `game-store/native/state/download-queue.js` (JS queue) over
  `native/shared/network.{cpp,hpp}` + `network_api.cpp` (byte-identical to upstream
  MyLuxy/overdrive since 0.3.3). Progress contract: `progress.written` = live bytes,
  `completedBytes` = fully-closed ranges only; v1.0.9 rule
  `if (completedBytes > 0 || !written)`. Stall watcher: 90 s, 10 restarts, only
  dlproxy.uk/FileKeeper hosts. Checkpoint 'P5RDL001'. Ranges: 4 MiB fresh, checkpoint size
  on resume. 64 connections.
- **Catalog**: `03_Catalog/xg5-catalog` (checkout) → pushed to **whiteravix/XCat5** (live,
  371 entries → 307 in-app cards via oneCardPerWork); pipeline
  `02_Sources/pipeline/build_catalog.py`; validation `check2.mjs`; identity rule
  upstream-title → URL id → page title_id.
- **Scraping**: `01_Tools/` (url_tool.py GUI, t2d_meta.py, grab_game_urls.py, scrape.py,
  ps5_probe.py — never run); output to `05_Scraped_URLs/` (never commit). UTF-8 forced
  (apparent_encoding → Windows-1254 mojibake bug).
- **Releases**: `04_Releases/builds/` — XG5-PPSA07070-0.3.8.exfat (63 MiB, Oct 25) + old
  137 MiB image (Oct 18, removal pending). exFAT script = Overdrive's verbatim, slack 8 MiB.
- **Reference**: `07_Reference/overdrive-source/` (frozen upstream), `~/Downloads/od-new`
  (MyLuxy/overdrive clone used for the engine swap), AnyPS5 v0.1.3 PRX libs at
  `~/Claude/libs/` + relinker (the PKG-conversion experiment, never completed).
- **Skills**: `.claude/skills/` in the app repo (overdrive-deploy with gitignored
  `config.local` PS5_ADDR, overdrive-release, batch runbooks) + `make-exfat` skill
  (saved Oct 25 20:04, the last successful write before the image-limit death).
- **Console**: jailbroken 12.4 Y2JB; logs at `/data/ps5-react/PPSA07070/app.log`
  (+app.prev.log); ShadowMountPlus mounts exFAT images (port 10101); elfldr :9021;
  user behind Iranian DPI (proxy fake-IPs 198.18.x.x — bypass for link tests).

---

## 6. Open items as of Oct 28 (current resume point)

**Done since the Oct 27 list:** 0.3.10 built (queue restored, vibration 50%, notice rewrap,
folder cleanup), 0.3.11 built (catalog sizes, red size on rows, working bar/total), test harness
repaired (143 queue / 13 release-sets / 13 sources / 10 install-location green), catalog pushed
to XCat5 (`eb26ef0`, live and serving sizes).

Still open:

1. **Nothing is committed in the app repo** — 0.3.2→0.3.11 all live in the working tree
   (~20 modified files). A `git checkout` would wipe the shipped work. Commit before any risky
   edit.
2. Old 137 MiB `XG5-PPSA07070.exfat` (Oct 18) in `04_Releases/builds/` — removal undecided.
3. `Xavirplay/XG5-C` deletion (planned once XCat5 confirmed working) — never confirmed done.
4. Update-feed 404 (publishing-side; `Xavirplay/XG5` releases repo has no releases).
5. GitHub line in startup notice is plain text, not pressable (flagged, never decided).
6. Persian translations never formally approved by the user; popup warning wording is
   Claude's.
7. 4 games still without URLs (site pending): Seven Days to Die, Coral Island, Reanimal,
   Star Wars Zero Company.
8. AnyPS5 PKG conversion (side experiment in 88cc7d2c): relinker never actually run.
9. One release of 5,592 has no parseable size (feed block lacked one) — shows no size rather
   than a guess.
10. Per-part sizes are the set's total split evenly; the set total is exact and the bar
    self-corrects once the engine reports each true part size.

# XG5 0.7.0 patches — image-cache + last-part + space-resume

**Folder:** `patches-0.7.0/` on `whiteravix/X5-SC` (main).

These are source overlays only. Original tree under `game-store/` is unchanged until you confirm and merge.

## Status of this folder (2026-12-06)

| File | On GitHub | Notes |
|------|-----------|--------|
| `README.md` | yes | this file |
| `native/game/art.js` | yes | OK |
| `native/state/catalog-location.js` | yes | OK |
| `native/ui/Cover.jsx` | yes | cacheArtOnLoad on onLoad |
| `native/ui/GameLogo.jsx` | yes | cacheArtOnLoad on onLoad |
| `native/game/GameHero.jsx` | **partial** | needs replace from zip (Meta incomplete) |
| `native/state/catalog.js` | **placeholder** | **use zip** (~44 KB) |
| `native/state/download-queue.js` | **missing** | **use zip** (~98 KB) |

**Complete files:** project folder `artifacts/XG5-0.7.0-patches.zip` and `artifacts/BackUp/game-store/native/`.

SHA-256 of the full sources to copy:

```
fd743f3bcd943f14a375695b29aa8555c85ebb90b0587005f58d6d5375436439  catalog.js
77b647a5ed28280aa766ff6eba72a042bc9c743307921121db1836b3459db70b  download-queue.js
8bd579b5d175eb98e5170ea38231fd6f4773cca467d448d5ecf6af7679bc72c0  GameHero.jsx
```

Copy those three from the zip into this folder (or into live `game-store/native/`), then build.

## Image flow (requested)

1. **Prefer local** `XG5/Images/{covers|heroes|logos}/<gameId>.*` when present (`artIndex` + `hostArt`).
2. **Otherwise keep remote** URLs from `games.json` (GitHub) so covers/heroes/logos still load while browsing.
3. **On successful Image load** of a remote URL, `cacheArtOnLoad` downloads a copy into the local Images folder (by game id). Next launch uses local; no bulk fetch at startup.
4. **Lazy**: only as cards/pages render (Cover / GameLogo / GameHero + existing `prefetchWhenSettled`). Not a sudden full catalog image download.
5. Users offline from GitHub can still drop files manually into `XG5/Images/...`; those are preferred immediately.

### Files touched for images

| Path | Change |
|------|--------|
| `native/state/catalog.js` | `hostArt` keeps remote when local missing; added `cacheArtOnLoad` |
| `native/ui/Cover.jsx` | onLoad → `cacheArtOnLoad(id, 'cover', uri)` |
| `native/ui/GameLogo.jsx` | onLoad → `cacheArtOnLoad(id, 'logo', uri)` |
| `native/game/GameHero.jsx` | Backdrop onLoad → `cacheArtOnLoad(id, 'hero', uri)` when hero URL loaded |

`syncImages` during full "Update catalogue" is unchanged (still bulk-fills the pack when the user chooses Update).

## Last-part download bugs

Users reported downloads stopping on the last volume for "no space" or ending with a corrupted last part.

### Causes found

1. **Incomplete last volume accepted**: after `task.done`, `part.completed = true` was set without checking on-disk size. When the host never reported `progress.total`, `part.total` stayed null, so the post-all-parts "short" check was skipped → extract of a truncated last volume.
2. **Space check skipped when destination path existed**: `if (!fs.exists(part.destination) && free < need)` meant a partial last part did not re-check free space; drive could fill during earlier volumes and the last part would fail mid-write or leave a short file.

### Fixes in `native/state/download-queue.js`

- After each part finishes: compare on-disk size to `part.total ?? part.options.expectedBytes`. If short by more than 64 bytes, clear the partial, throw incomplete-part error (resume re-fetches that volume only).
- Final short check also uses `options.expectedBytes` when `part.total` is null.
- Space is re-checked before **every** volume (including the last), not only when the destination path is missing.

## No space left → always resumable

If free space runs out at **any** stage (enqueue, mid-download volume, or extraction):

| Stage | What is kept | After freeing space |
|-------|--------------|---------------------|
| Before / during download | Partial file + queue job (`failed` or `paused`) | **Resume** continues from checkpoint |
| Multi-part set | Finished volumes + short partial of the current one | **Resume** re-checks space, finishes remaining volumes |
| Extraction | Full download (archives/volumes) on disk; partial extract folder is cleared on next try | **Resume** unpacks again from the kept download |

Messages explicitly say the download is kept and to free space then resume. Space is **re-checked on resume** before writing more. Failover to another source is **not** attempted for space/storage errors (would not help).

## Build status (0.7.0 binary)

This environment does **not** have the PS5 React framework required for a full console build. `version.js` on origin is already `0.7.0`. These are source patches only.

**To produce the console build:**

1. Overlay `patches-0.7.0/game-store/native/` (with the three full files from the zip) onto your `game-store/native/` tree.
2. `npm run build -- --app-dir native` against your `ps5-react`, then `make-exfat` → `XG5-PPSA07070-0.7.0.exfat`.

When confirmed, say so and we can push these into the live `game-store/` tree.

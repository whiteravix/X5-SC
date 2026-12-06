# XG5 0.7.0 patches — image-cache + last-part + space-resume

**Folder:** `patches-0.7.0/` on `whiteravix/X5-SC` (main).

These are source overlays only. Original tree under `game-store/` is unchanged until you confirm and merge.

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

This environment does **not** have the PS5 React framework (`PS5_REACT_DIR`) required to run:

```text
npm run build -- --app-dir game-store/native
make-exfat … → XG5-PPSA07070-0.7.0.exfat
```

`version.js` on origin is already `0.7.0`. The changes here are source patches only.

**To produce the console build on a machine that has the toolchain:**

1. Copy the files under `patches-0.7.0/game-store/native/` over the matching paths in your `X5-SC/game-store/native/` checkout (or merge them).
2. From the game-store release skill / your usual build host:
   - `npm run build -- --app-dir native` (against your `ps5-react`)
   - pack with `make-exfat` → `XG5-PPSA07070-0.7.0.exfat` (+ zip)
3. Or say the word and we can **push these patches into the live `game-store/` tree** so you build from GitHub.

## How to test (source / device)

1. Overlay these files on a 0.7.0 tree and build, or wait for a branch push.
2. Empty `XG5/Images` + GitHub catalog → covers appear as you scroll; files appear under `XG5/Images/covers/<id>.*`.
3. Relaunch offline → already-visited games keep local art.
4. Multi-part download with low free space near the end → incomplete-part or space error; free space → Resume continues without re-downloading finished volumes.
5. Extract with no room → row says download is kept; free space → Resume extracts.

When confirmed, say so and we can push to live `game-store/` and/or guide the release steps on your build machine.

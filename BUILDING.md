# Building XG5 from this repository

This repository holds the app, the engine and the payload SDK. It is enough to build
`PPSA07070` on any Linux x86_64 machine with the prerequisites below — nothing from the
author's computer is needed.

## Layout

```
game-store/          the app (native/, web/, landing/, scripts/)
ps5-react/           the engine (native/, runtime/, tools/, docs/, patches/)
ps5-react/.deps/sdk/ the PS5 payload SDK, with bin/prospero-clang
04_Releases/builds/  where build.sh writes its artifacts
```

`overdrive-catalog/` is **not** in this repository (it holds catalog data and real links).
Clone it beside `game-store/`, or point `OVERDRIVE_CATALOG_DIR` at it. `build.sh` stops with
"no catalog at …" without it. Only `store/games.json` is read by the build.

## Prerequisites

| Item | Notes |
|---|---|
| Linux x86_64, bash, git | |
| Node.js ≥ 18 | tests and `npm run build` |
| Python 3 | engine tools |
| zip | packaging the image |
| clang/LLVM **18** | **not 19** — clang 19 produces a SELF that crashes on the console. Either install (`clang-18 llvm-18 lld-18 libclang-common-18-dev libclang-cpp18 libllvm18`) or use a private copy and set `PS5_LLVM` to its `bin` directory |
| sudo **or** docker | only for the exFAT image step (it mounts the image) |

The SDK is already in the repo. The rest of the engine's dependencies (ports, fonts,
React, QuickJS) are downloaded during the build from the pinned URLs and SHA-256 hashes in
`ps5-react/dependencies.lock.json`, so the build machine needs network access to GitHub.

## Environment

```sh
export PS5_PAYLOAD_SDK=~/xg5-sdk          # space-free path; build.sh copies the repo SDK here
export PS5_LLVM=~/.local/llvm18/bin       # clang 18 bin directory (default if unset)
export OVERDRIVE_CATALOG_DIR=~/overdrive-catalog
```

`PS5_REACT_DIR` defaults to `../ps5-react` from `game-store/`, which is the layout above.

## Build

```sh
cd game-store
./scripts/build.sh
```

It runs every `*.test.mjs`, builds the title with the SDK, verifies the ELF/SELF and ZIP,
makes the 64 KiB-cluster exFAT image, and writes to `../04_Releases/builds/`:

- `XG5-PPSA07070-<version>.exfat`
- `XG5-PPSA07070.exfat.zip` (the asset name the in-app updater looks for)

Checks worth knowing:

- `xxd -s 24 -l 4 ps5-react/dist/PPSA07070/relauncher.elf` must read `68030000`.
- The build stops at the first failing step; `build.sh` prints the failing command.

## exFAT without sudo

`scripts/make-exfat.sh` mounts the image and needs root. Alternatives in the same folder:

- `make-exfat-docker.sh` — runs the same maker in a `--privileged` Debian container.
- `make-exfat-linux.sh` — no-root path for environments that allow `mkfs.exfat` only.

## The catalog the app reads

The app fetches its live catalog at startup from `REMOTE_BASE` (`native/state/catalog.js`,
XOR-packed). It currently points at `https://xcat5.wikigames.ir`. The catalog repository is
built separately; this repository does not contain it.

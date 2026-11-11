# X5-SC

The XG5 PS5 game store, as one buildable source tree.

| Folder | What it is |
|---|---|
| `game-store/` | The app: `native/` (console app), `web/` (storefront), release scripts |
| `ps5-react/` | The engine the app is built with |

## Build

The build script expects a catalog checkout beside `game-store/`:

```
X5-SC/
  game-store/
  ps5-react/
  overdrive-catalog/    <- private catalog, cloned separately
```

Then, on the build machine (LLVM 18 and the payload SDK are described in
`game-store/CLAUDE.md`):

```sh
game-store/scripts/build.sh
```

It runs the tests, builds `ps5-react`, makes the exFAT image and zips it under
`04_Releases/builds/` beside the checkout.

For a test build without the private catalog, point it at the bundled sample:

```sh
OVERDRIVE_CATALOG_DIR=game-store/native/data/sample game-store/scripts/build.sh
```

## exFAT image

`build.sh` calls `game-store/scripts/make-exfat.sh` (needs root and
`mkfs.exfat`). Two standalone variants are included:

- `game-store/scripts/make-exfat-linux.sh` — root + loop mount, Linux
- `game-store/scripts/make-exfat-docker.sh` — same inside a Docker container

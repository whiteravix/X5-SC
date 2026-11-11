# X5-SC

The XG5 PS5 game store, as one buildable source tree.

| Folder | What it is |
|---|---|
| `game-store/` | The app: `native/` (console app), `web/` (storefront), release scripts |
| `ps5-react/` | The engine the app is built with |

## Build

The build script expects the private catalog checkout beside `game-store/`:

```
X5-SC/
  game-store/
  ps5-react/
  overdrive-catalog/    <- cloned separately (private)
```

Then, on the build machine (LLVM 18 and the payload SDK are described in
`game-store/CLAUDE.md`):

```sh
game-store/scripts/build.sh
```

It runs the tests, builds `ps5-react`, makes the exFAT image and zips it under
`04_Releases/builds/` beside the checkout.

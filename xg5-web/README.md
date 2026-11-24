# xg5-web payload

A standalone ELF that serves XG5 over the console's LAN address, the way Orbit Store does.

- build: `make` (uses `/home/ravix/xg5-sdk/bin/prospero-clang`); the result `xg5_web.elf` is copied
  into `02_Sources/game-store/native/` so it ships inside the app folder.
- start: the app calls `Payloads.run('xg5_web.elf', 'start')` 5 s after the catalog opens, after
  probing `http://127.0.0.1:8090/api/health` so a running server is not started twice.
- lifetime: the ELF loader starts it as its own process. Closing the app leaves it running; a
  console restart ends it unless a payload manager starts it at boot.
- routes today: `/` (small page), `/api/health`, `/api/catalog/part-0…3` (the catalog's merged
  parts, read from `/data/XG5/state/catalog/part-N.json`).

There is no pairing code, by request: every device on the LAN can call the API. Add a token before
exposing download or delete actions.

Next: queue/download routes, artwork proxy/cache, and the full web UI.

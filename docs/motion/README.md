# XG5 — storyboard animation

Motion-graphics build of the 15-frame XG5 storyboard (logo intro → app store
flow → install). Everything is drawn procedurally: no upscaled bitmaps, so the
output is a crisp 1080×1920 file at any length.

```
out/xg5-storyboard.mp4        1080×1920 · 30 fps · 25.4 s · H.264 + AAC
out/xg5-storyboard-silent.mp4 same, no audio track
out/xg5-storyboard.wav        the soundtrack, synthesised in audio.py
```

## Render

```bash
cd "06_Docs/motion"
python3 render.py --video out/xg5-storyboard-silent.mp4 --workers 3   # ~7 min on 4 cores
python3 audio.py                                                      # ~20 s
ffmpeg -y -i out/xg5-storyboard-silent.mp4 -i out/xg5-storyboard.wav \
       -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart \
       out/xg5-storyboard.mp4
```

Review stills without encoding anything:

```bash
python3 render.py --stills 2.8,5.2,9.0,12.6     # -> out/stills/t*.png
```

## Timeline

| time | scene | beats |
|---|---|---|
| 0.0–7.1 | logo | controller in, camera punch on the pad, ring + X, XG5 lockup |
| 6.7–10.8 | home | header, carousel rises, tap → empty cover card |
| 10.45–15.5 | product | page push, format sheet, Exfat select, download press, "Download added" |
| 15.15–19.2 | downloads | progress 0 → 52 → 100 %, completion flash, queued item |
| 18.85–23.4 | install | Install button, press, "App installed" |
| 23.2–25.4 | end card | XG5 wordmark, fade out |

Scene boundaries overlap by 0.35 s; the overlaps use dip-to-black or a push,
chosen per boundary in `TIMELINE` in `render.py`.

## Files

| file | what it is |
|---|---|
| `draw.py` | canvas in a virtual 1080×1920 space, 2× supersampling, easing, transitions |
| `icons.py` | small SVG-path rasteriser + the lucide icons the app uses (gamepad, download, shield…) |
| `logo.py` | pulls the X / G5 / full wordmark out of `src/logo_src.png` (the project's own `xg5-store.png`) |
| `scenes.py` | the five scenes + end card, each a pure function of time |
| `render.py` | timeline, transitions, parallel renderer, ffmpeg pipe |
| `audio.py` | synthesised soundtrack (drone, whooshes, UI ticks, bell) |
| `src/` | storyboard reference and the brand logo source |

## Notes

- `SS = 2` in `draw.py` is the supersample factor. Halve it for a fast preview,
  double it for a 4K master.
- Everything is authored in virtual 1080×1920 coordinates, so changing the output
  size is one constant, not a layout rewrite.
- The app screens use placeholders ("App Name", `1.2 GB`) exactly like the
  storyboard. Swap `product_body()` / the downloads card for real catalogue data
  when this becomes a real promo.

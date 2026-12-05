"""Timeline + encoder for the XG5 storyboard animation.

    python3 render.py --stills 1.0,2.4,5.2      # dump review frames
    python3 render.py --video out/xg5.mp4       # full render
"""
import argparse
import os
import subprocess
import sys
import time

from PIL import Image

import scenes
from draw import (BG, SS, VH, VW, clamp, dip, downsample, ease_in_out_cubic, fade_to,
                  seg, zoom)

HERE = os.path.dirname(os.path.abspath(__file__))

# name, absolute start, duration
TIMELINE = [
    ("logo",      0.00, 7.10, scenes.scene_logo,      "zoomfade"),
    ("home",      6.70, 4.10, scenes.scene_home,      "zoomfade"),
    ("product",  10.45, 5.05, scenes.scene_product,   "push"),
    ("downloads", 15.15, 4.05, scenes.scene_downloads, "fade"),
    ("install",  18.85, 4.55, scenes.scene_install,   "pushback"),
    ("endcard",  23.20, 2.25, scenes.scene_endcard,   "fade"),
]


def bounds(i):
    n, s, d, fn, tr = TIMELINE[i]
    return s, s + d


def _push(a, b, p, direction=-1):
    """direction -1: new screen comes from the right."""
    w, h = a.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    off = int(direction * p * w)
    out.alpha_composite(a, (off, 0))
    out.alpha_composite(b, (off + w, 0) if direction < 0 else (off - w, 0))
    return out


def _zoomfade(a, b, p):
    e = ease_in_out_cubic(p)
    return dip(zoom(a, 1 + 0.45 * e), zoom(b, 1.10 - 0.10 * e), p)


def _fade(a, b, p):
    e = ease_in_out_cubic(p)
    return dip(a, zoom(b, 1.08 - 0.08 * e), p)


def transition(kind, a, b, p):
    if kind == "push":
        return _push(a, b, p, -1)
    if kind == "pushback":
        return _push(a, b, p, +1)
    if kind == "fade":
        return _fade(a, b, p)
    return _zoomfade(a, b, p)


def frame_image(T):
    active = []
    for i, (name, s, d, fn, tr) in enumerate(TIMELINE):
        e = s + d
        if s <= T <= e:
            active.append(i)
    if not active:
        return Image.new("RGBA", (VW * SS, VH * SS), tuple(BG) + (255,))

    if len(active) == 1:
        i = active[0]
        name, s, d, fn, tr = TIMELINE[i]
        return fn(T - s, d).to_pil()

    i, j = active[0], active[1]
    a_start, a_end = bounds(i)
    _, b_end = bounds(j)
    p = clamp((T - TIMELINE[j][1]) / max(0.001, (a_end - TIMELINE[j][1])))
    ai = TIMELINE[i][3](a_end - TIMELINE[i][1], TIMELINE[i][2]).to_pil()
    bi = TIMELINE[j][3](0.0, TIMELINE[j][2]).to_pil()
    if T - TIMELINE[j][1] > 0.02:
        bi = TIMELINE[j][3](T - TIMELINE[j][1], TIMELINE[j][2]).to_pil()
    return transition(TIMELINE[j][4], ai, bi, p)


TOTAL = 25.40


def render_video(path, fps=30, start=0.0, end=TOTAL, crf=17):
    n = int(round((end - start) * fps))
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{VW}x{VH}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
        "-x264-params", "aq-mode=3:aq-strength=1.0",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-movflags", "+faststart", path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for k in range(n):
        T = start + k / fps
        img = frame_image(T)
        im = downsample(img.convert("RGB"), VW, VH)
        fade = seg(T, TOTAL - 0.95, TOTAL - 0.05)
        if fade > 0:
            im = fade_to(im.convert("RGBA"), BG, fade).convert("RGB")
        proc.stdin.write(im.tobytes())
        if k % 30 == 0:
            el = time.time() - t0
            eta = el / (k + 1) * (n - k - 1)
            print(f"  {k}/{n} frames  {el:6.1f}s elapsed  eta {eta:5.1f}s", flush=True)
    proc.stdin.close()
    proc.wait()
    print(f"done -> {path}  ({n} frames, {time.time() - t0:.1f}s)")


def dump_stills(times, outdir):
    os.makedirs(outdir, exist_ok=True)
    for T in times:
        t0 = time.time()
        im = downsample(frame_image(T).convert("RGB"), VW, VH)
        p = os.path.join(outdir, f"t{T:05.2f}.png")
        im.save(p)
        print(f"{p}  ({time.time() - t0:.2f}s)")


def render_parallel(path, fps=30, workers=3):
    total_frames = int(round(TOTAL * fps))
    per = total_frames // workers
    cuts = [0]
    for i in range(1, workers):
        cuts.append(i * per)
    cuts.append(total_frames)
    parts, procs = [], []
    for i in range(workers):
        a, b = cuts[i] / fps, cuts[i + 1] / fps
        part = os.path.join(os.path.dirname(os.path.abspath(path)) or ".", f"_part{i}.mp4")
        parts.append(part)
        procs.append(subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "--video", part,
             "--start", f"{a:.6f}", "--end", f"{b:.6f}", "--fps", str(fps)],
            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    if any(p.returncode for p in procs):
        raise SystemExit("a worker failed")
    lst = os.path.join(os.path.dirname(os.path.abspath(path)) or ".", "_parts.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{os.path.basename(p)}'\n")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat",
                           "-safe", "0", "-i", lst, "-c", "copy", path])
    for p in parts:
        os.remove(p)
    os.remove(lst)
    print(f"done -> {path}  ({total_frames} frames, {workers} workers)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--dir", default=os.path.join(HERE, "out", "stills"))
    ap.add_argument("--video", default="")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=TOTAL)
    ap.add_argument("--workers", type=int, default=0)
    a = ap.parse_args()
    if a.stills:
        dump_stills([float(x) for x in a.stills.split(",") if x.strip()], a.dir)
    if a.video:
        if a.workers > 1 and a.start == 0.0 and a.end == TOTAL:
            render_parallel(a.video, a.fps, a.workers)
        else:
            render_video(a.video, a.fps, a.start, a.end)

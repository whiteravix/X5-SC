"""Sound design for the XG5 storyboard animation -- synthesised from scratch.

Pure python on purpose: no numpy on this box. Everything is additive: a low
drone bed, filtered-noise whooshes on the camera moves, impacts on the logo
hits, and short UI ticks on each tap.
"""
import array
import math
import random
import wave

SR = 44100
DUR = 25.45
N = int(SR * DUR)
rnd = random.Random(7)

dry = array.array("f", [0.0]) * N


def _env(i, n, attack, release):
    """0..1 window with a raised-cosine attack and release."""
    a = int(attack * n)
    r = int(release * n)
    if i < a:
        return 0.5 - 0.5 * math.cos(math.pi * i / max(1, a))
    if i > n - r:
        return 0.5 - 0.5 * math.cos(math.pi * (n - i) / max(1, r))
    return 1.0


def tone(freq, t0, dur, amp, attack=0.01, release=0.3, harm=(1.0,), sweep=None):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    for i in range(n):
        if 0 <= i0 + i < N:
            p = i / n
            f = freq * (sweep(p) if sweep else 1.0)
            ph = 2 * math.pi * f * (i / SR)
            s = sum(h * math.sin(ph * (k + 1)) for k, h in enumerate(harm))
            dry[i0 + i] += amp * s * _env(i, n, attack, release)


def noise(t0, dur, amp, lp=0.05, hp=0.0, attack=0.15, release=0.4, curve=1.0):
    """Filtered noise burst. lp/hp are one-pole coefficients (0..1)."""
    i0 = int(t0 * SR)
    n = int(dur * SR)
    y = 0.0
    yh = 0.0
    for i in range(n):
        if not (0 <= i0 + i < N):
            continue
        x = rnd.uniform(-1, 1)
        y += lp * (x - y)                      # low pass
        if hp:
            yh += hp * (y - yh)                # extra smoothing
            v = y - yh
        else:
            v = y
        dry[i0 + i] += amp * v * _env(i, n, attack, release) ** curve


def thump(t0, amp=0.5, dur=0.55):
    tone(52, t0, dur, amp, attack=0.004, release=0.75,
         harm=(1.0, 0.45, 0.2), sweep=lambda p: 1.0 + 0.9 * (1 - p) ** 2)


def click(t0, amp=0.10, freq=2600):
    i0 = int(t0 * SR)
    n = int(0.05 * SR)
    for i in range(n):
        if 0 <= i0 + i < N:
            e = math.exp(-i / (0.006 * SR))
            dry[i0 + i] += amp * e * math.sin(2 * math.pi * freq * i / SR)


def ding(t0, amp=0.22):
    for f, a, d in ((784, 1.0, 0.9), (1176, 0.5, 0.7), (1568, 0.28, 0.5)):
        tone(f, t0, d, amp * a, attack=0.004, release=0.85, harm=(1.0,))


# ------------------------------------------------------------------ bed
# low drone that runs under the whole piece
tone(55, 0.0, DUR, 0.085, attack=0.12, release=0.35, harm=(1.0, 0.35, 0.12))
tone(82.5, 0.0, DUR, 0.045, attack=0.18, release=0.4, harm=(1.0, 0.2))
# slow shimmer that swells across the logo build
tone(220, 2.3, 3.2, 0.020, attack=0.45, release=0.5, harm=(1.0,),
     sweep=lambda p: 1.0 + 0.004 * math.sin(p * 18))
tone(329.6, 4.2, 2.9, 0.014, attack=0.5, release=0.55)

# ------------------------------------------------------------------ logo
noise(1.15, 1.55, 0.11, lp=0.02, attack=0.85, release=0.25, curve=1.6)   # punch riser
thump(2.92, 0.42)
noise(2.7, 0.9, 0.09, lp=0.06, attack=0.2, release=0.6)                  # ring wash
noise(3.95, 0.95, 0.10, lp=0.035, attack=0.5, release=0.35, curve=1.4)   # G5 slide
thump(4.78, 0.5)
ding(4.82, 0.10)
noise(6.35, 0.7, 0.05, lp=0.01, attack=0.4, release=0.6)                 # transition out

# ------------------------------------------------------------------ home
click(7.02, 0.06, 1800)
click(7.30, 0.04, 2100)
click(9.02, 0.11, 1500)                                                  # tap
noise(9.0, 0.35, 0.035, lp=0.12, attack=0.02, release=0.7)

# ------------------------------------------------------------------ product
click(11.55, 0.06, 1900)                                                 # format sheet in
click(12.62, 0.07, 2400)                                                 # select exfat
click(13.05, 0.05, 2000)
click(13.32, 0.10, 1300)                                                 # download press
noise(13.35, 0.45, 0.03, lp=0.10, attack=0.02, release=0.8)
click(14.15, 0.06, 1900)                                                 # added sheet

# ------------------------------------------------------------------ downloads
for k in range(14):                                                      # data ticks
    click(15.75 + k * 0.19, 0.018 + 0.01 * (k / 14), 3200)
tone(330, 18.55, 0.5, 0.05, attack=0.01, release=0.8, harm=(1.0, 0.4))
ding(18.6, 0.07)

# ------------------------------------------------------------------ install
click(19.35, 0.06, 1800)
click(20.10, 0.11, 1300)                                                 # install press
noise(20.12, 0.4, 0.03, lp=0.10, attack=0.02, release=0.8)
ding(20.65, 0.16)                                                        # installed

# ------------------------------------------------------------------ master
peak = max(abs(v) for v in dry) or 1.0
gain = 0.72 / peak
# gentle fade in / out
fade_in = int(0.25 * SR)
fade_out = int(1.3 * SR)
out = array.array("h", [0]) * N
for i in range(N):
    v = dry[i] * gain
    if i < fade_in:
        v *= i / fade_in
    if i > N - fade_out:
        v *= (N - i) / fade_out
    v = max(-1.0, min(1.0, v))
    out[i] = int(v * 32000)

with wave.open("out/xg5-storyboard.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(out.tobytes())
print("wrote out/xg5-storyboard.wav", f"{N/SR:.2f}s peak={peak:.3f}")

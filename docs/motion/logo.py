"""XG5 wordmark, taken from the project's own brand asset.

The PNG is white-on-transparent, so its alpha channel *is* the logo shape and
can be recoloured / scaled to any size without quality loss.
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "logo_src.png")

# glyph bounds in the source asset (measured from the alpha channel)
ROW = (72, 410)
X_COL = (59, 453)
G5_COL = (453, 1198)
G_COL = (453, 830)
S5_COL = (830, 1198)

_cache = {}


def _load():
    im = Image.open(SRC).convert("RGBA")
    a = im.getchannel("A")
    white = Image.new("RGBA", im.size, (255, 255, 255, 255))
    white.putalpha(a)
    return white


def glyph(name, height):
    """White wordmark piece scaled to `height` virtual px. Cached."""
    key = (name, int(round(height)))
    hit = _cache.get(key)
    if hit is not None:
        return hit
    src = _load()
    cols = {"full": (X_COL[0], G5_COL[1]), "X": X_COL, "G5": G5_COL,
            "G": G_COL, "5": S5_COL}[name]
    crop = src.crop((cols[0], ROW[0], cols[1], ROW[1]))
    k = height / (ROW[1] - ROW[0])
    w = max(1, int(round(crop.width * k)))
    h = max(1, int(round(height * 2)))  # rendered supersampled
    out = crop.resize((w * 2, h), Image.LANCZOS)
    _cache[key] = out
    return out


def size(name, height):
    """Virtual (w, h) of a glyph drawn at `height`."""
    src = _load()
    cols = {"full": (X_COL[0], G5_COL[1]), "X": X_COL, "G5": G5_COL,
            "G": G_COL, "5": S5_COL}[name]
    w = (cols[1] - cols[0]) / (ROW[1] - ROW[0]) * height
    return w, height

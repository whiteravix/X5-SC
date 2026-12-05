"""Drawing core for the XG5 storyboard animation.

Everything is authored in a virtual 1080x1920 space and rendered at SS scale,
then downsampled once per frame -- that is what gives clean edges from PIL,
which has no anti-aliasing of its own.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SS = 2                      # supersample factor
VW, VH = 1080, 1920         # virtual canvas size

# ---------------------------------------------------------------- palette
BG      = (9, 9, 10)
WHITE   = (255, 255, 255)
DIM     = (138, 138, 145)
DIM2    = (96, 96, 103)
SKEL    = (58, 58, 64)
SKEL_D  = (36, 36, 41)
STROKE  = (58, 58, 65)
PANEL   = (17, 17, 19)
BLACK   = (0, 0, 0)

_FONTS = {
    "bold":  "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "reg":   "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "black": "/usr/share/fonts/truetype/lato/Lato-Black.ttf",
    "heavy": "/usr/share/fonts/truetype/lato/Lato-Heavy.ttf",
    "lb":    "/usr/share/fonts/truetype/lato/Lato-Bold.ttf",
    "lm":    "/usr/share/fonts/truetype/lato/Lato-Medium.ttf",
    "lr":    "/usr/share/fonts/truetype/lato/Lato-Regular.ttf",
}
_font_cache = {}


def font(key, size):
    """Size is in virtual px; cached at supersampled resolution."""
    k = (key, int(round(size * SS)))
    f = _font_cache.get(k)
    if f is None:
        f = ImageFont.truetype(_FONTS[key], int(round(size * SS)))
        _font_cache[k] = f
    return f


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, a, b):
    """Normalised progress of t inside [a, b], clamped to 0..1."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def ease_in_cubic(p):
    return p ** 3


def ease_in_out_cubic(p):
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def ease_out_quint(p):
    return 1 - (1 - p) ** 5


def ease_in_quint(p):
    return p ** 5


def ease_out_expo(p):
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)


def ease_in_expo(p):
    return 0.0 if p <= 0 else 2 ** (10 * p - 10)


def ease_out_back(p, s=1.9):
    c3 = s + 1
    return 1 + c3 * (p - 1) ** 3 + s * (p - 1) ** 2


def pulse(p, peak=0.5):
    """0 -> 1 -> 0."""
    return 1 - abs(p * 2 - 1) if 0 <= p <= 1 else 0.0


# ---------------------------------------------------------------- canvas
class Canvas:
    """RGBA drawing surface addressed in virtual 1080x1920 coordinates."""

    def __init__(self, bg=BG, w=VW, h=VH):
        self.w, self.h = w, h
        self.col = bg
        self.img = Image.new("RGBA", (w * SS, h * SS), tuple(bg) + (255,))
        self.d = ImageDraw.Draw(self.img)

    # -- construction helpers -------------------------------------------
    @classmethod
    def transparent(cls, w=VW, h=VH):
        c = cls.__new__(cls)
        c.w, c.h = w, h
        c.col = None
        c.img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        c.d = ImageDraw.Draw(c.img)
        return c

    def copy(self):
        c = Canvas.__new__(Canvas)
        c.w, c.h = self.w, self.h
        c.col = self.col
        c.img = self.img.copy()
        c.d = ImageDraw.Draw(c.img)
        return c

    def refresh(self):
        self.d = ImageDraw.Draw(self.img)
        return self

    # -- primitives ------------------------------------------------------
    def rect(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        self.d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill,
                         outline=outline, width=int(round(width * SS)))

    def rrect(self, box, r, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle(
            [x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=fill,
            outline=outline, width=int(round(width * SS)))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                       fill=fill, outline=outline,
                       width=int(round(width * SS)))

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=None, width=1):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS],
                       fill=fill, outline=outline, width=int(round(width * SS)))

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=int(round(width * SS)),
                        joint="curve")

    def line(self, pts, fill, width=2, caps=True):
        p = [(x * SS, y * SS) for x, y in pts]
        w = int(round(width * SS))
        self.d.line(p, fill=fill, width=w, joint="curve")
        if caps and w > 2:
            r = w / 2
            for x, y in (p[0], p[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def dashed_rrect(self, box, r, dash=14, gap=11, fill=WHITE, width=2.5):
        """Dashed rounded rectangle, drawn as polygon segments of the outline."""
        x0, y0, x1, y1 = box
        pts = []
        per = 2 * (x1 - x0 + y1 - y0) - 4 * r + 2 * math.pi * r
        step = dash + gap
        n = int(per / step)
        # sample the rounded-rect perimeter parametrically
        corners = [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                   (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]
        path = []
        for i, (cx, cy, a0) in enumerate(corners):
            if i == 0:
                path.append((x0 + r, y0))
                path.append((x1 - r, y0))
            for k in range(1, 13):
                a = math.radians(a0 + 90 * k / 12)
                path.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            nxt = [(x1, y0 + r), (x1, y1 - r), (x0, y1 - r), (x0, y0 + r)][i]
            path.append(nxt)
        # walk the path, emitting dash spans by arc length
        total = 0.0
        spans = []
        for i in range(len(path) - 1):
            (ax, ay), (bx, by) = path[i], path[i + 1]
            d = math.hypot(bx - ax, by - ay)
            spans.append((total, total + d, (ax, ay), (bx, by)))
            total += d
        pos = 0.0
        while pos < total:
            end = min(pos + dash, total)
            pts = []
            for s0, s1, (ax, ay), (bx, by) in spans:
                if s1 <= pos or s0 >= end:
                    continue
                u0 = clamp((pos - s0) / (s1 - s0), 0, 1) if s1 > s0 else 0
                u1 = clamp((end - s0) / (s1 - s0), 0, 1) if s1 > s0 else 1
                pts.append((lerp(ax, bx, u0), lerp(ay, by, u0)))
                pts.append((lerp(ax, bx, u1), lerp(ay, by, u1)))
            if len(pts) >= 2:
                self.line(pts, fill=fill, width=width, caps=False)
            pos = end + gap

    def text(self, xy, s, key="bold", size=32, fill=WHITE, anchor="la",
             tracking=0.0):
        f = font(key, size)
        x, y = xy
        if tracking == 0:
            self.d.text((x * SS, y * SS), s, font=f, fill=fill, anchor=anchor)
            return
        # manual tracking for display type
        adv = [f.getlength(ch) for ch in s]
        total = sum(adv) + tracking * SS * (len(s) - 1)
        if anchor[0] == "m":
            cx = x * SS - total / 2
        elif anchor[0] == "r":
            cx = x * SS - total
        else:
            cx = x * SS
        for ch, a in zip(s, adv):
            self.d.text((cx, y * SS), ch, font=f, fill=fill, anchor="l" + anchor[1])
            cx += a + tracking * SS

    def text_width(self, s, key="bold", size=32, tracking=0.0):
        f = font(key, size)
        return (sum(f.getlength(ch) for ch in s) + tracking * (len(s) - 1)) / SS

    # -- compositing -----------------------------------------------------
    def composite(self, other, dx=0, dy=0, alpha=1.0, scale=1.0):
        """Alpha-composite another canvas (or RGBA image) onto this one."""
        im = other.img if isinstance(other, Canvas) else other
        if scale != 1.0:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))),
                           Image.LANCZOS)
        if alpha < 1.0:
            a = im.getchannel("A").point(lambda v: int(v * alpha))
            im = im.copy()
            im.putalpha(a)
        self.img.alpha_composite(im, (int(dx * SS), int(dy * SS)))
        return self

    def paste(self, im, x, y, alpha=1.0):
        self.composite(im, x, y, alpha)

    def blur(self, radius):
        self.img = self.img.filter(ImageFilter.GaussianBlur(radius * SS))
        self.d = ImageDraw.Draw(self.img)
        return self

    def dim(self, amount=0.55, color=(0, 0, 0)):
        """Cheap screen dim: scales the existing pixels toward black."""
        if amount <= 0.001:
            return self
        rgb = self.img.convert("RGB").point(lambda v: int(v * (1 - amount)))
        a = self.img.getchannel("A")
        self.img = rgb.convert("RGBA")
        self.img.putalpha(a)
        self.d = ImageDraw.Draw(self.img)
        return self

    def vignette(self, strength=0.55, power=1.6):
        v = _vignette_mask(self.w, self.h, strength, power)
        self.img.alpha_composite(v)
        return self

    # -- output ----------------------------------------------------------
    def to_pil(self):
        return self.img

    def final(self):
        return downsample(self.img.convert("RGB"), self.w, self.h)


def downsample(im, w, h):
    """Box-average when the factor is exactly 2 (ideal SSAA), else Lanczos."""
    if int(SS) == SS and SS >= 2 and im.width == w * SS and im.height == h * SS:
        return im.reduce(int(SS))
    return im.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- fx helpers
_vig_cache = {}


def _vignette_mask(w, h, strength, power):
    key = (w, h, round(strength, 3), round(power, 2))
    m = _vig_cache.get(key)
    if m is not None:
        return m
    sw, sh = 180, int(180 * h / w)
    img = Image.new("L", (sw, sh), 0)
    px = img.load()
    for y in range(sh):
        for x in range(sw):
            nx = (x / sw - 0.5) * 2
            ny = (y / sh - 0.5) * 2
            d = math.sqrt(nx * nx + ny * ny) / 1.414
            px[x, y] = int(255 * strength * (d ** power) * 1.15)
    img = img.filter(ImageFilter.GaussianBlur(3)).resize((w * SS, h * SS), Image.BICUBIC)
    black = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 255))
    black.putalpha(img)
    _vig_cache[key] = black
    return black


def shift_blur(src, dx, dy, n=10, alpha_fn=None, blur=0.0):
    """Directional motion blur: average of n shifted copies of an RGBA image."""
    if blur:
        src = src.filter(ImageFilter.GaussianBlur(blur))
    w, h = src.width, src.height
    pad = int(max(abs(dx), abs(dy)) * SS) + 4
    acc = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    for i in range(n):
        u = i / max(1, n - 1)
        gx = pad + int(dx * SS * (u - 0.5) * 2)
        gy = pad + int(dy * SS * (u - 0.5) * 2)
        a = 1.0 if alpha_fn is None else alpha_fn(u)
        tmp = src
        if a < 1.0:
            tmp = src.copy()
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a)))
        acc.alpha_composite(tmp, (gx, gy))
    return acc, pad


def zoom(img, factor, cx=None, cy=None):
    """Crop-zoom an RGBA image about a point given in image pixels."""
    w, h = img.size
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    nw, nh = w / factor, h / factor
    x0 = clamp(cx - nw / 2, 0, w - nw)
    y0 = clamp(cy - nh / 2, 0, h - nh)
    return img.crop((int(x0), int(y0), int(x0 + nw), int(y0 + nh))).resize((w, h), Image.LANCZOS)


def screen_slide(a, b, p, direction=-1):
    """Push-style transition between two full-frame RGBA images."""
    w, h = a.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    off = int(direction * p * w)
    out.alpha_composite(a, (off, 0))
    out.alpha_composite(b, (off + w * -direction * -1, 0)) if False else None
    out.alpha_composite(b, (off + w, 0) if direction < 0 else (off - w, 0))
    return out


def alpha_scale(im, a):
    """Uniform fade of an opaque RGBA image over black."""
    if a >= 0.999:
        return im
    out = im.copy()
    out.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a))))
    return out


def dip(a, b, p):
    """Fade out to black, then in -- the cleanest way between two dark looks."""
    out = Image.new("RGBA", a.size, (0, 0, 0, 255))
    fa = 1 - clamp(p / 0.46)
    fb = clamp((p - 0.54) / 0.46)
    if fa > 0.001:
        out.alpha_composite(alpha_scale(a, fa))
    if fb > 0.001:
        out.alpha_composite(alpha_scale(b, fb))
    return out


def crossfade(a, b, p, scale_b=None):
    if scale_b is not None and scale_b != 1.0:
        b2 = b.resize((int(b.width * scale_b), int(b.height * scale_b)), Image.LANCZOS)
        pad = Image.new("RGBA", b.size, (0, 0, 0, 0))
        pad.alpha_composite(b2, ((b.width - b2.width) // 2, (b.height - b2.height) // 2))
        b = pad
    return Image.blend(a, b, p)


def fade_to(img, color=BG, amount=1.0):
    layer = Image.new("RGBA", img.size, tuple(color) + (int(255 * clamp(amount)),))
    out = img.copy()
    out.alpha_composite(layer)
    return out

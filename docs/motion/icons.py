"""Minimal SVG path rasteriser + the lucide icon set the app actually uses.

Shapes are stroked as polylines at supersampled resolution and cached, so an
icon costs one raster for the whole render.
"""
import math
import re

from PIL import Image, ImageDraw

from draw import SS, WHITE

# ---------------------------------------------------------------- icon data
ICONS = {
    "gamepad-2": [
        ("line", dict(x1=6, x2=10, y1=11, y2=11)),
        ("line", dict(x1=8, x2=8, y1=9, y2=13)),
        ("line", dict(x1=15, x2=15.01, y1=12, y2=12)),
        ("line", dict(x1=18, x2=18.01, y1=10, y2=10)),
        ("path", dict(d="M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 "
                         "9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 "
                         "9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0"
                         "-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5z")),
    ],
    "menu": [("path", dict(d="M4 5h16")), ("path", dict(d="M4 12h16")),
             ("path", dict(d="M4 19h16"))],
    "search": [("path", dict(d="m21 21-4.34-4.34")), ("circle", dict(cx=11, cy=11, r=8))],
    "chevron-left": [("path", dict(d="m15 18-6-6 6-6"))],
    "chevron-right": [("path", dict(d="m9 18 6-6-6-6"))],
    "ellipsis-vertical": [("circle", dict(cx=12, cy=5, r=1)), ("circle", dict(cx=12, cy=12, r=1)),
                          ("circle", dict(cx=12, cy=19, r=1))],
    "download": [("path", dict(d="M12 15V3")),
                 ("path", dict(d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4")),
                 ("path", dict(d="m7 10 5 5 5-5"))],
    "cloud-download": [("path", dict(d="M12 13v8l-4-4")), ("path", dict(d="m12 21 4-4")),
                       ("path", dict(d="M4.393 15.269A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 "
                                      "2.436 8.284"))],
    "shield-check": [("path", dict(d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 "
                                    "20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 "
                                    "1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z")),
                     ("path", dict(d="m9 12 2 2 4-4"))],
    "check": [("path", dict(d="M20 6 9 17l-5-5"))],
    "plus": [("path", dict(d="M5 12h14")), ("path", dict(d="M12 5v14"))],
    "square": [("rect", dict(width=18, height=18, x=3, y=3, rx=2))],
    "x-mark": [("path", dict(d="M18 6 6 18")), ("path", dict(d="m6 6 12 12"))],
}

# ---------------------------------------------------------------- path parser
_TOK = re.compile(r"[A-Za-z]|-?(?:\d+\.\d+|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def _arc_points(x1, y1, rx, ry, phi_deg, fa, fs, x2, y2, n=26):
    if rx == 0 or ry == 0:
        return [(x2, y2)]
    phi = math.radians(phi_deg)
    cosp, sinp = math.cos(phi), math.sin(phi)
    dx2, dy2 = (x1 - x2) / 2, (y1 - y2) / 2
    x1p = cosp * dx2 + sinp * dy2
    y1p = -sinp * dx2 + cosp * dy2
    rx, ry = abs(rx), abs(ry)
    lam = (x1p ** 2) / (rx ** 2) + (y1p ** 2) / (ry ** 2)
    if lam > 1:
        s = math.sqrt(lam)
        rx, ry = rx * s, ry * s
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if fa == fs:
        co = -co
    cxp = co * rx * y1p / ry
    cyp = -co * ry * x1p / rx
    cx = cosp * cxp - sinp * cyp + (x1 + x2) / 2
    cy = sinp * cxp + cosp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        d = (ux * vx + uy * vy) / (math.hypot(ux, uy) * math.hypot(vx, vy))
        d = max(-1.0, min(1.0, d))
        a = math.acos(d)
        return -a if ux * vy - uy * vx < 0 else a

    th1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dth > 0:
        dth -= 2 * math.pi
    elif fs and dth < 0:
        dth += 2 * math.pi
    out = []
    for i in range(1, n + 1):
        a = th1 + dth * i / n
        x = cx + rx * math.cos(a) * cosp - ry * math.sin(a) * sinp
        y = cy + rx * math.cos(a) * sinp + ry * math.sin(a) * cosp
        out.append((x, y))
    return out


def _bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt ** 3 * p0[0] + 3 * mt ** 2 * t * p1[0] + 3 * mt * t ** 2 * p2[0] + t ** 3 * p3[0],
                    mt ** 3 * p0[1] + 3 * mt ** 2 * t * p1[1] + 3 * mt * t ** 2 * p2[1] + t ** 3 * p3[1]))
    return out


def parse_path(d):
    toks = _TOK.findall(d)
    i, n = 0, len(toks)
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    prev_ctrl = None
    prev_cmd = None
    cmd = None
    subs, pts = [], []

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    while i < n:
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
        elif cmd == "M":
            cmd = "L"
        elif cmd == "m":
            cmd = "l"
        rel = cmd.islower()
        C = cmd.upper()

        if C == "M":
            x, y = num(), num()
            if rel:
                x, y = cur[0] + x, cur[1] + y
            if pts:
                subs.append(pts)
            pts = [(x, y)]
            cur = start = (x, y)
            prev_ctrl = None
        elif C == "L":
            x, y = num(), num()
            if rel:
                x, y = cur[0] + x, cur[1] + y
            pts.append((x, y))
            cur = (x, y)
            prev_ctrl = None
        elif C == "H":
            x = num()
            x = cur[0] + x if rel else x
            pts.append((x, cur[1]))
            cur = (x, cur[1])
            prev_ctrl = None
        elif C == "V":
            y = num()
            y = cur[1] + y if rel else y
            pts.append((cur[0], y))
            cur = (cur[0], y)
            prev_ctrl = None
        elif C == "C":
            p1 = (num(), num()); p2 = (num(), num()); p3 = (num(), num())
            if rel:
                p1 = (cur[0] + p1[0], cur[1] + p1[1])
                p2 = (cur[0] + p2[0], cur[1] + p2[1])
                p3 = (cur[0] + p3[0], cur[1] + p3[1])
            pts += _bez(cur, p1, p2, p3)
            prev_ctrl = p2
            cur = p3
        elif C == "S":
            p2 = (num(), num()); p3 = (num(), num())
            if rel:
                p2 = (cur[0] + p2[0], cur[1] + p2[1])
                p3 = (cur[0] + p3[0], cur[1] + p3[1])
            p1 = (2 * cur[0] - prev_ctrl[0], 2 * cur[1] - prev_ctrl[1]) if prev_ctrl and prev_cmd in "CcSs" else cur
            pts += _bez(cur, p1, p2, p3)
            prev_ctrl = p2
            cur = p3
        elif C == "Q":
            p1 = (num(), num()); p2 = (num(), num())
            if rel:
                p1 = (cur[0] + p1[0], cur[1] + p1[1])
                p2 = (cur[0] + p2[0], cur[1] + p2[1])
            ctrl = (cur[0] + 2 / 3 * (p1[0] - cur[0]), cur[1] + 2 / 3 * (p1[1] - cur[1]))
            ctrl2 = (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1]))
            pts += _bez(cur, ctrl, ctrl2, p2)
            prev_ctrl = p1
            cur = p2
        elif C == "A":
            rx, ry, rot, fa, fs = num(), num(), num(), num(), num()
            x, y = num(), num()
            if rel:
                x, y = cur[0] + x, cur[1] + y
            pts += _arc_points(cur[0], cur[1], rx, ry, rot, int(fa), int(fs), x, y)
            cur = (x, y)
            prev_ctrl = None
        elif C == "Z":
            if pts:
                pts.append(start)
                subs.append(pts)
                pts = []
            cur = start
            prev_ctrl = None
        else:
            i += 1
            continue
        prev_cmd = cmd
        if C == "Z" and i < n and not toks[i].isalpha():
            continue
    if pts and len(pts) > 1:
        subs.append(pts)
    return subs


# ---------------------------------------------------------------- raster
_cache = {}


def _stroke(d, pts, w, col):
    """Round-cap/-join stroke as a union of quads + discs.

    PIL's own joint="curve" leaves visible teeth at large widths, so the
    geometry is built by hand -- and the result is cached anyway.
    """
    r = w / 2.0
    cleaned = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - cleaned[-1][0]) > 0.05 or abs(p[1] - cleaned[-1][1]) > 0.05:
            cleaned.append(p)
    for (x0, y0), (x1, y1) in zip(cleaned, cleaned[1:]):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 1e-6:
            continue
        nx, ny = -dy / ln * r, dx / ln * r
        d.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], fill=col)
    for x, y in cleaned:
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def raster(name, size, color=WHITE, sw=2.0):
    """Rasterise a 24-unit lucide icon at `size` virtual px, anchored top-left."""
    key = (name, round(size, 2), tuple(color[:3]), round(sw, 2))
    hit = _cache.get(key)
    if hit is not None:
        return hit

    k = size * SS / 24.0
    w = int(math.ceil(size * SS))
    pad = int(math.ceil(sw * SS)) + 2
    W = w + 2 * pad
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(1, int(round(sw * k)))
    col = tuple(color[:3]) + (255,)

    def P(x, y):
        return (x * k + pad, y * k + pad)

    for kind, a in ICONS[name]:
        if kind == "path":
            for sub in parse_path(a["d"]):
                _stroke(d, [P(x, y) for x, y in sub], lw, col)
        elif kind == "line":
            _stroke(d, [P(a["x1"], a["y1"]), P(a["x2"], a["y2"])], lw, col)
        elif kind == "circle":
            cx, cy = P(a["cx"], a["cy"])
            r = a["r"] * k
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=lw)
        elif kind == "rect":
            x, y = P(a["x"], a["y"])
            d.rounded_rectangle([x, y, x + a["width"] * k, y + a["height"] * k],
                                radius=a.get("rx", 0) * k, outline=col, width=lw)
    _cache[key] = (im, pad)
    return _cache[key]


def icon(c, name, cx, cy, size, color=WHITE, sw=2.0):
    """Draw icon centred on (cx, cy) in virtual coordinates."""
    im, pad = raster(name, size, color, sw)
    c.img.alpha_composite(im, (int(cx * SS - im.width / 2), int(cy * SS - im.height / 2)))


def icon_img(name, size, color=WHITE, sw=2.0):
    return raster(name, size, color, sw)[0]

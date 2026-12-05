"""The scenes: logo intro, home, product, downloads, install."""
import math

from PIL import Image, ImageFilter

import logo
from draw import (BG, DIM, DIM2, PANEL, SKEL, SKEL_D, SS, STROKE, VH, VW, WHITE,
                  Canvas, clamp, ease_in_cubic, ease_in_out_cubic, ease_out_back,
                  ease_out_cubic, ease_out_expo, ease_out_quint, lerp, pulse, seg,
                  shift_blur)
from icons import icon

# ---------------------------------------------------------------- page base
PAGE_TOP = (14, 14, 16)
PAGE_BOT = (5, 5, 6)
_bg = None
_small = None


def page_bg():
    global _bg
    if _bg is None:
        h = 64
        s = Image.new("RGB", (1, h))
        for y in range(h):
            t = y / (h - 1)
            s.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(PAGE_TOP, PAGE_BOT)))
        _bg = s.resize((VW * SS, VH * SS), Image.BILINEAR)
    return _bg


def _small_bg():
    global _small
    if _small is None:
        _small = page_bg().resize((540 * SS, 960 * SS), Image.BILINEAR)
    return _small


def page():
    c = Canvas()
    c.img.paste(page_bg(), (0, 0))
    return c


def mix(bg, fg, a):
    a = clamp(a)
    return tuple(int(b + (f - b) * a) for b, f in zip(bg, fg))


def skel(c, x, y, w, h=22, col=SKEL, a=1.0):
    c.rrect((x, y, x + w, y + h), h / 2, fill=mix(BG, col, a))


_glow_cache = {}
_gsp = None


def _glow_sprite():
    global _gsp
    if _gsp is None:
        n = 256
        im = Image.new("L", (n, n), 0)
        px = im.load()
        for y in range(n):
            for x in range(n):
                dx = (x - n / 2) / (n / 2)
                dy = (y - n / 2) / (n / 2)
                d = min(1.0, math.hypot(dx, dy))
                px[x, y] = int(255 * (1 - d) ** 2.6)
        im = im.filter(ImageFilter.GaussianBlur(6))
        rgba = Image.new("RGBA", (n, n), (255, 255, 255, 255))
        rgba.putalpha(im)
        _gsp = rgba
    return _gsp


def glow(c, cx, cy, r, a=0.18):
    key = (round(r, 1), round(a, 3))
    s = _glow_cache.get(key)
    if s is None:
        s = _glow_sprite().resize((int(2 * r * SS), int(2 * r * SS)), Image.BICUBIC)
        s = s.filter(ImageFilter.GaussianBlur(r * SS * 0.02))
        if a < 1.0:
            s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
        _glow_cache[key] = s
    c.img.alpha_composite(s, (int(cx * SS - s.width / 2), int(cy * SS - s.height / 2)))


def stagger(p, i, n=6, spread=0.6):
    return clamp((p - i / max(1, n) * spread) / (1 - spread))


def paste_center(c, im, cx, cy, a=1.0):
    if a <= 0.01:
        return
    if a < 1.0:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    c.img.alpha_composite(im, (int(cx * SS - im.width / 2), int(cy * SS - im.height / 2)))


def paste_mb(c, im, cx, cy, dx=0.0, dy=0.0, n=9, blur=0.0, a=1.0):
    if abs(dx) < 0.6 and abs(dy) < 0.6 and blur < 0.4:
        paste_center(c, im, cx, cy, a)
        return
    out, pad = shift_blur(im, dx, dy, n, blur=blur * SS)
    if a < 1.0:
        out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    c.img.alpha_composite(out, (int(cx * SS - out.width / 2), int(cy * SS - out.height / 2)))


# ---------------------------------------------------------------- chrome
def header(c, a=1.0, title="XG5", left="menu", kebab=False, search=False, dy=0.0,
           size=66, x_center=540):
    col = mix(BG, WHITE, a)
    if left == "menu":
        icon(c, "menu", 74, 138 + dy, 54, col, 2.2)
    elif left == "back":
        icon(c, "chevron-left", 72, 138 + dy, 62, col, 2.1)
    if title:
        c.text((x_center, 138 + dy), title, "bold", size, col, anchor="mm", tracking=-1.6)
    if kebab:
        icon(c, "ellipsis-vertical", 1006, 138 + dy, 56, col, 2.2)
    if search:
        icon(c, "search", 1006, 138 + dy, 52, col, 2.2)


# ---------------------------------------------------------------- home
CARD_W, CARD_H = 620, 600


def draw_card(c, cx, cy, active=True, a=1.0, scale=1.0, plus=0.0, icon_a=1.0):
    w, h = CARD_W * scale, CARD_H * scale
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    bgc = mix(BG, (16, 16, 19), a)
    edge = (255, 255, 255) if active else (70, 70, 78)
    c.rrect(box, 42 * scale, fill=bgc, outline=mix(BG, edge, a * (0.92 if active else 1)),
            width=3.4 if active else 2.6)
    if icon_a > 0.01 and plus < 0.6:
        icon(c, "gamepad-2", cx, cy - 88 * scale, 250 * scale, mix(BG, WHITE, a * icon_a), 1.6)
        skel(c, cx - 160 * scale, cy + 92 * scale, 320 * scale, 24 * scale, a=a * icon_a)
        skel(c, cx - 110 * scale, cy + 146 * scale, 220 * scale, 24 * scale, a=a * icon_a)
    if plus > 0.01:
        inset = 24 * scale
        ib = (box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset)
        c.dashed_rrect(ib, 30 * scale, dash=26, gap=18,
                       fill=mix(BG, WHITE, a * plus), width=3.0)
        icon(c, "plus", cx, cy + 10 * scale, 150 * scale, mix(BG, WHITE, a * plus), 1.3)


def scene_home(t, dur=4.0):
    c = page()
    p_head = ease_out_cubic(seg(t, 0.05, 0.45))
    header(c, a=p_head, dy=(1 - p_head) * -30, search=True)

    p_c = ease_out_cubic(seg(t, 0.12, 0.78))
    p_l = ease_out_cubic(seg(t, 0.24, 0.95))
    p_r = ease_out_cubic(seg(t, 0.30, 1.0))

    tap = seg(t, 2.35, 2.75)
    morph = ease_in_out_cubic(seg(t, 2.55, 3.15))
    press = math.sin(math.pi * clamp(tap)) if 0 < tap < 1 else 0.0
    cscale = 1 - 0.03 * press - 0.015 * morph

    for cx, p in ((-170, p_l), (1250, p_r)):
        if p <= 0:
            continue
        draw_card(c, cx, 880 + (1 - p) * 100, active=False, a=p * 0.6, scale=0.96)
    if p_c > 0:
        draw_card(c, 540, 880 + (1 - p_c) * 80, active=True, a=p_c, scale=cscale,
                  plus=morph, icon_a=p_c * (1 - morph))

    if 0 < tap < 1:
        c.circle(540, 880, 60 + 260 * ease_out_cubic(tap),
                 outline=mix(BG, WHITE, 0.32 * (1 - tap)), width=4 * (1 - tap) + 0.6)

    p_d = ease_out_cubic(seg(t, 0.5, 0.95))
    for i in range(4):
        x = 540 + (i - 1.5) * 42
        col = mix(BG, WHITE, (0.95 if i == 1 else 0.32) * p_d)
        c.circle(x, 1300, 9, fill=col)

    c.vignette(0.16, 3.2)
    return c


# ---------------------------------------------------------------- product page
def product_body(c, a=1.0, btn_label="Download", press=0.0, btn_a=1.0, btn_col=None,
                 icon_name="cloud-download", btn_dy=0.0):
    col = lambda alpha: mix(BG, WHITE, a * alpha)
    c.rrect((64, 208, 336, 480), 48, outline=col(1), width=4)
    icon(c, "gamepad-2", 200, 344, 176, col(0.95), 1.6)
    c.text((384, 240), "App Name", "bold", 74, col(1))
    skel(c, 384, 350, 430, 24, a=a)
    skel(c, 384, 398, 320, 24, a=a)

    icon(c, "square", 84, 588, 42, col(0.9), 2.0)
    c.text((140, 552), "Size", "reg", 32, col(0.5))
    c.text((140, 594), "1.2 GB", "bold", 44, col(0.95))
    c.line([(486, 536), (486, 648)], fill=col(0.16), width=2.5)
    icon(c, "shield-check", 536, 588, 50, col(0.9), 1.9)
    c.text((586, 552), "Version", "reg", 32, col(0.5))
    c.text((586, 594), "1.0.0", "bold", 44, col(0.95))

    for i, w in enumerate((952, 952, 790)):
        skel(c, 64, 750 + i * 58, w, 24, a=a)
    skel(c, 64, 990, 640, 24, a=a * 0.85)

    # screenshot strip
    c.text((64, 1074), "Screenshots", "bold", 36, col(0.7))
    for i in range(3):
        x = 64 + i * 320
        c.rrect((x, 1132, x + 280, 1512), 30, fill=mix(BG, (17, 17, 20), a),
                outline=mix(BG, (44, 44, 50), a), width=2.4)
        icon(c, "gamepad-2", x + 140, 1322, 118, mix(BG, (62, 62, 68), a), 1.8)

    if btn_a > 0.01:
        pe = ease_out_cubic(press)
        bh = 136 * (1 - 0.03 * pe)
        bw = 952 * (1 - 0.02 * pe)
        by = 1666 + btn_dy
        box = (540 - bw / 2, by - bh / 2, 540 + bw / 2, by + bh / 2)
        fill = mix(BG, btn_col or WHITE, a * btn_a)
        txt = mix(BG, (0, 0, 0), a * btn_a)
        c.rrect(box, bh / 2, fill=fill)
        lbl_w = c.text_width(btn_label, "bold", 44)
        gx = 540 - (lbl_w + 70) / 2
        icon(c, icon_name, gx + 24, by, 52, txt, 1.9)
        c.text((gx + 72 + lbl_w / 2, by), btn_label, "bold", 44, txt, anchor="mm")


def _sheet(c, x, a=1.0):
    c.rrect((x, 0, VW + 90, VH), 44, fill=(12, 12, 14))
    c.rrect((x, 0, VW + 90, VH), 44, outline=(54, 54, 60), width=2.5)


SHEET_X = 380


def _confirm_sheet(c, add_in, t, title, t_check):
    if add_in <= 0.001:
        return
    c.dim(0.62 * min(1.0, add_in))
    w = VW - SHEET_X + 90
    L = Canvas.transparent(w, VH)
    L.rrect((0, 0, w, VH), 44, fill=(12, 12, 14))
    L.rrect((0, 0, w, VH), 44, outline=(54, 54, 60), width=2.5)
    cx = w / 2
    chk = ease_out_back(clamp(seg(t_check, 0, 0.5)))
    r = 66 * chk
    if r > 1:
        L.circle(cx, 640, r, fill=mix(BG, WHITE, add_in))
        icon(L, "check", cx, 640, 68 * chk, mix(WHITE, (0, 0, 0), add_in), 3.4)
    L.text((cx, 812), title, "bold", 56, mix(BG, WHITE, add_in), anchor="mm")
    L.rrect((cx - 250, 1480, cx + 250, 1580), 32, outline=mix(BG, WHITE, add_in), width=2.8)
    L.text((cx, 1530), "OK", "bold", 40, mix(BG, WHITE, add_in), anchor="mm")
    c.composite(L, dx=SHEET_X + (1 - add_in) * (VW - SHEET_X))


def scene_product(t, dur=5.0):
    c = page()
    p = ease_out_cubic(seg(t, 0.0, 0.5))
    header(c, a=1.0, title=None, left="back", kebab=True)
    press = seg(t, 3.25, 3.6)
    btn_col = mix(WHITE, (168, 168, 174), ease_out_cubic(press)) if press > 0 else None
    product_body(c, a=p, btn_label="Download", press=press, btn_col=btn_col)

    # ---- format sheet -------------------------------------------------
    sheet_in = ease_out_cubic(seg(t, 1.05, 1.55))
    sheet_out = ease_in_cubic(seg(t, 2.75, 3.15))
    sheet_p = sheet_in * (1 - sheet_out)
    if sheet_p > 0.001:
        c.dim(0.62 * min(1.0, sheet_in) * (1 - sheet_out))
        w = VW - 400 + 90
        L = Canvas.transparent(w, VH)
        L.rrect((0, 0, w, VH), 44, fill=(12, 12, 14))
        L.rrect((0, 0, w, VH), 44, outline=(54, 54, 60), width=2.5)
        ca = stagger(sheet_in, 0, 4, 0.55)
        L.text((62, 236), "Choose Format", "bold", 44, mix(BG, WHITE, ca))
        sel = ease_out_cubic(seg(t, 1.6, 1.95))
        L.rrect((36, 306, w - 6, 432), 26, outline=mix(BG, WHITE, ca * 0.95), width=2.8)
        L.circle(88, 369, 19, outline=mix(BG, WHITE, ca), width=3)
        if sel > 0:
            L.circle(88, 369, 10 * sel, fill=mix(BG, WHITE, ca))
        L.text((138, 369), "Exfat", "reg", 42, mix(BG, WHITE, ca), anchor="lm")
        L.circle(88, 512, 19, outline=mix(BG, DIM, ca), width=3)
        L.text((138, 512), "Fpkg", "reg", 42, mix(BG, DIM, ca), anchor="lm")
        L.line([(36, 596), (w - 6, 596)], fill=mix(BG, (42, 42, 48), ca), width=2.5)
        for i in range(3):
            skel(L, 62, 668 + i * 84, 330 - i * 44, 20, a=ca * 0.8)
        okp = 1 - 0.04 * math.sin(math.pi * clamp(seg(t, 2.45, 2.7)))
        L.rrect((36, 1596, w - 6, 1596 + 104 * okp), 30, outline=mix(BG, WHITE, ca), width=2.8)
        L.text(((36 + w - 6) / 2, 1596 + 52), "OK", "bold", 40, mix(BG, WHITE, ca),
               anchor="mm")
        c.composite(L, dx=400 + (1 - sheet_p) * (VW - 400))

    add_in = ease_out_cubic(seg(t, 3.6, 4.1))
    add_out = ease_in_cubic(seg(t, 4.52, 4.86))
    add_p = add_in * (1 - add_out)
    if add_p > 0.001:
        _confirm_sheet(c, add_p, t, "Download added", seg(t, 3.85, 4.35))

    c.vignette(0.16, 3.2)
    return c


# ---------------------------------------------------------------- downloads
def scene_downloads(t, dur=4.0):
    c = page()
    p = ease_out_cubic(seg(t, 0.0, 0.45))
    header(c, a=p, title="Downloads", left="back", kebab=True, dy=(1 - p) * -24)

    pc = ease_out_cubic(seg(t, 0.12, 0.62))
    if t < 2.5:
        pr = 0.52 * ease_in_out_cubic(seg(t, 0.55, 2.5))
    elif t < 2.8:
        pr = 0.52
    else:
        pr = lerp(0.52, 1.0, ease_in_out_cubic(seg(t, 2.8, 3.5)))
    flash = pulse(seg(t, 3.5, 3.95)) if t > 3.5 else 0.0

    dy = (1 - pc) * 44
    edge = mix(STROKE, WHITE, 0.6 * flash)
    c.rrect((56, 258 + dy, 1024, 618 + dy), 34, outline=mix(BG, edge, pc), width=2.6)
    c.rrect((88, 300 + dy, 268, 480 + dy), 30, outline=mix(BG, WHITE, pc * 0.9), width=3)
    icon(c, "gamepad-2", 178, 390 + dy, 132, mix(BG, WHITE, pc * 0.85), 1.7)
    c.text((304, 352 + dy), "App Name", "bold", 50, mix(BG, WHITE, pc), anchor="lm")
    c.text((988, 352 + dy), f"{int(round(pr * 100))}%", "reg", 38, mix(BG, DIM, pc),
           anchor="rm")
    c.rrect((304, 404 + dy, 988, 432 + dy), 14, fill=mix(BG, (34, 34, 40), pc))
    if pr > 0.001:
        c.rrect((304, 404 + dy, 304 + 684 * pr, 432 + dy), 14,
                fill=mix(BG, WHITE, pc * (0.85 + 0.15 * flash)))
    mb = int(round(pr * 1228))
    label = "1.2 GB / 1.2 GB" if pr > 0.995 else f"{mb} MB / 1.2 GB"
    c.text((304, 508 + dy), label, "reg", 34, mix(BG, DIM, pc), anchor="lm")

    if t > 3.4:
        q = ease_out_cubic(seg(t, 3.4, 3.9))
        c.rrect((56, 660, 1024, 1020), 34, outline=mix(BG, STROKE, q * 0.8), width=2.6)
        c.rrect((88, 702, 268, 882), 30, outline=mix(BG, (92, 92, 98), q), width=3)
        icon(c, "gamepad-2", 178, 792, 132, mix(BG, (124, 124, 130), q), 1.7)
        c.text((304, 754), "App Name", "bold", 50, mix(BG, (150, 150, 156), q), anchor="lm")
        c.text((988, 754), "Queued", "reg", 38, mix(BG, DIM2, q), anchor="rm")
        c.rrect((304, 806, 988, 834), 14, fill=mix(BG, (32, 32, 38), q))
        c.text((304, 910), "0 MB / 2.4 GB", "reg", 34, mix(BG, DIM2, q), anchor="lm")

    c.vignette(0.16, 3.2)
    return c


# ---------------------------------------------------------------- install
def scene_install(t, dur=4.4):
    c = page()
    header(c, a=1.0, title=None, left="back", kebab=True)
    btn_a = ease_out_cubic(seg(t, 0.30, 0.80))
    press = seg(t, 1.15, 1.45)
    product_body(c, a=1.0, btn_label="Install", press=press, btn_a=btn_a,
                 icon_name="download", btn_dy=(1 - btn_a) * 34,
                 btn_col=mix(WHITE, (168, 168, 174), ease_out_cubic(press)) if press > 0 else None)

    add_in = ease_out_cubic(seg(t, 1.65, 2.15))
    if add_in > 0.001:
        _confirm_sheet(c, add_in, t, "App installed", seg(t, 1.9, 2.4))

    c.vignette(0.16, 3.2)
    return c


# ---------------------------------------------------------------- logo intro
LOGO_H = 267.0
LOGO_W = LOGO_H * 1139 / 338


def _ctrl_frame(t):
    c = Canvas()
    glow(c, 540, 960, 700, 0.045)
    a = ease_out_cubic(clamp(seg(t, 0.28, 0.95)))
    pk = ease_out_back(clamp(seg(t, 0.28, 1.3)), 1.5)
    size = 470 * (0.88 + 0.12 * pk)
    if a > 0.01:
        icon(c, "gamepad-2", 540, 960, size, mix(BG, WHITE, a), 1.5)
    c.vignette(0.62)
    return c


_punch_src = None


def _punch_src_small():
    global _punch_src
    if _punch_src is None:
        _punch_src = _ctrl_frame(1.7).to_pil().resize((VW, VH), Image.LANCZOS)
    return _punch_src


def _punch_frame(t):
    """Camera punch-in on the pad, ending as a defocused wash."""
    from draw import zoom
    p = ease_in_cubic(clamp(seg(t, 1.62, 2.42)))
    z = 1 + 7.0 * p
    img = zoom(_punch_src_small(), z, cx=(540 + 150) * 1.0, cy=(960 - 55) * 1.0)
    blur = 1.5 + 26 * p ** 1.4
    img = img.filter(ImageFilter.GaussianBlur(blur))
    out = Canvas()
    out.img.paste(img.resize((VW * SS, VH * SS), Image.BILINEAR))
    return out


def _ring_frame(t):
    blur = lerp(34, 0.5, ease_in_out_cubic(clamp(seg(t, 1.9, 2.95))))
    sc = lerp(0.9, 1.0, ease_out_cubic(clamp(seg(t, 1.9, 2.95))))
    w, h = 540, 960
    s = Canvas(w=w, h=h)
    s.img.paste(_small_bg(), (0, 0))
    glow(s, w / 2, h / 2, 340, 0.09)
    s.circle(w / 2, h / 2, 262 * sc, outline=(255, 255, 255), width=16 * sc + 4)
    xg = logo.glyph("X", 215 * sc)
    s.img.alpha_composite(xg, (int(w / 2 * SS - xg.width / 2), int(h / 2 * SS - xg.height / 2)))
    s.img = s.img.filter(ImageFilter.GaussianBlur(blur))
    out = Canvas()
    out.img.paste(s.img.resize((VW * SS, VH * SS), Image.BICUBIC))
    out.vignette(0.7)
    return out


def _lockup_frame(t):
    c = Canvas()
    breathe = 0.5 - 0.5 * math.cos(clamp(seg(t, 4.9, 7.1)) * math.pi)
    glow(c, 540, 960, 820, 0.04 + 0.045 * breathe)

    hf = LOGO_H
    eps = 0.033
    if t < 4.0:
        pt = clamp(seg(t, 3.0, 3.45))
        hx = lerp(430, 402, ease_out_cubic(pt))
        cx = 540.0
        dx = 0.0
    else:
        pk = ease_in_out_cubic(clamp(seg(t, 4.0, 4.75)))
        hx = lerp(402, hf, pk)
        cx = lerp(540, 90 + LOGO_H * 394 / 338 / 2, pk)
        pk2 = ease_in_out_cubic(clamp(seg(t - eps, 4.0, 4.75)))
        dx = cx - lerp(540, 90 + LOGO_H * 394 / 338 / 2, pk2)

    xg = logo.glyph("X", hx)
    paste_mb(c, xg, cx, 960, dx=dx * 3.4, n=11)

    pg = clamp(seg(t, 4.02, 4.8))
    if pg > 0:
        back = ease_out_back(pg, 1.1)
        gx_center = lerp(1250, 695, back)
        e_prev = ease_out_back(clamp(seg(t - eps, 4.02, 4.8)), 1.1)
        gx_prev = lerp(1250, 695, e_prev)
        g5 = logo.glyph("G5", hf)
        paste_mb(c, g5, gx_center, 960, dx=(gx_center - gx_prev) * 1.7, n=13,
                 a=clamp(pg * 1.6))

    c.vignette(0.34)
    return c


def scene_logo(t, dur=7.1):
    if t < 1.62:
        return _ctrl_frame(t)
    if t < 2.62:
        a = _punch_frame(t)
        p = ease_in_out_cubic(clamp(seg(t, 2.28, 2.62)))
        if p > 0:
            a.img = Image.blend(a.img, _ring_frame(t).img, p)
        return a
    if t < 3.0:
        return _ring_frame(t)
    return _lockup_frame(t)


# ---------------------------------------------------------------- end card
def scene_endcard(t, dur=2.2):
    c = Canvas()
    p = ease_out_cubic(clamp(seg(t, 0.05, 0.6)))
    s = 1.04 - 0.04 * ease_out_cubic(clamp(seg(t, 0.0, 2.2)))
    glow(c, 540, 960, 760, 0.05 * p)
    h = LOGO_H * 1.05 * s
    lg = logo.glyph("full", h)
    paste_center(c, lg, 540, 960, p)
    c.vignette(0.22)
    return c

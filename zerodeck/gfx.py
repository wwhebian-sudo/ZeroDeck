"""Crisp 320x170 PIL drawing helpers & original vector icons for ZeroDeck."""

import math
from typing import List, Optional, Tuple
from PIL import Image, ImageDraw
from .fonts import get_font
from .theme import RGB, Theme

WIDTH = 320
HEIGHT = 170
STATUS_H = 19
FOOTER_H = 16
BODY_TOP = STATUS_H
BODY_BOTTOM = HEIGHT - FOOTER_H
BODY_H = BODY_BOTTOM - BODY_TOP


def make_canvas(theme: Theme) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (WIDTH, HEIGHT), theme.bg)
    draw = ImageDraw.Draw(img)
    # Subtle horizontal scanline / ambient top glow
    for y in range(STATUS_H, min(HEIGHT, STATUS_H + 26)):
        t = (y - STATUS_H) / 26.0
        r = int(theme.bg_alt[0] * (1 - t) + theme.bg[0] * t)
        g = int(theme.bg_alt[1] * (1 - t) + theme.bg[1] * t)
        b = int(theme.bg_alt[2] * (1 - t) + theme.bg[2] * t)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
    return img, draw


def card(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int, int, int],
    theme: Theme,
    selected: bool = False,
    radius: int = 5,
    fill: Optional[RGB] = None,
    outline: Optional[RGB] = None,
) -> None:
    f = fill if fill is not None else (theme.panel_hi if selected else theme.panel)
    o = outline if outline is not None else (theme.border_hi if selected else theme.border)
    draw.rounded_rectangle(xy, radius=radius, fill=f, outline=o, width=1)


def progress_bar(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int, int, int],
    value: float,
    theme: Theme,
    color: Optional[RGB] = None,
) -> None:
    x0, y0, x1, y1 = xy
    v = max(0.0, min(1.0, value))
    draw.rounded_rectangle(xy, radius=2, fill=theme.bar_bg)
    fill_w = int((x1 - x0) * v)
    if fill_w > 2:
        draw.rounded_rectangle((x0, y0, x0 + fill_w, y1), radius=2, fill=color or theme.accent)


def text_trunc(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> str:
    if draw.textlength(text, font=font) <= max_w:
        return text
    s = text
    while len(s) > 1 and draw.textlength(s + "…", font=font) > max_w:
        s = s[:-1]
    return s + "…"


def draw_status_bar(
    draw: ImageDraw.ImageDraw,
    theme: Theme,
    title: str,
    clock_str: str,
    battery_pct: int = 86,
    wifi_ok: bool = True,
    badge: Optional[str] = None,
) -> None:
    draw.rectangle((0, 0, WIDTH, STATUS_H - 1), fill=theme.bg_alt)
    draw.line([(0, STATUS_H - 1), (WIDTH, STATUS_H - 1)], fill=theme.border, width=1)

    # Small brand dot / slash
    draw.rounded_rectangle((6, 5, 10, 14), radius=2, fill=theme.accent)
    f_title = get_font(10, bold=True)
    draw.text((14, 3), text_trunc(draw, title, f_title, 155), font=f_title, fill=theme.text)

    # Optional badge
    if badge:
        fb = get_font(8, bold=True)
        bw = int(draw.textlength(badge, font=fb)) + 8
        bx = 178
        draw.rounded_rectangle((bx, 4, bx + bw, 14), radius=3, fill=theme.accent_soft, outline=theme.accent_dim)
        draw.text((bx + 4, 4), badge, font=fb, fill=theme.accent)

    # Right cluster: WiFi bars + battery + clock
    fc = get_font(10, mono=True)
    cw = int(draw.textlength(clock_str, font=fc))
    cx = WIDTH - 6 - cw
    draw.text((cx, 4), clock_str, font=fc, fill=theme.text)

    # Battery icon
    bx = cx - 22
    by = 5
    draw.rounded_rectangle((bx, by, bx + 15, by + 9), radius=2, outline=theme.text_dim, width=1)
    draw.rectangle((bx + 16, by + 2, bx + 17, by + 7), fill=theme.text_dim)
    pct_w = max(1, int(11 * max(0, min(100, battery_pct)) / 100))
    bat_color = theme.ok if battery_pct > 25 else (theme.warn if battery_pct > 12 else theme.err)
    draw.rectangle((bx + 2, by + 2, bx + 2 + pct_w, by + 7), fill=bat_color)

    # Mini WiFi bars
    wx = bx - 14
    wcol = theme.accent if wifi_ok else theme.text_mute
    for i in range(3):
        h = 3 + i * 2
        draw.rectangle((wx + i * 3, 13 - h, wx + i * 3 + 1, 13), fill=wcol)


def draw_footer(
    draw: ImageDraw.ImageDraw,
    theme: Theme,
    hints: List[Tuple[str, str]],
) -> None:
    y0 = HEIGHT - FOOTER_H
    draw.rectangle((0, y0, WIDTH, HEIGHT), fill=theme.bg_alt)
    draw.line([(0, y0), (WIDTH, y0)], fill=theme.border, width=1)

    fk = get_font(8, bold=True)
    fl = get_font(9)
    x = 7
    for key, label in hints:
        kw = int(draw.textlength(key, font=fk)) + 6
        if x + kw > WIDTH - 10:
            break
        draw.rounded_rectangle((x, y0 + 3, x + kw, y0 + 13), radius=2, fill=theme.panel_hi, outline=theme.border)
        draw.text((x + 3, y0 + 3), key, font=fk, fill=theme.accent)
        x += kw + 3
        draw.text((x, y0 + 2), label, font=fl, fill=theme.text_dim)
        x += int(draw.textlength(label, font=fl)) + 10


def draw_toast(draw: ImageDraw.ImageDraw, theme: Theme, msg: str) -> None:
    f = get_font(10)
    w = min(WIDTH - 30, int(draw.textlength(msg, font=f)) + 20)
    x0 = (WIDTH - w) // 2
    y0 = BODY_BOTTOM - 28
    draw.rounded_rectangle((x0, y0, x0 + w, y0 + 21), radius=5, fill=theme.panel_hi, outline=theme.accent, width=1)
    draw.text((x0 + 10, y0 + 4), text_trunc(draw, msg, f, w - 16), font=f, fill=theme.text)


# 7-segment digit renderer for Chrono app
_SEG_MAP = {
    "0": "abcdef",
    "1": "bc",
    "2": "abdeg",
    "3": "abcdg",
    "4": "bcfg",
    "5": "acdfg",
    "6": "acdefg",
    "7": "abc",
    "8": "abcdefg",
    "9": "abcdfg",
    "-": "g",
    " ": "",
}


def draw_7seg_digit(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    t: int,
    ch: str,
    on_color: RGB,
    off_color: RGB,
) -> None:
    segs = _SEG_MAP.get(ch, "")
    mh = h // 2
    gap = 1

    def seg_rect(name: str, active: bool):
        c = on_color if active else off_color
        if name == "a":
            draw.rounded_rectangle((x + t, y, x + w - t, y + t), radius=1, fill=c)
        elif name == "d":
            draw.rounded_rectangle((x + t, y + h - t, x + w - t, y + h), radius=1, fill=c)
        elif name == "g":
            draw.rounded_rectangle((x + t, y + mh - t // 2, x + w - t, y + mh + t - t // 2), radius=1, fill=c)
        elif name == "f":
            draw.rounded_rectangle((x, y + t + gap, x + t, y + mh - gap), radius=1, fill=c)
        elif name == "b":
            draw.rounded_rectangle((x + w - t, y + t + gap, x + w, y + mh - gap), radius=1, fill=c)
        elif name == "e":
            draw.rounded_rectangle((x, y + mh + gap, x + t, y + h - t - gap), radius=1, fill=c)
        elif name == "c":
            draw.rounded_rectangle((x + w - t, y + mh + gap, x + w, y + h - t - gap), radius=1, fill=c)

    for s in "abcdefg":
        seg_rect(s, s in segs)


def draw_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, color: RGB, size: int = 16) -> None:
    """Original crisp geometric vector icons for ZeroDeck apps."""
    r = size // 2
    if kind == "home":
        draw.polygon([(cx, cy - r), (cx + r, cy - 1), (cx - r, cy - 1)], outline=color)
        draw.rectangle((cx - r + 2, cy - 1, cx + r - 2, cy + r - 1), outline=color, width=1)
        draw.rectangle((cx - 2, cy + 2, cx + 2, cy + r - 1), fill=color)
    elif kind == "chrono":
        draw.ellipse((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), outline=color, width=2)
        draw.line([(cx, cy), (cx, cy - r + 4)], fill=color, width=1)
        draw.line([(cx, cy), (cx + 4, cy + 2)], fill=color, width=1)
    elif kind == "wifi":
        for rad in (r, r - 3, r - 6):
            if rad > 1:
                draw.arc((cx - rad, cy - rad + 3, cx + rad, cy + rad + 3), 215, 325, fill=color, width=2)
        draw.ellipse((cx - 1, cy + 4, cx + 2, cy + 7), fill=color)
    elif kind == "ble":
        pts = [(cx - 3, cy - 3), (cx + 4, cy + 3), (cx, cy + 7), (cx, cy - 7), (cx + 4, cy - 3), (cx - 3, cy + 3)]
        draw.line(pts, fill=color, width=2)
    elif kind == "signal":
        pts = []
        for i in range(-r, r + 1, 2):
            ang = i * 0.55
            pts.append((cx + i, cy + int(math.sin(ang) * (r - 2))))
        draw.line(pts, fill=color, width=2)
    elif kind == "vault":
        draw.polygon([(cx - r, cy - r + 2), (cx - 1, cy - r + 2), (cx + 1, cy - r + 5), (cx + r, cy - r + 5),
                      (cx + r, cy + r - 1), (cx - r, cy + r - 1)], outline=color)
        draw.line([(cx - r + 2, cy), (cx + r - 2, cy)], fill=color, width=1)
    elif kind == "hw":
        draw.rounded_rectangle((cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2), radius=2, outline=color, width=2)
        for off in (-3, 0, 3):
            draw.line([(cx + off, cy - r), (cx + off, cy - r + 2)], fill=color)
            draw.line([(cx + off, cy + r - 2), (cx + off, cy + r)], fill=color)
            draw.line([(cx - r, cy + off), (cx - r + 2, cy + off)], fill=color)
            draw.line([(cx + r - 2, cy + off), (cx + r, cy + off)], fill=color)
        draw.rectangle((cx - 2, cy - 2, cx + 2, cy + 2), fill=color)
    elif kind == "macro":
        draw.rounded_rectangle((cx - r, cy - r + 1, cx + r, cy + r - 1), radius=2, outline=color, width=1)
        draw.line([(cx - 4, cy - 3), (cx - 1, cy), (cx - 4, cy + 3)], fill=color, width=2)
        draw.line([(cx + 1, cy + 3), (cx + 5, cy + 3)], fill=color, width=2)
    elif kind == "toolbox":
        draw.rounded_rectangle((cx - r, cy - r + 2, cx + r, cy + r), radius=2, outline=color, width=1)
        draw.line([(cx - 3, cy - r + 2), (cx - 3, cy - r), (cx + 3, cy - r), (cx + 3, cy - r + 2)], fill=color)
        draw.line([(cx - r, cy - 1), (cx + r, cy - 1)], fill=color)
        draw.rectangle((cx - 1, cy - 2, cx + 1, cy + 1), fill=color)
    elif kind == "settings":
        draw.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), outline=color, width=2)
        for k in range(6):
            a = k * math.pi / 3
            x1 = cx + int(math.cos(a) * 4)
            y1 = cy + int(math.sin(a) * 4)
            x2 = cx + int(math.cos(a) * (r - 1))
            y2 = cy + int(math.sin(a) * (r - 1))
            draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
    elif kind == "apps":
        for dx in (-4, 2):
            for dy in (-4, 2):
                draw.rounded_rectangle((cx + dx, cy + dy, cx + dx + 4, cy + dy + 4), radius=1, fill=color)

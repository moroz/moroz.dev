#!/usr/bin/env python3
"""Generate pixel-authentic Windows XP Luna Blue IE6 and PuTTY top chrome PNGs.

Renders at native 1x XP pixels (640px wide) using 1-bit unaliased bitmap text
(PIL fontmode="1"), then upscales 2x with nearest-neighbor (1280px wide) so the
aliased bitmap glyphs stay razor-sharp on HiDPI displays without uneven pixel
dropping when downscaled on compact cards.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "src" / "assets" / "xp-chrome"

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W = 640
TITLE_H = 29
MENU_H = 21
ADDR_H = 24
IE6_H = TITLE_H + MENU_H + ADDR_H  # 74px
PUTTY_H = TITLE_H  # 29px
RAIL = 3  # 3px XP Luna Blue side border (0.46875% of 640px)

IE6_TARGETS = [
    ("ie6-indutch.png", "InDutch - Microsoft Internet Explorer", "https://indutch.app/app"),
    ("ie6-pindakaas.png", "Pindakaas - Microsoft Internet Explorer", "https://pindakaas.localhost/"),
    ("ie6-neter-ch.png", "Frauenarztpraxis am Graben - Microsoft Internet Explorer", "https://neter.ch/"),
    ("ie6-haarentfernung-aarau.png", "Lasertherapie Aarau - Microsoft Internet Explorer", "https://lasertherapie-aarau.ch/"),
]

PUTTY_TARGETS = [
    ("putty-pindakaas.png", "pindakaas.localhost - PuTTY"),
]


def lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        round(c1[0] + (c2[0] - c1[0]) * t),
        round(c1[1] + (c2[1] - c1[1]) * t),
        round(c1[2] + (c2[2] - c1[2]) * t),
    )


def gradient_color(stops: list[tuple[float, tuple[int, int, int]]], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            local = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return lerp_rgb(c0, c1, local)
    return stops[-1][1]


def draw_vgradient(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stops: list[tuple[float, tuple[int, int, int]]],
) -> None:
    px = img.load()
    span = max(1, y1 - y0 - 1)
    for y in range(y0, y1):
        c = gradient_color(stops, (y - y0) / span)
        for x in range(x0, x1):
            px[x, y] = (*c, 255)


def draw_ie6_icon(img: Image.Image, ox: int, oy: int) -> None:
    """16x16 pixel-art IE6 'e' icon with golden orbit swoosh."""
    px = img.load()

    def put(x: int, y: int, c: tuple[int, int, int]) -> None:
        if 0 <= x < img.width and 0 <= y < img.height:
            px[x, y] = (*c, 255)

    blue_dark = (28, 122, 224)
    blue_mid = (72, 174, 255)
    blue_hi = (168, 224, 255)
    gold = (255, 214, 48)
    gold_hi = (255, 248, 186)
    gold_dark = (206, 140, 12)

    e_rows = [
        "......XXXX......",
        "....XXXXXXXX....",
        "...XXXXXXXXXX...",
        "..XXXX....XXXX..",
        "..XXX......XXX..",
        "..XXXXXXXXXXXX..",
        "..XXXXXXXXXXXX..",
        "..XXX...........",
        "..XXX...........",
        "..XXXX....XXXX..",
        "...XXXXXXXXXX...",
        "....XXXXXXXX....",
        "......XXXX......",
    ]
    for r, row in enumerate(e_rows):
        for c, ch in enumerate(row):
            if ch == "X":
                if r <= 2:
                    col = blue_hi
                elif r >= 10:
                    col = blue_dark
                else:
                    col = blue_mid
                put(ox + c, oy + r + 1, col)

    for (x, y) in [(5, 3), (6, 2), (7, 2), (8, 2), (9, 2), (10, 3)]:
        put(ox + x, oy + y, (195, 232, 255))

    swoosh = [
        (13, 1, gold_hi), (14, 1, gold), (14, 2, gold), (13, 2, gold_hi),
        (12, 3, gold), (11, 4, gold), (14, 3, gold_dark),
        (2, 10, gold), (1, 11, gold), (1, 12, gold), (2, 12, gold_hi),
        (3, 13, gold_hi), (4, 13, gold), (5, 13, gold), (6, 12, gold),
        (7, 12, gold), (8, 11, gold_dark), (2, 13, gold_dark), (3, 14, gold_dark),
    ]
    for x, y, col in swoosh:
        put(ox + x, oy + y, col)


def draw_putty_icon(img: Image.Image, ox: int, oy: int) -> None:
    """16x16 classic PuTTY icon: two CRT monitors with a yellow lightning bolt."""
    draw = ImageDraw.Draw(img)
    px = img.load()

    def draw_crt(cx: int, cy: int) -> None:
        # Outer dark frame + beige CRT casing
        draw.rectangle([cx, cy, cx + 8, cy + 6], fill=(214, 210, 198, 255), outline=(42, 46, 56, 255))
        # Highlight top/left inner bezel
        draw.line([(cx + 1, cy + 1), (cx + 7, cy + 1)], fill=(248, 246, 240, 255))
        # Glowing cyan/blue CRT screen
        draw.rectangle([cx + 2, cy + 2, cx + 6, cy + 4], fill=(40, 148, 236, 255))
        px[cx + 2, cy + 2] = (158, 224, 255, 255)
        # Little CRT stand underneath
        draw.rectangle([cx + 2, cy + 7, cx + 6, cy + 7], fill=(168, 164, 152, 255))
        draw.rectangle([cx + 1, cy + 8, cx + 7, cy + 8], fill=(64, 68, 78, 255))

    # Top-left CRT monitor and bottom-right CRT monitor
    draw_crt(ox + 0, oy + 0)
    draw_crt(ox + 7, oy + 7)

    # Classic yellow lightning bolt bridging the two monitors
    bolt = [
        (8, 3), (9, 3), (10, 4), (9, 4), (10, 5), (11, 5),
        (8, 6), (9, 6), (10, 6), (9, 7), (10, 7), (11, 8),
        (4, 8), (5, 8), (5, 9), (6, 9), (7, 10), (6, 10),
    ]
    for bx, by in bolt:
        px[ox + bx, oy + by] = (255, 228, 42, 255)
    # Bright core pixels
    for bx, by in [(9, 4), (9, 6), (5, 9), (6, 9)]:
        px[ox + bx, oy + by] = (255, 252, 184, 255)


def draw_page_icon(img: Image.Image, ox: int, oy: int) -> None:
    """14x14 classic IE6 URL bar document icon."""
    draw = ImageDraw.Draw(img)
    draw.rectangle([ox + 1, oy + 1, ox + 11, oy + 13], fill=(255, 255, 255, 255), outline=(112, 128, 152, 255))
    draw.rectangle([ox + 9, oy + 1, ox + 11, oy + 3], fill=(224, 232, 244, 255))
    draw.line([(ox + 9, oy + 1), (ox + 11, oy + 3)], fill=(112, 128, 152, 255))
    draw.rectangle([ox + 3, oy + 5, ox + 8, oy + 10], fill=(42, 132, 224, 255))
    draw.rectangle([ox + 5, oy + 6, ox + 7, oy + 7], fill=(255, 255, 255, 255))
    draw.line([(ox + 4, oy + 8), (ox + 8, oy + 8)], fill=(255, 255, 255, 255))
    draw.point((ox + 8, oy + 5), fill=(255, 212, 64, 255))
    draw.point((ox + 3, oy + 10), fill=(255, 212, 64, 255))


def draw_luna_button(img: Image.Image, x: int, y: int, kind: str) -> None:
    """21x21 authentic Windows XP Luna caption button (min / max / close)."""
    size = 21
    px = img.load()

    if kind == "close":
        stops = [
            (0.0, (242, 142, 120)),
            (0.18, (232, 92, 66)),
            (0.55, (218, 58, 30)),
            (0.88, (186, 36, 16)),
            (1.0, (206, 62, 38)),
        ]
        border_outer = (128, 22, 12)
        hi_corner = (255, 200, 186)
    else:
        stops = [
            (0.0, (124, 184, 255)),
            (0.18, (52, 132, 246)),
            (0.55, (22, 102, 232)),
            (0.88, (14, 74, 198)),
            (1.0, (32, 104, 224)),
        ]
        border_outer = (10, 44, 132)
        hi_corner = (196, 228, 255)

    for dy in range(size):
        for dx in range(size):
            if (dx in (0, size - 1)) and (dy in (0, size - 1)):
                continue
            gx, gy = x + dx, y + dy
            is_edge = (
                dx == 0
                or dx == size - 1
                or dy == 0
                or dy == size - 1
                or (dx in (1, size - 2) and dy in (1, size - 2))
            )
            if is_edge:
                px[gx, gy] = (*border_outer, 255)
            elif dx == 1 or dy == 1:
                px[gx, gy] = (255, 255, 255, 255) if (dx == 1 and dy < 16) or (dy == 1 and dx < 16) else (*hi_corner, 255)
            elif dx == size - 2 or dy == size - 2:
                px[gx, gy] = (232, 240, 255, 255) if kind != "close" else (248, 214, 206, 255)
            else:
                c = gradient_color(stops, (dy - 2) / (size - 4))
                if dx <= 5 and dy <= 5:
                    c = lerp_rgb(c, (255, 255, 255), 0.25)
                px[gx, gy] = (*c, 255)

    white = (255, 255, 255, 255)
    draw = ImageDraw.Draw(img)
    if kind == "min":
        draw.rectangle([x + 6, y + 14, x + 13, y + 16], fill=white)
    elif kind == "max":
        draw.rectangle([x + 5, y + 5, x + 15, y + 7], fill=white)
        draw.rectangle([x + 5, y + 5, x + 6, y + 15], fill=white)
        draw.rectangle([x + 14, y + 5, x + 15, y + 15], fill=white)
        draw.rectangle([x + 5, y + 14, x + 15, y + 15], fill=white)
    elif kind == "close":
        for i in range(9):
            px[x + 6 + i, y + 6 + i] = white
            px[x + 7 + i, y + 6 + i] = white
            px[x + 14 - i, y + 6 + i] = white
            px[x + 13 - i, y + 6 + i] = white


def draw_xp_flag(img: Image.Image, ox: int, oy: int) -> None:
    """Classic Windows XP 4-color wavy flag inside the IE6 menu-bar throbber."""
    draw = ImageDraw.Draw(img)
    draw.rectangle([ox, oy, ox + 29, oy + 19], fill=(255, 255, 255, 255))
    draw.line([(ox, oy), (ox, oy + 19)], fill=(172, 168, 153, 255))
    draw.line([(ox + 1, oy), (ox + 1, oy + 19)], fill=(255, 255, 255, 255))

    cx, cy = ox + 9, oy + 4
    draw.polygon([(cx, cy + 1), (cx + 5, cy), (cx + 4, cy + 5), (cx - 1, cy + 6)], fill=(232, 62, 34, 255))
    draw.polygon([(cx + 7, cy + 1), (cx + 12, cy + 2), (cx + 11, cy + 7), (cx + 6, cy + 6)], fill=(108, 186, 46, 255))
    draw.polygon([(cx - 1, cy + 7), (cx + 4, cy + 6), (cx + 3, cy + 11), (cx - 2, cy + 12)], fill=(38, 134, 232, 255))
    draw.polygon([(cx + 6, cy + 7), (cx + 11, cy + 8), (cx + 10, cy + 13), (cx + 5, cy + 12)], fill=(246, 188, 24, 255))


def draw_go_button(img: Image.Image, ox: int, oy: int) -> None:
    """Classic XP green glossy Go arrow square (18x18)."""
    px = img.load()
    size = 18
    stops = [
        (0.0, (148, 226, 136)),
        (0.35, (64, 182, 64)),
        (0.85, (36, 144, 40)),
        (1.0, (54, 164, 58)),
    ]
    border = (32, 108, 38)
    for dy in range(size):
        for dx in range(size):
            if (dx in (0, size - 1)) and (dy in (0, size - 1)):
                continue
            gx, gy = ox + dx, oy + dy
            if dx in (0, size - 1) or dy in (0, size - 1):
                px[gx, gy] = (*border, 255)
            elif dx == 1 or dy == 1:
                px[gx, gy] = (212, 248, 206, 255)
            else:
                c = gradient_color(stops, (dy - 2) / (size - 4))
                px[gx, gy] = (*c, 255)

    white = (255, 255, 255, 255)
    draw = ImageDraw.Draw(img)
    draw.rectangle([ox + 4, oy + 7, ox + 11, oy + 10], fill=white)
    draw.polygon([(ox + 9, oy + 4), (ox + 14, oy + 8), (ox + 14, oy + 9), (ox + 9, oy + 13)], fill=white)


def draw_dropdown_btn(img: Image.Image, ox: int, oy: int, w: int = 16, h: int = 16) -> None:
    """Classic Windows XP Luna light-blue combo dropdown button."""
    draw_vgradient(
        img,
        ox,
        oy,
        ox + w,
        oy + h,
        [
            (0.0, (226, 238, 255)),
            (0.45, (192, 214, 248)),
            (1.0, (164, 194, 240)),
        ],
    )
    draw = ImageDraw.Draw(img)
    draw.rectangle([ox, oy, ox + w - 1, oy + h - 1], outline=(127, 157, 185, 255))
    draw.line([(ox + 1, oy + 1), (ox + w - 2, oy + 1)], fill=(255, 255, 255, 255))
    cx, cy = ox + w // 2, oy + 6
    for i in range(4):
        draw.line([(cx - 3 + i, cy + i), (cx + 3 - i, cy + i)], fill=(30, 54, 108, 255))


def draw_gripper(img: Image.Image, ox: int, oy: int, height: int) -> None:
    """XP toolbar vertical dotted gripper."""
    px = img.load()
    for y in range(oy, oy + height, 3):
        px[ox, y] = (255, 255, 255, 255)
        px[ox + 1, y + 1] = (156, 152, 138, 255)


def draw_luna_titlebar(img: Image.Image, title: str, icon_fn) -> None:
    """Draw the 29px Windows XP Luna Blue titlebar with rounded top corners."""
    px = img.load()
    title_stops = [
        (0.00, (61, 149, 255)),
        (0.08, (22, 114, 244)),
        (0.22, (0, 88, 230)),
        (0.50, (0, 83, 225)),
        (0.84, (0, 62, 198)),
        (0.94, (0, 74, 214)),
        (1.00, (0, 56, 184)),
    ]
    draw_vgradient(img, 0, 0, W, TITLE_H, title_stops)

    for x in range(8, W - 8):
        px[x, 1] = (92, 174, 255, 255)
        px[x, 0] = (0, 58, 176, 255)

    corner_cuts = [6, 4, 3, 2, 1, 1]
    for y, cut in enumerate(corner_cuts):
        for x in range(cut):
            px[x, y] = (0, 0, 0, 0)
            px[W - 1 - x, y] = (0, 0, 0, 0)
        px[cut, y] = (0, 52, 164, 255)
        px[W - 1 - cut, y] = (0, 52, 164, 255)

    icon_fn(img, 7, 7)

    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    font_title = ImageFont.truetype(FONT_BOLD, 12)
    draw.text((28, 9), title, font=font_title, fill=(10, 24, 118, 255))
    draw.text((27, 8), title, font=font_title, fill=(255, 255, 255, 255))

    draw_luna_button(img, W - 72, 4, "min")
    draw_luna_button(img, W - 49, 4, "max")
    draw_luna_button(img, W - 26, 4, "close")


def render_ie6(filename: str, title: str, url: str) -> None:
    img = Image.new("RGBA", (W, IE6_H), (0, 0, 0, 0))
    px = img.load()

    draw_luna_titlebar(img, title, draw_ie6_icon)

    for y in range(TITLE_H, IE6_H):
        px[0, y] = (0, 30, 146, 255)
        px[1, y] = (0, 84, 227, 255)
        px[2, y] = (42, 126, 244, 255)
        px[W - 3, y] = (42, 126, 244, 255)
        px[W - 2, y] = (0, 84, 227, 255)
        px[W - 1, y] = (0, 30, 146, 255)

    draw = ImageDraw.Draw(img)
    draw.rectangle([RAIL, TITLE_H, W - RAIL - 1, IE6_H - 1], fill=(236, 233, 216, 255))

    menu_bot = TITLE_H + MENU_H - 1
    draw.line([(RAIL, menu_bot - 1), (W - RAIL - 1, menu_bot - 1)], fill=(212, 208, 192, 255))
    draw.line([(RAIL, menu_bot), (W - RAIL - 1, menu_bot)], fill=(255, 255, 255, 255))

    draw.line([(RAIL, IE6_H - 2), (W - RAIL - 1, IE6_H - 2)], fill=(172, 168, 153, 255))
    draw.line([(RAIL, IE6_H - 1), (W - RAIL - 1, IE6_H - 1)], fill=(127, 157, 185, 255))

    draw.fontmode = "1"
    font_ui = ImageFont.truetype(FONT_REGULAR, 12)

    draw_gripper(img, RAIL + 4, TITLE_H + 3, 13)
    mx = RAIL + 13
    my = TITLE_H + 4
    for item in ["File", "Edit", "View", "Favorites", "Tools", "Help"]:
        draw.text((mx, my), item, font=font_ui, fill=(0, 0, 0, 255))
        bbox = draw.textbbox((mx, my), item, font=font_ui)
        mx = bbox[2] + 13

    draw_xp_flag(img, W - RAIL - 30, TITLE_H)

    ay = TITLE_H + MENU_H
    draw_gripper(img, RAIL + 4, ay + 4, 15)
    draw.text((RAIL + 13, ay + 4), "Address", font=font_ui, fill=(116, 112, 100, 255))

    input_x0 = RAIL + 57
    input_x1 = W - RAIL - 50
    input_y0 = ay + 2
    input_y1 = ay + 20
    draw.rectangle([input_x0, input_y0, input_x1, input_y1], fill=(255, 255, 255, 255), outline=(127, 157, 185, 255))
    draw_page_icon(img, input_x0 + 2, input_y0 + 2)
    draw.text((input_x0 + 20, input_y0 + 2), url, font=font_ui, fill=(0, 0, 0, 255))
    draw_dropdown_btn(img, input_x1 - 17, input_y0 + 1, 16, 16)

    go_x = input_x1 + 5
    draw_go_button(img, go_x, ay + 2)
    draw.text((go_x + 22, ay + 4), "Go", font=font_ui, fill=(0, 0, 0, 255))

    out_path = OUT_DIR / filename
    out_img = img.resize((W * 2, IE6_H * 2), Image.NEAREST)
    out_img.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_img.size[0]}x{out_img.size[1]}, {out_path.stat().st_size} bytes)")


def render_putty(filename: str, title: str) -> None:
    img = Image.new("RGBA", (W, PUTTY_H), (0, 0, 0, 0))
    draw_luna_titlebar(img, title, draw_putty_icon)

    out_path = OUT_DIR / filename
    out_img = img.resize((W * 2, PUTTY_H * 2), Image.NEAREST)
    out_img.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_img.size[0]}x{out_img.size[1]}, {out_path.stat().st_size} bytes)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, title, url in IE6_TARGETS:
        render_ie6(filename, title, url)
    for filename, title in PUTTY_TARGETS:
        render_putty(filename, title)


if __name__ == "__main__":
    main()

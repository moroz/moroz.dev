#!/usr/bin/env python3
"""Generate 3-slice pixel-authentic Windows XP Luna Blue IE6 and PuTTY sprites.

Generates two native 1-bit unaliased pixel scales ("md" for hero banners, "sm"
for split and compact cards) plus a typed TypeScript manifest. Every sprite is
rendered at exact 1x native CSS pixel dimensions (to be displayed with
`image-rendering: pixelated` at its exact intrinsic width/height), while the
stretchable window rails, titlebar background, menu bar, and URL box expand via
CSS flex so the chrome scales cleanly to any container width with zero blur or
aspect distortion.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "src" / "assets" / "xp-chrome"

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


@dataclass(frozen=True)
class ScaleSpec:
    name: str
    title_h: int
    menu_h: int
    addr_h: int
    btn_size: int
    icon_size: int
    title_font_px: int
    ui_font_px: int
    flag_w: int
    page_size: int
    dropdown_size: int
    go_size: int


SCALES: dict[str, ScaleSpec] = {
    "md": ScaleSpec(
        name="md",
        title_h=29,
        menu_h=21,
        addr_h=24,
        btn_size=21,
        icon_size=16,
        title_font_px=12,
        ui_font_px=12,
        flag_w=30,
        page_size=14,
        dropdown_size=16,
        go_size=18,
    ),
    "sm": ScaleSpec(
        name="sm",
        title_h=22,
        menu_h=18,
        addr_h=20,
        btn_size=15,
        icon_size=13,
        title_font_px=10,
        ui_font_px=11,
        flag_w=24,
        page_size=12,
        dropdown_size=14,
        go_size=14,
    ),
}

# Variable chrome text per domain (parameterized)
IE6_WINDOWS: list[tuple[str, str, str, str]] = [
    ("indutch", "https://indutch.app/app", "InDutch - Microsoft Internet Explorer", "https://indutch.app/app"),
    ("pindakaas", "pindakaas.localhost", "Pindakaas - Microsoft Internet Explorer", "https://pindakaas.localhost/"),
    ("neter_ch", "neter.ch", "Frauenarztpraxis am Graben - Microsoft Internet Explorer", "https://neter.ch/"),
    ("haarentfernung", "lasertherapie-aarau.ch", "Lasertherapie Aarau - Microsoft Internet Explorer", "https://lasertherapie-aarau.ch/"),
]

PUTTY_WINDOWS: list[tuple[str, str, str]] = [
    ("pindakaas", "pindakaas.localhost", "pindakaas.localhost - PuTTY"),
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


def draw_luna_button(img: Image.Image, x: int, y: int, size: int, kind: str) -> None:
    """Authentic Windows XP Luna caption button (min / max / close) at 21px or 15px."""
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
                or (size >= 18 and dx in (1, size - 2) and dy in (1, size - 2))
            )
            if is_edge:
                px[gx, gy] = (*border_outer, 255)
            elif dx == 1 or dy == 1:
                px[gx, gy] = (255, 255, 255, 255) if (dx == 1 and dy < size - 4) or (dy == 1 and dx < size - 4) else (*hi_corner, 255)
            elif dx == size - 2 or dy == size - 2:
                px[gx, gy] = (232, 240, 255, 255) if kind != "close" else (248, 214, 206, 255)
            else:
                c = gradient_color(stops, (dy - 2) / max(1, size - 4))
                if dx <= max(3, size // 4) and dy <= max(3, size // 4):
                    c = lerp_rgb(c, (255, 255, 255), 0.25)
                px[gx, gy] = (*c, 255)

    white = (255, 255, 255, 255)
    draw = ImageDraw.Draw(img)
    if size >= 20:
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
    else:
        # Crisp 15x15 glyphs
        if kind == "min":
            draw.rectangle([x + 4, y + 10, x + 9, y + 11], fill=white)
        elif kind == "max":
            draw.rectangle([x + 4, y + 4, x + 10, y + 5], fill=white)
            draw.rectangle([x + 4, y + 4, x + 4, y + 10], fill=white)
            draw.rectangle([x + 10, y + 4, x + 10, y + 10], fill=white)
            draw.rectangle([x + 4, y + 10, x + 10, y + 10], fill=white)
        elif kind == "close":
            for i in range(7):
                px[x + 4 + i, y + 4 + i] = white
                px[x + 10 - i, y + 4 + i] = white
                if i < 6:
                    px[x + 5 + i, y + 4 + i] = white
                    px[x + 9 - i, y + 4 + i] = white


def make_controls(spec: ScaleSpec) -> Image.Image:
    gap = 2
    s = spec.btn_size
    w = s * 3 + gap * 2
    h = s
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_luna_button(img, 0, 0, s, "min")
    draw_luna_button(img, s + gap, 0, s, "max")
    draw_luna_button(img, (s + gap) * 2, 0, s, "close")
    return img


def make_ie6_icon(size: int) -> Image.Image:
    """Crisp 16x16 IE6 'e' icon (optionally resized cleanly to 13x13 for sm)."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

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
                col = blue_hi if r <= 2 else (blue_dark if r >= 10 else blue_mid)
                px[c, r + 1] = (*col, 255)

    for (x, y) in [(5, 3), (6, 2), (7, 2), (8, 2), (9, 2), (10, 3)]:
        px[x, y] = (195, 232, 255, 255)

    swoosh = [
        (13, 1, gold_hi), (14, 1, gold), (14, 2, gold), (13, 2, gold_hi),
        (12, 3, gold), (11, 4, gold), (14, 3, gold_dark),
        (2, 10, gold), (1, 11, gold), (1, 12, gold), (2, 12, gold_hi),
        (3, 13, gold_hi), (4, 13, gold), (5, 13, gold), (6, 12, gold),
        (7, 12, gold), (8, 11, gold_dark), (2, 13, gold_dark), (3, 14, gold_dark),
    ]
    for x, y, col in swoosh:
        px[x, y] = (*col, 255)

    if size != 16:
        return img.resize((size, size), Image.NEAREST)
    return img


def make_putty_icon(size: int) -> Image.Image:
    """Classic 16x16 PuTTY icon: two CRT monitors connected by a yellow bolt."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    def draw_crt(cx: int, cy: int) -> None:
        draw.rectangle([cx, cy, cx + 8, cy + 6], fill=(214, 210, 198, 255), outline=(42, 46, 56, 255))
        draw.line([(cx + 1, cy + 1), (cx + 7, cy + 1)], fill=(248, 246, 240, 255))
        draw.rectangle([cx + 2, cy + 2, cx + 6, cy + 4], fill=(40, 148, 236, 255))
        px[cx + 2, cy + 2] = (158, 224, 255, 255)
        draw.rectangle([cx + 2, cy + 7, cx + 6, cy + 7], fill=(168, 164, 152, 255))
        draw.rectangle([cx + 1, cy + 8, cx + 7, cy + 8], fill=(64, 68, 78, 255))

    draw_crt(0, 0)
    draw_crt(7, 7)

    bolt = [
        (8, 3), (9, 3), (10, 4), (9, 4), (10, 5), (11, 5),
        (8, 6), (9, 6), (10, 6), (9, 7), (10, 7), (11, 8),
        (4, 8), (5, 8), (5, 9), (6, 9), (7, 10), (6, 10),
    ]
    for bx, by in bolt:
        px[bx, by] = (255, 228, 42, 255)
    for bx, by in [(9, 4), (9, 6), (5, 9), (6, 9)]:
        px[bx, by] = (255, 252, 184, 255)

    if size != 16:
        return img.resize((size, size), Image.NEAREST)
    return img


def make_page_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([1, 1, 11, 13], fill=(255, 255, 255, 255), outline=(112, 128, 152, 255))
    draw.rectangle([9, 1, 11, 3], fill=(224, 232, 244, 255))
    draw.line([(9, 1), (11, 3)], fill=(112, 128, 152, 255))
    draw.rectangle([3, 5, 8, 10], fill=(42, 132, 224, 255))
    draw.rectangle([5, 6, 7, 7], fill=(255, 255, 255, 255))
    draw.line([(4, 8), (8, 8)], fill=(255, 255, 255, 255))
    draw.point((8, 5), fill=(255, 212, 64, 255))
    draw.point((3, 10), fill=(255, 212, 64, 255))
    if size != 14:
        return img.resize((size, size), Image.NEAREST)
    return img


def make_dropdown(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw_vgradient(
        img,
        0,
        0,
        size,
        size,
        [
            (0.0, (226, 238, 255)),
            (0.45, (192, 214, 248)),
            (1.0, (164, 194, 240)),
        ],
    )
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, size - 1, size - 1], outline=(127, 157, 185, 255))
    draw.line([(1, 1), (size - 2, 1)], fill=(255, 255, 255, 255))
    cx = size // 2
    cy = size // 2 - 2
    span = 3 if size >= 16 else 2
    for i in range(span + 1):
        draw.line([(cx - span + i, cy + i), (cx + span - i, cy + i)], fill=(30, 54, 108, 255))
    return img


def make_go_sprite(spec: ScaleSpec) -> Image.Image:
    """Green XP Go button + 1-bit unaliased 'Go' label."""
    s = spec.go_size
    font = ImageFont.truetype(FONT_REGULAR, spec.ui_font_px)
    tmp = Image.new("RGBA", (100, 30), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    bb = td.textbbox((0, 0), "Go", font=font)
    tw = bb[2] - bb[0]
    w = s + 4 + tw + 2
    h = max(s, spec.ui_font_px + 4)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    oy = (h - s) // 2
    stops = [
        (0.0, (148, 226, 136)),
        (0.35, (64, 182, 64)),
        (0.85, (36, 144, 40)),
        (1.0, (54, 164, 58)),
    ]
    border = (32, 108, 38)
    for dy in range(s):
        for dx in range(s):
            if (dx in (0, s - 1)) and (dy in (0, s - 1)):
                continue
            gx, gy = dx, oy + dy
            if dx in (0, s - 1) or dy in (0, s - 1):
                px[gx, gy] = (*border, 255)
            elif dx == 1 or dy == 1:
                px[gx, gy] = (212, 248, 206, 255)
            else:
                c = gradient_color(stops, (dy - 2) / max(1, s - 4))
                px[gx, gy] = (*c, 255)

    draw = ImageDraw.Draw(img)
    white = (255, 255, 255, 255)
    if s >= 18:
        draw.rectangle([4, oy + 7, 11, oy + 10], fill=white)
        draw.polygon([(9, oy + 4), (14, oy + 8), (14, oy + 9), (9, oy + 13)], fill=white)
    else:
        draw.rectangle([3, oy + 6, 8, oy + 7], fill=white)
        draw.polygon([(7, oy + 3), (11, oy + 6), (11, oy + 7), (7, oy + 10)], fill=white)

    draw.fontmode = "1"
    ty = (h - (bb[3] - bb[1])) // 2 - bb[1]
    draw.text((s + 4 - bb[0], ty), "Go", font=font, fill=(0, 0, 0, 255))
    return img


def make_xp_flag(spec: ScaleSpec) -> Image.Image:
    """White throbber tile with the 4-color wavy Windows XP flag."""
    w = spec.flag_w
    h = spec.menu_h - 1
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.line([(0, 0), (0, h - 1)], fill=(172, 168, 153, 255))
    draw.line([(1, 0), (1, h - 1)], fill=(255, 255, 255, 255))

    if w >= 28:
        cx, cy = 9, (h - 13) // 2 + 1
        draw.polygon([(cx, cy + 1), (cx + 5, cy), (cx + 4, cy + 5), (cx - 1, cy + 6)], fill=(232, 62, 34, 255))
        draw.polygon([(cx + 7, cy + 1), (cx + 12, cy + 2), (cx + 11, cy + 7), (cx + 6, cy + 6)], fill=(108, 186, 46, 255))
        draw.polygon([(cx - 1, cy + 7), (cx + 4, cy + 6), (cx + 3, cy + 11), (cx - 2, cy + 12)], fill=(38, 134, 232, 255))
        draw.polygon([(cx + 6, cy + 7), (cx + 11, cy + 8), (cx + 10, cy + 13), (cx + 5, cy + 12)], fill=(246, 188, 24, 255))
    else:
        cx, cy = 7, (h - 11) // 2 + 1
        draw.polygon([(cx, cy + 1), (cx + 4, cy), (cx + 3, cy + 4), (cx - 1, cy + 5)], fill=(232, 62, 34, 255))
        draw.polygon([(cx + 6, cy + 1), (cx + 10, cy + 2), (cx + 9, cy + 6), (cx + 5, cy + 5)], fill=(108, 186, 46, 255))
        draw.polygon([(cx - 1, cy + 6), (cx + 3, cy + 5), (cx + 2, cy + 9), (cx - 2, cy + 10)], fill=(38, 134, 232, 255))
        draw.polygon([(cx + 5, cy + 6), (cx + 9, cy + 7), (cx + 8, cy + 11), (cx + 4, cy + 10)], fill=(246, 188, 24, 255))
    return img


def draw_gripper(img: Image.Image, ox: int, oy: int, height: int) -> None:
    px = img.load()
    for y in range(oy, oy + height, 3):
        if y + 1 < img.height:
            px[ox, y] = (255, 255, 255, 255)
            px[ox + 1, y + 1] = (156, 152, 138, 255)


def make_menubar_left(spec: ScaleSpec) -> Image.Image:
    font = ImageFont.truetype(FONT_REGULAR, spec.ui_font_px)
    items = ["File", "Edit", "View", "Favorites", "Tools", "Help"]
    gap = 12 if spec.name == "md" else 9

    tmp = Image.new("RGBA", (400, 30), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    mx = 10
    for item in items:
        bb = td.textbbox((mx, 0), item, font=font)
        mx = bb[2] + gap
    w = mx - gap + 4
    h = spec.menu_h - 1

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_gripper(img, 2, 3, h - 6)
    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    # Anchor baseline consistently across all items using "Favorites" height
    ref = draw.textbbox((0, 0), "Favorites", font=font)
    ty = (h - (ref[3] - ref[1])) // 2 - ref[1]
    mx = 10
    for item in items:
        draw.text((mx, ty), item, font=font, fill=(0, 0, 0, 255))
        bb = draw.textbbox((mx, ty), item, font=font)
        mx = bb[2] + gap
    return img


def make_addr_left(spec: ScaleSpec) -> Image.Image:
    font = ImageFont.truetype(FONT_REGULAR, spec.ui_font_px)
    tmp = Image.new("RGBA", (120, 30), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    bb = td.textbbox((0, 0), "Address", font=font)
    w = 10 + (bb[2] - bb[0]) + 4
    h = spec.addr_h - 2

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_gripper(img, 2, 3, h - 6)
    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    ty = (h - (bb[3] - bb[1])) // 2 - bb[1]
    draw.text((10 - bb[0], ty), "Address", font=font, fill=(116, 112, 100, 255))
    return img


def make_title_text(text: str, spec: ScaleSpec) -> Image.Image:
    """Transparent 1-bit unaliased bold white title with 1px dark-blue shadow."""
    font = ImageFont.truetype(FONT_BOLD, spec.title_font_px)
    tmp = Image.new("RGBA", (900, 40), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    bb = td.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 2
    h = (bb[3] - bb[1]) + 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    ox = -bb[0]
    oy = -bb[1]
    draw.text((ox + 1, oy + 1), text, font=font, fill=(10, 24, 118, 255))
    draw.text((ox, oy), text, font=font, fill=(255, 255, 255, 255))
    return img


def make_url_text(text: str, spec: ScaleSpec) -> Image.Image:
    """Transparent 1-bit unaliased black URL text."""
    font = ImageFont.truetype(FONT_REGULAR, spec.ui_font_px)
    tmp = Image.new("RGBA", (900, 40), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.fontmode = "1"
    bb = td.textbbox((0, 0), text, font=font)
    w = (bb[2] - bb[0]) + 1
    h = (bb[3] - bb[1]) + 1
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.fontmode = "1"
    draw.text((-bb[0], -bb[1]), text, font=font, fill=(0, 0, 0, 255))
    return img


def save_sprite(name: str, img: Image.Image, registry: dict[str, tuple[str, int, int]]) -> None:
    path = OUT_DIR / f"{name}.png"
    img.save(path, optimize=True)
    registry[name] = (f"./{name}.png", img.width, img.height)


def write_manifest(registry: dict[str, tuple[str, int, int]]) -> None:
    lines: list[str] = [
        "// Auto-generated by scripts/generate-xp-chrome.py — do not edit by hand.",
        "",
        "export interface XpSprite {",
        "  url: string;",
        "  width: number;",
        "  height: number;",
        "}",
        "",
        'export type XpScale = "sm" | "md";',
        "",
    ]

    def ident(name: str) -> str:
        return "s_" + name.replace("-", "_")

    for name, (rel, _, _) in sorted(registry.items()):
        lines.append(f'import {ident(name)} from "{rel}?url";')

    lines.append("")
    lines.append("const SPRITES = {")
    for name, (_, w, h) in sorted(registry.items()):
        lines.append(f'  "{name}": {{ url: {ident(name)}, width: {w}, height: {h} }},')
    lines.append("} as const satisfies Record<string, XpSprite>;")
    lines.append("")

    lines.append("export const XP_SHARED: Record<")
    lines.append("  XpScale,")
    lines.append("  {")
    lines.append("    titleH: number;")
    lines.append("    menuH: number;")
    lines.append("    addrH: number;")
    lines.append("    controls: XpSprite;")
    lines.append("    iconIe6: XpSprite;")
    lines.append("    iconPutty: XpSprite;")
    lines.append("    menubarLeft: XpSprite;")
    lines.append("    menubarRight: XpSprite;")
    lines.append("    addrLeft: XpSprite;")
    lines.append("    addrPage: XpSprite;")
    lines.append("    addrDropdown: XpSprite;")
    lines.append("    addrGo: XpSprite;")
    lines.append("  }")
    lines.append("> = {")
    for sname, spec in SCALES.items():
        lines.append(f"  {sname}: {{")
        lines.append(f"    titleH: {spec.title_h},")
        lines.append(f"    menuH: {spec.menu_h},")
        lines.append(f"    addrH: {spec.addr_h},")
        lines.append(f'    controls: SPRITES["controls-{sname}"],')
        lines.append(f'    iconIe6: SPRITES["icon-ie6-{sname}"],')
        lines.append(f'    iconPutty: SPRITES["icon-putty-{sname}"],')
        lines.append(f'    menubarLeft: SPRITES["menubar-left-{sname}"],')
        lines.append(f'    menubarRight: SPRITES["menubar-right-{sname}"],')
        lines.append(f'    addrLeft: SPRITES["addr-left-{sname}"],')
        lines.append(f'    addrPage: SPRITES["addr-page-{sname}"],')
        lines.append(f'    addrDropdown: SPRITES["addr-dropdown-{sname}"],')
        lines.append(f'    addrGo: SPRITES["addr-go-{sname}"],')
        lines.append("  },")
    lines.append("};")
    lines.append("")

    lines.append("export const IE6_TEXT_BY_DOMAIN: Record<")
    lines.append("  string,")
    lines.append("  Record<XpScale, { title: XpSprite; url: XpSprite }>")
    lines.append("> = {")
    for key, domain, _, _ in IE6_WINDOWS:
        lines.append(f'  "{domain}": {{')
        for sname in SCALES:
            lines.append(
                f'    {sname}: {{ title: SPRITES["title-ie6-{key}-{sname}"], url: SPRITES["url-{key}-{sname}"] }},'
            )
        lines.append("  },")
    lines.append("};")
    lines.append("")

    lines.append("export const PUTTY_TEXT_BY_DOMAIN: Record<")
    lines.append("  string,")
    lines.append("  Record<XpScale, { title: XpSprite }>")
    lines.append("> = {")
    for key, domain, _ in PUTTY_WINDOWS:
        lines.append(f'  "{domain}": {{')
        for sname in SCALES:
            lines.append(f'    {sname}: {{ title: SPRITES["title-putty-{key}-{sname}"] }},')
        lines.append("  },")
    lines.append("};")
    lines.append("")

    (OUT_DIR / "manifest.ts").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any legacy full-width PNGs
    for old in OUT_DIR.glob("*.png"):
        old.unlink()

    registry: dict[str, tuple[str, int, int]] = {}

    for sname, spec in SCALES.items():
        save_sprite(f"controls-{sname}", make_controls(spec), registry)
        save_sprite(f"icon-ie6-{sname}", make_ie6_icon(spec.icon_size), registry)
        save_sprite(f"icon-putty-{sname}", make_putty_icon(spec.icon_size), registry)
        save_sprite(f"menubar-left-{sname}", make_menubar_left(spec), registry)
        save_sprite(f"menubar-right-{sname}", make_xp_flag(spec), registry)
        save_sprite(f"addr-left-{sname}", make_addr_left(spec), registry)
        save_sprite(f"addr-page-{sname}", make_page_icon(spec.page_size), registry)
        save_sprite(f"addr-dropdown-{sname}", make_dropdown(spec.dropdown_size), registry)
        save_sprite(f"addr-go-{sname}", make_go_sprite(spec), registry)

        for key, _domain, title, url in IE6_WINDOWS:
            save_sprite(f"title-ie6-{key}-{sname}", make_title_text(title, spec), registry)
            save_sprite(f"url-{key}-{sname}", make_url_text(url, spec), registry)

        for key, _domain, title in PUTTY_WINDOWS:
            save_sprite(f"title-putty-{key}-{sname}", make_title_text(title, spec), registry)

    write_manifest(registry)
    total_bytes = sum(p.stat().st_size for p in OUT_DIR.glob("*.png"))
    print(f"Generated {len(registry)} sprites ({total_bytes} bytes total) + manifest.ts")


if __name__ == "__main__":
    main()

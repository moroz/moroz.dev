#!/usr/bin/env python3
"""
Process raw intermediate portfolio screenshots from .cache/portfolio-screenshots/
into the final content/projects/<slug>/screen-*.png assets.
"""

from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "portfolio-screenshots"
PROJECTS = ROOT / "content" / "projects"


def resize_phone(src: Path, dst: Path, size: tuple[int, int] = (540, 1200)) -> None:
    im = Image.open(src).convert("RGB")
    im = im.resize(size, Image.Resampling.LANCZOS)
    im.save(dst, optimize=True)


def process_duongondro() -> None:
    src_dir = CACHE / "duongondro"
    dst_dir = PROJECTS / "duongondro"
    pairs = [
        ("refuge_light.png", "screen-practice-light.png"),
        ("refuge_dark.png", "screen-practice-dark.png"),
        ("today_light.png", "screen-today-light.png"),
        ("today_dark.png", "screen-today-dark.png"),
    ]
    for src_name, dst_name in pairs:
        resize_phone(src_dir / src_name, dst_dir / dst_name)
    print("Processed duongondro screenshots.")


def process_codeshare() -> None:
    src_dir = CACHE / "codeshare"
    dst_dir = PROJECTS / "codeshare"
    pairs = [
        ("home_light.png", "screen-home-light.png"),
        ("home_dark.png", "screen-home-dark.png"),
        ("detail_light.png", "screen-secondary-light.png"),
        ("detail_dark.png", "screen-secondary-dark.png"),
    ]
    for src_name, dst_name in pairs:
        resize_phone(src_dir / src_name, dst_dir / dst_name)
    print("Processed codeshare screenshots.")


def process_indutch() -> None:
    src_dir = CACHE / "indutch"
    dst_dir = PROJECTS / "indutch"
    for mode in ("light", "dark"):
        home = Image.open(src_dir / f"Home_in_progress_{mode}.png").convert("RGB")
        home.save(dst_dir / f"screen-primary-{mode}.png", optimize=True)

        # Crop Stats_week (400x1400) to match Home's 411:900 viewport aspect ratio
        stats = Image.open(src_dir / f"Stats_week_{mode}.png").convert("RGB")
        target_h = round(stats.width * (home.height / home.width))
        stats.crop((0, 0, stats.width, min(stats.height, target_h))).save(
            dst_dir / f"screen-secondary-{mode}.png", optimize=True
        )
    print("Processed indutch screenshots.")


def main() -> None:
    targets = sys.argv[1:] or ["duongondro", "codeshare", "indutch"]
    dispatch = {
        "duongondro": process_duongondro,
        "codeshare": process_codeshare,
        "indutch": process_indutch,
    }
    for target in targets:
        if target == "all":
            for fn in dispatch.values():
                fn()
        elif target in dispatch:
            dispatch[target]()
        else:
            raise SystemExit(f"Unknown target: {target} (expected: duongondro, codeshare, indutch, all)")


if __name__ == "__main__":
    main()

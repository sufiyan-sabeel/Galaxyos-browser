#!/usr/bin/env python3
"""Render the Chromium icon contract for the GalaxyOS product.

Chromium expects a fixed set of icon files at fixed sizes under
chrome/app/theme/... . This script reproduces that contract from the
GalaxyOS vector masters so the set cannot drift from brand/.

What it can and cannot produce, honestly:
  PNG / ICO / ICNS / SVG / XPM  -> produced here
  .ai (Illustrator source)      -> not produced; see docs/BRAND_ASSETS.md
  Assets.car (macOS asset catalog, needs xcrun actool) -> not produced;
                                   app.icns is written directly instead and
                                   the .xcassets sources are shipped so a Mac
                                   can rebuild the .car with one command.
"""

import json
import os
from pathlib import Path

import cairosvg
from PIL import Image

BRAND = Path(__file__).resolve().parent
REPO = BRAND.parent
DEST = Path(
    os.environ.get("GALAXYOS_ICONS_OUT")
    or (REPO / "packages/browseros/resources/galaxyos/icons")
)

ICON = str(BRAND / "svg/galaxyos-icon.svg")          # full detail, >=64px
COMPACT = str(BRAND / "svg/galaxyos-icon-compact.svg")  # 16-48px
MONO = str(BRAND / "svg/galaxyos-logo-mono-inverse.svg")

SIZES = [16, 22, 24, 32, 48, 64, 128, 192, 256, 512, 1024]


def render(src: str, size: int, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(
        url=src, write_to=str(dst), output_width=size, output_height=size
    )


def pick(size: int) -> str:
    return COMPACT if size <= 48 else ICON


def xpm(src_png: Path, dst: Path, name: str) -> None:
    """Write a valid X11 XPM from a rendered PNG."""
    im = Image.open(src_png).convert("RGBA")
    w, h = im.size
    px = im.load()
    colors: dict[tuple, str] = {}
    chars = " .+@#$%&*=-;:,<>?abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    grid = []
    for y in range(h):
        row = []
        for x in range(w):
            c = px[x, y]
            if c[3] < 128:
                c = (0, 0, 0, 0)
            if c not in colors:
                colors[c] = chars[len(colors) % len(chars)]
            row.append(colors[c])
        grid.append("".join(row))

    lines = [f'/* XPM */', f'static char * {name}[] = {{',
             f'"{w} {h} {len(colors)} 1",']
    for c, ch in colors.items():
        if c[3] == 0:
            lines.append(f'"{ch} c None",')
        else:
            lines.append(f'"{ch} c #{c[0]:02x}{c[1]:02x}{c[2]:02x}",')
    for i, row in enumerate(grid):
        comma = "," if i < len(grid) - 1 else ""
        lines.append(f'"{row}"{comma}')
    lines.append("};")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")


def ico(size_list, dst: Path) -> None:
    tmp = dst.parent / "_tmp_ico.png"
    render(pick(max(size_list)), max(size_list), tmp)
    Image.open(tmp).save(
        str(dst), format="ICO", sizes=[(s, s) for s in size_list]
    )
    tmp.unlink()


def icns(size_list, dst: Path) -> None:
    # Pillow builds a multi-entry ICNS from a single large image.
    tmp = dst.parent / "_tmp_icns.png"
    render(ICON, max(size_list), tmp)
    Image.open(tmp).save(str(dst), format="ICNS")
    tmp.unlink()


def main() -> None:
    written = []

    # ---- top-level product logos -------------------------------
    for s in SIZES:
        p = DEST / f"product_logo_{s}.png"
        render(pick(s), s, p)
        written.append(p)
    render(ICON, 128, DEST / "product_logo.png")
    written.append(DEST / "product_logo.png")

    # monochrome 22px (used on coloured title bars)
    render(MONO, 22, DEST / "product_logo_22_mono.png")
    written.append(DEST / "product_logo_22_mono.png")

    # "logo + name" titlebar marks
    for name, s in (
        ("product_logo_name_22.png", 22),
        ("product_logo_name_22_2x.png", 44),
        ("product_logo_name_22_white.png", 22),
        ("product_logo_name_22_white_2x.png", 44),
    ):
        src = MONO if "white" in name else COMPACT
        render(src, s, DEST / name)
        written.append(DEST / name)

    # vector sources shipped into the theme dir
    (DEST / "product_logo.svg").write_text(
        (BRAND / "svg/galaxyos-icon.svg").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (DEST / "product_logo_animation.svg").write_text(
        (BRAND / "svg/galaxyos-icon.svg").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    written += [DEST / "product_logo.svg", DEST / "product_logo_animation.svg"]

    # ---- DPI-bucketed theme assets ------------------------------
    d100 = DEST / "default_100_percent"
    for s in (16, 32):
        render(pick(s), s, d100 / f"product_logo_{s}.png")
        render(pick(s), s, d100 / "linux" / f"product_logo_{s}.png")
    render(COMPACT, 22, d100 / "product_logo_name_22.png")
    render(MONO, 22, d100 / "product_logo_name_22_white.png")

    d200 = DEST / "default_200_percent"
    for base, s in ((16, 32), (32, 64)):
        render(pick(s), s, d200 / f"product_logo_{base}.png")
    render(COMPACT, 44, d200 / "product_logo_name_22.png")
    render(MONO, 44, d200 / "product_logo_name_22_white.png")

    # ---- Linux -------------------------------------------------
    for s in (24, 48, 64, 128, 256):
        render(pick(s), s, DEST / "linux" / f"product_logo_{s}.png")
    tmp = DEST / "linux" / "_32.png"
    render(COMPACT, 32, tmp)
    xpm(tmp, DEST / "linux" / "product_logo_32.xpm", "galaxyos_product_logo_32")
    tmp.unlink()

    # ---- macOS -------------------------------------------------
    mac = DEST / "mac"
    icns([16, 32, 128, 256, 512, 1024], mac / "AppIcon.icns")
    icns([16, 32, 128, 256, 512, 1024], mac / "app.icns")
    icns([16, 32, 128, 256, 512, 1024], mac / "document.icns")

    appiconset = mac / "Assets.xcassets/AppIcon.appiconset"
    for s in (16, 32, 64, 128, 256, 512, 1024):
        render(pick(s), s, appiconset / f"appicon_{s}.png")
    (appiconset / "Contents.json").write_text(
        json.dumps(
            {
                "images": [
                    {"filename": f"appicon_{s}.png", "idiom": "mac",
                     "scale": "1x", "size": f"{s}x{s}"}
                    for s in (16, 32, 64, 128, 256, 512, 1024)
                ],
                "info": {"author": "xcode", "version": 1},
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    iconset = mac / "Assets.xcassets/Icon.iconset"
    render(ICON, 256, iconset / "icon_256x256.png")
    render(ICON, 512, iconset / "icon_256x256@2x.png")
    (mac / "Assets.xcassets/Contents.json").write_text(
        json.dumps({"info": {"author": "xcode", "version": 1}}, indent=2) + "\n",
        encoding="utf-8",
    )

    # ---- Windows -----------------------------------------------
    win = DEST / "win"
    for name in ("app_list.ico", "chromium.ico", "chromium_doc.ico", "chromium_pdf.ico"):
        ico([16, 24, 32, 48, 64, 128, 256], win / name)

    # ---- ChromeOS ----------------------------------------------
    ch = DEST / "chromeos"
    for name, s in (
        ("chrome_app_icon_32.png", 32),
        ("chrome_app_icon_192.png", 192),
        ("crosh_app_icon_256.png", 256),
        ("webstore_app_icon_16.png", 16),
        ("webstore_app_icon_128.png", 128),
    ):
        render(pick(s), s, ch / name)

    print(f"wrote icon set under {DEST}")
    n = sum(1 for _ in DEST.rglob("*") if _.is_file())
    print(f"{n} files")


if __name__ == "__main__":
    main()

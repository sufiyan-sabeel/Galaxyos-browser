#!/usr/bin/env python3
"""GalaxyOS Browser brand asset generator.

Single source of geometry: every mark, icon, favicon and wordmark lockup in
brand/ is derived from the functions below, so the family cannot drift.

Mark concept: "The Guardian Prism"
  - flat-top hexagonal shield  -> the Guardian (protection, structure)
  - four-point celestial star  -> Galaxy
  - orbital ellipse + nodes    -> OS / orbit
All shapes are pure vector paths. No raster tracing, no third-party artwork.

Run:  python3 brand/gen_brand.py   (from the repository root)
"""

import math
import os
import shutil

# --------------------------------------------------------------------------
# Palette — see docs/BRANDING_GUIDELINES.md
# --------------------------------------------------------------------------
SPACE_BLACK = "#05070B"
GRAPHITE_900 = "#12151C"
GRAPHITE_800 = "#1A1E27"
SILVER_400 = "#9AA6B8"
SILVER_200 = "#C9D3E0"
SILVER_050 = "#EDF1F7"
BLUE_600 = "#2F5FD0"
BLUE_500 = "#4A7FE0"
BLUE_300 = "#7FA8F5"

FONT_STACK = (
    "'Inter','SF Pro Display','Segoe UI Variable Display','Segoe UI',"
    "'Helvetica Neue',Arial,sans-serif"
)

# Output dir is overridable so brand/verify_assets.py can render into a
# temporary tree and compare against the committed one.
OUT = os.environ.get("GALAXYOS_ASSET_OUT") or os.path.dirname(os.path.abspath(__file__))
DIRS = ["svg", "png", "ico", "macos", "android", "favicon"]


def pt(cx, cy, r, deg):
    """Point on a circle. 0 deg = right, 90 deg = top (screen coords, y down)."""
    a = math.radians(deg)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def f(v):
    """Compact number formatting for path data."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def hexagon_path(cx, cy, r, corner=26.0):
    """Flat-top hexagon with softened corners (quadratic fillets)."""
    verts = [pt(cx, cy, r, 60 * i) for i in range(6)]  # 0,60,...,300 -> flat top
    segs = []
    n = len(verts)
    for i in range(n):
        p0 = verts[(i - 1) % n]
        p1 = verts[i]
        p2 = verts[(i + 1) % n]
        # trim `corner` length back along each edge
        d1 = math.dist(p0, p1)
        d2 = math.dist(p1, p2)
        t1 = corner / d1
        t2 = corner / d2
        a = (p1[0] + (p0[0] - p1[0]) * t1, p1[1] + (p0[1] - p1[1]) * t1)
        b = (p1[0] + (p2[0] - p1[0]) * t2, p1[1] + (p2[1] - p1[1]) * t2)
        if i == 0:
            segs.append(f"M{f(a[0])} {f(a[1])}")
        else:
            segs.append(f"L{f(a[0])} {f(a[1])}")
        segs.append(f"Q{f(p1[0])} {f(p1[1])} {f(b[0])} {f(b[1])}")
    segs.append("Z")
    return " ".join(segs)


def star4_path(cx, cy, outer, inner, twist=0.0):
    """Four-point celestial star with concave waist."""
    pts = []
    for i in range(4):
        deg = 90 * i + twist
        ox, oy = pt(cx, cy, outer, deg)
        ix, iy = pt(cx, cy, inner, deg + 45)
        pts.append((ox, oy, ix, iy))
    d = [f"M{f(pts[0][0])} {f(pts[0][1])}"]
    for i in range(4):
        ox, oy, ix, iy = pts[i]
        nox, noy, _, _ = pts[(i + 1) % 4]
        d.append(f"L{f(ix)} {f(iy)}")
        d.append(f"L{f(nox)} {f(noy)}")
    d.append("Z")
    return " ".join(d)


def orbit(cx, cy, rx, ry, rot, opacity=0.45, width=7, color=SILVER_400):
    return (
        f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" '
        f'transform="rotate({rot} {f(cx)} {f(cy)})" fill="none" '
        f'stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}"/>'
    )


def orbit_nodes(cx, cy, rx, ry, rot, color=BLUE_300, r=11):
    """Two nodes sitting on the orbital ellipse."""
    out = []
    a = math.radians(rot)
    for t in (0.0, 180.0):
        th = math.radians(t)
        x0 = rx * math.cos(th)
        y0 = ry * math.sin(th)
        x = cx + x0 * math.cos(a) - y0 * math.sin(a)
        y = cy + x0 * math.sin(a) + y0 * math.cos(a)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{color}"/>')
    return "".join(out)


def gradients(prefix, dark):
    """Shared gradient defs. `dark` picks the surface-appropriate ramp."""
    if dark:
        star = f"{BLUE_300}>{SILVER_200}>{SILVER_050}"
        ring = f"{SILVER_400}>{SILVER_200}"
        plate = f"{GRAPHITE_800}>{SPACE_BLACK}"
    else:
        star = f"{BLUE_600}>{BLUE_500}>{SILVER_200}"
        ring = f"{SILVER_400}>{GRAPHITE_800}"
        plate = f"{SILVER_050}>{SILVER_200}"
    s = star.split(">")
    r = ring.split(">")
    p = plate.split(">")
    return f"""<defs>
<linearGradient id="{prefix}-star" x1="0" y1="0" x2="0.6" y2="1">
<stop offset="0" stop-color="{s[0]}"/><stop offset="0.55" stop-color="{s[1]}"/><stop offset="1" stop-color="{s[2]}"/>
</linearGradient>
<linearGradient id="{prefix}-ring" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{r[0]}"/><stop offset="1" stop-color="{r[1]}"/>
</linearGradient>
<linearGradient id="{prefix}-plate" x1="0.15" y1="0" x2="0.85" y2="1">
<stop offset="0" stop-color="{p[0]}"/><stop offset="1" stop-color="{p[1]}"/>
</linearGradient>
</defs>"""


# --------------------------------------------------------------------------
# Mark
# --------------------------------------------------------------------------
def mark(prefix="g", dark=True, detail="full", size=512, stroke_k=24.0, star_k=1.0):
    """The Guardian Prism mark on a `size` square canvas.

    detail: "full"  -> hexagon + orbit + nodes + star  (>=64px)
            "compact"-> hexagon + star                (16-48px)
    stroke_k / star_k let the compact cut thicken the geometry so it still
    reads at 16-32px, where a faithful downscale turns to mush.
    """
    c = size / 2.0
    k = size / 512.0
    hexr = 208 * k
    star_out = 118 * k * star_k
    star_in = 36 * k * star_k
    body = []

    body.append(
        f'<path d="{hexagon_path(c, c, hexr, 26 * k)}" fill="url(#{prefix}-plate)" '
        f'stroke="url(#{prefix}-ring)" stroke-width="{f(stroke_k * k)}" stroke-linejoin="round"/>'
    )
    if detail == "full":
        body.append(orbit(c, c, 150 * k, 50 * k, -28, opacity=0.40, width=7 * k))
        body.append(orbit_nodes(c, c, 150 * k, 50 * k, -28, BLUE_300, 9 * k))
    body.append(
        f'<path d="{star4_path(c, c, star_out, star_in)}" fill="url(#{prefix}-star)"/>'
    )
    return "\n".join(body)


def svg(width, height, content, dark=True, title="GalaxyOS Browser"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(width)}" '
        f'height="{f(height)}" viewBox="0 0 {f(width)} {f(height)}" '
        f'role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n{content}\n</svg>\n"
    )


def wordmark(x, y, size, fill, weight=600, tracking=1.2):
    return (
        f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT_STACK}" '
        f'font-size="{f(size)}" font-weight="{weight}" fill="{fill}" '
        f'letter-spacing="{tracking}">GalaxyOS</text>'
    )


# --------------------------------------------------------------------------
# Asset builders
# --------------------------------------------------------------------------
def build_primary(dark):
    """Stacked lockup: mark above wordmark."""
    p = "g-d" if dark else "g-l"
    txt = SILVER_050 if dark else GRAPHITE_900
    inner = gradients(p, dark) + "\n" + mark(p, dark, "full", 512)
    w, h = 512, 660
    body = f'<g transform="translate(0,0)">{inner}</g>\n'
    body += wordmark(256, 590, 62, txt)
    body += (
        f'<text x="256" y="626" font-family="{FONT_STACK}" font-size="19" '
        f'font-weight="500" fill="{SILVER_400}" letter-spacing="4.6" '
        f'text-anchor="middle">BROWSER</text>'
    )
    return svg(w, h, body, dark, "GalaxyOS Browser logo")


def build_horizontal(dark):
    p = "g-d" if dark else "g-l"
    txt = SILVER_050 if dark else GRAPHITE_900
    body = gradients(p, dark) + "\n"
    body += f'<g transform="translate(8,8) scale(0.98)">{mark(p, dark, "full", 256)}</g>\n'
    body += f'<g transform="translate(272,0)">{wordmark(0, 152, 78, txt, 600, 0.6)}</g>'
    body += (
        f'<text x="276" y="198" font-family="{FONT_STACK}" font-size="25" '
        f'font-weight="500" fill="{SILVER_400}" letter-spacing="6.8">BROWSER</text>'
    )
    return svg(760, 264, body, dark, "GalaxyOS Browser horizontal logo")


def build_icon(dark=True, rounded=True):
    """App icon: full-bleed plate with the mark inset, safe for masking."""
    p = "g-d" if dark else "g-l"
    plate = SPACE_BLACK if dark else SILVER_050
    r = 112 if rounded else 0
    body = gradients(p, dark)
    body += (
        f'<rect x="0" y="0" width="512" height="512" rx="{r}" fill="{plate}"/>'
    )
    # subtle radial halo, drawn as a low-opacity circle
    body += (
        f'<circle cx="256" cy="238" r="230" fill="{BLUE_600}" fill-opacity="0.10"/>'
    )
    body += f'<g transform="translate(46,46) scale(0.82)">{mark(p, dark, "full", 512)}</g>'
    return svg(512, 512, body, dark, "GalaxyOS Browser icon")


def build_icon_compact():
    """Small-size icon: no orbit, heavier geometry, survives 16px."""
    p = "g-c"
    body = gradients(p, True)
    body += f'<rect x="0" y="0" width="512" height="512" rx="112" fill="{SPACE_BLACK}"/>'
    body += (
        f'<g transform="translate(36,36) scale(0.86)">'
        f'{mark(p, True, "compact", 512, stroke_k=40, star_k=1.22)}</g>'
    )
    return svg(512, 512, body, True, "GalaxyOS Browser icon (compact)")


def build_mono(dark=False):
    """Single-colour mark for print, embossing, favicons on flat backgrounds."""
    fill = SPACE_BLACK if not dark else SILVER_050
    c = 256.0
    body = f'<path d="{hexagon_path(c, c, 208, 26)}" fill="none" stroke="{fill}" stroke-width="30" stroke-linejoin="round"/>'
    body += f'<path d="{star4_path(c, c, 112, 34)}" fill="{fill}"/>'
    return svg(512, 512, body, dark, "GalaxyOS Browser mark (monochrome)")


def build_favicon():
    p = "g-f"
    body = gradients(p, True)
    body += f'<rect width="64" height="64" rx="14" fill="{SPACE_BLACK}"/>'
    body += (
        f'<g transform="translate(7,7) scale(0.098)">'
        f'{mark(p, True, "compact", 512)}</g>'
    )
    return svg(64, 64, body, True, "GalaxyOS Browser favicon")


def build_android():
    """Adaptive icon: foreground (safe 66dp circle), background, monochrome."""
    p = "g-a"
    fg = gradients(p, True)
    # 108dp canvas; the mark lives inside the central 66dp safe zone
    fg += (
        f'<g transform="translate(21.5,21.5) scale(0.127)">'
        f'{mark(p, True, "compact", 512)}</g>'
    )
    foreground = svg(108, 108, fg, True, "GalaxyOS adaptive icon foreground")

    bg = (
        f'<defs><radialGradient id="g-a-bg" cx="0.5" cy="0.42" r="0.75">'
        f'<stop offset="0" stop-color="{GRAPHITE_800}"/>'
        f'<stop offset="1" stop-color="{SPACE_BLACK}"/></radialGradient></defs>'
        f'<rect width="108" height="108" fill="url(#g-a-bg)"/>'
    )
    background = svg(108, 108, bg, True, "GalaxyOS adaptive icon background")

    mono = (
        f'<path d="{hexagon_path(54, 54, 36, 4)}" fill="none" stroke="#FFFFFF" '
        f'stroke-width="7" stroke-linejoin="round"/>'
        f'<path d="{star4_path(54, 54, 21, 6.4)}" fill="#FFFFFF"/>'
    )
    monochrome = svg(108, 108, mono, True, "GalaxyOS adaptive icon monochrome")
    return foreground, background, monochrome


def build_social_card():
    p = "g-s"
    body = gradients(p, True)
    body += f'<rect width="1280" height="640" fill="{SPACE_BLACK}"/>'
    body += (
        f'<circle cx="1050" cy="120" r="420" fill="{BLUE_600}" fill-opacity="0.09"/>'
        f'<circle cx="180" cy="600" r="320" fill="{BLUE_500}" fill-opacity="0.06"/>'
    )
    body += f'<g transform="translate(96,140) scale(0.86)">{mark(p, True, "full", 512)}</g>'
    body += wordmark(560, 300, 92, SILVER_050, 600, 0.4)
    body += (
        f'<text x="564" y="356" font-family="{FONT_STACK}" font-size="28" '
        f'font-weight="500" fill="{SILVER_400}" letter-spacing="8">BROWSER</text>'
    )
    body += (
        f'<text x="564" y="432" font-family="{FONT_STACK}" font-size="25" '
        f'font-weight="400" fill="{SILVER_400}">An intelligent browsing experience,</text>'
        f'<text x="564" y="468" font-family="{FONT_STACK}" font-size="25" '
        f'font-weight="400" fill="{SILVER_400}">designed for everyone.</text>'
    )
    return svg(1280, 640, body, True, "GalaxyOS Browser social card")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    for d in DIRS:
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    os.makedirs(os.path.join(OUT, "macos/AppIcon.iconset"), exist_ok=True)

    files = {
        "svg/galaxyos-logo.svg": build_primary(True),
        "svg/galaxyos-logo-light.svg": build_primary(False),
        "svg/galaxyos-logo-dark.svg": build_primary(True),
        "svg/galaxyos-logo-horizontal.svg": build_horizontal(True),
        "svg/galaxyos-logo-horizontal-light.svg": build_horizontal(False),
        "svg/galaxyos-icon.svg": build_icon(True),
        "svg/galaxyos-icon-light.svg": build_icon(False),
        "svg/galaxyos-icon-compact.svg": build_icon_compact(),
        "svg/galaxyos-logo-mono.svg": build_mono(False),
        "svg/galaxyos-logo-mono-inverse.svg": build_mono(True),
        "favicon/favicon.svg": build_favicon(),
        "svg/galaxyos-social-card.svg": build_social_card(),
    }
    fg, bg, mono = build_android()
    files["android/ic_launcher_foreground.svg"] = fg
    files["android/ic_launcher_background.svg"] = bg
    files["android/ic_launcher_monochrome.svg"] = mono

    for rel, content in files.items():
        path = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)

    # ---- raster exports -------------------------------------------------
    import cairosvg
    from PIL import Image

    icon_svg = os.path.join(OUT, "svg/galaxyos-icon.svg")
    compact_svg = os.path.join(OUT, "svg/galaxyos-icon-compact.svg")
    fav_svg = os.path.join(OUT, "favicon/favicon.svg")
    mono_svg = os.path.join(OUT, "svg/galaxyos-logo-mono.svg")

    def render(src, size, dst, bg=None):
        cairosvg.svg2png(
            url=src, write_to=dst, output_width=size, output_height=size,
            background_color=bg,
        )

    png_sizes = [16, 24, 32, 48, 64, 128, 180, 256, 512, 1024]
    for s in png_sizes:
        src = compact_svg if s <= 48 else icon_svg
        render(src, s, os.path.join(OUT, "png", f"galaxyos-icon-{s}.png"))

    # Windows .ico (multi-resolution)
    ico_frames = []
    for s in (16, 24, 32, 48, 64, 128, 256):
        tmp = os.path.join(OUT, "png", f"_ico_{s}.png")
        render(compact_svg if s <= 48 else icon_svg, s, tmp)
        ico_frames.append(tmp)
    base = Image.open(ico_frames[-1])
    base.save(
        os.path.join(OUT, "ico/galaxyos.ico"),
        format="ICO",
        sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)],
    )

    # macOS .iconset (run `iconutil -c icns` on a Mac to produce the .icns)
    iconset = {
        "icon_16x16.png": 16, "icon_16x16@2x.png": 32,
        "icon_32x32.png": 32, "icon_32x32@2x.png": 64,
        "icon_128x128.png": 128, "icon_128x128@2x.png": 256,
        "icon_256x256.png": 256, "icon_256x256@2x.png": 512,
        "icon_512x512.png": 512, "icon_512x512@2x.png": 1024,
    }
    for name, s in iconset.items():
        render(icon_svg, s, os.path.join(OUT, "macos/AppIcon.iconset", name))

    # Linux hicolor icon theme sizes
    for s in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        render(
            compact_svg if s <= 48 else icon_svg,
            s,
            os.path.join(OUT, "png", f"galaxyos-{s}x{s}.png"),
        )

    # favicon.ico + png favicons
    render(fav_svg, 16, os.path.join(OUT, "favicon", "favicon-16.png"))
    render(fav_svg, 32, os.path.join(OUT, "favicon", "favicon-32.png"))
    render(fav_svg, 180, os.path.join(OUT, "favicon", "apple-touch-icon.png"))
    fi = [os.path.join(OUT, "favicon", "favicon-32.png")]
    Image.open(fi[0]).save(
        os.path.join(OUT, "favicon", "favicon.ico"),
        format="ICO", sizes=[(16, 16), (32, 32)],
    )

    # Android legacy raster mipmaps
    for dpi, s in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96),
                   ("xxhdpi", 144), ("xxxhdpi", 192)):
        render(compact_svg, s, os.path.join(OUT, "android", f"ic_launcher-{dpi}.png"))

    # Wordmark renders
    for name, s in (("galaxyos-logo", 1024), ("galaxyos-logo-horizontal", 1520),
                    ("galaxyos-social-card", 1280)):
        cairosvg.svg2png(
            url=os.path.join(OUT, "svg", f"{name}.svg"),
            write_to=os.path.join(OUT, "png", f"{name}.png"),
            output_width=s,
        )

    for tmp in ico_frames:
        os.remove(tmp)

    # tidy
    for junk in ("png/_ico_16.png",):
        p = os.path.join(OUT, junk)
        if os.path.exists(p):
            os.remove(p)

    print("assets written to", OUT)
    for root, _, fs in os.walk(OUT):
        for fn in sorted(fs):
            p = os.path.join(root, fn)
            print(f"  {os.path.relpath(p, OUT):55s} {os.path.getsize(p):>9,d} B")


if __name__ == "__main__":
    main()

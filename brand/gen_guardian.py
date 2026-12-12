#!/usr/bin/env python3
"""Generate the GalaxyOS Guardian mascot.

Design intent — read docs/BRANDING_GUIDELINES.md §9 before changing this.

The Guardian is a *helmet*, not a face. That is a deliberate choice:

  - a rendered anime face in vector paths lands in the uncanny valley and
    reads as cheap at small sizes;
  - a helmet is legible at 48px, scales to a 1024px hero, and carries the
    "premium, futuristic, approachable" brief without needing anatomy;
  - it keeps the mascot clearly separate from the app icon, which is the
    Guardian Prism hexagon and must stay geometric.

Palette is restricted to the brand tokens. No purple, no neon, one celestial
accent per element.

Run:  python3 brand/gen_guardian.py
"""

import math
import os

SPACE_BLACK = "#05070B"
GRAPHITE_950 = "#0A0D13"
GRAPHITE_900 = "#12151C"
GRAPHITE_800 = "#1A1E27"
GRAPHITE_700 = "#232936"
GRAPHITE_600 = "#2E3644"
SILVER_500 = "#7C8899"
SILVER_400 = "#9AA6B8"
SILVER_300 = "#B4BECC"
SILVER_200 = "#C9D3E0"
SILVER_050 = "#EDF1F7"
BLUE_700 = "#24479B"
BLUE_600 = "#2F5FD0"
BLUE_500 = "#4A7FE0"
BLUE_400 = "#6E9BFF"
BLUE_300 = "#7FA8F5"

OUT = os.environ.get("GALAXYOS_ASSET_OUT") or os.path.dirname(
    os.path.abspath(__file__)
)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def defs(p):
    return f"""<defs>
  <linearGradient id="{p}-cape" x1="0.1" y1="0" x2="0.9" y2="1">
    <stop offset="0" stop-color="{GRAPHITE_700}"/>
    <stop offset="0.55" stop-color="{GRAPHITE_900}"/>
    <stop offset="1" stop-color="{SPACE_BLACK}"/>
  </linearGradient>
  <linearGradient id="{p}-helm" x1="0.25" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="{SILVER_050}"/>
    <stop offset="0.4" stop-color="{SILVER_300}"/>
    <stop offset="0.78" stop-color="{SILVER_500}"/>
    <stop offset="1" stop-color="{GRAPHITE_700}"/>
  </linearGradient>
  <linearGradient id="{p}-visor" x1="0" y1="0" x2="1" y2="0.4">
    <stop offset="0" stop-color="{BLUE_700}"/>
    <stop offset="0.45" stop-color="{BLUE_500}"/>
    <stop offset="1" stop-color="{BLUE_300}"/>
  </linearGradient>
  <linearGradient id="{p}-hair" x1="0.1" y1="0" x2="0.9" y2="1">
    <stop offset="0" stop-color="{SILVER_050}"/>
    <stop offset="0.5" stop-color="{SILVER_200}"/>
    <stop offset="1" stop-color="{SILVER_400}"/>
  </linearGradient>
  <radialGradient id="{p}-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0.42" stop-color="{BLUE_600}" stop-opacity="0"/>
    <stop offset="0.80" stop-color="{BLUE_600}" stop-opacity="0.20"/>
    <stop offset="0.94" stop-color="{BLUE_500}" stop-opacity="0.10"/>
    <stop offset="1" stop-color="{BLUE_400}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{p}-core" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{BLUE_300}" stop-opacity="0.9"/>
    <stop offset="1" stop-color="{BLUE_600}" stop-opacity="0"/>
  </radialGradient>
</defs>"""


def star4(cx, cy, outer, inner):
    pts = []
    for i in range(4):
        deg = 90 * i
        a = math.radians(deg)
        ox, oy = cx + outer * math.cos(a), cy - outer * math.sin(a)
        ia = math.radians(deg + 45)
        ix, iy = cx + inner * math.cos(ia), cy - inner * math.sin(ia)
        pts.append((ox, oy, ix, iy))
    d = [f"M{f(pts[0][0])} {f(pts[0][1])}"]
    for i in range(4):
        ox, oy, ix, iy = pts[i]
        nox, noy, _, _ = pts[(i + 1) % 4]
        d.append(f"L{f(ix)} {f(iy)}")
        d.append(f"L{f(nox)} {f(noy)}")
    d.append("Z")
    return " ".join(d)


def guardian(p="g", detail="full", size=512):
    """The Guardian bust on a `size` square canvas.

    Built from opaque primitives — capsules, rounded rects, simple paths — so
    every shape reads as a solid at any scale. An earlier version used
    freeform cubic curves and rendered as a wireframe; solid geometry is more
    reliable in flat vector and survives 48px.

    detail: "full"    -> halo, cape, helmet, visor, crest, chest star
            "compact" -> helmet + visor + crest only, for 32-96px
    """
    k = size / 512.0
    c = size / 2.0

    def n(v):
        return f(v * k)

    body = []

    if detail == "full":
        body.append(
            f'<circle cx="{n(c)}" cy="{n(232)}" r="{n(214)}" fill="url(#{p}-halo)"/>'
        )
        body.append(
            f'<ellipse cx="{n(c)}" cy="{n(232)}" rx="{n(196)}" ry="{n(70)}" '
            f'transform="rotate(-20 {n(c)} {n(232)})" fill="none" '
            f'stroke="{BLUE_500}" stroke-width="{n(2.5)}" stroke-opacity="0.45"/>'
        )

    # ---------- cape ----------
    if detail == "full":
        body.append(
            f'<path d="M{n(66)} {n(512)} '
            f'C{n(74)} {n(400)} {n(132)} {n(344)} {n(190)} {n(330)} '
            f'L{n(322)} {n(330)} '
            f'C{n(380)} {n(344)} {n(438)} {n(400)} {n(446)} {n(512)} Z" '
            f'fill="url(#{p}-cape)" stroke="{GRAPHITE_600}" stroke-width="{n(2)}"/>'
        )
        body.append(
            f'<path d="M{n(196)} {n(330)} L{n(316)} {n(330)} '
            f'L{n(300)} {n(366)} L{n(212)} {n(366)} Z" '
            f'fill="{BLUE_700}" fill-opacity="0.65"/>'
        )

    # ---------- neck ----------
    if detail == "full":
        body.append(
            f'<rect x="{n(234)}" y="{n(300)}" width="{n(44)}" height="{n(52)}" '
            f'rx="{n(16)}" fill="{GRAPHITE_600}"/>'
        )

    # ---------- helmet: a capsule ----------
    hx = 256
    body.append(
        f'<rect x="{n(hx - 84)}" y="{n(112)}" width="{n(168)}" height="{n(206)}" '
        f'rx="{n(84)}" fill="url(#{p}-helm)" stroke="{SILVER_400}" '
        f'stroke-width="{n(2)}"/>'
    )

    # ---------- ear fins ----------
    body.append(
        f'<rect x="{n(hx - 104)}" y="{n(196)}" width="{n(26)}" height="{n(64)}" '
        f'rx="{n(13)}" fill="{GRAPHITE_600}" stroke="{SILVER_400}" '
        f'stroke-width="{n(1.5)}"/>'
    )
    body.append(
        f'<rect x="{n(hx + 78)}" y="{n(196)}" width="{n(26)}" height="{n(64)}" '
        f'rx="{n(13)}" fill="{GRAPHITE_600}" stroke="{SILVER_400}" '
        f'stroke-width="{n(1.5)}"/>'
    )

    # ---------- crest ----------
    body.append(
        f'<path d="M{n(hx - 20)} {n(118)} '
        f'C{n(hx - 8)} {n(66)} {n(hx + 22)} {n(58)} {n(hx + 34)} {n(96)} '
        f'C{n(hx + 22)} {n(96)} {n(hx + 4)} {n(106)} {n(hx - 20)} {n(118)} Z" '
        f'fill="{BLUE_300}" stroke="{BLUE_700}" stroke-width="{n(1.5)}"/>'
    )

    # ---------- visor ----------
    body.append(
        f'<rect x="{n(hx - 68)}" y="{n(196)}" width="{n(136)}" height="{n(58)}" '
        f'rx="{n(29)}" fill="url(#{p}-visor)" stroke="{BLUE_700}" '
        f'stroke-width="{n(1.5)}"/>'
    )
    body.append(
        f'<rect x="{n(hx - 50)}" y="{n(210)}" width="{n(72)}" height="{n(9)}" '
        f'rx="{n(4.5)}" fill="{SILVER_050}" fill-opacity="0.7"/>'
    )

    # ---------- chest star ----------
    if detail == "full":
        body.append(
            f'<path d="{star4(c, 438 * k, 24 * k, 6.5 * k)}" '
            f'fill="{BLUE_400}" fill-opacity="0.95"/>'
        )

    return "\n".join(body)


def svg(size, content, title, p="g"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 {size} {size}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n{defs(p)}\n{content}\n</svg>\n"
    )


def main():
    files = {
        "svg/galaxyos-guardian.svg": svg(
            512, guardian("gd", "full", 512), "GalaxyOS Guardian", p="gd"
        ),
        "svg/galaxyos-guardian-compact.svg": svg(
            512, guardian("gc", "compact", 512),
            "GalaxyOS Guardian (compact)", p="gc"
        ),
    }
    for rel, content in files.items():
        path = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        print("wrote", rel)

    # raster exports
    import cairosvg

    png_dir = os.path.join(OUT, "png")
    os.makedirs(png_dir, exist_ok=True)
    for name, src, sizes in (
        ("guardian", "svg/galaxyos-guardian.svg", [256, 512, 1024]),
        ("guardian-compact", "svg/galaxyos-guardian-compact.svg", [48, 96, 192]),
    ):
        for s in sizes:
            out = os.path.join(png_dir, f"galaxyos-{name}-{s}.png")
            cairosvg.svg2png(
                url=os.path.join(OUT, src), write_to=out,
                output_width=s, output_height=s,
            )
            print(f"  png/galaxyos-{name}-{s}.png")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verify the committed brand assets against a fresh generation.

Why this is not a byte-for-byte diff:

    PNG, ICO and ICNS bytes depend on the encoder stack (libpng, zlib, cairo,
    Pillow). The same SVG rendered on a developer machine and on a GitHub
    Actions runner produces visually identical files that differ by a few
    bytes in the compressed stream, and an XPM derived from those pixels
    differs in its colour table for the same reason.

    So a byte diff across environments is not a correctness signal. It was
    tried, it failed CI for that reason alone, and this script replaces it.

What IS a correctness signal, and what this checks:

    1. The SVG masters, Contents.json files and Python generators are pure
       text and fully deterministic -> compared byte for byte.
    2. Every raster has the exact pixel dimensions the generator intends.
       A silent size regression (a 256px icon shipped as 128px) is caught.
    3. The file set is identical in both directions. A dropped asset or an
       orphaned leftover is caught.
    4. The XPM's declared dimensions match.

Exit code 0 = the committed tree is a faithful generation. Non-zero = drift,
with a list of exactly which files.

Usage:
    python3 brand/verify_assets.py
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BRAND = Path(__file__).resolve().parent
REPO = BRAND.parent
ICONS = REPO / "packages/browseros/resources/galaxyos/icons"

# Text artefacts that must be byte-identical.
TEXT_SUFFIXES = {".svg", ".json", ".py", ".md"}
# Raster artefacts compared by dimensions.
RASTER_SUFFIXES = {".png", ".ico", ".icns"}
# Derived text with a pixel-dependent colour table; dimensions only.
DIMENSION_ONLY_SUFFIXES = {".xpm"}


def dims(path: Path):
    """(width, height) for a raster, or None if unreadable."""
    suffix = path.suffix.lower()
    if suffix == ".xpm":
        m = re.search(r'"(\d+)\s+(\d+)\s+\d+\s+\d+"', path.read_text(errors="replace"))
        return (int(m.group(1)), int(m.group(2))) if m else None
    if suffix == ".icns":
        # ICNS stores several sizes; Pillow reports the largest.
        try:
            from PIL import Image
            with Image.open(path) as im:
                return im.size
        except Exception:
            return None
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def collect(root: Path):
    out = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        parts = p.relative_to(root).parts
        if "__pycache__" in parts or p.suffix == ".pyc":
            continue
        out[str(p.relative_to(root))] = p
    return out


def main() -> int:
    failures = []
    tmp = Path(tempfile.mkdtemp(prefix="galaxyos-assets-"))
    brand_out = tmp / "brand"
    icons_out = tmp / "icons"
    brand_out.mkdir(parents=True)
    icons_out.mkdir(parents=True)

    env = dict(os.environ)
    env["GALAXYOS_ASSET_OUT"] = str(brand_out)
    env["GALAXYOS_ICONS_OUT"] = str(icons_out)

    for script in ("gen_brand.py", "gen_icons.py", "gen_guardian.py"):
        r = subprocess.run(
            [sys.executable, str(BRAND / script)],
            env=env, capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(f"FAIL: {script} exited {r.returncode}")
            print(r.stderr[-2000:])
            return 1

    # ---- compare brand/ -------------------------------------------------
    pairs = [("brand/", BRAND, brand_out), ("resources/galaxyos/icons/", ICONS, icons_out)]

    for label, committed_root, fresh_root in pairs:
        committed = collect(committed_root)
        fresh = collect(fresh_root)

        # The generators themselves live in brand/ but are not outputs.
        for script in (
            "gen_brand.py",
            "gen_icons.py",
            "gen_guardian.py",
            "verify_assets.py",
            "design_tokens.py",
        ):
            committed.pop(script, None)

        missing = sorted(set(committed) - set(fresh))
        orphan = sorted(set(fresh) - set(committed))
        for m in missing:
            failures.append(f"{label}{m}: committed but not produced by the generator")
        for o in orphan:
            failures.append(f"{label}{o}: produced by the generator but not committed")

        for rel in sorted(set(committed) & set(fresh)):
            c, f = committed[rel], fresh[rel]
            suffix = c.suffix.lower()

            if suffix in TEXT_SUFFIXES:
                if c.read_bytes() != f.read_bytes():
                    failures.append(f"{label}{rel}: text differs from a fresh generation")
            elif suffix in RASTER_SUFFIXES or suffix in DIMENSION_ONLY_SUFFIXES:
                cd, fd = dims(c), dims(f)
                if cd is None:
                    failures.append(f"{label}{rel}: unreadable committed raster")
                elif cd != fd:
                    failures.append(
                        f"{label}{rel}: dimensions {cd} committed vs {fd} generated"
                    )

    # ---- report ---------------------------------------------------------
    n_brand = len([p for p in collect(brand_out)])
    n_icons = len([p for p in collect(icons_out)])
    print(f"generated {n_brand} brand files and {n_icons} icon files")

    if failures:
        print(f"\n{len(failures)} problem(s):")
        for f_ in failures:
            print("  -", f_)
        print(
            "\nNote: PNG/ICO/ICNS/XPM bytes are encoder-dependent and are "
            "compared by dimension, not by hash. See this file's docstring."
        )
        return 1

    print("committed assets are a faithful generation of brand/gen_*.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())

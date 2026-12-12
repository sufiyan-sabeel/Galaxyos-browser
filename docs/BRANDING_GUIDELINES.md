# Branding guidelines

GalaxyOS Browser has one original identity, defined once and generated from
code. The masters live in `brand/` and are produced by `brand/gen_brand.py`.
Do not hand-edit a generated asset; edit the generator and re-run it.

## 1. The mark — "Guardian Prism"

Three geometric elements, all pure vector paths:

| Element | Meaning | Construction |
|---|---|---|
| Flat-top hexagon, rounded joins | the Guardian — structure, protection | regular hexagon, vertices at 60° steps, circumradius 208/512, corner fillet 26/512, stroke 24/512 |
| Four-point star, concave waist | Galaxy | outer radius 118/512, inner radius 36/512 |
| Orbital ellipse + two nodes | OS — orbit, continuity | `rx 150 / ry 50`, rotated −28°, stroke 7/512 at 40% opacity |

Nothing here is traced from another logo, and no character from any anime or
game appears in it. The "Guardian" is a shape, not a figure. A painted anime
mascot was considered and deliberately not produced — see
`docs/BRAND_ASSETS.md` §5.

## 2. Palette

| Token | Hex | Use |
|---|---|---|
| `space-black` | `#05070B` | AMOLED background, icon plate |
| `graphite-900` | `#12151C` | elevated surface |
| `graphite-800` | `#1A1E27` | card, glass base |
| `silver-400` | `#9AA6B8` | secondary text, orbit line |
| `silver-200` | `#C9D3E0` | ring gradient end |
| `silver-050` | `#EDF1F7` | primary text, dark-mode wordmark |
| `blue-600` | `#2F5FD0` | celestial accent, pressed state |
| `blue-500` | `#4A7FE0` | primary accent |
| `blue-300` | `#7FA8F5` | orbit nodes, focus ring |

Rules:

- Accent blue is an **accent**. It never fills a large surface. If a screen is
  more than ~10% blue, it is wrong.
- No purple. The project brief explicitly excludes purple-neon cyberpunk.
- No more than one gradient per element. The mark uses three, each on a
  different element, and none has more than three stops.

## 3. Typography

- Display / UI: **Inter**, falling back to `SF Pro Display`, `Segoe UI
  Variable Display`, `Segoe UI`, `Helvetica Neue`, Arial.
- Wordmark: Inter SemiBold (600) at −1% tracking. The `GalaxyOS` lockup is set
  as live text in the SVG with a font stack; it is not outlined to paths, so
  the file remains editable. Converting to outlines is a Mac/Illustrator step
  and is tracked in `docs/BRAND_ASSETS.md` §5.
- Monospace (code, logs): **JetBrains Mono** or the platform default.

## 4. Clear space and minimum size

- Clear space on all sides of the mark: **25% of the mark's height**. Nothing
  enters that band — no text, no border, no other icon.
- Minimum sizes:
  - full-detail mark (with orbit): **64 px**
  - compact mark (hexagon + star only): **16 px**
  - horizontal lockup: **180 px** wide
  - stacked lockup: **120 px** wide
- Below 64 px, always use `brand/svg/galaxyos-icon-compact.svg`. It is not a
  scaled copy: the stroke is thickened to 40/512 and the star enlarged 1.22×,
  because a faithful downscale of the full mark turns to mush at 16–32 px.

## 5. Do not

- Do not place the mark on a busy photograph. It needs a flat field.
- Do not recolour the star to anything outside the silver→blue ramp.
- Do not stretch, skew, or rotate the mark.
- Do not add a drop shadow, glow or outer stroke.
- Do not put the wordmark inside the hexagon.
- Do not rebuild the logo from the favicon; the favicon is a reduced derivative.
- Do not use the light-mode mark on a dark background or vice versa. Both
  variants exist; pick the right one.

## 6. Light and dark

Two complete variants ship, not one with a filter:

- `galaxyos-logo-dark.svg` — silver star, graphite plate, silver ring. For dark
  and AMOLED surfaces.
- `galaxyos-logo-light.svg` — blue-silver star, silver plate, graphite ring. For
  white and paper surfaces.

The app icon is always the dark plate. An OS icon sits on an unknown background,
and a dark plate with a light mark survives both light and dark docks; a
transparent light mark disappears on a white dock.

## 7. Where each asset is used

| Surface | Asset |
|---|---|
| Windows taskbar, Start menu, installer | `resources/galaxyos/icons/win/*.ico` |
| macOS dock, Finder | `resources/galaxyos/icons/mac/AppIcon.icns` |
| Linux launcher, `.desktop` | `resources/galaxyos/icons/linux/product_logo_*.png` |
| Browser tab strip, titlebar | `default_100_percent/product_logo_16.png`, `product_logo_name_22.png` |
| About page, new tab | `brand/svg/galaxyos-logo-horizontal.svg` |
| Website, README | `brand/svg/galaxyos-logo.svg`, `brand/png/galaxyos-social-card.png` |
| Favicon | `brand/favicon/favicon.svg`, `.ico` |
| ChromeOS theme slot | `resources/galaxyos/icons/chromeos/` |
| Android (future) | `brand/android/ic_launcher_*.svg` |

## 8. Regenerating

```sh
python3 brand/gen_brand.py       # brand/ masters and rasters
python3 brand/gen_icons.py      # the Chromium icon contract under resources/galaxyos/
python3 brand/gen_guardian.py   # the Guardian mascot
python3 brand/verify_assets.py  # proves the committed files are a faithful generation
```

Both scripts are deterministic **for a given toolchain**: the SVG masters and
JSON files are pure text and come out byte-identical anywhere, but PNG, ICO,
ICNS and XPM bytes depend on the encoder stack (libpng, zlib, cairo, Pillow).
The same SVG rendered on macOS and on a CI runner produces visually identical
files that differ by a few bytes in the compressed stream.

So do not verify these assets with a byte diff — that check fails for reasons
that have nothing to do with correctness. Use:

```sh
python3 brand/verify_assets.py
```

It regenerates into a temporary tree and checks: text artefacts byte-for-byte,
rasters by pixel dimensions, and the file set in both directions. An earlier
version of CI used `git diff` and failed on run 48787729483 for exactly this
reason; the check was wrong, not the assets.

## 9. The GalaxyOS Guardian

The mascot is a **helmeted figure**, not a rendered anime face. Generated by
`brand/gen_guardian.py`.

| Element | Construction | Colour |
|---|---|---|
| Helmet | capsule, `168×206`, radius 84, at (256, 112) | silver-050 → silver-300 → silver-500 → graphite-700 |
| Visor | rounded rect `136×58`, radius 29 | blue-700 → blue-500 → blue-300, with a silver-050 specular bar |
| Ear fins | rounded rects `26×64`, radius 13 | graphite-600, silver-400 stroke |
| Crest | single curved fin above the crown | blue-300, blue-700 stroke |
| Cape | one path from y=330 to y=512 | graphite-700 → graphite-900 → space-black |
| Halo | radial gradient + one orbit ellipse at −20° | blue-600 at 20% max |
| Chest star | four-point star, outer 24 | blue-400 |

Rules:

- **Never** put the Guardian inside the app icon. The icon is the Guardian Prism
  hexagon; the mascot is illustration. They must stay distinguishable.
- One celestial accent per element. No second hue.
- Never place the Guardian over page content — it appears in onboarding, the
  welcome screen, empty states, AI loading and About only.
- The compact variant (helmet + visor + crest, no cape or halo) is the only one
  used below 96px.
- No painted or AI-generated character art. If a human illustrator is
  commissioned later, the brief in `docs/BRAND_ASSETS.md` §6 governs, and the
  helmet silhouette must remain recognisable.

## 10. Design tokens in the application

The UI palette is generated, not hand-written. `brand/design_tokens.py` converts
the hex palette above into the OKLCH custom properties the app's shadcn/ui
design system consumes, and gates on WCAG contrast.

```sh
python3 brand/design_tokens.py --check   # fails on drift or contrast
```

Never edit a colour in `apps/app/styles/global.css` directly — edit the palette
in `brand/design_tokens.py` and re-splice. See `docs/UI_PHASE3.md` §3.

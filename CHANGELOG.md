# Changelog

All notable changes to GalaxyOS Browser are recorded here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Nothing yet. The first tagged release will be `v1.0.0`, and it will only be
tagged once a release workflow has produced a named artifact.

## [0.1.2] — GalaxyOS design system, About screen, Guardian

The visual identity now lives in the application, not only in the brand folder.

### Added

- `brand/design_tokens.py` — converts the brand palette to the OKLCH custom
  properties the app's shadcn/ui system consumes, and **gates on WCAG 2.1
  contrast** (15 pairs). It caught two real defects on first run: light-mode
  muted text at 3.17:1 and 3.60:1, both below 4.5. Fixed by adding silver-600
  for light-mode muted text only.
- `--check` mode that fails if `apps/app/styles/global.css` drifts from the
  generator. Verified by hand-editing a token and confirming it fails.
- `brand/gen_guardian.py` — the GalaxyOS Guardian mascot. A **helmeted figure**,
  not a rendered face, so it is legible at 48px and stays distinct from the app
  icon. Full and compact variants, SVG and PNG.
- `apps/app/screens/about/AboutPage.tsx` at `/settings/about`, with the brief's
  content: product name, tagline, creator credits, upstream attribution, the
  AGPL section 13 source offer, and a privacy statement. Reachable from a new
  settings-sidebar item and from the sidebar footer, which previously linked to
  upstream's documentation site.
- `AboutPage.test.tsx` — 6 tests asserting that content literally, so the
  attribution cannot be weakened silently.
- `apps/app/scripts/render-tokens.tsx` and `render-about.tsx` — server-render the
  real components with the real stylesheet for visual review. Used to produce
  `docs/images/galaxyos/*.png`.
- `docs/UI_PHASE3.md` — what changed, what was measured, and what was not done.

### Changed

- **The whole application palette.** Upstream's orange primary
  (`oklch(0.646 0.222 41.116)`) is replaced with GalaxyOS graphite / silver /
  celestial blue across `:root` and `.dark`. Because every component reads these
  tokens, all 13 screens are re-skinned without a component edit.
- `--accent-orange` / `--accent-orange-bright` values remapped to celestial blue,
  with new `--accent-brand` / `--accent-brand-bright` aliases. 150 call sites
  keep working; the rename is deferred and tracked.
- Added `--glass`, `--glass-border`, `.galaxy-glass`, `.galaxy-accent-gradient`,
  and a `prefers-reduced-motion: reduce` block — the app shipped five decorative
  animations with no reduced-motion handling.

### Verified

- `bun test` in `apps/app`: **358 pass / 12 fail / 3 errors** across 370 tests.
  Before this change: 352 / 12 / 3 across 364. The same 12 fail before and
  after; the 6 new passes are the About tests. No regression.
- `bun build entrypoints/app/App.tsx`: success, so the new route and sidebar
  imports resolve.
- `biome check` on changed paths: clean.
- `python3 brand/design_tokens.py --check`: pass, 97 token lines.
- Contrast: 15/15 pass.

### Fixed

- **`lefthook.yml` hooks were bash-only and failed on Debian.** Both the
  `conventional` commit-msg check and the `file-length` pre-commit check used
  `[[ ]]` and `=~`, but lefthook runs them with `/bin/sh`, which is dash on
  Debian and Ubuntu. They worked on macOS, where `/bin/sh` is bash, so upstream
  never saw it. Rewritten in POSIX sh and verified under dash: a valid
  `feat(ui): ...` message is accepted, `bad message` is rejected.
- **The `pre-push` branch-name hook had the same bug and blocked every push
  from Debian or Ubuntu.** It failed before it could compare the branch at all,
  so `git push` from such a machine was impossible without `--no-verify`.
  Rewritten in POSIX sh; verified that `main` is allowed, `feat/add-auth` passes,
  and `Bad_Branch` warns.

### Not done

New-tab rebuild, navigation refinement, AI sidebar rebuild, settings additions,
responsiveness audit, and full keyboard/focus/screen-reader verification. All
listed with reasons in `docs/UI_PHASE3.md` §9.

### Environment note

`wxt prepare` cannot run here — it exceeds the 1.6 GB memory cap with a
WebAssembly OOM. `.wxt/tsconfig.json` was reconstructed by hand (gitignored) so
`@/` aliases resolve. A CI run on a larger runner should regenerate it.

## [0.1.1] — CI honesty fix

The first CI run against this repository (run
[48787729483](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787729483))
failed one job and passed two. The failing job was correct to fail.

### Fixed

- **Removed a false claim.** `docs/BRANDING_GUIDELINES.md`, `docs/BRAND_ASSETS.md`
  and the CI job all asserted that the asset generators produce *byte-identical*
  output, enforced with `git diff`. They do not, across different encoder stacks:
  54 files differed by a few bytes because PNG/ICO/ICNS bytes depend on
  libpng/zlib/cairo/Pillow versions, not on the SVG input. The images were
  visually identical; the claim was wrong.
- **Replaced the check** with `brand/verify_assets.py`: text artefacts compared
  byte-for-byte, rasters compared by pixel dimension, file set compared in both
  directions. Verified by deliberately corrupting an SVG and resizing a PNG to
  confirm the script fails, then restoring.
- `brand/gen_brand.py` and `brand/gen_icons.py` gained an output-directory
  override (`GALAXYOS_ASSET_OUT`, `GALAXYOS_ICONS_OUT`) so the verifier can
  render into a temporary tree without touching the working copy.

### Unchanged and confirmed by that same run

- Product contract + build-system tests: **pass** on a clean runner, including
  the four documented mode-bit failures being tolerated and nothing else.
- Documentation claims match the repository: **pass**.

## [0.1.0] — fork point

The initial derivation of GalaxyOS Browser from BrowserOS. **No binary is
produced by this entry**; it records the source-level work.

### Added

- `galaxyos` product in the build system
  (`packages/browseros/bos_build/products/galaxyos/product.py`): display name,
  artifact prefix, macOS bundle ids, Linux desktop identity, Windows app model
  id and a fresh installer GUID (`{D6D6AC36-1D2C-4455-A982-E14EF413D10C}`).
- Chromium branding overlay for the new product
  (`chromium_files/products/galaxyos/`): `BRANDING.release`, `BRANDING.debug`,
  `chrome/updater/branding.gni`, `chrome/enterprise_companion/branding.gni`,
  with all updater and enterprise-companion GUIDs regenerated so they cannot
  collide with an installed BrowserOS.
- Original visual identity — the Guardian Prism mark — as 12 SVG masters with
  deterministic generators (`brand/gen_brand.py`, `brand/gen_icons.py`), plus
  PNG, ICO, ICNS, XPM and Android adaptive-icon exports.
- The full Chromium icon contract under
  `packages/browseros/resources/galaxyos/icons/` (58 files), generated rather
  than hand-drawn so it cannot drift from the masters.
- Eight `product: galaxyos` icon copy operations in `copy_resources.yaml`.
- Documentation set: architecture, platform support, upstream attribution,
  branding guidelines, brand assets, build guide, security, migration plan.
- CI workflows: `galaxyos-ci.yml` (product contract, reproducibility, docs) and
  `galaxyos-release.yml` (real artifact lanes that fail rather than stub).
- `NOTICE` recording upstream lineage and the AGPL-3.0 source offer.

### Changed

- `BROWSEROS_SERVER_BUNDLE` now declares `product_ids=("browseros", "galaxyos")`.
  GalaxyOS ships the same agent binary at the same in-tree path, so it shares the
  bundle instead of duplicating an output path that packaging and signing walk
  as a list.
- `release/feeds/spec.py` gained a `galaxyos` browser-feed slug. `galaxyos` is
  deliberately **not** in `_BROWSER_FEED_CLIENTS`, so its feeds are registered
  but flagged unpublishable until the patched updater selects them.
- `products_test.py` and `cli/release_test.py` updated for the third product.

### Changed (continued)

- Removed the `push` trigger from 11 upstream workflows, including
  `release-server.yml` and `release-claw-*.yml`, which would otherwise have
  attempted to publish to upstream's release infrastructure on every push to
  `main`. No workflow was deleted and no step was edited. See
  `.github/workflows/UPSTREAM_WORKFLOWS.md`.

### Removed

- The `.internal-docs` git submodule, which pointed at a private upstream
  repository and broke every public clone. No source code was removed.

### Verified

- `python -m bos_build product doctor` → `all products (browseros, browserclaw,
  galaxyos) healthy`.
- `python -m pytest bos_build -q` → `1417 passed, 4 failed, 2 skipped`. The four
  failures are the documented mode-bit assertions that also fail on an
  unmodified upstream clone.
- Brand assets regenerate byte-identically from the committed generators.

### Not done

- No Chromium build has been run. No `.apk`, `.exe`, `.dmg`, `.AppImage` or
  `.deb` exists.
- No signing credentials, no CDN, no auto-update path for this product.
- No Android application — there is none upstream, and a WebView wrapper was
  explicitly excluded.

## Upstream lineage

- **Upstream:** [BrowserOS](https://github.com/browseros-ai/BrowserOS)
- **Audited commit:** `16c3e55476d3564bea713314b2fff638749ce3e6`
- **Chromium base:** `155.0.8059.26`
- **Licence:** AGPL-3.0

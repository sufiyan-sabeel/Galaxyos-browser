# Migration plan

How GalaxyOS Browser was derived from BrowserOS, what was measured first, what
was changed, and what is left. Written to be checked against the repository, not
trusted.

## 1. Audit findings (Phase 1)

Measured on the audited commit `16c3e55476d3564bea713314b2fff638749ce3e6`.

| Question | Answer |
|---|---|
| Repository size (working tree) | 175 MB without `.git` |
| Chromium base | `155.0.8059.26` |
| Build system | Python 3.12, `packages/browseros/bos_build`, `typer` CLI |
| Patch files | 426 under `chromium_patches/`, plus a `series_patches/` set for Windows |
| Product mechanism | `bos_build/products/<id>/product.py` + `chromium_files/products/<id>/` overlay |
| Products upstream | `browseros`, `browserclaw` |
| Agent runtime | Rust workspace, edition 2024, `rust-version` 1.94, 13 members; Bun/TS workspace with 11 packages |
| CI | 39 workflows in `.github/workflows/` |
| Files referencing upstream branding | 1791 across `.ts/.tsx/.json/.rs/.py/.js` |
| Android application | **none** — only two `browser_handler_android.cc/.h` DevTools headers |
| Electron | **none** — this is a real Chromium build, not a shell |
| Upstream submodule | `.internal-docs` → private repo, removed here |
| Licence | AGPL-3.0 + BSD-3-Clause (`LICENSE.ungoogled_chromium`) |

### Baseline test run

```
python3 -m pytest bos_build -q
1417 passed, 4 failed, 2 skipped, 594 subtests passed
```

The four failures, with their assertions:

| Test | Failure |
|---|---|
| `release/extensions/workspace_test.py::ResolveSourceTest::test_external_fresh_clone_command` | environment |
| `release/lane_test.py::LaneManifestTest::test_linux_lane_attests_the_exact_registered_pair` | `DEB mode is 664; expected archive mode 644` |
| `steps/package/linux_packaging_test.py::LinuxArtifactResolutionTest::test_complete_registered_pair_resolves_in_format_order` | same mode assertion |
| `steps/storage/upload_test.py::UploadMetadataTest::test_deferred_linux_upload_uses_only_the_registered_exact_pair` | same mode assertion |

All four are caused by the audit environment creating files with mode `664`
where the packaging contract requires `644`. They are **not** code defects and
they are **not** caused by the GalaxyOS changes: the same four fail on the
unmodified upstream clone.

## 2. Decision: product profile, not patch fork

The project brief describes a full rebrand with a dedicated Android application.
Two of those are achievable here and one is not; the split is deliberate.

### Chosen: a first-class product in the existing build system

The build system already supports N products — that is what `browserclaw`
proves, and `products/__init__.py` documents the recipe. GalaxyOS is added the
same way:

- `products/galaxyos/product.py` — one `ProductDescriptor.define()` call.
- `chromium_files/products/galaxyos/` — four overlay branding files.
- Registration in `products/__init__.py` and `release/feeds/spec.py`.
- Eight `product: galaxyos` icon copy operations.
- The Chromium icon contract generated under `resources/galaxyos/icons/`.

Why not sed the 1791 branding references:

1. **Rebase cost.** Upstream moves. A product profile rebases as a handful of
   files; a mass rename rebases as 1791 conflicts.
2. **Two mechanisms, one truth.** Chromium already reads `BRANDING.release`,
   `branding.gni` and the `.grd` string tables. Writing GalaxyOS into those is
   the supported path; renaming symbols in the patch set fights the mechanism.
3. **It is verifiable.** `browseros product doctor` is a checked contract, so
   "is the branding correct" is a test result rather than an opinion.

### Not done: a patch fork of Chromium

Rejected. 426 patches against Chromium 155 is already at the limit of what a
small team can carry. Adding a fork of the patch set would mean every upstream
security fix becomes a manual merge. The brief's instruction "do not rewrite
working systems without a technical reason" applies.

### Not done: the Android application

There is no Android app upstream and the brief forbids a WebView wrapper. Building
Chromium for Android is a separate multi-week effort with its own SDK/NDK
toolchain. Marked **Blocked** in `docs/PLATFORM_SUPPORT.md` with three realistic
paths, the recommended one being an honest AndroidX WebView app that does not
pretend to be Chromium.

## 3. What was changed, in milestone order

| Milestone | Work | Verified by |
|---|---|---|
| 1. Audit and baseline | clone, structure, dependency and branding inventory, baseline test run | `1417 passed, 4 failed` recorded above |
| 2. Brand identity | `brand/` generator, 12 SVG masters + rasters, guidelines, asset docs | rendered and inspected at 16/32/512 px; ICO/ICNS read back as valid |
| 3. Product registration | `galaxyos` product descriptor + 4 overlay files + 8 icon operations | `browseros product doctor` → healthy |
| 4. Icon contract | Chromium icon set under `resources/galaxyos/icons/` | 58 files; all 8 copy sources resolve; filenames mirror upstream layout |
| 5. Regression check | re-ran the full suite after every change | back to `1417 passed, 4 failed` — no new failures |
| 6. Documentation | this set | — |
| 7. CI | product-scoped workflows | executed on push — see `docs/CI_RUNS.md` |
| 8. Release | — | **Blocked**: no signing credentials, no CDN, no Chromium build |

## 4. Regression discipline

The rule applied throughout: **the failure count must return to baseline after
every change.**

Two genuine regressions were introduced and fixed during the work, and both are
worth recording because they were design errors, not typos:

1. **A duplicate server bundle.** The first attempt gave GalaxyOS its own
   `ServerBundle` with the same output root as BrowserOS's. `all_server_bundles()`
   then returned two bundles owning one path, which the packaging and signing
   steps walk as a list — a latent double-sign. Fixed by declaring
   `product_ids=("browseros", "galaxyos")` on the existing bundle. Five tests
   caught this; they were right.
2. **A missing feed slug.** `release/feeds/spec.py` raises if a product has no
   browser-feed slug. GalaxyOS was registered as a product before the feed table
   knew about it. Fixed by adding the slug, and deliberately *not* adding
   `galaxyos` to `_BROWSER_FEED_CLIENTS`, because the patched updater does not
   yet select a GalaxyOS feed — so the feeds stay unpublishable, which is the
   truthful state.

A third regression was found by CI itself, after the first push, and is worth
recording because it was a **false claim rather than a broken build**:

3. **"Byte-identical" asset generation was not true.** The brand docs and the
   CI job both asserted that `gen_brand.py` / `gen_icons.py` produce byte-identical
   output and that a `git diff` enforced it. CI run
   [48787729483](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787729483)
   failed that job: 54 files differed, by a few bytes each. PNG/ICO/ICNS bytes
   are produced by the encoder stack (libpng, zlib, cairo, Pillow), and a CI
   runner's versions are not a developer machine's. The images were visually
   identical; the *claim* was wrong.
   Fixed by replacing the byte diff with `brand/verify_assets.py`, which compares
   text artefacts byte-for-byte, rasters by pixel dimensions, and the file set in
   both directions — and by correcting the claim in
   `docs/BRANDING_GUIDELINES.md` and `docs/BRAND_ASSETS.md`. The new verifier was
   itself tested by corrupting an SVG and resizing a PNG, to confirm it fails.

Two upstream tests encode the product set as a literal and were updated:
`products_test.py` and `cli/release_test.py`. Those are legitimate expectation
changes when a product is added, not test weakening.

## 5. Remaining work

| # | Task | Status | Blocker |
|---|---|---|---|
| 1 | Produce a real Linux artifact | Planned | needs a full Chromium checkout; run `release-linux.yml` on a runner |
| 2 | macOS DMG | Blocked | Developer ID + notarytool + `MAC_TEAM_ID` |
| 3 | Windows installer | Blocked | Authenticode certificate |
| 4 | Self-hosted CDN + `CDN_BASE_URL` change | Planned | bucket + domain |
| 5 | GalaxyOS-aware updater patch (`GetProduct()` selection) | Planned | C++ patch work in `chromium_patches/` |
| 6 | Rename the runtime path `chrome/browser/browseros/` | Planned | needs matching patch changes; low value, high rebase cost |
| 7 | Android app (WebView-based, honest) | Planned — architecture proposal written, `docs/ANDROID_ARCHITECTURE.md` | new app, no upstream base |
| 7a | Rust + npm dependency audit | Planned | no cargo/bun in the audit env, api.osv.dev unreachable; commands in `docs/SECURITY.md` §8 |
| 7b | Verify the 12-line UI rebrand (`bun test`) | Planned | needs `bun install` |
| 7c | Replace display strings with a `PRODUCT_NAME` constant | Planned | touches many files; needs a working test suite first |
| 7d | Decide the fate of the two BrowserOS-neo promo banners | Planned — flagged in `docs/UI_BRANDING_AUDIT.md` §3 | product decision, not mechanical |
| 8 | Alpine/musl port | Blocked | musl sysroot, libc++ rebuild, static agent binaries |
| 9 | RPM packaging | Planned | no lane upstream |
| 10 | Painted Guardian mascot | Planned | needs an illustrator; brief in `docs/BRAND_ASSETS.md` §6 |
| 11 | Outlined wordmark | Planned | needs a font toolchain |
| 12 | Independent security audit | Planned | — |

## 6. How to check this document

```sh
# the product is real and valid
cd packages/browseros && python3 -m bos_build product doctor

# no regression
python3 -m pytest bos_build -q      # expect 1417 passed, 4 failed

# the icon contract resolves
python3 -c "
import yaml, pathlib
ops = yaml.safe_load(open('bos_build/config/copy_resources.yaml'))['copy_operations']
print([o['source'] for o in ops if o.get('product')=='galaxyos'
       and not list(pathlib.Path('.').glob(o['source']))] or 'all resolve')
"

# the assets regenerate identically
python3 brand/gen_brand.py && python3 brand/gen_icons.py && git status --short brand packages/browseros/resources/galaxyos
```

If any of those disagree with this document, the document is wrong and should be
fixed in the same commit as the code.

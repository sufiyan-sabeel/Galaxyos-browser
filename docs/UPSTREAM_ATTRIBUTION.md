# Upstream attribution and licence obligations

GalaxyOS Browser is a derivative work. This file states exactly what is
inherited, what is added, and what the AGPL-3.0 requires of anyone distributing
a build.

## 1. Upstream

| Field | Value |
|---|---|
| Project | BrowserOS |
| Repository | <https://github.com/browseros-ai/BrowserOS> |
| Audited commit | `16c3e55476d3564bea713314b2fff638749ce3e6` |
| Licence | GNU Affero General Public License v3.0 |
| Additional licence file | `LICENSE.ungoogled_chromium` (BSD-3-Clause, for the ungoogled-chromium patch series) |
| Contributor agreement | `CLA.md` (upstream) |

BrowserOS is itself built on Chromium. Chromium is BSD-3-Clause with additional
notices for third-party components; those notices live in the Chromium checkout
and are not reproduced here.

## 2. What this repository inherits unchanged

These are upstream files, carried forward without modification except where
listed in §3:

- `LICENSE` — AGPL-3.0, byte-identical to upstream.
- `LICENSE.ungoogled_chromium` — unchanged.
- `CLA.md`, `CONTRIBUTING.md` at repository root — unchanged.
- `packages/browseros/chromium_patches/**` — 426 patch files, unchanged.
- `packages/browseros/series_patches/**` — unchanged.
- `packages/browseros-agent/**` — the agent runtime, unchanged.
- `packages/browseros/bos_build/**` — the build system, with the additions in
  §3 only.
- `.github/workflows/**` — upstream workflows, plus the additions in §3.
- `docs/**` — the upstream Docusaurus site, unchanged apart from the GalaxyOS
  documents added alongside it.

## 3. What this repository adds or changes

Every change is additive and greppable:

| Path | Change | Purpose |
|---|---|---|
| `packages/browseros/bos_build/products/galaxyos/` | **new** | the `galaxyos` product descriptor |
| `packages/browseros/chromium_files/products/galaxyos/` | **new** | the four overlay branding files |
| `packages/browseros/resources/galaxyos/icons/` | **new** | Chromium icon contract, generated from `brand/` |
| `packages/browseros/bos_build/products/__init__.py` | edited | registers the new product |
| `packages/browseros/bos_build/products/browseros/product.py` | edited | server bundle now serves `("browseros", "galaxyos")` |
| `packages/browseros/bos_build/release/feeds/spec.py` | edited | `galaxyos` browser-feed slug registered |
| `packages/browseros/bos_build/config/copy_resources.yaml` | edited | 8 icon copy operations scoped to `product: galaxyos` |
| `packages/browseros/bos_build/products/products_test.py` | edited | expected product set includes `galaxyos` |
| `packages/browseros/bos_build/cli/release_test.py` | edited | expected product list includes `galaxyos` |
| `brand/` | **new** | original GalaxyOS vector identity |
| `docs/*.md` (this set) | **new** | GalaxyOS documentation |
| `README.md` | replaced | GalaxyOS presentation; upstream credit retained |
| `CHANGELOG.md`, `NOTICE` | **new** | release history and attribution notice |
| `.github/workflows/galaxyos-*.yml` | **new** | CI and release pipelines for this product |

No upstream file was deleted. The `.internal-docs` git submodule was removed
because it points at a private upstream repository that a public clone cannot
fetch; that removal does not delete any source code.

## 4. AGPL-3.0 obligations, stated plainly

The AGPL is stronger than the GPL in one specific way that matters here:
**section 13 requires that users who interact with the software over a network
be offered the corresponding source.**

If you distribute or host GalaxyOS Browser, you must:

1. **Ship the licence.** Include `LICENSE` and this file with every binary.
2. **Offer complete corresponding source.** For a browser build that means this
   repository *plus* the Chromium checkout and patch application described in
   `docs/BUILD_GUIDE.md` — the build inputs are part of "corresponding source".
3. **Offer source to network users.** If you run a GalaxyOS-hosted service,
   surface a visible source offer to those users.
4. **Preserve notices.** Do not strip upstream copyright headers from source
   files, and do not remove `LICENSE`, `LICENSE.ungoogled_chromium` or
   third-party notice files.
5. **State modifications.** Section 5(a) requires modified files to carry
   prominent notice of the change and its date. §3 above is that record; keep
   it current as you add changes.
6. **Do not relicense.** GalaxyOS branding is original, but the combined work
   remains AGPL-3.0. You may not present the browser as proprietary, and you may
   not claim the upstream contributions as entirely original work.

Nothing in this file is legal advice. If you plan to ship a commercial or
hosted product on top of this code, have a lawyer read AGPL-3.0 §13 against your
deployment.

## 5. Attribution as it appears in the product

- Repository `README.md` credits BrowserOS and links upstream.
- `NOTICE` at repository root lists the upstream project and commit.
- `docs/UPSTREAM_ATTRIBUTION.md` (this file) is the long form.
- The `CHANGELOG.md` first entry records the fork point.

## 6. Trademarks

"BrowserOS", "Chrome", "Chromium", "Google", "Apple", "Windows", "Linux" and
"Android" are trademarks of their respective owners. GalaxyOS Browser uses these
names only to describe compatibility and lineage. The GalaxyOS name and the
Guardian Prism mark are original to this project and are not derived from any
existing browser, character or logo.

# Architecture

GalaxyOS Browser is a product of the BrowserOS build system. This document
describes the repository as it actually is, measured on the audit date, not as
a generic browser diagram.

- Upstream: <https://github.com/browseros-ai/BrowserOS>
- Audited commit: `16c3e55476d3564bea713314b2fff638749ce3e6`
- Chromium base: `155.0.8059.26`
- Licence: AGPL-3.0 (see `LICENSE`, `LICENSE.ungoogled_chromium`)

## 1. The shape of the repository

```
BrowserOS/
├── packages/
│   ├── browseros/            Python build system + Chromium patch set
│   │   ├── bos_build/        the build system itself (Python 3.12)
│   │   ├── chromium_patches/ 426 files: C++ patches applied to Chromium
│   │   ├── chromium_files/   per-product overlay files (BRANDING, gni)
│   │   ├── series_patches/   patch series for ungoogled-chromium on Windows
│   │   ├── resources/        per-product icons, entitlements, binaries
│   │   └── docker/           container targets for the agent runtime
│   └── browseros-agent/      the agent runtime (Rust + Bun/TypeScript)
│       ├── crates/           8 crate groups, 13 workspace members
│       ├── apps/             6 apps (server, app, claw-*)
│       └── packages/         11 TS packages
├── docs/                     Docusaurus site + this documentation set
├── updates/                  appcast/update-feed sources
├── .github/workflows/        39 workflows
└── signatures/               CLA signature ledger
```

There is **no Android application in this repository.** See
`docs/PLATFORM_SUPPORT.md` for what that means for the Android target.

## 2. How a browser binary is produced

The build is not a fork of Chromium's source tree. It is a *patch and overlay*
system that operates on a Chromium checkout:

1. **Provision** — `bos_build source` fetches a Chromium checkout pinned to
   `CHROMIUM_VERSION` / `BASE_COMMIT`. This is a multi-gigabyte, long-running
   step and is not vendored into the repository.
2. **Patch** — `chromium_patches/` holds 426 files across `base`, `chrome`,
   `components`, `content`, `extensions`, `third_party`, `tools` and `ui`.
   `series_patches/` additionally carries an ungoogled-chromium series used on
   Windows.
3. **Overlay** — `chromium_files/products/<product>/` supplies the files
   Chromium expects for a branded build (`BRANDING.release`, `BRANDING.debug`,
   `chrome/updater/branding.gni`,
   `chrome/enterprise_companion/branding.gni`).
4. **Resources** — `bos_build/config/copy_resources.yaml` copies the product's
   icon set into the Chromium tree. Every operation is scoped by a `product:`
   key, so one checkout can serve several products.
5. **String replacement** — `bos_build/steps/resources/string_replaces.py`
   rewrites `chrome/app/chromium_strings.grd` and
   `settings_chromium_strings.grdp` using the product's
   `string_replacements` table.
6. **Configure and compile** — GN args come from
   `bos_build/config/gn/flags.<os>.<type>.gn`. The product id is passed to GN as
   `browseros_product`, which the patches read.
7. **Package and sign** — per-OS packaging (`steps/package/`) and signing
   (`steps/sign/`) produce DMG, AppImage, DEB, and a Windows installer.
8. **Release** — `bos_build release` builds the artifact matrix, writes the
   appcast feeds in `updates/`, and publishes to object storage.

## 3. The agent runtime

`packages/browseros-agent` is a Rust workspace (edition 2024, `rust-version`
1.94) plus a Bun-managed TypeScript workspace. Its role is to expose browser
automation and an AI assistant to the browser UI.

- `crates/browseros-core` — shared runtime
- `crates/browseros-cdp` — Chrome DevTools Protocol client (vendored
  `protocol.json`, byte-exact)
- `crates/browseros-mcp` — Model Context Protocol server
- `crates/browseros-decide` — action gating
- `crates/neo-sdk/*` — the `neo-*` crates (playwright, snapshot, screencast,
  takeover, trace, telemetry, captcha, http, server)
- `apps/server` — the bundled `browseros_server` binary
- `apps/claw-server` — the `browseros-claw-server` binary used by the
  BrowserClaw product

The compiled `browseros_server` is copied into the Chromium tree at
`chrome/browser/browseros/server/resources` and then packaged into the app
bundle (`Contents/Resources/BrowserOSServer/default/resources` on macOS). The
patched Chromium code resolves that path at runtime, so it is a **contract**,
not an incidental location.

## 4. Products

The build system is multi-product by design. `bos_build/products/` holds one
package per product; `bos_build/products/__init__.py` documents the extension
point: *"create `products/<id>/product.py` with a `ProductDescriptor.define()`
call (plus its ServerBundle definitions), import it below, and run
`browseros product doctor` until green."*

| Product id   | Display name     | Owner    | Status |
|--------------|------------------|----------|--------|
| `browseros`  | BrowserOS        | upstream | upstream flagship |
| `browserclaw`| BrowserOS neo    | upstream | upstream |
| `galaxyos`   | GalaxyOS Browser | this repo| added here |

`browseros product doctor` is a **checked contract**: it verifies identifier
uniqueness across products, extension-id and GUID formats, and that each
product ships its four overlay branding files. It is not a lint; a product that
fails it cannot build.

GalaxyOS is implemented as a product profile, not a patch fork. Rationale is in
`docs/MIGRATION_PLAN.md` §2.

## 5. Why GalaxyOS shares BrowserOS's server bundle

`BROWSEROS_SERVER_BUNDLE` now declares `product_ids=("browseros", "galaxyos")`.
GalaxyOS ships the same agent binary at the same in-tree path, because:

- The C++ patches resolve `chrome/browser/browseros/server/resources` by
  literal path. Renaming it would require a matching patch change and would
  break on every upstream rebase.
- Two bundles owning one output path would be walked twice by the packaging and
  signing steps, which iterate a list of bundles. That is a latent double-sign,
  not a cosmetic problem.

A future rename of the runtime path is tracked in `docs/MIGRATION_PLAN.md` §5.

## 6. What is *not* branded by this repository

Three surfaces cannot be renamed by configuration and are documented rather
than faked:

1. **Chrome extension IDs** (`bflpfmnmnokmjhmgnolecpppdbdophmk` for the agent,
   `adlpneommgkgeanpaekgoaolcpncohkf` for the bug reporter). An extension id is
   derived from the signing key, so a rename is not possible without
   republishing a differently-signed CRX.
2. **CDN endpoints.** `bos_build/release/feeds/spec.py` sets
   `CDN_BASE_URL = "https://cdn.browseros.com"`. GalaxyOS has no CDN, so its
   update feeds are registered but flagged unpublishable.
3. **macOS notarisation and Windows Authenticode.** Both need credentials this
   project does not hold. See `docs/BUILD_GUIDE.md` §6.

## 7. Baseline test state

`packages/browseros`, audit date:

```
python3 -m pytest bos_build -q
1417 passed, 4 failed, 2 skipped, 594 subtests passed
```

All four failures are environmental, not code defects: the packaging step
asserts archive files are mode `644`, and this sandbox creates files as `664`.
They are listed in `docs/MIGRATION_PLAN.md` §4 with the exact assertion text so
a future contributor can confirm they are the same four.

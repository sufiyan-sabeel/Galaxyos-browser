# Build guide

## 0. What this guide can and cannot promise

It documents the real commands in `bos_build`. It has **not** been executed
end-to-end for the `galaxyos` product, because a Chromium build needs a
checkout of roughly 100 GB and hours of compilation. Where a step is unverified
for GalaxyOS, it says so.

Verified for GalaxyOS in this repository:

```
$ python3 -m bos_build product doctor
✅ Product doctor: all products (browseros, browserclaw, galaxyos) healthy
```

That check confirms the product descriptor, the four overlay branding files, the
extension ids, the installer GUID and the server-bundle registration. It does
not compile anything.

## 1. Prerequisites

| Need | Version | Why |
|---|---|---|
| Python | 3.12+ | `bos_build` requires `>=3.12` |
| Git | any recent | Chromium provisioning uses `depot_tools` |
| `depot_tools` | current | provides `gclient`, `gn`, `autoninja` |
| Disk | ~100 GB free | Chromium checkout + build output |
| RAM | 16 GB+ | linking Chromium |
| OS-specific | see §5 | Xcode, MSVC, or `build-essential` |

The agent runtime additionally needs **Rust 1.94+** (workspace
`rust-version = 1.94`, edition 2024) and **Bun** for the TypeScript workspace.

## 2. Install the build system

```sh
cd packages/browseros
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

This installs the `browseros` console script from
`[project.scripts] browseros = "bos_build.browseros:app"`. You can equally run
`python3 -m bos_build`.

## 3. Verify the product before building anything

```sh
browseros product doctor            # all products
browseros product doctor galaxyos   # just this one
```

Both must print `healthy`. This is the cheapest failure you can catch, and it
catches the ones that otherwise surface three hours into a build.

## 4. Build GalaxyOS

```sh
# 1. provision depot_tools + the Chromium source at the pinned tag
#    (long and network-heavy; --root is required and holds depot_tools/,
#    .gclient and src/)
bos_build source ensure --root ~/chromium

# 2. build, naming the product
bos_build build --preset release --product galaxyos
```

There is no separate "apply patches" step. Patch application is a module
inside the build pipeline (`patches`, and `series_patches` on Windows), so
`build` runs it in order between `resources` and `configure`.

Useful flags on `build`:

| Flag | Values | Note |
|---|---|---|
| `--preset` | `release`, `debug` | composes the step list |
| `--product` / `-p` | `browseros`, `browserclaw`, `galaxyos` | lists itself from the registry |
| `--arch` / `-a` | `arm64`, `x64`, `universal` | `universal` is macOS-only |
| `--modules` / `-m` | any module name | run an explicit subset instead of a preset |
| `--list` / `-l` | — | print every module and exit |

`bos_build build --list` is the authoritative list of steps; `bos_build dev`
only has `doctor` and `extract`, and `bos_build source` has `ensure`,
`clean-outputs`, `workspace`, `cleanup-workspaces` and `cache`.

The product id `galaxyos` is what selects:

- `chromium_files/products/galaxyos/**` as the overlay,
- the `product: galaxyos` operations in `config/copy_resources.yaml`,
- `GalaxyOS Browser` in the string-replacement table,
- the artifact names from `artifact_filename()`.

Build output lands in the Chromium `out/` directory. **This repository does not
contain a prebuilt binary and will not ship one until a lane has produced it.**

### Build-type notes

- `release` — uses `config/gn/flags.<os>.release.gn`, `symbol_level = 0`,
  `is_official_build = true`. This is what ships.
- `debug` — uses the `.debug.gn` flags and the `BRANDING.debug` overlay, so a
  debug build shows "GalaxyOS Browser Dev" and cannot be confused with a release
  binary. Debug builds use `com.galaxyos.dev.GalaxyOSBrowser` as the bundle id
  and are side-by-side installable.

## 5. Per-OS requirements

### Linux (x64)

```sh
sudo apt install build-essential pkg-config libgtk-3-dev libnss3-dev \
  libasound2-dev libdrm-dev libgbm-dev
```

Packages as `.AppImage` and `.deb` via the Linux lane. No signing authority is
needed. This is the easiest platform to get a first working artifact.

### macOS

- Xcode with the macOS SDK matching Chromium 155's requirement.
- Signing is **required** for a distributable DMG. `steps/sign/macos.py` raises
  `"<product> release MAC_TEAM_ID is empty"` when the release branding has no
  team id — this repository ships that field empty on purpose, because there is
  no Apple Developer account behind it.
- To enable signing, set `MAC_TEAM_ID` in
  `chromium_files/products/galaxyos/chrome/app/theme/chromium/BRANDING.release`
  and provide a `notarytool` keychain profile.
- Rebuild `Assets.car` on a Mac if you change the icon set:
  `xcrun actool resources/galaxyos/icons/mac/Assets.xcassets --compile Assets.car --platform macosx --minimum-deployment-target 11.0 --app-icon AppIcon --output-partial-info-plist /dev/null`

### Windows (x64, arm64)

- Visual Studio 2022 with the C++ desktop workload and the Windows SDK.
- Authenticode signing needs a code-signing certificate; without it the
  installer builds unsigned and Windows SmartScreen will warn.
- The Windows lane also applies the `series_patches/windows/ungoogled-chromium/`
  series, which is where the RC-file fixes live.

## 6. What you cannot do without credentials

Stated plainly so nobody discovers it at release time:

| Task | Blocked by |
|---|---|
| Signed + notarised macOS DMG | Apple Developer ID certificate, notarytool profile, `MAC_TEAM_ID` |
| Signed Windows installer | Authenticode certificate |
| Publishing update feeds | An object-storage bucket and CDN. `feeds/spec.py` hardcodes `CDN_BASE_URL = "https://cdn.browseros.com"`, which is upstream's. |
| Auto-update in a GalaxyOS build | The patched updater selects its feed by `browseros::GetProduct()`. `galaxyos` is deliberately absent from `_BROWSER_FEED_CLIENTS`, so its feeds are registered but flagged unpublishable. Shipping auto-update requires a patch change plus a real CDN. |

An unsigned build is still useful: it runs locally on Linux and (with a
right-click bypass) on macOS and Windows. It is simply not distributable, and
this project will not describe it as if it were.

## 7. Rebuilding the brand assets

```sh
python3 brand/gen_brand.py    # SVG masters, PNG/ICO/ICNS rasters
python3 brand/gen_icons.py    # the Chromium icon contract
```

Requires `cairosvg` and `Pillow`. Both scripts are deterministic.

## 8. Running the tests

```sh
cd packages/browseros
python3 -m pytest bos_build -q
```

Note: an earlier revision of this guide documented `browseros source provision`,
`browseros dev patch apply` and `--build-type release`. None of those three
exist. The guide was corrected against `bos_build --help` output on the audit
date; if a command here does not run, the help output is right and this file is
wrong.

Expected on a clean checkout:

```
1417 passed, 4 failed, 2 skipped
```

The four failures are mode-bit assertions: the packaging step requires archive
files to be `644`, and some environments (including containers with
`umask 002`) create them `664`. If you see a *different* set of failures, that
is a real regression. See `docs/MIGRATION_PLAN.md` §4.

## 9. Adding another product

The build system is designed for this. Create
`packages/browseros/bos_build/products/<id>/product.py` with a
`ProductDescriptor.define()` call, add the four overlay files under
`chromium_files/products/<id>/`, register it in `products/__init__.py` and
`release/feeds/spec.py`, and run `browseros product doctor` until green.
`galaxyos` is a worked example of exactly that.

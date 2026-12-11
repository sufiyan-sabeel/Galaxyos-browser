# Platform support

Every row carries a status. The status vocabulary is fixed and means exactly
this:

| Status | Meaning |
|---|---|
| **Implemented** | Code exists in this repository and is reachable by a build command. |
| **Tested** | A test or check has been executed and its result recorded here. |
| **Built** | A binary artifact was produced, and this document names it. |
| **Released** | That artifact is downloadable at a public URL. |
| **Planned** | Work is specified but not started. |
| **Blocked** | Work cannot proceed without something this project does not have, named in the row. |

**A platform is never marked Built or Released on the strength of a workflow
file existing.** Building Chromium requires a full checkout and hours of
compilation on a runner; that has not happened for this repository yet, so no
row is Built.

## Matrix

| Platform | Arch | Package format | Implemented | Tested | Built | Released | Notes |
|---|---|---|---|---|---|---|---|
| Windows | x64 | installer `.exe` | Yes (upstream lane) | No | No | No | Needs Authenticode certificate + upstream's build secrets |
| Windows | arm64 | installer `.exe` | Yes (upstream lane) | No | No | No | As above |
| macOS | arm64 | `.dmg` | Yes (upstream lane) | No | No | No | Needs Developer ID + notarisation profile |
| macOS | x64 | `.dmg` | Yes (upstream lane) | No | No | No | As above |
| macOS | universal | `.dmg` | Yes (upstream lane) | No | No | No | Preferred feed artifact when present |
| Linux | x64 | `.AppImage` | Yes (upstream lane) | No | No | No | No signing authority required |
| Linux | x64 | `.deb` | Yes (upstream lane) | No | No | No | `dpkg-deb` available on any Debian host |
| Linux | arm64 | `.deb` | **Blocked** | No | No | No | Needs an arm64 Chromium toolchain; upstream lane is x64 only |
| Linux | x64/arm64 | `.rpm` | **Planned** | No | No | No | No RPM lane exists upstream |
| Alpine (musl) | x64 | tarball | **Blocked** | No | No | No | Chromium links glibc; see §Alpine |
| ChromeOS | — | — | **Blocked** | No | No | No | Upstream ships ChromeOS *icons* only, not a ChromeOS build |
| Android | arm64-v8a | `.apk` / `.aab` | **Blocked** | No | No | No | No Android app exists upstream; see §Android |
| Android | armeabi-v7a | `.apk` | **Blocked** | No | No | No | As above |
| FreeBSD / OpenBSD | — | — | **Blocked** | No | No | No | Chromium BSD support is a separate downstream effort |

## Status detail per row

### Windows, macOS, Linux — Implemented, not Built

The lanes exist and are named in `.github/workflows/`:
`release-windows.yml`, `release-macos.yml`, `release-linux.yml`, plus the
product-aware build in `build-browseros.yml`. The `galaxyos` product descriptor
supplies the identities those lanes consume; `browseros product doctor` verifies
them and reports healthy.

What has *not* happened: no Chromium checkout, no compilation, no artifact. A
Chromium build is roughly 100 GB of checkout and tens of thousands of files;
it cannot run in a constrained sandbox, and it has not been run on this
repository's CI yet. Until it has, these rows stay at Implemented.

**Why no artifact exists yet** — the attempted provisioning run, the exact
network error, and the disk arithmetic are in `docs/CI_RUNS.md` §3a. Short
version: `chromium.googlesource.com` is unreachable from the audit environment,
and the ~60 GB checkout exceeds both that environment (55 GB free) and a
GitHub-hosted runner (~14 GB).

**What a real build needs** (see `docs/BUILD_GUIDE.md`):

- Windows: an Authenticode code-signing certificate and the upstream
  `release_secrets` bundle referenced by `tools/release_secrets`.
- macOS: an Apple Developer ID Application certificate, a `notarytool`
  credential profile, and a non-empty `MAC_TEAM_ID` in
  `chromium_files/products/galaxyos/chrome/app/theme/chromium/BRANDING.release`.
  The signing step raises an explicit error while that value is empty, which is
  the correct behaviour: it fails loudly instead of producing an unsigned DMG
  labelled as signed.
- Linux: no signing authority needed; `release-linux.yml` can produce AppImage
  and DEB on a stock runner.

### Alpine Linux — Blocked

Chromium on Linux links against glibc and the sysroot that
`flags.linux.release.gn` selects (`use_sysroot = true`,
`use_custom_libcxx = true`). Alpine ships musl. The concrete blockers:

1. No musl sysroot in the build configuration.
2. `use_custom_libcxx` assumes a libc++ built against glibc headers.
3. Several bundled agent binaries are dynamically linked against glibc and would
   need static rebuilds.

A musl port is a real project, not a flag. It is not claimed here. The honest
alternative for Alpine users today is a glibc compatibility layer (`gcompat`) or
running the Linux AppImage inside a container — both are workarounds, not
support, and neither is tested.

### Android — Blocked

**There is no Android application in the upstream repository.** The only
Android-named files are two Chromium DevTools protocol headers
(`browser_handler_android.cc/.h`) that ship inside the patch set. Nothing
buildable targets Android.

The brief for this project asks for a dedicated Android browser and explicitly
rules out wrapping the desktop app in a WebView. That is the correct rule, and it
is also why this row is Blocked rather than Planned-with-a-date:

- Chromium for Android is a different build target (`target_os = "android"`)
  requiring the Android SDK, NDK, and a Java/Kotlin shell (`//chrome/android`).
  Upstream's patch set does not touch it.
- The agent runtime is a desktop binary; there is no Android build of it.
- Reusing Android WebView would produce a shell around the system browser
  engine, which the brief excludes and which would not be Chromium 155.

**Realistic path**, in order:

1. Ship an Android build of the *existing* Chromium patches by adding an
   `android` GN target set — a multi-week project for someone with Android
   Chromium build experience.
2. Or ship a separate Kotlin app on AndroidX WebView with the Galaxy AI
   assistant talking to the same MCP server over loopback. This is honest about
   being WebView-based, and is deliverable far sooner.
3. Or build on GeckoView, which has a maintained embedding API, at the cost of
   not being Chromium.

Option 2 is the recommended first release; it is tracked as **Planned**.
Full comparison, including licensing, maintenance and build requirements, is in
`docs/ANDROID_ARCHITECTURE.md`.

### ChromeOS — Blocked

Upstream ships ChromeOS icon assets under
`resources/<product>/icons/chromeos/` because Chromium's theme system expects
them. That is not a ChromeOS build. ChromeOS builds require the ChromeOS
toolchain and Google's board configuration.

## Artifact naming

`ProductDescriptor.artifact_filename()` defines the names. For `galaxyos` with
`artifact_prefix = "GalaxyOS-Browser"`:

| Target | Produced name |
|---|---|
| macOS arm64 | `GalaxyOS-Browser_v<version>_arm64.dmg` |
| macOS x64 | `GalaxyOS-Browser_v<version>_x64.dmg` |
| macOS universal | `GalaxyOS-Browser_v<version>_universal.dmg` |
| Linux x64 AppImage | `GalaxyOS-Browser_v<version>_x64.AppImage` |
| Linux x64 DEB | `GalaxyOS-Browser_v<version>_amd64.deb` |
| Windows x64 installer | `GalaxyOS-Browser_v<version>_x64_installer.exe` |
| Windows arm64 installer | `GalaxyOS-Browser_v<version>_arm64_installer.exe` |

The build system uses `_v<version>_` and `_installer.exe`, not the
`-Setup.exe` spelling in the project brief. The build system's naming is
generated in one function and consumed by the release lanes, so changing the
spelling means changing `artifact_filename()` and every workflow that
downloads the result. The generated names are used here; this paragraph is the
record of the deviation.

## How to move a row

1. Run the lane, get an artifact.
2. Record its exact filename and the run URL in this table.
3. Only then change the status column.

A row that says Built without a filename is a bug in this document.

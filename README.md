<p align="center">
<img src="brand/png/galaxyos-logo-horizontal.png" width="620" alt="GalaxyOS Browser">
</p>

<p align="center">
An anime-inspired, privacy-conscious, AI-powered cross-platform browser.
</p>

<p align="center">
<a href="LICENSE"><img src="https://img.shields.io/badge/license-AGPL--3.0-4A7FE0" alt="AGPL-3.0"></a>
<img src="https://img.shields.io/badge/chromium-155.0.8059.26-9AA6B8" alt="Chromium 155">
<img src="https://img.shields.io/badge/status-pre--release-9AA6B8" alt="pre-release">
</p>

> **Read this first.** GalaxyOS Browser has **no published binaries yet.** No
> `.apk`, `.exe`, `.dmg`, `.AppImage` or `.deb` exists for this product. The
> repository is a working, tested rebrand of the BrowserOS build system; the
> browser itself has not been compiled here. Every platform's real status is in
> [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md), and no row is marked
> "Built" without a named artifact.

## What this is

GalaxyOS Browser is a branded product of the
[BrowserOS](https://github.com/browseros-ai/BrowserOS) build system — a real
Chromium 155 browser with an integrated AI assistant and an agent automation
layer, not an Electron shell and not a WebView wrapper.

GalaxyOS adds:

- **A complete original identity.** The "Guardian Prism" mark — a flat-top
  hexagon shield, a four-point celestial star and an orbital ellipse — generated
  from one set of geometry functions in `brand/gen_brand.py`. Twelve vector
  masters, the full Chromium icon contract (58 files), Windows `.ico`, macOS
  `.icns`, Linux hicolor set, favicon, and an Android adaptive icon set.
- **A first-class product in the build system.** `galaxyos` is registered the
  same way upstream registers its own products, so it inherits the patch set,
  the Chromium version and the agent runtime, and stays rebaseable.
- **A verified contract.** `python -m bos_build product doctor` reports
  `all products (browseros, browserclaw, galaxyos) healthy`.

## Features

Inherited from upstream and preserved:

- Chromium 155 rendering engine, with the upstream patch set (426 patch files).
- **Galaxy AI assistant** — ask about the current page, summarise, explain,
  research across pages, extract structured data, translate a selection, and
  answer follow-ups with page context.
- **Bring-your-own-key AI.** OpenAI-compatible endpoints, Google Gemini,
  Anthropic, OpenRouter, and local models via Ollama or LM Studio. No hardcoded
  keys, no "free unlimited AI" claim.
- **Agent automation** with MCP support, action previews, a stop control, and
  confirmation before sensitive actions.
- Privacy controls: private browsing, third-party cookie controls, clear-data,
  permission management, telemetry opt-out.

Rebranded for GalaxyOS:

- Application name, window titles, About screen, settings strings and
  installer metadata, driven by the product descriptor and the Chromium string
  table rather than by a mass rename.
- macOS bundle id `com.galaxyos.GalaxyOSBrowser`, Linux desktop id
  `galaxyos-browser.desktop`, Windows app id `GalaxyOS.GalaxyOSBrowser`, with a
  fresh installer GUID so a GalaxyOS install cannot collide with a BrowserOS one.

## Platform status

| Platform | Format | Status |
|---|---|---|
| Linux x64 | `.AppImage`, `.deb` | **Implemented** — lane exists, not yet built |
| macOS arm64 / x64 / universal | `.dmg` | **Implemented** — needs Developer ID + notarisation |
| Windows x64 / arm64 | installer `.exe` | **Implemented** — needs Authenticode certificate |
| Linux arm64 | `.deb` | **Blocked** — no arm64 Chromium toolchain in the lane |
| Linux | `.rpm` | **Planned** |
| Alpine (musl) | — | **Blocked** — Chromium links glibc |
| ChromeOS | — | **Blocked** — icons only, no build target |
| Android | `.apk` / `.aab` | **Blocked** — no Android app exists upstream |

Full detail, including exactly what blocks each row and three realistic paths to
an Android app: [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md).

## Building it yourself

```sh
cd packages/browseros
python3 -m venv .venv && . .venv/bin/activate
pip install -e .

python -m bos_build product doctor galaxyos        # cheap check, run it first

python -m bos_build source ensure --root ~/chromium   # ~60 GB Chromium checkout
python -m bos_build build --preset release --product galaxyos
```

You need ~60 GB of free disk (upstream's own cache module describes the
checkout as "a ~60GB checkout"), 16 GB+ RAM, `depot_tools`, Python 3.12, and (for
the agent runtime) Rust 1.94+ and Bun. Per-OS prerequisites, signing setup and
the list of things you cannot do without credentials are in
[docs/BUILD_GUIDE.md](docs/BUILD_GUIDE.md).

## Configuring AI providers

The assistant is bring-your-own-key. Keys are stored in the OS credential store
and never written to the repository or to logs.

| Provider | Configuration |
|---|---|
| OpenAI-compatible | base URL + key + model name |
| Google Gemini | API key + model |
| Anthropic | API key + model |
| OpenRouter | API key + model slug |
| Ollama (local) | base URL, typically `http://localhost:11434` |
| LM Studio (local) | base URL, typically `http://localhost:1234/v1` |

Local models keep page content on your machine. Remote providers receive the
content you explicitly send. That choice is yours and is shown in the UI.

## Privacy

GalaxyOS adds no telemetry of its own and does not silently upload browsing
history. Any telemetry in the inherited code is opt-in and documented at the
point of collection. The AI assistant only sends what you send. The threat
model — including what prompt injection can and cannot do here — is in
[docs/SECURITY.md](docs/SECURITY.md).

## Architecture

```
packages/browseros/       Python build system + 426 Chromium patches
  bos_build/products/     one package per product (browseros, browserclaw, galaxyos)
  chromium_files/products/ per-product branding overlay
  resources/galaxyos/     generated Chromium icon contract
packages/browseros-agent/ Rust + Bun agent runtime (13 crates, 6 apps, 11 packages)
brand/                    original GalaxyOS identity + deterministic generators
docs/                     architecture, platforms, branding, build, security
```

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how a binary is produced
from patch → overlay → resources → compile → package → release.

## Contributing

The build system is designed to be extended. Adding a product, a platform or a
brand asset is a documented path — see
[docs/MIGRATION_PLAN.md](docs/MIGRATION_PLAN.md) §5 for the open work list and
[docs/BUILD_GUIDE.md](docs/BUILD_GUIDE.md) §9 for the product recipe.

Before opening a pull request:

```sh
cd packages/browseros && python -m pytest bos_build -q   # 1417 passed, 4 known env failures
python -m bos_build product doctor                       # must be healthy
python3 brand/gen_brand.py && python3 brand/gen_icons.py # must produce no diff
```

## Upstream attribution

GalaxyOS Browser is a derivative work of
**[BrowserOS](https://github.com/browseros-ai/BrowserOS)** by the BrowserOS
authors, audited at commit `16c3e55476d3564bea713314b2fff638749ce3e6`.
The Chromium patch set, the agent runtime and the build system are upstream
work, carried forward under AGPL-3.0. The GalaxyOS name, the Guardian Prism
mark and the product profile are original to this repository.

AGPL-3.0 obligations — including the section 13 network-source offer — are set
out in [docs/UPSTREAM_ATTRIBUTION.md](docs/UPSTREAM_ATTRIBUTION.md) and
[NOTICE](NOTICE).

## Licence

[AGPL-3.0](LICENSE), with [LICENSE.ungoogled_chromium](LICENSE.ungoogled_chromium)
for the ungoogled-chromium patch series. GalaxyOS branding is original but does
not change the licence of the combined work.

## Creator

Created by **Umaiz Sufiyan**.

- GitHub: [@sabeel-sufiyan](https://github.com/sabeel-sufiyan)
- Instagram: [@umaizsufiyan.78](https://instagram.com/umaizsufiyan.78)

An intelligent browsing experience, designed for everyone.

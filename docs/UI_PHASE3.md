# Phase 3 — visual identity and UX

What changed in the actual browser UI, what was measured, and what was **not**
done. Read §9 before assuming this phase is complete.

## 1. The frontend, as found

| Question | Answer |
|---|---|
| Framework | React 19, TypeScript, built by **WXT** as a Chrome MV3 extension |
| Styling | **Tailwind v4** with `@theme inline` mapping CSS custom properties to utilities |
| Components | **shadcn/ui** — 34 primitives in `components/ui/`, Radix underneath |
| Design tokens | **OKLCH** custom properties in `apps/app/styles/global.css`, `:root` + `.dark` |
| Theming | `ThemeProvider` already supports **light / dark / system**, persisted through WXT storage |
| Fonts | Geist + Geist Mono, self-hosted in `public/geist*/`, copied to the bundle root |
| Entry points | `entrypoints/app` (main UI), `sidepanel`, `background`, `content` |
| Screens | 13 directories under `screens/`, routed in `entrypoints/app/App.tsx` |
| Animation | 5 custom keyframes: `float`, `shimmer`, `pulse-slow`, `glow-once`, `shine` |

The important finding: **the entire visual identity is controlled by ~40 token
values.** Every component reads `--background`, `--primary`, `--ring` and so on.
That makes a rebrand a token change, not a component rewrite — which is why this
phase could touch the whole UI without touching component logic.

## 2. What was wrong

The app shipped upstream's palette: an **orange** primary
(`oklch(0.646 0.222 41.116)`), and two brand accents literally named
`--accent-orange` / `--accent-orange-bright`, referenced from **150 call sites**.

GalaxyOS's brand is graphite, silver and celestial blue. Orange appears nowhere
in `docs/BRANDING_GUIDELINES.md`.

## 3. The design system change

`brand/design_tokens.py` is now the single source of truth. It converts the
brand hex palette to OKLCH, emits the token block, and **gates on WCAG
contrast**. It is generated, not hand-written, so the palette in the brand
document and the palette in the running UI cannot diverge.

Applied to `apps/app/styles/global.css`:

| Token group | Light | Dark |
|---|---|---|
| `--background` | `#EDF1F7` silver-050 | `#05070B` space-black (AMOLED) |
| `--card` / `--popover` | white / graphite-900 | graphite-900 / graphite-800 |
| `--foreground` | graphite-900 | silver-050 |
| `--muted-foreground` | **`#5F6B7A` silver-600** | `#9AA6B8` silver-400 |
| `--primary` | `#2F5FD0` blue-600 | `#4A7FE0` blue-500 |
| `--ring` | blue-500 | blue-400 |
| `--border` / `--input` | silver-200 | graphite-600 |
| `--destructive` | `#E5484D` | `#E5484D` |

### The `--accent-orange` problem, and why it was not renamed

150 call sites use `--accent-orange*`. Renaming them is a large diff across
components this phase did not otherwise touch, and every rename is a chance to
break something invisible.

Instead the *values* were remapped to celestial blue and semantic aliases were
added:

```css
--accent-brand:        /* blue-600 light / blue-500 dark */
--accent-brand-bright: /* blue-500 light / blue-400 dark */
--accent-orange:        var(--accent-brand)        /* deprecated alias */
--accent-orange-bright: var(--accent-brand-bright) /* deprecated alias */
```

Every existing call site now renders blue without a single component edit. New
code should use `--accent-brand`. The rename is tracked as remaining work.

### New tokens and utilities

```css
--glass / --glass-border        translucent surface + hairline
.galaxy-glass                   backdrop blur 16px, saturate 140%, one layer
.galaxy-accent-gradient         2-stop blue gradient for hero / glow
```

`--color-accent-brand`, `--color-accent-brand-bright`, `--color-glass` and
`--color-glass-border` are mapped in `@theme inline`, so
`bg-accent-brand` / `border-glass-border` work as utilities.

### Reduced motion

The app ships five decorative animations and had no reduced-motion handling.
Added a `prefers-reduced-motion: reduce` block that suppresses all animation and
collapses transitions to 0.01ms — state changes still read as immediate rather
than as a jump cut.

## 4. Accessibility — measured, not asserted

`brand/design_tokens.py` computes WCAG 2.1 contrast for 15 text and UI pairs and
**fails the build** below threshold.

It caught two real defects on first run:

```
FAIL  3.17 : 1  (need 4.5)  light: muted text
FAIL  3.60 : 1  (need 4.5)  light: muted text on card
```

`#7C8899` (silver-500) is too light on a light surface. Fixed by adding
silver-600 `#5F6B7A` for light-mode muted text only — dark mode keeps silver-400,
which measures 8.18:1.

All 15 checks now pass:

| Check | Ratio | Need |
|---|---|---|
| dark: body text | 17.78 | 4.5 |
| dark: muted text | 8.18 | 4.5 |
| dark: primary on background | 7.48 | 4.5 |
| dark: text on primary | 5.19 | 4.5 |
| light: body text | 16.11 | 4.5 |
| light: muted text | 4.79 | 4.5 |
| light: text on primary | 5.72 | 4.5 |
| light: focus ring | 3.43 | 3.0 |

Not verified: keyboard navigation order, focus visibility in a live window, and
screen-reader output. Those need a running browser.

## 5. New screen — About GalaxyOS

`apps/app/screens/about/AboutPage.tsx`, routed at `/settings/about`, reachable
from a new **About GalaxyOS** item in the settings sidebar and from the sidebar
footer link.

The footer link previously pointed at `https://docs.browseros.com/` — upstream's
documentation site. It now opens the in-app screen.

Content, per the brief:

- Product name and the tagline "An intelligent browsing experience, designed for
  everyone."
- Created by **Umaiz Sufiyan**, with GitHub and Instagram links.
- Upstream attribution: BrowserOS, Chromium 155.0.8059.26, AGPL-3.0 badge.
- The AGPL section 13 network-source offer, with the repository link — rendered
  in the app rather than linked away, so it is readable offline.
- A privacy statement: no telemetry of its own, only what you send.

`AboutPage.test.tsx` asserts all of the above literally, so the copy cannot be
weakened silently. 6 tests, all passing.

## 6. The GalaxyOS Guardian

`brand/gen_guardian.py` generates an original mascot:

| File | Size | Use |
|---|---|---|
| `brand/svg/galaxyos-guardian.svg` | 512 | onboarding, About, welcome |
| `brand/svg/galaxyos-guardian-compact.svg` | 512 | 32–96px empty states |
| `brand/png/galaxyos-guardian-{256,512,1024}.png` | raster | docs, store listings |
| `public/guardian/*.svg` | bundle | what the app loads |

**It is a helmet, not a face.** That is a design decision, recorded because it
looks like a shortcut and is not:

- a vector anime face lands in the uncanny valley and reads as cheap at 48px;
- a helmet is legible at 48px, scales to 1024px, and carries "premium,
  futuristic, approachable" without anatomy;
- it keeps the mascot visually separate from the app icon, which stays the
  geometric Guardian Prism hexagon.

Palette is restricted to brand tokens: silver helmet, graphite cape, one
celestial-blue visor, a thin orbit behind. No purple, no neon, no second accent.

Built from opaque primitives (capsules, rounded rects, simple paths). An earlier
version used freeform cubic curves and rendered as a wireframe at every size;
that was caught by rendering it and looking, not by reading the code.

Integrated in: the About screen (header). **Not** integrated in: onboarding, the
welcome screen, AI loading states, or empty states — see §9.

## 7. Verification — what actually ran

Environment: node 20.20.2, bun 1.4.5, 1.9 GB RAM, headless Chromium available.

| Check | Command | Result |
|---|---|---|
| Dependency install | `bun install --frozen-lockfile` | 1950 packages, 2.4 GB |
| Frontend tests, **before** | `bun test` | 352 pass / 12 fail / 3 errors / 364 tests |
| Frontend tests, **after** | `bun test` | **358 pass / 12 fail / 3 errors / 370 tests** |
| New tests | `bun test screens/about` | 6 pass, 0 fail |
| Compile check | `bun build entrypoints/app/App.tsx` | success — resolves the new route and sidebar imports |
| Lint | `biome check` on changed paths | clean, 7 files |
| CSS compile | `@tailwindcss/cli -i styles/global.css` | 195 KB output, tokens present |
| Token drift | `python3 brand/design_tokens.py --check` | pass (97 token lines) |
| Contrast gate | `python3 brand/design_tokens.py` | 15/15 pass |
| Asset generation | `python3 brand/verify_assets.py` | 65 brand + 58 icon files faithful |

**No regression:** the same 12 tests fail before and after. Six more pass, which
are the new About tests.

### About those 12 failures

They are pre-existing and environmental, not caused by this phase:

- 5 × `resolveAgentServerUrl` — **pass when run in isolation**, fail in the full
  run. Order-dependent mock leakage in upstream's suite.
- 1 × `getModelPickerRows` — times out at 5 s inside an 18 s file. Likely the
  1.9 GB memory limit; the file does 931 assertions.
- 3 × unhandled module-resolution errors + 3 unnamed — the same class.

`wxt prepare` **cannot run here**: it needs WebAssembly memory beyond the 1.6 GB
cgroup cap (`WebAssembly.instantiate(): Out of memory`). Its generated
`.wxt/tsconfig.json` was reconstructed by hand so `@/` aliases resolve. That file
is gitignored and is *not* committed.

## 8. Screenshots — and exactly what they are

Files in `docs/images/galaxyos/`:

| File | What it is |
|---|---|
| `tokens-dark.png`, `tokens-light.png` | the app's real `Button`, `Badge`, `Card`, `Input`, `Progress`, `Kbd`, `Separator`, `Alert` — imported unchanged — rendered with the app's real compiled `global.css` |
| `about-dark.png`, `about-light.png` | the real `AboutPage` component, server-rendered the same way |
| `guardian.png` | the mascot SVG rendered on the brand dark background |

**These are component renders, not screenshots of a running browser.** There is
no WXT bridge, no `chrome.browserOS` API and no agent server behind them, so
interactive state is whatever server rendering produces. They prove the design
tokens, the typography and the component markup are correct. They do **not**
prove the application runs.

Reproduce with:

```sh
cd packages/browseros-agent/apps/app
bunx @tailwindcss/cli@4 -i styles/global.css -o /tmp/compiled.css
bun scripts/render-tokens.tsx && bun scripts/render-about.tsx
# then screenshot /tmp/render/*.html in any browser
```

## 9. What was NOT done — read this before calling Phase 3 complete

The brief for this phase is much larger than the work above. Being explicit:

| Brief item | Status | Why |
|---|---|---|
| §1 Inspect the UI | **Done** — §1 | |
| §2 Design system | **Done** — §3, §4 | |
| §3 New-tab page rebuild | **Not done** | The new-tab is `AgentCommandHome` (search + agent entry) plus `NewTabLayout`. Reshaping it needs a running browser to judge; the token change already re-skins it. |
| §4 Navigation refinement | **Not done** | Tab bar and address bar are Chromium-side (`chromium_patches/`), not React. Editing them needs a Chromium build to verify. |
| §5 Galaxy AI sidebar | **Not done** | Re-skinned by tokens only. A rebuild needs the agent server running. |
| §6 Guardian integration | **Partial** | About screen only. Onboarding, welcome, empty states and AI loading states are untouched. |
| §7 Settings additions | **Not done** | Theme (light/dark/system) already existed. Accent-colour picker, animation settings, download/search/startup preferences are not built. |
| §8 About GalaxyOS | **Done** — §5 | |
| §9 Responsiveness | **Not done** | Not audited at multiple widths; needs a live window. |
| §10 Accessibility | **Partial** | Contrast measured and passing. Keyboard, focus and screen-reader behaviour not verified. |
| §11 Testing | **Partial** | Frontend suite run, new tests added, lint and compile clean. Typecheck (`tsc --noEmit`) not run — memory. |
| §12 Report | This document | |

The honest summary: **the design system was transformed and verified; the
screens were re-skinned but not rebuilt.** A re-skinned UI is what the tokens
deliver across all 13 screens at once. Rebuilding individual screens without a
running browser to look at would be guesswork presented as design.

## 10. Remaining branding references

| Location | Count | Note |
|---|---|---|
| `--accent-orange*` token names | 150 call sites | values now blue; rename tracked |
| `claw-app` (BrowserOS neo) | ~120 | different product, not shipped by GalaxyOS |
| `docs/` upstream Docusaurus site | many | upstream documentation, intentionally preserved |
| Chromium `.grd` strings | — | handled by the product descriptor |
| Promo banners | 2 | flagged in `docs/UI_BRANDING_AUDIT.md` §3 |

## 11. Known defects

1. **`--accent-orange` still exists as a name.** Values are blue; the naming is a
   lie until the rename lands. Documented at the definition site.
2. **12 pre-existing test failures** (§7). Not fixed; they are upstream's and
   appear order-dependent or memory-related.
3. **`wxt prepare` cannot run in this environment**, so `.wxt/tsconfig.json` was
   reconstructed by hand. A real CI run on a larger runner should regenerate it
   and confirm the aliases match.
4. **The Guardian crest reads as a small droplet** at large sizes. Acceptable but
   the weakest part of the mark; a designer would redraw it.
5. **The dark-mode destructive button uses dark text on red** (`--destructive-foreground: space-black`).
   That is the accessible choice — white on `#E5484D` measures 4.2:1 and fails —
   but it looks unusual next to most design systems.
6. **No screenshots of the running browser**, because no build exists. Unchanged
   from Phase 2.

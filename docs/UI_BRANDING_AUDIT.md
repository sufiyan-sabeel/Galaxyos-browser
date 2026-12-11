# UI branding audit

Source-level audit of user-facing BrowserOS branding in the application UI, run
after the product-level rebrand. This is an audit of **code**, not of a running
browser — no GalaxyOS build exists yet, so nothing here is verified visually.

Method: `grep -rn "BrowserOS"` across `packages/browseros-agent`, then classify
every hit as one of:

| Class | Meaning | Action |
|---|---|---|
| **Display string** | text or `alt`/`aria` shown to the user | rebranded |
| **Technical identifier** | code symbol, import path, config key, error string | **left alone** — renaming breaks the app |
| **Cross-promotion** | advertises a *different* upstream product | flagged, not changed |
| **Upstream marketing** | links to upstream's launch/marketing pages | partially retargeted |

Raw hit count in `.tsx`/`.jsx` across the agent workspace: **280**. Most are
technical identifiers or belong to the `claw-app` product (BrowserOS neo), which
is not the product GalaxyOS ships.

## 1. Display strings — changed

Eight strings in `apps/app`, the UI GalaxyOS actually ships. All are pure string
substitutions; no structure, import or logic changed.

| File | Line | Before | After |
|---|---|---|---|
| `components/layout/SidebarLayout.tsx` | 77 | `BrowserOS` (sidebar header) | `GalaxyOS` |
| `components/sidebar/SidebarBranding.tsx` | 26 | `alt="BrowserOS"` | `alt="GalaxyOS"` |
| `components/sidebar/SidebarBranding.tsx` | 33 | fallback `'BrowserOS'` | `'GalaxyOS'` |
| `components/sidebar/SidebarUserFooter.tsx` | 53 | `About BrowserOS` | `About GalaxyOS` |
| `components/sidebar/SidebarUserFooter.tsx` | 93 | tooltip `About BrowserOS` | `About GalaxyOS` |
| `screens/onboarding-ai/OnboardingAiPage.tsx` | 52 | `BrowserOS runs on the provider you bring.` | `GalaxyOS runs on…` |
| `screens/newtab/personalize/Personalize.tsx` | 20 | `Help BrowserOS understand who you are` | `Help GalaxyOS…` |
| `screens/newtab/personalize/Personalize.tsx` | 69 | `Tell BrowserOS about yourself...` | `Tell GalaxyOS…` |

Plus one provider label, changed in both source and its test:

| File | Change |
|---|---|
| `components/chat/ChatProviderSelector.helpers.ts` | `'BrowserOS agent + your LLM'` → `'GalaxyOS agent + your LLM'` |
| `components/chat/ChatProviderSelector.test.tsx` | matching expectation updated |

And one starter prompt that sent the agent to upstream's repository:

| File | Change |
|---|---|
| `modules/chat/starter-prompts.ts` | `Support BrowserOS on Github` → `Support GalaxyOS on GitHub`, and `http://git.new/browseros` → the GalaxyOS repository URL |

**These changes were not executed.** There is no `node_modules` and no `bun` in
the audit environment, so the TypeScript test suite did not run. The diff is 12
changed lines, all string literals, reviewed line by line. Treat it as
unverified until a `bun test` run exists.

## 2. Technical identifiers — deliberately not changed

Renaming these would break the application or its build:

| Pattern | Count (approx.) | Why left alone |
|---|---|---|
| `getBrowserOSAdapter`, `createBrowserOSAction` | several | exported symbols; renaming requires updating every call site |
| `@/lib/browseros/*`, `modules/browseros/*` | several | import paths and directory layout |
| `'BrowserOS agent server URL is not ready'` | 4 | internal error message, not user-facing prose; changing it breaks nothing but helps nothing |
| `Capabilities.getBrowserOSVersion()` | 1 | a Chromium-exposed native function name; the C++ side defines it |
| `chrome/browser/browseros/...` resource paths | — | runtime contract between the patches and the agent; see `docs/ARCHITECTURE.md` §5 |
| extension ids `bflpfmnm…`, `adlpneom…` | — | derived from the signing key; cannot be renamed without republishing the CRX |

A rename of these is a separate, larger project and is listed as remaining work
in `docs/MIGRATION_PLAN.md` §5.

## 3. Cross-promotion — flagged, not changed

Two banners in `apps/app` advertise **upstream's other product**, not GalaxyOS:

| File | Text | Rendered at |
|---|---|---|
| `components/promo/BrowserClawPromoBanner.tsx` | "Meet BrowserOS neo — the browser for AI agents", "A new product from the BrowserOS team" | `screens/agent-command/AgentCommandHome.tsx:149`, `screens/ai-settings/BrowserOsAiPane.tsx:154` |
| `components/promo/ProductHuntBanner.tsx` | "BrowserOS neo just launched. Take a look and share your feedback." | `screens/agent-command/AgentCommandHome.tsx:149` |

**Why this was not changed.** There is no honest rebrand for these. Rewriting
them to "Meet GalaxyOS neo" would advertise a product that does not exist.
The real options are:

1. **Remove the banners** from the GalaxyOS build.
2. **Gate them behind a build-time flag** that is off for GalaxyOS and on for
   upstream, so rebasing stays clean.
3. **Keep them**, on the argument that GalaxyOS is a fork and crediting upstream
   is fair.

That is a product decision, not a mechanical one, and removing UI from code that
cannot be run here is a bigger risk than documenting it. Recommendation:
**option 2**, implemented as one `SHOW_UPSTREAM_PROMOS` constant, defaulting to
`false` in the GalaxyOS product. It is a small change and it survives rebase.

## 4. Upstream marketing — partially retargeted

`modules/chat/starter-prompts.ts` contains a demonstration prompt that sends the
agent to `https://dub.sh/browseros-launch` to "read about our vision and upvote".
It is upstream's Product Hunt launch.

Retargeted: the GitHub star prompt now points at the GalaxyOS repository.
Not retargeted: the launch/upvote prompt. There is no GalaxyOS launch page to
send it to, and inventing one would be worse than leaving a stale demo. Flagged
here so it is a conscious leftover rather than an oversight.

## 5. Not audited

| Surface | Why |
|---|---|
| A running browser window, tabs, address bar, new-tab page, settings, About | no build exists; cannot be inspected |
| Installer branding | no installer exists |
| `claw-app` (BrowserOS neo) | different product; not shipped by GalaxyOS |
| Onboarding video scenes (`packages/onboarding-video`) | rendered video assets, not live strings; would need re-render |
| The Chromium `.grd` string tables | handled by the product descriptor's `string_replacements`, not by this audit — see `docs/ARCHITECTURE.md` §2 step 5 |

## 6. How to finish this work

1. Get a Linux build (see `docs/BUILD_GUIDE.md`), launch it, and walk the seven
   surfaces in §5. Every string this audit could not see will be visible there.
2. Run `bun test` in `packages/browseros-agent` to verify the 12-line diff.
3. Decide §3 (recommendation: gate the promos off).
4. Then, and only then, replace the display-string edits with a single
   `PRODUCT_NAME` constant so future upstream edits cannot reintroduce the old
   brand. That refactor is deliberately deferred: it touches many files and
   needs a working test suite to be safe.

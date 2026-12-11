# Android architecture proposal

Status: **proposal only.** No Android application exists in this repository and
none is claimed. `docs/PLATFORM_SUPPORT.md` marks every Android row **Blocked**,
and this document explains what it would take to unblock it.

## 1. The starting position, measured

| Fact | Value |
|---|---|
| Android app in upstream BrowserOS | **none** |
| Android-related files in the repo | 2 Chromium DevTools protocol headers (`browser_handler_android.cc/.h`) that ship inside the patch set |
| Agent runtime | desktop binaries (Rust + Bun); no Android build target |
| Chromium version to match | 155.0.8059.26 |
| Patches that would need an Android port | 426 files, all targeting desktop |

So this is not "enable an Android target". It is "build a mobile browser", and
the three candidate engines lead to three genuinely different products.

## 2. The three options, compared

### Option A — Chromium for Android

Build `//chrome/android` from the same Chromium 155 checkout, apply an
Android-specific subset of the patch set, and ship a Chromium-based app.

| Dimension | Assessment |
|---|---|
| Engine parity | **Full.** Same Blink/V8 as the desktop product. |
| Feature parity with GalaxyOS desktop | Highest achievable — same engine, same agent CDP protocol in principle. |
| Build requirement | Android SDK + NDK, `target_os = "android"`, a Java/Kotlin shell, and a Chromium-for-Android build (another multi-hundred-GB checkout). Weeks of setup, hours per build. |
| Maintenance | **Highest cost.** Every one of the 426 patches that touches `chrome/browser/**` needs an Android review. Upstream does not test Android, so breakage lands silently on rebase. |
| Licensing | Chromium is BSD-3-Clause; the combined app stays AGPL-3.0 via the BrowserOS patches. Google Play additionally requires compliance with Play policy on engine updates. |
| AI integration | The agent talks CDP. Android Chromium exposes CDP over a local socket, so the existing agent protocol is reusable — but the agent runtime must be rebuilt for Android (no Bun desktop binary). |
| Mobile UI | **Must be written from scratch.** Desktop UI is React in a Chromium WebUI; Android needs native or Compose UI. No reuse. |
| Performance | Best engine performance; largest APK (~150–250 MB per ABI split). |
| Realistic first artifact | 3–6 months for one experienced Android Chromium developer. |

### Option B — GeckoView

Embed Mozilla's GeckoView as the engine and build the browser shell in Kotlin.

| Dimension | Assessment |
|---|---|
| Engine parity | **None.** Not Chromium; not Chromium 155. |
| Feature parity with desktop GalaxyOS | Low. The 426 Chromium patches do not apply. The agent's CDP client does not apply — GeckoView exposes WebExtension APIs and a different remote protocol. |
| Build requirement | Android SDK + NDK, GeckoView artifacts from Mozilla's Maven repo. **The most achievable build of the three.** |
| Maintenance | **Low.** Mozilla maintains the engine; you maintain the shell. |
| Licensing | MPL-2.0 for GeckoView — file-level copyleft, compatible with an AGPL-3.0 app but a different licence surface to explain to users. |
| AI integration | Moderate. Page text is available via WebExtensions; CDP-based automation must be rewritten against GeckoView's API. |
| Mobile UI | Written from scratch, but on a documented embedding API with reference browsers to learn from. |
| Performance | Good, generally behind Chromium on JS-heavy pages. APK ~60–90 MB. |
| Realistic first artifact | 4–8 weeks for one Android developer. |

### Option C — Android WebView (recommended first step)

A Kotlin app using `android.webkit.WebView`, with the Galaxy AI assistant
talking to the existing agent server over loopback.

| Dimension | Assessment |
|---|---|
| Engine parity | **Partial.** WebView is Chromium on most devices, but the version is the *system* WebView, not Chromium 155. It updates with the OS/Play Store, not with your app. |
| Feature parity with desktop GalaxyOS | Low on browser internals, **high on the parts users notice**: tabs, address bar, bookmarks, history, downloads, private mode, the AI sidebar. |
| Build requirement | Android SDK only. No NDK, no Chromium checkout. **Buildable on a normal CI runner.** |
| Maintenance | **Lowest.** You own a shell, not an engine. |
| Licensing | Your shell can be AGPL-3.0. WebView itself is a system component under its own terms. |
| AI integration | Good and honest: the assistant reads page text via `evaluateJavascript` and calls the agent server. No CDP pretence. |
| Mobile UI | Compose UI, designed mobile-first. This is where the effort goes. |
| Performance | Adequate. Bounded by the system WebView. APK ~15–25 MB. |
| Realistic first artifact | 2–3 weeks for one Android developer. |

## 3. Recommendation

**Ship Option C first, and describe it accurately as a WebView browser.**

Reasons, in order of weight:

1. **The project brief forbids pretending.** It says explicitly: do not wrap the
   desktop app in a WebView and call it a native browser. Option C does not do
   that — it is a real Android browser with its own UI — but it *is* WebView-based,
   and the app store listing and README must say so. That is compatible with the
   brief's intent; claiming Chromium-155 parity would not be.
2. **It is the only option with a realistic first artifact.** 2–3 weeks versus
   3–6 months. A shipped, honest WebView browser is worth more than a stalled
   Chromium port.
3. **It does not block Option A.** The Compose UI, the AI integration, the
   storage layer and the product identity are all reusable if you later move to
   Chromium for Android. Only the engine-binding layer is thrown away.
4. **Option B is a dead end for this product specifically.** GalaxyOS's value
   proposition is the inherited Chromium patch set and the CDP-based agent. Both
   are Chromium-specific. Choosing GeckoView means rebuilding the product, not
   porting it.

### If you later want Option A

The migration path from C to A is: keep the Compose UI, replace the
`WebView`-bound engine layer with a Chromium `Tab`/`ContentView` binding, keep
the assistant and storage. Budget for a Chromium-for-Android build pipeline
before starting — that pipeline is the hard part, not the app.

## 4. What Option C would actually contain

| Layer | Choice | Note |
|---|---|---|
| UI | Jetpack Compose, Material 3 | GalaxyOS tokens from `docs/BRANDING_GUIDELINES.md` §2 |
| Engine | `android.webkit.WebView` | system Chromium; version varies by device |
| Tabs | Compose + a `WebView` per tab, LRU-evicted | memory is the constraint |
| Storage | Room for history/bookmarks; EncryptedSharedPreferences for keys | mirrors the desktop "secure credential storage" rule |
| AI | HTTP to the agent server, or direct provider calls with the user's key | never ship a bundled key |
| Icons | `brand/android/ic_launcher_*.svg` | **already generated and committed** |
| Packaging | `.aab` for Play, `.apk` per ABI for sideloading | debug signing only until a real keystore exists |

### Prerequisites that do not exist yet

- An Android application ID under the `com.galaxyos` namespace.
- A Play Console account, if Play distribution is intended.
- A release keystore, stored as a CI secret.
- An agent server reachable from the phone. The desktop server binds to
  localhost, so either the phone runs its own server (needs an Android build of
  the Rust agent — a separate project) or the assistant calls providers directly.

That last point is the real open question for the AI feature on mobile. It is
why this document is a proposal and not a plan with dates.

## 5. Security requirements specific to Android

Inherited from `docs/SECURITY.md`, plus:

- **No `setJavaScriptEnabled` without a reason.** The assistant needs it to read
  page text; enable it only in the assistant's WebView context if possible.
- **Never `addJavascriptInterface` with an object that can reach credentials.**
  Prompt injection from page content reaches that bridge.
- **Certificate errors must not be bypassed** — no `onReceivedSslError` handler
  that calls `proceed()`.
- **File access off by default**: `setAllowFileAccess(false)`,
  `setAllowContentAccess(false)` unless a feature requires it.
- **`android:usesCleartextTraffic="false"`** except for a loopback agent server,
  scoped by a network security config.

## 6. What this document is not

It is not a commitment, a schedule, or a claim of partial implementation. No
Android code has been written. `docs/PLATFORM_SUPPORT.md` remains the source of
truth for status, and it says **Blocked**.

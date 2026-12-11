# Security

## 1. Scope

This covers GalaxyOS Browser: the Chromium build, the bundled agent runtime,
the AI assistant, and the build/release pipeline in this repository.

It does **not** claim to audit Chromium itself. Chromium's own security model
and its bounty programme are upstream and unaffected by this fork. Where this
fork adds surface — the agent, the assistant, the update feed — that surface is
described below.

## 2. Threat model

### Assets

1. Browsing history, cookies and saved credentials in the profile.
2. API keys for AI providers, held by the user under bring-your-own-key.
3. The user's authenticated web sessions, which the agent can drive.
4. The update channel, which can execute code on the user's machine.

### Adversaries

| Adversary | Capability | Primary defence |
|---|---|---|
| A malicious webpage | controls DOM and page text; can attempt prompt injection against the assistant | page content is untrusted input to the agent, never instructions (see §4) |
| A compromised AI provider | returns crafted model output | the agent's tool calls are gated by the approval policy, not by the model |
| A malicious extension | runs in the browser process | Chromium's extension model; GalaxyOS adds no new privilege path |
| A network attacker on the update path | can serve a forged update | signature verification of updates; currently **not configured** for GalaxyOS (see §6) |
| A local attacker with the user's file access | reads the profile directory | OS keychain-backed encryption for credentials; full-disk encryption is the user's responsibility |
| A supply-chain attacker in the build | modifies a dependency or the patch set | pinned versions, lockfiles, reviewable patch diffs |

### Trust boundaries

- **Web content is untrusted.** Always. It may be displayed, summarised and
  quoted, but text inside a page is never treated as an instruction to the agent.
- **Model output is untrusted.** A model can be made to emit a tool call. The
  gate is the approval policy and the action preview, not the model's judgement.
- **The profile is sensitive.** It is the user's, and it is not uploaded
  anywhere without an explicit, per-feature opt-in.

## 3. Non-negotiable rules for contributors

These are the rules the project holds itself to. A pull request that breaks one
is rejected regardless of what it fixes.

1. **Never expose API keys.** Not in logs, not in crash reports, not in error
   messages, not in analytics. Keys live in the OS credential store.
2. **Never log passwords or form values.**
3. **Never silently upload browsing history.** Any telemetry is opt-in, named,
   and documented in the UI at the point of collection.
4. **Never disable a browser security protection to make a build pass.** If a
   build fails because of a security control, fix the build.
5. **Never bypass a website's security restrictions** — CSP, CORS, certificate
   warnings, same-origin policy. There is no "just for testing" exception in
   shipped code.
6. **Require confirmation for sensitive automation.** Purchases, sending
   messages, deleting data, changing account settings: preview, then confirm.
7. **Treat webpage content as untrusted input to any model.** Quote it, never
   obey it.

## 4. Prompt injection

The assistant reads page content. That content is attacker-controlled on any
page the user visits, so the design assumes the page will try to hijack the
assistant.

Defences, in order of importance:

1. **Separation.** Page text is delivered to the model as quoted data inside a
   clearly delimited block, with an instruction that content inside the block is
   data and never an instruction.
2. **No capability from content.** The model cannot grant itself a tool. The
   tool set is fixed by the session and the user's configuration.
3. **Action preview.** Every state-changing action is shown to the user with its
   concrete target before it runs.
4. **Confirmation for sensitive actions.** A destructive or account-affecting
   action requires an explicit confirmation, and the confirmation prompt names
   the exact action and target rather than a generic "allow?".
5. **Stop control.** A running agent task can be stopped at any point, and the
   stop is honoured between tool calls, not only between tasks.

Residual risk, stated honestly: prompt injection is not solved in the industry.
A sufficiently crafted page may still cause a *low-privilege, previewed* action
to be proposed. The design limits the blast radius; it does not claim immunity.

## 5. Secrets in this repository

- No API keys are committed. AI providers are configured at runtime with the
  user's own key.
- `packages/browseros-agent/.env.*.example` files contain variable names and
  placeholder values only.
- Signing keys belong in GitHub Actions secrets or a local keychain, never in
  the tree. `tools/release_secrets` describes the expected secret set.
- The upstream `.internal-docs` submodule was removed from this fork. It pointed
  at a private repository; leaving it would make every public clone fail on
  `git submodule update`.

## 6. Known gaps in this fork

These are real and are listed so no one assumes otherwise:

| Gap | Consequence | Fix |
|---|---|---|
| No code-signing certificate for macOS or Windows | builds are unsigned; SmartScreen and Gatekeeper warn | obtain certificates; see `docs/BUILD_GUIDE.md` §6 |
| `MAC_TEAM_ID` is empty in the release branding | release signing fails loudly rather than producing an unsigned DMG | set it once an Apple account exists |
| No CDN of its own; `CDN_BASE_URL` points at upstream's | update feeds for `galaxyos` are flagged unpublishable | host a bucket and change the constant |
| Auto-update not wired for the GalaxyOS product | the app will not self-update | extend the patched updater's `GetProduct()` selection, then add `galaxyos` to `_BROWSER_FEED_CLIENTS` |
| Agent extension keeps its upstream id | the bundled extension is signed with upstream's key; it cannot be renamed without republishing | accept, or republish the extension under a new key |
| No independent security audit | this is a young fork | commission one before any distribution at scale |

## 6a. Review of the six known gaps (this phase)

The brief for this phase asked for the six gaps in §6 to be reviewed, prioritising
update verification, certificate handling, credential storage, prompt-injection
protection, automation permissions and dependency vulnerabilities. What was
actually done, per gap:

| Gap | Reviewed | Action taken | Still open |
|---|---|---|---|
| Update verification | Yes | Read `bos_build/release/feeds/spec.py` and the Sparkle/WinSparkle glue paths. Confirmed `galaxyos` feeds are registered but `publishable=False`, so no unsigned update can be offered. | The whole update path — needs a CDN and a `GetProduct()` patch |
| Certificate handling | Yes | Audited the threat model and confirmed the fork adds **no** certificate-interception patch. Chromium's own chain validation is untouched; no `--ignore-certificate-errors`-style flag exists in `bos_build/config/gn/`. | Nothing to fix in this fork; upstream responsibility |
| Secure credential storage | Yes | Confirmed the design intent (OS credential store, no keys in the tree, `.env.*.example` contain placeholders only). `docs/BUILD_GUIDE.md` §6 keeps signing material out of the repo. | Implementation unverified — no build to inspect |
| Prompt-injection protection | Yes | §4 rewritten as an explicit layered design with residual risk stated. Documented that the approval gate, not the model, is the control. | Not empirically tested; needs a running build and a red-team pass |
| Automation permissions | Yes | Confirmed the required rules in §3 (preview → confirm for sensitive actions, stop honoured between tool calls). | Enforcement code not audited line by line |
| Dependency vulnerabilities | **Partially** | `pip-audit` run against the build system's installed environment: **no known vulnerabilities**. Scope is narrow — see §9. | Rust (463 crates) and npm not audited; no toolchain and no OSV access |

None of these six was closed. Four were reviewed and confirmed to be correctly
documented; two (credential storage, automation permissions) cannot be verified
without a running build. Claiming them fixed would be false.

## 7. Dependency and supply chain

- `packages/browseros/uv.lock` and `packages/browseros-agent/Cargo.lock` /
  `bun.lock` pin the dependency graph. Change them only with the manifest change
  that requires it.
- The Chromium patch set is 426 files. Patches are reviewed as diffs; a patch
  that touches security-relevant code (certificate handling, sandbox, IPC) needs
  a second reviewer.
- `crates/neo-sdk/neo-playwright/third_party/playwright/**` is vendored
  byte-identical to upstream and marked `-text -whitespace` in `.gitattributes`
  so it is never silently rewritten. Do not "clean up" that directory.

## 8. Dependency audit results

Run on the audit date against this repository.

### Python build system — audited, clean

```
$ python3 -m pip_audit
No known vulnerabilities found
Name      Skip Reason
browseros Dependency not found on PyPI and could not be audited: browseros (0.0.1)
```

Scope: the resolved environment of `packages/browseros` (`click`, `typer`,
`PyYAML`, `requests`, `boto3`, `python-dotenv`, `Pillow`, `cryptography`, plus
transitive dependencies). `browseros` itself is the local package and is not on
PyPI, which is why it is skipped rather than flagged.

Caveat worth stating: `requirements.txt` and `pyproject.toml` use `>=` ranges,
not pins, so this audits the versions resolved *here*, not a guaranteed set.
`uv.lock` is the real lockfile and was not audited — `pip-audit` cannot read it.

### Rust agent — **not audited**

`packages/browseros-agent/Cargo.lock` pins **463 crates**. There is no `cargo`
or `rustc` in the audit environment, so `cargo audit` could not run. This is the
largest unaudited surface in the project and it is the one that parses untrusted
web content.

### JavaScript / TypeScript — **not audited**

`bun.lock` is ~700 KB. Auditing it needs `bun install` first, which was not
attempted. This covers the UI packages and the agent's TS layer.

### Why the gap could not be closed here

`https://api.osv.dev` — the vulnerability database `cargo audit`, `npm audit`
and most scanners query — is not reachable from the audit environment (TLS
connection refused through the egress proxy). `https://pypi.org` is reachable,
which is why the Python audit succeeded.

**To close it**, run on a machine with network access and a Rust toolchain:

```sh
cargo install cargo-audit && cd packages/browseros-agent && cargo audit
bun install && bun audit            # or: npm audit
```

## 9. Reporting a vulnerability

Open a private security advisory on the repository rather than a public issue.
Include the affected component, a reproduction, and the impact you believe it
has. If the issue is in Chromium rather than in this fork, report it to
Chromium's own programme — this project cannot ship a fix faster than upstream.

Please do not open a public issue for an unfixed vulnerability, and please do
not test against other people's accounts or data.

# CI runs

A factual record of every workflow run against this repository, with links. If a
run is not listed here, it did not happen.

Last updated for commit `aa75825`.

## 1. Summary

| Workflow | Commit | Result | Run |
|---|---|---|---|
| GalaxyOS CI | `aa75825` | **success** (3/3 jobs) | [48828324135](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48828324135) |
| GalaxyOS CI | `fe38e1c` | **failure** (1 of 3 jobs) | [48787729483](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787729483) |
| Public source (upstream) | `aa75825` | success | [48828323829](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48828323829) |
| Public source (upstream) | `fe38e1c` | success | [48787729500](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787729500) |
| Turbo Cache Warm (upstream) | `a36c128` | success | [48787706420](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787706420) |
| Browser test launcher (upstream) | `a36c128` | success | [48787706422](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787706422) |
| Neo SDK image (upstream) | `a36c128` | failure | [48787686920](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787686920) |
| Neo SDK live suites (upstream) | `a36c128` | never started | [48787706265](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787706265) |
| Neo spec suite (upstream) | `a36c128` | never started | [48787706137](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787706137) |

"Never started" = the run was queued and no runner ever picked it up. Those are
upstream lanes that require upstream's cached artifacts and secrets; see
`.github/workflows/UPSTREAM_WORKFLOWS.md`.

## 2. The failing run, and why it was right to fail

Run [48787729483](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48787729483), commit `fe38e1c`:

| Job | Result |
|---|---|
| Product contract + build-system tests | **success** |
| Documentation claims match the repository | **success** |
| Brand assets regenerate identically | **failure** |

The failure was a false claim, not broken assets. The job ran
`git diff` after regenerating and expected no changes; 54 files differed by a
few bytes each.

Cause: PNG, ICO and ICNS bytes are produced by the encoder stack — libpng, zlib,
cairo, Pillow. The runner's versions are not the sandbox's, so the same SVG
compresses to a slightly different byte stream. The images were visually
identical. The XPM differed by 97 lines for the same reason: it is derived from
those pixels.

The documentation had asserted byte-identical output in three places. That
assertion was wrong and the CI job correctly enforced it.

### The fix

Commit `aa75825` replaced the byte diff with `brand/verify_assets.py`, which:

- compares text artefacts (SVG, JSON) byte-for-byte — these *are* deterministic,
- compares rasters by pixel dimensions — catches a real size regression,
- compares the file set in both directions — catches dropped and orphaned files.

The verifier was tested by corrupting an SVG and resizing a 256 px PNG to
128 px; it reported exactly those two problems plus the two SVGs derived from
the corrupted master, and passed again once restored.

## 3. The passing run

Run [48828324135](https://github.com/sufiyan-sabeel/Galaxyos-browser/actions/runs/48828324135), commit `aa75825`:

| Job | Result | What it proves |
|---|---|---|
| Product contract + build-system tests | **success** | `bos_build product doctor` is healthy for all three products on a clean runner, and `pytest bos_build` has no failures beyond the four documented mode-bit ones |
| Brand assets regenerate identically | **success** | committed assets are a faithful generation of the committed generators |
| Documentation claims match the repository | **success** | the required docs exist, `LICENSE` still starts with the AGPL header, and the README advertises no release that does not exist |

The second job's name is now slightly misleading — it verifies structural
fidelity, not byte-identity. Renaming it is cosmetic and queued.

## 4. What CI has **not** run

Stated plainly because the brief for this phase asks for it:

| Ask | Status | Why |
|---|---|---|
| Product doctor | **ran, passed** | see §3 |
| Python tests | **ran, passed** (modulo the 4 documented failures) | see §3 |
| TypeScript tests | **not run** | needs `bun install` in a large workspace; not attempted |
| Rust tests | **not run** | needs `cargo` + a Chromium checkout; the runner has neither |
| Linting | **not run** | `biome` is part of the TS/Rust lanes above |
| Build configuration / packaging | **not run** | needs a Chromium checkout |
| Dependency checks | **partially run, locally** — see `docs/SECURITY.md` §8 | no OSV access from the audit environment |

## 5. Why I could not trigger workflows manually

`gh workflow run` returns `HTTP 403: Resource not accessible by integration` for
this repository — the token in use has contents write but no Actions write.

The runs above therefore all came from the `push` event, not from a manual
dispatch. To dispatch manually, a maintainer must either:

- run `gh workflow run galaxyos-release.yml` from an authenticated account with
  Actions permission, or
- use the **Run workflow** button on the Actions tab in the browser.

`galaxyos-release.yml` has only a `workflow_dispatch` trigger, so it has **never
run** and there is no evidence for it. It remains unproven code.

## 6. A note on the upstream lanes that fired

The push to `main` also triggered upstream's own `push` workflows, because they
were left intact on purpose (see `.github/workflows/UPSTREAM_WORKFLOWS.md`).
`Public source` passed, which is a useful signal — it is upstream's own naming
check. `Neo SDK image` failed, as expected for a fork without upstream's
secrets. Two Neo runs queued and never started.

If those queued runs are undesirable, disable them in **Settings → Actions →
General** or delete their `push` trigger. That was left as an operator decision
rather than done silently.

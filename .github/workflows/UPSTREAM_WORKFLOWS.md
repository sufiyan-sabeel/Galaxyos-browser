# Upstream workflows: what runs, and what will not

This repository carries 39 workflows from upstream BrowserOS plus 2 GalaxyOS
workflows. Most upstream workflows depend on infrastructure this fork does not
own — upstream's CDN, signing certificates, object storage and organisation
secrets. They are **kept in the tree for reference and for a future fork that
does own that infrastructure**, not because they will pass here.

## What was changed

Four upstream workflows that triggered on `push` had that trigger removed:
`release-app-onboard.yml`, `release-claw-onboard.yml`, `release-claw-server.yml`
and `release-server.yml`. They now trigger on `workflow_dispatch` and
`workflow_call` only.

These are publish lanes. On a fork they would have attempted to push artifacts
to upstream's release infrastructure on every push to `main`. Pointing a fork's
push event at another project's publishing pipeline is worth preventing
structurally rather than with a README warning. No workflow file was deleted and
no step was edited; only the `on:` trigger changed.

The build and test lanes were deliberately **left alone**. An earlier attempt
removed `push` from them too, and `ci_workflow_test.py::NeoSdkImageWorkflowTest`
caught it — `neo-sdk-image.yml` is contractually required to build and test on
every change to its inputs. The test was right and the change was narrowed
rather than the test relaxed.

## What will still fail

| Workflow | Why |
|---|---|
| `release-*.yml` | need upstream signing certs, storage credentials and CDN keys |
| `audit.yml`, `cla-check.yml`, `branch-cleaner.yml`, `rust-cache-bust.yml`, `sync-internal-docs.yml`, `top-issues.yml` | scheduled jobs that call upstream org APIs; they will fail on a schedule |
| `code-quality.yml`, `test.yml`, `bos-build-tests.yml`, `neo-*.yml` | pull_request lanes that expect upstream's cached Chromium/Rust artifacts |
| `claude.yml`, `cla-trigger.yml`, `pr-title.yml` | bot workflows keyed to upstream's app installations |

To stop the scheduled noise, disable them in **Settings → Actions → General** or
delete the `schedule:` trigger in the file you no longer want. That is a
deliberate operator decision, not something this repository should do silently.

## What does run

| Workflow | Trigger | What it proves |
|---|---|---|
| `galaxyos-ci.yml` | push, pull_request, manual | the `galaxyos` product descriptor is valid, the build-system test suite has no *new* failures, brand assets regenerate byte-identically, every icon copy source resolves, and the docs set exists |
| `galaxyos-release.yml` | manual | real artifacts, or an honest failure. It checks free disk before starting and refuses to publish a stub |

## Running an upstream lane anyway

Once you have the credentials, `workflow_dispatch` is still available:

```sh
gh workflow run release-linux.yml -f product=galaxyos
```

Check that lane's inputs before running it — the input names differ per lane and
are declared in each file's `workflow_dispatch.inputs` block.

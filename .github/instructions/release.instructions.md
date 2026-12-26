---
applyTo: 'python/pyproject.toml,rust/Cargo.toml,docs/release-notes.md,docs/qm-release-notes.md,.github/workflows/py-release.yml,.github/workflows/release.yml,Makefile'
---

# Release Instructions

The python package and the rust crates are released on their own, each with its tags.
Only the command lines have a GitHub Release, because it is where they are installed
from. The python package is released on PyPI only.

## The python package

Releases are driven by `py-v*` git tags. Pushing a tag triggers
`.github/workflows/py-release.yml`, which checks that `docs/release-notes.md` has a
`## vX.Y.Z` section for the version, runs lint and the test suite, then publishes
the package to PyPI (`make py-publish`). It creates no GitHub Release: the release
notes are kept in `docs/release-notes.md`, which the documentation site publishes.

### Cutting a release

1. Bump `version` in `python/pyproject.toml`. That is the single source of truth —
   `metablock.__version__` is read from the installed package metadata with
   `importlib.metadata.version`, so there is nothing else to edit.
2. Add a `## vX.Y.Z` section at the top of `docs/release-notes.md` with the
   notes for the release. The header text is matched verbatim by the
   workflow, so it must be `## vX.Y.Z` exactly (no trailing dash, no title
   after the version). The `py-release` workflow fails before publishing if this
   section is missing.
3. Open a pull request to `main` and merge it once the `py-build` workflow passes.
4. From `main`, run `make py-release` — it reads the version from
   `python/pyproject.toml`, asks for confirmation, then creates an annotated
   `py-vX.Y.Z` tag and pushes it. The `py-release` workflow takes it from there.

Do not publish to PyPI manually, and do not revive the old
`head_commit.message == 'release'` flow — the tag-triggered workflow is the
only supported path.

Note that the test suite runs against the **live** metablock API, so a release
signs in with the identity of the `ci` environment, which an app of the
`quantmind` organization must have, and will fail if the API is down or
has drifted from the client.

## qm and the rust crates

`qm` and the crates have one version, in `rust/Cargo.toml`. Pushing a `v*` tag
triggers `.github/workflows/release.yml`, which builds `qm` for each platform and
creates the GitHub Release with the programs, their checksums and the install scripts.

1. Bump `version` in `rust/Cargo.toml`, with the version of the `metablock` and
   `quantmind` dependencies, and run `cargo check` in `rust/` to update `Cargo.lock`.
2. Add a `## vX.Y.Z` section at the top of `docs/qm-release-notes.md`.
3. Open a pull request to `main` and merge it once the `build` workflow passes, which
   builds `qm` for each platform too.
4. From `main`, run `make rs-release`.

The version is always three numbers, `qm update` compares them. The latest GitHub
Release has to be one of `qm`, because the install scripts and `qm update` download it,
so no other workflow creates one.

The crates are not published to crates.io yet, and `qm` does not need them there.
`make rs-publish` publishes `metablock` and `quantmind` when we decide to, after a
`cargo login`. `quantmind-cli` is never published there: `qm` is installed with the
scripts of the GitHub Release.

## Release-notes conventions

The `## vX.Y.Z` section in `docs/release-notes.md` is the only record of what changed
in a python release, so it must follow these conventions:

- Open with a one-paragraph summary describing the theme of the release. If
  the release contains breaking changes, point readers to the **Breaking
  changes** section in that paragraph.
- Group entries under H3 subsections in this order: `### Breaking changes`,
  `### New features`, `### Improvements and fixes`,
  `### Documentation and assets`. Omit any subsection that has no entries.
- Every PR reference must be a markdown link of the form
  `[#NN](https://github.com/quantmind/quantmind-clients/pull/NN)` — never a bare
  `(#NN)`. GitHub's auto-linking only works in some contexts, and the explicit
  URL works everywhere. When one entry references multiple PRs, list them
  comma-separated inside one set of parentheses, each as its own link.
- Build the PR list by running `git log py-vPREV..HEAD --oneline` against the
  previous release tag and following each squashed-merge commit back to its
  PR. Cross-check with `gh pr list --state merged --base main` for any PRs
  merged since the previous tag.
- End the section with a
  `[Full changelog](https://github.com/quantmind/quantmind-clients/compare/py-vPREV...py-vX.Y.Z)`
  link comparing the new tag against the previous one.

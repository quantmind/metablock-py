# AGENTS.md

Guidance for AI coding agents. The same conventions apply to human contributors.

## Using metablock in another project

If you are writing code that uses the client rather than changing it, read the
documentation first, it is published in agent friendly form:

- <https://py.metablock.io/ai-agents/index.md>, the patterns of the client and the common mistakes
- <https://py.metablock.io/llms.txt>, an index of every page
- <https://py.metablock.io/llms-full.txt>, the whole documentation in one file

The package ships `py.typed`, so a type checker resolves every signature.

## Working in this repository

Set up and check your work with the make targets, run `make help` for the full
list:

```bash
make py-install   # install everything with uv
make py-lint      # black, ruff and mypy, with fixes applied
make py-test      # pytest with coverage, against the live API
make docs      # build the documentation in strict mode
make py-models    # download the API spec and regenerate python/metablock/schema.py
```

Layout:

- `python/metablock/` the package, with one module per group of managers
- `python/metablock/schema.py` the models, generated from `specs/metablock.json`
- `python/metablock/cli.py` the `metablock` command line
- `python/tests/` the test suite
- `rust/` the rust crates, generated from `specs/` by `codegen/` with `make rs-generate`
- `docs/` the mkdocs site, `docs/reference/` is generated from docstrings by mkdocstrings

## Conventions

Read the instruction files before making changes, they are the authority:

- [.github/instructions/code.instructions.md](.github/instructions/code.instructions.md), tooling, layout and code conventions
- [.github/instructions/git.instructions.md](.github/instructions/git.instructions.md), branches and pull requests
- [.github/instructions/update.instructions.md](.github/instructions/update.instructions.md), updating the client from the API spec
- [.github/instructions/makefile.instructions.md](.github/instructions/makefile.instructions.md), makefile conventions
- [.github/instructions/rust.instructions.md](.github/instructions/rust.instructions.md), the rust clients and their generator
- [.github/instructions/release.instructions.md](.github/instructions/release.instructions.md), how releases are cut

The points most often missed:

- Never edit `python/metablock/schema.py` or `specs/metablock.json` by hand, run
  `make py-models`.
- The transport is `httpx2`, not `httpx`. It is not a typo.
- Managers hold the behaviour and models hold the data. Never subclass a model
  to add a method, and never add a re-export to `python/metablock/__init__.py`.
- The organization is sent in the `x-metablock-org-id` header, never in the
  path.
- The tests call the live API and need `METABLOCK_API_TOKEN`, or the identity of
  the job in GitHub Actions. A test only
  reads: never write one that creates, updates or deletes anything.
- A new documentation page gets a line in the `nav` and in the `llmstxt`
  sections of `mkdocs.yml`, otherwise it is missing from `llms.txt`.
- Work on a branch and open a pull request, never commit or push to `main`.
- Never commit or push unless the developer explicitly asks.

## Before you finish

- `make py-lint` and `make py-test` pass.
- `make docs` passes if you touched `docs/`, `mkdocs.yml` or any docstring.
- A change worth mentioning has an entry in the `## Unreleased` section of
  `docs/release-notes.md`.

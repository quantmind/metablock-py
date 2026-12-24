# Quantmind Clients

[![Build](https://github.com/quantmind/quantmind-clients/actions/workflows/build.yml/badge.svg)](https://github.com/quantmind/quantmind-clients/actions/workflows/build.yml)

The clients of the [Metablock API](https://api.metablock.io/v1/docs) and of the
[Quantmind API](https://api.quantmind.com/v1/docs), written for the OpenAPI specs
the APIs publish.

| Client | Folder | Install |
|---|---|---|
| Metablock for Python, with the `metablock` command line | [python](./python/readme.md) | `pip install metablock` |
| Metablock for Rust | [rust/crates/metablock](./rust/crates/metablock/readme.md) | not published yet |
| Quantmind for Rust | [rust/crates/quantmind](./rust/crates/quantmind/readme.md) | not published yet |
| `qm`, the Quantmind command line | [rust/crates/quantmind-cli](./rust/crates/quantmind-cli/readme.md) | not published yet |

The documentation is at <https://py.metablock.io/>.

## Layout

- `python/` the `metablock` Python package and its tests
- `rust/` the Rust crates, `quantmind` builds on `metablock`
- `codegen/` generates the Rust crates from the specs
- `specs/` the OpenAPI specs the clients are written for
- `docs/` the documentation site

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
`make py-install`. The make targets of the Python client start with `py-`,
those of the Rust crates with `rs-`, and `make help` lists them all.

The `schema` workflow downloads the spec every day and, when it changed, opens a
pull request that updates the client.

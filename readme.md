# Quantmind Clients

[![Build](https://github.com/quantmind/quantmind-clients/actions/workflows/build.yml/badge.svg)](https://github.com/quantmind/quantmind-clients/actions/workflows/build.yml)

The clients of the [Metablock API](https://api.metablock.io/v1/docs), written for
the OpenAPI spec the API publishes.

| Client | Folder | Install |
|---|---|---|
| Metablock for Python, with the `metablock` command line | [python](./python/readme.md) | `pip install metablock` |

The documentation is at <https://py.metablock.io/>.

## Layout

- `python/` the `metablock` Python package and its tests
- `specs/` the OpenAPI specs the clients are written for
- `docs/` the documentation site

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
`make py-install`. The make targets of the Python client start with `py-`, and
`make help` lists them all.

The `schema` workflow downloads the spec every day and, when it changed, opens a
pull request that updates the client.

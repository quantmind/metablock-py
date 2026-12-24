# Metablock Python Client

[Metablock](https://metablock.io) is a cloud platform for hosting web
applications and running containerised services. Organizations, spaces, blocks,
servers and deployments are all managed through the
[Metablock API](https://api.metablock.io/v1/docs), a REST API described by an
OpenAPI specification.

`metablock` is the asynchronous Python client for that API. Each resource has a
manager on the client, such as `cli.spaces` or `cli.servers`, with one method
per API operation, and every response comes back as a typed Pydantic model
generated from the specification, so payloads are validated and your editor can
complete their fields. The package also provides a `metablock` command line
tool, most often used in CI pipelines to ship a block or deploy a new release of
an application.

This guide covers installing the client and using it from Python and the
command line. For the platform itself, including how spaces, blocks and servers
fit together, see the [Metablock documentation](https://docs.metablock.io).

There are also [Rust clients](rust.md) for the Metablock and Quantmind APIs, and
[`qm`](qm.md), a command line for the Quantmind API.

## Installation

```bash
pip install metablock
```

The command line needs the `cli` extra:

```bash
pip install metablock[cli]
```

## Usage

The client is asynchronous. It reads the API token from the
`METABLOCK_API_TOKEN` environment variable when `auth_key` is not given. In a
GitHub Actions job with the `id-token: write` permission no token is needed: the
client signs in as the app which has the job as an identity.

```python
from metablock import Metablock

async with Metablock(auth_key="your-token") as cli:
    spaces = await cli.spaces.get_list()
```

Every group of endpoints of the API is a manager of the
[client](reference/client.md), such as `cli.spaces` or `cli.servers`. The
methods of the managers return the [models](reference/models.md) of the API.

The [command line](reference/cli.md) applies block manifests, ships HTML blocks
and deploys applications.

## AI agents

The documentation is published in a form coding agents can read directly,
following the [llms.txt](https://llmstxt.org/) convention:

- [Use with AI agents](ai-agents.md): the patterns of the client, the mistakes
  that are easy to make and how to point an agent at this documentation

- [llms.txt](https://py.metablock.io/llms.txt): an index of every page, each
  with a one-line description
- [llms-full.txt](https://py.metablock.io/llms-full.txt): the whole
  documentation in a single file

Any page is also available as markdown by appending `index.md` to its URL.

# metablock

`metablock` is the Python client and the command line for the
[Metablock API](https://api.metablock.io/v1/docs).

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
`METABLOCK_API_TOKEN` environment variable when `auth_key` is not given.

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

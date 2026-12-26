# A Python Client for Metablock API

[![PyPI version](https://badge.fury.io/py/metablock.svg)](https://badge.fury.io/py/metablock)
[![Python versions](https://img.shields.io/pypi/pyversions/metablock.svg)](https://pypi.org/project/metablock)
[![Build](https://github.com/quantmind/quantmind-clients/actions/workflows/py-build.yml/badge.svg)](https://github.com/quantmind/quantmind-clients/actions/workflows/py-build.yml)
[![codecov](https://codecov.io/gh/quantmind/quantmind-clients/branch/main/graph/badge.svg?token=EAdSVpD0Af)](https://codecov.io/gh/quantmind/quantmind-clients)

This is an asynchronous python client for [metablock API](https://api.metablock.io/v1/docs).

The reference of the client and of the command line is at
<https://py.metablock.io/>.

## Installation

This is a simple python package you can install via pip:

```
pip install metablock
```

## Usage

Create the client

```python
from metablock import Metablock

cli = Metablock()

# get the user associated with the API token
user = await cli.user.get()
```

For the authentication token, you can use the `METABLOCK_API_TOKEN` environment variable,
alternatively, you can pass it to the client constructor:

```python
cli = Metablock(auth_key="your-token")
```

In a GitHub Actions job with the `id-token: write` permission no token is needed:
the client signs in as the app which has the job as an identity.

Most endpoints act within an organization, which is selected by the
`x-metablock-org-id` header rather than by the URL. Set it via the
`METABLOCK_ORG_ID` environment variable or pass it to the constructor:

```python
cli = Metablock(auth_key="your-token", org_id="your-org-id")
```

### Resource managers

The client exposes a manager per resource. Managers hold the behaviour and
return plain data models, which are generated from the API's OpenAPI spec and
live in `metablock.schema`:

```python
# spaces, blocks and extensions are scoped to the org set on the client
spaces = await cli.spaces.get_list()
space = await cli.spaces.get("my-space")
blocks = await cli.spaces.blocks(space.id)

block = await cli.blocks.get(block_id)
await cli.blocks.ship(block.id, "path/to/bundle.zip", env="prod")

extensions = await cli.org_extensions.get_list()
org = await cli.orgs.get("my-org")
members = await cli.orgs.members(org.id)

# servers and the applications running on them
servers = await cli.servers.get_list()
apps = await cli.servers.apps(servers[0].id)
logs = await cli.apps.logs(apps[0].id, limit=50)
```

The client exposes these managers: `cli.spaces`, `cli.blocks`, `cli.orgs`,
`cli.extensions`, `cli.org_extensions`, `cli.user`, `cli.servers`, `cli.apps`,
`cli.deployments`, `cli.peerings`, `cli.file_systems`, `cli.instance_types`,
`cli.dashboards`, `cli.ai`, `cli.accounts`, `cli.providers`, `cli.countries`,
`cli.photos` and `cli.identity`.

The managers follow the API spec committed as `specs/metablock.json`. The `schema`
workflow downloads the spec every day and, when it changed, opens a pull
request that updates the models and the managers.

## Command line

You can also use the client from the command line, to do so, install the package with the `cli` extra:

```bash
pip install metablock[cli]
```

Then you can use the `metablock` command:

```bash
metablock --help
```

### Deploy an application

`metablock deploy` deploys a tag of an application to a server, from the
manifest of the application:

```bash
metablock deploy web.yaml --server my-server --tag 1.2.0
```

The manifest is a YAML file with the fields of the application. The application
is named after the file, so `web.yaml` is the application `web`:

```yaml
image: ghcr.io/my-org/web
cpu: 0.5
memory: 512
port: 8080
env:
  RELEASE: "{{ tag }}"
```

The manifest is a template: `{{ server }}`, `{{ app }}` and `{{ tag }}` are
replaced with the server, the name of the application and the tag.

- When the server does not have the application, the command creates it with
  the tag.
- When the server has it, the command updates the fields which differ from the
  manifest, then deploys the tag when it is not the one running.
- `--dry-run` prints the manifest and deploys nothing.

`--server` and `--tag` default to the `METABLOCK_SERVER` and `METABLOCK_TAG`
environment variables.

#### Secrets

The secrets of an application are given in a file of their own, encrypted with
[sops](https://github.com/getsops/sops), and passed with `--secrets`:

```bash
metablock deploy web.yaml --server my-server --tag 1.2.0 --secrets web.secrets.yaml
```

The file has the secrets under a `secrets` key, by name:

```yaml
secrets:
  DATABASE_URL: postgres://user:password@host/db
  API_KEY: a-key
```

The command decrypts the file with the `sops` command, which has to be
installed and able to use the key the file is encrypted with.

- The command sends the secrets when the application is created and whenever
  the file changed since the last deployment. It keeps the hash of the
  encrypted file in the `METABLOCK_SECRETS_HASH` environment variable of the
  application to tell.
- A secret of the application which is no longer in the file is removed.
- Without `--secrets` the command leaves the secrets of the application as
  they are.

## AI agents

The documentation is published in a form coding agents can read directly,
following the [llms.txt](https://llmstxt.org/) convention:

- [Use with AI agents](https://py.metablock.io/ai-agents/): the patterns of the
  client, the mistakes that are easy to make and how to point an agent at the
  documentation.
- [llms.txt](https://py.metablock.io/llms.txt): an index of every page, each
  with a one-line description, so an agent can fetch only what it needs.
- [llms-full.txt](https://py.metablock.io/llms-full.txt): the whole
  documentation in a single file, API reference included.

Every page is also served as markdown, by appending `index.md` to its URL.

[Metablock](https://metablock.io) is the platform the API belongs to, and its
documentation is at [docs.metablock.io](https://docs.metablock.io).

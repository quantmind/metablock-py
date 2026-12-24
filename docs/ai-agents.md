# Use with AI agents

Coding agents write a lot of the code that calls the Metablock API, so this
documentation is published in a form they can read directly, following the
[llms.txt](https://llmstxt.org/) convention. This page is about pointing your
agent at it, and it doubles as the short brief an agent should read first.

## What is published

| Resource | Size | When to use it |
|---|---|---|
| [this page](https://py.metablock.io/ai-agents/index.md) | ~1.7k tokens | Always. The patterns of the client and the mistakes that are easy to make |
| [llms.txt](https://py.metablock.io/llms.txt) | ~0.6k tokens | The index. Every page with a one-line description, to pick the one that matters |
| any page, with `index.md` appended to its URL | under 1.5k tokens, ~21k for the models | The manager or the command at hand |
| [llms-full.txt](https://py.metablock.io/llms-full.txt) | ~32k tokens | A broad sweep, or one-shot ingestion into a vector store |

The package also ships `py.typed`, so a type checker resolves every signature,
which is the cheapest context an agent can have.

## What an agent needs to know

The client is asynchronous and every call is awaited. Use it as a context
manager so the HTTP session is closed:

```python
from metablock import Metablock, MetablockResponseError

async with Metablock() as cli:
    space = await cli.spaces.get("my-space")
    blocks = await cli.spaces.blocks(space.id)
    try:
        await cli.blocks.get("not-a-block")
    except MetablockResponseError as exc:
        print(exc.status, exc.message)
```

The settings come from the environment, or from the constructor:

| Environment variable | Argument | Purpose |
|---|---|---|
| `METABLOCK_API_TOKEN` | `auth_key` | The API token, sent as the `x-metablock-api-key` header. Not needed in a GitHub Actions job with the `id-token: write` permission, which signs in with its identity |
| `METABLOCK_ORG_ID` | `org_id` | The organization the requests act within, sent as the `x-metablock-org-id` header |
| `METABLOCK_URL` | `url` | The API root, `https://api.metablock.io/v1` by default |

The rules of the client:

- Every group of endpoints is a manager on the [client](reference/client.md),
  such as `cli.spaces`, `cli.blocks`, `cli.servers` or `cli.apps`. There is one
  method for each operation of the API.
- The methods return the pydantic [models](reference/models.md) of the API,
  which are plain data. Import them from `metablock.schema`.
- A method of a nested resource takes the identifier of the parent as its first
  argument, as in `cli.spaces.blocks(space.id)`.
- Query parameters are keyword arguments, and the ones left as `None` are not
  sent.
- A response with a status of 400 or more raises `MetablockResponseError`, with
  the status in `status` and the body of the response in `message`.

The mistakes that are easy to make:

- **Leaving the organization out.** Most endpoints need it and answer `422`
  without it. Set `METABLOCK_ORG_ID` or pass `org_id`.
- **Putting the organization in the path.** Spaces are `cli.spaces`, not
  something under an organization. The organization travels in the header.
- **Calling a method without `await`**, or from synchronous code. Wrap the
  calls in a coroutine and run it with `asyncio.run`.
- **Importing a model from `metablock`.** The package root exports only
  `Metablock`, `MetablockError` and `MetablockResponseError`.
- **Looking for methods on a model.** `space.blocks()` does not exist, the
  behaviour is on the managers: `cli.spaces.blocks(space.id)`.
- **Passing an `httpx` session.** The transport is `httpx2`, so a `session`
  given to the constructor is an `httpx2.AsyncClient`.

The [command line](reference/cli.md) needs the `cli` extra,
`pip install metablock[cli]`. It has three commands: `metablock apply` for
block manifests, `metablock ship` for HTML blocks and `metablock deploy` for
applications.

## Pointing your agent at it

Put this in the instructions file your agent reads, `AGENTS.md`, `CLAUDE.md`,
`.cursor/rules` or the equivalent, and adjust the last section to your project:

```markdown
## Metablock API (metablock-py)

This project uses [metablock](https://py.metablock.io/), the Python client of
the Metablock API.

Before writing or changing code that calls the API, read
<https://py.metablock.io/ai-agents/index.md>. It is short and covers the
patterns of the client and the mistakes that are easy to make.

For more detail:
- <https://py.metablock.io/llms.txt> indexes every page, fetch the one you need
- any page is available as markdown by appending `index.md` to its URL, for example
  <https://py.metablock.io/reference/spaces/index.md>
- <https://py.metablock.io/llms-full.txt> is the entire documentation in one
  file, use it only when you need a broad sweep

In this project:
- the client is created in `myapp/metablock.py` and shared by the application
- `METABLOCK_API_TOKEN` and `METABLOCK_ORG_ID` come from the environment
- applications are deployed by CI with `metablock deploy`, from the manifests
  in `deploy/`
```

That last section is the part that pays off. The documentation cannot know
which organization your project acts within or where its manifests live, and
those are exactly the things an agent will otherwise guess wrong.

## Prefer this page to the full dump

Feeding `llms-full.txt` into every session is the tempting mistake. Most of it
is the reference of the models, which is unrelated to the task at hand and
crowds out your own code. The cheaper path is this page for the patterns, then
[llms.txt](https://py.metablock.io/llms.txt) to fetch the single page of the
manager that came up.

## Agents without web access

When the agent cannot fetch URLs, vendor a copy into your repository and point
the instructions at the local path:

```bash
curl -o docs/vendor/metablock-py.md https://py.metablock.io/ai-agents/index.md
```

Refresh it when you upgrade the package.

## The platform

This site documents the Python client only. [Metablock](https://metablock.io)
is the platform, its documentation is at
[docs.metablock.io](https://docs.metablock.io), and the reference of the API
itself is at [api.metablock.io](https://api.metablock.io/v1/docs).

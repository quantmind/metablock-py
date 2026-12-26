# Release notes

## Unreleased

### Breaking changes

- Blocks no longer have an upstream: the `Block`, `BlockCreate` and
  `BlockUpdate` models drop `upstream`, and `Block` and `BlockEntry` drop
  `service_id`, as the API spec did. Every route now has its own upstream:
  `upstream` of the `Route` and `RouteDetails` models is required.
- The `plugins` of the `Route` and `RouteDetails` models are models rather than
  dictionaries, such as `RedirectPlugin`: read a plugin with
  `route.plugins[0].root`.
- `user.permissions` returns `MetablockPermission` values, the permissions of the
  whole API. The `OrgPermission` model is removed, and the role models
  `OrgRoleNamedPermissionsOrgPermission`, `RoleNamedPermissionsOrgPermission` and
  `UpdateRoleNamedPermissionsOrgPermission` now end with `MetablockPermission`.

### New features

- The client and the command line sign in with the identity of a GitHub Actions
  job, when there is no API token and the job has the `id-token: write`
  permission.
- Organizations: the apps of an organization and their identities (`apps`,
  `create_app`, `get_app`, `delete_app`, `app_identities`, `create_app_identity`,
  `delete_app_identity`), and `create_app_token` to run an app on your own machine.
- Servers: `metrics`.
- Spaces: `verification`, the `TXT` record which proves that the organization
  controls the domain of a space, and `verify_domain`, to verify the domain once the
  record is published. The `Space` model has a `domain_status`: a space whose
  domain is `pending` cannot have blocks or DNS records.
- The `SpaceNameServers` model has the `zone` which holds the records of the space.
- User: `approve_login`, to approve a command line login.
- New `cli.identity` manager, with `exchange_token` and `exchange_login_code`.

### Improvements and fixes

- `user.get_invite` reads the invitation from `/invites/{token}`, where the API moved
  it.
- `metablock apply` sets an `upstream` given at the top of a block manifest on
  the routes of the block which set none, so existing manifests keep working.

## v3.0.0

The client now covers every operation of the API spec, with new managers for
servers, applications, file systems, dashboards, AI agents and provider
accounts. A few methods that no longer match the spec were changed or removed;
see **Breaking changes** below.

### Breaking changes

- Python 3.12 is the minimum supported version: Python 3.11 is no longer
  supported. The build workflow tests Python 3.12 to 3.15.
- `cli.blocks.add_route()` and `cli.blocks.update_route()` were removed: the
  `/blocks/{block_id}/routes` endpoints are not in the API spec. Set routes with
  `cli.blocks.update(block_id, routes=[...])`. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- `cli.user.delete()` was removed: `DELETE /user` is not in the API spec. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- `cli.spaces.blocks()` returns `BlockEntry` models, as the spec gives for the
  listing, rather than `Block`; the entries carry no `upstream` or `routes`,
  so fetch the block with `cli.blocks.get()` for those. ([#32](https://github.com/quantmind/metablock-py/pull/32), [#37](https://github.com/quantmind/metablock-py/pull/37))
- The `Block` model no longer has the `internal` field, and the `RouteDetails`
  model no longer has `created_at` and `updated_at`: the API spec dropped them. ([#37](https://github.com/quantmind/metablock-py/pull/37))
- `service_id` of the `Block` and `BlockEntry` models is optional and can be
  `None`, as the API spec now allows. ([#37](https://github.com/quantmind/metablock-py/pull/37))
- `cli.blocks.ship()` returns the created `Deployment` model instead of a `dict`. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- `cli.orgs.create_role()` returns the created role model instead of a `dict`. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- The `Server` model, and the bodies of `cli.servers.create()` and
  `cli.servers.update()`, replace `size` with `size_min`, the number of
  instances the server always runs, and `size_max`, the number it can scale up
  to when an application does not fit on the running ones. ([#34](https://github.com/quantmind/metablock-py/pull/34))

### New features

- `cli.servers.instances()` lists the instances of a server newest first,
  including the ones the server no longer runs: the `ServerInstance` model has
  the new `terminated` timestamp, and the `launch_cause` and `terminate_cause`
  AWS gave for launching and terminating the instance. ([#35](https://github.com/quantmind/metablock-py/pull/35))
- The `Route` and `RouteDetails` models have the new optional `upstream`, the
  URL of the service receiving the requests of the route when it is not the
  upstream of the block. Set it in the `routes` passed to
  `cli.blocks.update()` so one block serves paths answered by different
  services. ([#36](https://github.com/quantmind/metablock-py/pull/36))
- New `metablock deploy` command: deploys a tag of an application to a server
  from a YAML manifest, creating the application when the server does not have
  it. Its `--secrets` option takes the secrets of the application from a file
  encrypted with sops. ([#33](https://github.com/quantmind/metablock-py/pull/33))
- New managers: `cli.servers`, `cli.apps`, `cli.deployments`, `cli.peerings`,
  `cli.file_systems`, `cli.instance_types`, `cli.dashboards`, `cli.ai`,
  `cli.accounts`, `cli.providers`, `cli.countries` and `cli.photos`. ([#31](https://github.com/quantmind/metablock-py/pull/31), [#32](https://github.com/quantmind/metablock-py/pull/32))
- Spaces: DNS records (`records`, `create_record`, `update_record`,
  `delete_record`), `delete_extension` and `extension_blocks`. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- Blocks: `extensions`, `update_extension` and `delete_extension`. ([#32](https://github.com/quantmind/metablock-py/pull/32))
- Organizations: `members`, `upload_logo`, and invitations (`invites`,
  `create_invite`, `delete_invite`). ([#32](https://github.com/quantmind/metablock-py/pull/32))
- User: `permissions`, `sessions`, `delete_session`, and invitations
  (`invites`, `get_invite`, `accept_invite`, `decline_invite`). ([#32](https://github.com/quantmind/metablock-py/pull/32))
- Organization extensions: `get` and `spaces`. ([#32](https://github.com/quantmind/metablock-py/pull/32))

### Improvements and fixes

- `cli.extensions.get_list()` accepts the `name`, `search` and `limit` filters,
  and `cli.blocks.deployments()` accepts `name` and `search`. ([#32](https://github.com/quantmind/metablock-py/pull/32))

### Documentation and assets

- The documentation publishes [llms.txt](https://py.metablock.io/llms.txt) and
  [llms-full.txt](https://py.metablock.io/llms-full.txt) for coding agents, with
  a [page](https://py.metablock.io/ai-agents/) on using the client with them and
  an `AGENTS.md` in the repository, and
  its home page links to [metablock.io](https://metablock.io) and
  [docs.metablock.io](https://docs.metablock.io).

[Full changelog](https://github.com/quantmind/quantmind-clients/compare/py-v2.0.1...py-v3.0.0)

## v2.0.1

The `ship` command takes a `--timeout` option, defaulting to `METABLOCK_API_TIMEOUT` (60 seconds), replacing the hardcoded 10 second upload timeout.

The package now publishes trove classifiers, including the supported Python versions, so the PyPI Python versions badge renders again.

[Full changelog](https://github.com/quantmind/quantmind-clients/compare/py-v2.0.0...py-v2.0.1)

## v2.0.0

A ground-up rework of the client. Data models are now generated from the API's
OpenAPI spec instead of being maintained by hand, and behaviour has moved out of
the models into manager classes, so a model is plain data and never holds a
reference to the client. The API itself also changed: the organization is now
selected by a header rather than by the URL. Almost every call site changes —
see **Breaking changes** below before upgrading.

### Breaking changes

- Models are generated from the OpenAPI spec into `metablock.schema` and are
  plain pydantic models. The `MetablockComponent` / `MetablockEntity` classes and
  their `root` / `root_path` fields are gone, so entities no longer chain:
  `space.blocks.get_list()` becomes `cli.spaces.blocks(space.id)`, and
  `block.ship(...)` becomes `cli.blocks.ship(block.id, ...)`.
- Behaviour lives in manager dataclasses reachable from the client: `cli.spaces`,
  `cli.blocks`, `cli.orgs`, `cli.extensions`, `cli.org_extensions`, `cli.user`.
- `cli.get_user()` / `cli.update_user()` / `cli.delete_user()` are replaced by
  `cli.user.get()` / `cli.user.update()` / `cli.user.delete()`.
- Spaces are no longer scoped by URL: `GET /orgs/{org}/spaces` became
  `GET /spaces`, so `org.spaces.get_list()` becomes `cli.spaces.get_list()`.
- Organization extensions moved to the sibling path `/orgs-extensions` and are
  managed through `cli.org_extensions`.
- Most endpoints now require an `x-metablock-org-id` header naming the
  organization the request acts within. Set it with `Metablock(org_id=...)`, the
  `METABLOCK_ORG_ID` environment variable, or `--org` on the CLI. Requests that
  need it fail with a `422` when it is missing.
- `metablock/__init__.py` exports only `Metablock`, `MetablockError` and
  `MetablockResponseError`. Import models from `metablock.schema` and managers
  from their own modules.
- The transport is now `httpx2` rather than `httpx`.
- Endpoints that no longer exist on the API were removed: `Domains.check()`,
  `Org.add_info()`, `User.get_permissions()`, `User.check_password()`, the
  `Orgs.get_list()` listing, and the empty organization members and roles stubs.
  Roles are now implemented against the real `/orgs/{org}/roles` endpoints.

### New features

- `metablock.schema` covers the whole documented API surface, including
  resources the client did not previously model such as servers, dashboards,
  peerings and API tokens.
- `make models` regenerates the models from the live spec via `.dev/models`.
- New organization operations: `cli.orgs.update()` and the full role set
  (`roles`, `get_role`, `create_role`, `update_role`, `delete_role`).
- `cli.org_extensions.get_list()` supports `name`, `search`, `limit` and
  `cursor` filters, and `cli.spaces.get_list()` / `cli.spaces.create()` operate
  on the organization selected by the client.
- User API tokens are exposed through `cli.user.tokens()`, `create_token()` and
  `delete_token()`.
- The CLI takes a `--org` option on both `apply` and `ship`.

### Improvements and fixes

- Added coverage for certificate retrieval, block deployments, space
  nameservers, organization roles and user API tokens, which the client
  exposed but never exercised.
- Fixed the `422` failures caused by the missing organization header.
- Packaging moved from poetry to uv with the hatchling build backend;
  `uv.lock` replaces `poetry.lock` and the dev dependencies moved to a PEP 735
  dependency group so they are no longer published.
- `black` is pinned to `target-version = py311` so formatting is identical
  across the whole supported Python range instead of varying with the
  interpreter running it.
- `make publish` clears `dist/` before building, so a stale artefact from an
  earlier version can no longer be uploaded.
- Releases are now driven by `v*` tags through `.github/workflows/release.yml`
  and `make release`, replacing the `release` commit-message trigger.

### Documentation and assets

- The readme documents the manager API and the organization header.
- Repository guidance moved to `.github/instructions/`, with `CLAUDE.md`
  referencing it.

[Full changelog](https://github.com/quantmind/quantmind-clients/compare/py-v1.2.0...py-v2.0.0)

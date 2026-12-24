---
name: metablock-py update instructions
applyTo: "**"
description: How the client is brought in step with the metablock API spec - one manager method per operation, read-only tests and release notes.
---

# Updating the Client From the Spec

`specs/metablock.json` is the OpenAPI spec of the metablock API, committed in the
repo.
The client covers every operation of that spec: each operation has one method
on a manager. The `schema` workflow downloads the spec every day, and when it
changed an agent applies these instructions and the workflow opens a pull
request.

The rules in [code.instructions.md](./code.instructions.md) apply to all the
code written here.

## What Changed

- `make py-models` downloads the spec to `specs/metablock.json` and regenerates
  `python/metablock/schema.py` from it. Never edit either file by hand.
- `git diff specs/metablock.json` shows the operations that were added, changed
  or removed. Work from that diff.
- On a full run, ignore the diff: list every operation under `paths` in
  `specs/metablock.json` and compare it with the managers.

## From an Operation to a Method

- **Manager**: one manager per first segment of the path. `/servers/...` is
  `Servers` with `path = "servers"`, `/apps/...` is `Apps` with
  `path = "apps"`. Managers of related resources share a module, as `Spaces`
  and `Blocks` share `python/metablock/spaces.py`.
- **New manager**: a `@dataclass` subclassing `Manager`, with a one line
  docstring, exposed as a property of `Metablock` in `python/metablock/client.py` and
  added to the layout table of `code.instructions.md` and to `python/readme.md`.
  It also gets a `::: metablock.<module>.<Manager>` line in the page of its
  module under `docs/reference/`. A new module gets a new page there, listed
  under `Reference` in the `nav` of `mkdocs.yml`.
- **Method name**: follow the names the managers already use.

  | Operation | Method |
  |---|---|
  | `GET /spaces` | `get_list` |
  | `POST /spaces` | `create` |
  | `GET /spaces/{id}` | `get` |
  | `PATCH /spaces/{id}` | `update` |
  | `DELETE /blocks/{id}` | `delete` |
  | `GET /spaces/{id}/blocks` | `blocks` |
  | `POST /spaces/{id}/blocks` | `create_block` |
  | `GET /orgs/{id}/roles/{role}` | `get_role` |
  | `PATCH /orgs/{id}/roles/{role}` | `update_role` |
  | `DELETE /user/tokens/{id}` | `delete_token` |

- **Path parameters** are positional arguments, the parent identifier first,
  named as the spec names them.
- **Query parameters** are keyword only arguments defaulting to `None`,
  annotated with `Annotated[T, Doc(...)]` using the description in the spec,
  and sent with `params=compact_dict(...)`.
- **Body**: `**data: Any` sent as `json=data`. A field the operation requires
  can be a named argument, as `name` is in `Spaces.create_block`.
- **Result**: the model of `metablock.schema` that the spec gives for the
  success response, a `list` of them for an array, and `None` for a `204`.
  Return a `dict` only when the spec gives no schema.
- **Docstring**: one line taken from the summary of the operation.

Do not add re-exports to `python/metablock/__init__.py`, and do not add a runtime
dependency.

## Changed and Removed Operations

- A changed operation updates its method: arguments, return model, docstring.
- A removed operation removes its method, and a manager left with no method is
  removed with its property on `Metablock`.
- Never rename or remove a method whose operation is still in the spec.
- `python/metablock/cli.py` is written by hand. Change it only when a method it calls
  changed, and only to keep it working.

## Tests

The tests call the live API with the token of the CI.

- Write one test for each new or changed `GET` operation, in the test module
  of its manager, in the style of `python/tests/test_spaces.py`.
- A test only reads. Find the object to read by listing first, as
  `test_get_space` does, and accept an empty list.
- Never write a test that creates, updates or deletes anything. An operation
  that cannot be tested by reading has no test.
- A `GET` the token of the CI is not allowed to call has no test.
- Leave the existing tests as they are, unless the method they call was
  removed.

## Release Notes

Add an entry to the `## Unreleased` section at the top of
`docs/release-notes.md`, creating the section when it is missing, under the
subsections that [release.instructions.md](./release.instructions.md) lists. A
removed method or a changed signature goes under `### Breaking changes`. Do
not change `version` in `python/pyproject.toml`.

## Before Finishing

- `make py-lint` passes.
- `make docs` passes.
- `make py-test` passes. A failure of a test that was passing before is fixed in
  the client, never by changing the test.
- Do not commit, push or open a pull request: the workflow does that.

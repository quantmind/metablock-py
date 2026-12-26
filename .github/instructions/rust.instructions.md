---
name: rust instructions
applyTo: "rust/**,codegen/**"
description: How the rust clients are generated from the API specs, and what is written by hand.
---

# Rust Clients

| Path | Purpose |
|---|---|
| `rust/crates/metablock` | client of the Metablock API, and everything the clients share |
| `rust/crates/quantmind` | client of the Quantmind API, with only what it adds |
| `rust/crates/quantmind-cli` | the `qm` command line |
| `codegen/` | the generator, python with no dependency |

`make rs-generate` writes the `generated` modules of the crates and
`docs/qm-reference.md` from `specs/`. **Never edit them by hand**: change the
generator and run it again. The `build` workflow fails when they are not up to date.

## What Is Shared

`quantmind` depends on `metablock` and takes from it the sign in, the errors, the
pages, the uploads and the operations both APIs have.

An operation is shared when it has the same id, path, parameters and models in both
specs. It is then a method of `metablock::Common`, and both clients dereference to
`Common`. An operation or a model that differs in any way is generated again in
`quantmind`. The generator decides, so there is no list to keep.

## Models

- A model and an enum are `#[non_exhaustive]`, so a new field or value in the API is
  not a breaking change of the crate.
- An enum keeps a value it does not know in `Other`.
- A model sent to the API has a `new` function with the required fields, and one
  method for each optional field. A field left out is not sent.
- In the body of a `PATCH`, a field that can be null is an `Option<Option<T>>`:
  `None` leaves it as it is and `Some(None)` sends null.
- The API sends decimals as strings and some dates without a timezone:
  `serde_util` reads both.

## Tests

The tests never call the API. `wiremock` serves canned responses, and
`rust/crates/quantmind/tests/data` has responses of the public endpoints.

Before finishing, run `make rs-generate`, `make rs-lint`, `make rs-test` and
`make rs-docs`.

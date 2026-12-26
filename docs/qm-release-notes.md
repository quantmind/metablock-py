# qm release notes

The releases of `qm` and of the `metablock` and `quantmind` crates, which have the same
version.

## v0.1.0

The first release of `qm`, the command line for the Quantmind API, and of the Rust
clients for the Metablock and Quantmind APIs.

### New features

- `qm` has one command for each operation of the Quantmind API, and `--all` reads every
  page of a list.
- `qm login` logs in from the browser.
- `qm update` updates `qm` to the latest release.
- The `metablock` and `quantmind` crates have one method for each operation of their API.
  They are not on crates.io yet: add them to a project from the git repository.

### Install

On Linux and macOS:

```bash
curl -fsSL https://github.com/quantmind/quantmind-clients/releases/latest/download/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://github.com/quantmind/quantmind-clients/releases/latest/download/install.ps1 | iex
```

The [guide](https://py.metablock.io/qm/) has the other ways to install it.

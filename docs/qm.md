# qm

`qm` is the command line for the
[Quantmind API](https://api.quantmind.com/v1/docs). It has one command for each
operation of the API and prints the response as JSON.

## Install

On Linux and macOS:

```bash
curl -fsSL https://github.com/quantmind/quantmind-clients/releases/latest/download/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://github.com/quantmind/quantmind-clients/releases/latest/download/install.ps1 | iex
```

The script installs `qm` in `~/.local/bin`, or in `%LOCALAPPDATA%\Programs\qm` on
Windows. Set `QM_INSTALL_DIR` to install it in another folder.

`qm update` updates it to the latest release. Both check the SHA-256 checksum of the
program they download.

With [Rust](https://rustup.rs) 1.88 or later, `qm` can be built from the source. The same
command updates it:

```bash
cargo install --git https://github.com/quantmind/quantmind-clients quantmind-cli --locked
```

## Log in

`qm login` logs in from the browser:

```bash
qm login
```

It opens a page of [quantmind.com](https://quantmind.com) where you approve the login,
then `qm` gets an API token of its own and saves it in
`~/.config/quantmind/credentials.json`, which only you can read.

- The login lasts 14 days at most. An organization can set fewer days, and the shortest
  among your organizations applies.
- When you belong to one organization, the commands act within it. Otherwise choose one
  with `qm login --org-id your-org-id`, or with `--org-id` on each command.
- `--no-browser` prints the link and does not open the browser. The link has to be opened
  on the machine where `qm` runs, so `qm login` does not work over SSH.

`qm logout` deletes the token.

## Use an API token

Without a login, `qm` reads the API token and the id of the organization from the environment:

```bash
export QUANTMIND_API_TOKEN=your-token
export QUANTMIND_ORG_ID=your-org-id
```

The `--api-token` and `--org-id` options do the same for one command. A token given
this way is used instead of the login. The commands of
public data, such as the securities, need neither.

In a GitHub Actions job with the `id-token: write` permission no token is needed.

## Run a command

The commands are in groups. `--help` describes the group or the command it follows:

```bash
qm --help
qm securities --help
qm securities get-securities --search btc --limit 10
```

The [commands](qm-reference.md) page lists them all.

### Lists

A list with pages prints the first page. `--all` gets every page:

```bash
qm securities get-securities --exchange binance --all
```

### Send data

Each field of the body is an option. `--json` gives the whole body, as text, from a
file with `@` or from the standard input with `-`:

```bash
qm orgs update-org my-org --full-name "My Organization"
qm orgs update-org my-org --json @org.json
echo '{"website": "https://example.com"}' | qm orgs update-org my-org --json -
```

An option replaces the same field of `--json`.

## Exit codes

`qm` exits with 0 when the command succeeds, 1 when the request fails and 2 when the
command is not valid. Errors are printed to the standard error.

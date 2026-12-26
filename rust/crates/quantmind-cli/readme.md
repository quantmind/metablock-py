# quantmind-cli

`qm`, the command line for the [Quantmind API](https://api.quantmind.com/v1/docs).

## Install

On Linux and macOS:

```bash
curl -fsSL https://github.com/quantmind/quantmind-clients/releases/latest/download/install.sh | sh
```

On Windows, in PowerShell:

```powershell
irm https://github.com/quantmind/quantmind-clients/releases/latest/download/install.ps1 | iex
```

## Use

```bash
qm login
qm securities get-securities --search btc
```

The guide is at <https://py.metablock.io/qm/>.

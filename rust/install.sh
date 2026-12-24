#!/bin/sh
# Installs qm, the command line for the Quantmind API, on Linux and macOS:
#
#   curl -fsSL https://github.com/quantmind/quantmind-clients/releases/latest/download/install.sh | sh
#
# QM_INSTALL_DIR is the folder to install into, ~/.local/bin by default.
set -eu

fail() {
    echo "error: $1" >&2
    exit 1
}

# everything is in a function, so a script cut short by the network runs nothing
main() {
    url="${QM_DOWNLOAD_URL:-https://github.com/quantmind/quantmind-clients/releases/latest/download}"
    folder="${QM_INSTALL_DIR:-$HOME/.local/bin}"

    case "$(uname -s)" in
        Linux) system=unknown-linux-musl ;;
        Darwin) system=apple-darwin ;;
        *) fail "there is no qm for $(uname -s)" ;;
    esac
    case "$(uname -m)" in
        x86_64 | amd64) machine=x86_64 ;;
        aarch64 | arm64) machine=aarch64 ;;
        *) fail "there is no qm for $(uname -m)" ;;
    esac
    asset="qm-$machine-$system"

    temp="$(mktemp -d)"
    trap 'rm -rf "$temp"' EXIT
    echo "Downloading $asset"
    curl -fsSL "$url/SHA256SUMS" -o "$temp/SHA256SUMS" || fail "cannot download the checksums"
    curl -fsSL "$url/$asset" -o "$temp/$asset" || fail "cannot download $asset"

    expected="$(awk -v name="$asset" '$2 == name { print $1 }' "$temp/SHA256SUMS")"
    if command -v sha256sum >/dev/null; then
        sum="$(sha256sum "$temp/$asset")"
    else
        sum="$(shasum -a 256 "$temp/$asset")"
    fi
    if [ -z "$expected" ] || [ "${sum%% *}" != "$expected" ]; then
        fail "the checksum of $asset does not match"
    fi

    mkdir -p "$folder"
    # moved in place, so a running qm is not written over
    cp "$temp/$asset" "$folder/qm-new"
    chmod 755 "$folder/qm-new"
    mv "$folder/qm-new" "$folder/qm"
    echo "Installed $("$folder/qm" --version) in $folder"
    case ":$PATH:" in
        *":$folder:"*) ;;
        *) echo "Add $folder to your PATH to run qm" ;;
    esac
}

main

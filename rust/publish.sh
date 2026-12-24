#!/bin/sh
# Publish the crates to crates.io, each after the ones it depends on. A version which is
# already there is skipped, so a release which failed half way can be run again.
set -eu
version="$(sed -n 's/^version = "\(.*\)"/\1/p' Cargo.toml | head -1)"
for crate in metablock quantmind quantmind-cli; do
    status="$(curl -sS -o /dev/null -w '%{http_code}' -A quantmind-clients \
        "https://crates.io/api/v1/crates/$crate/$version")"
    case "$status" in
        200) echo "$crate $version is already published" ;;
        404) cargo publish --locked --package "$crate" ;;
        *) echo "crates.io answered $status for $crate" >&2; exit 1 ;;
    esac
done

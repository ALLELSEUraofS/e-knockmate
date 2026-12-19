#!/bin/sh
set -eu

cd "$(dirname "$0")/.."

mkdir -p guest/keymaps

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

ckbcomp -model pc105 -layout us > "$TMP/us.map"
ckbcomp -model jp106 -layout jp > "$TMP/jp106.map"

loadkeys -b "$TMP/us.map" > "$TMP/us.bmap"
loadkeys -b "$TMP/jp106.map" > "$TMP/jp106.bmap"

for f in us jp106; do
    test "$(head -c 7 "$TMP/$f.bmap")" = bkeymap
    install -m 644 \
        "$TMP/$f.bmap" "guest/keymaps/$f.bmap"
done

sha256sum guest/keymaps/*.bmap

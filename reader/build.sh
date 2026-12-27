#!/bin/sh
# Builds the reader: sh reader/build.sh [OUTPUT]     (or: sh reader/build.sh test)
#
# On Linux, set BLOOD_SRC to a checkout of Blood v0.0.23: its `ui` package has a line of assembly there, and Blood
# only takes assembly from packages of the same workspace, never from downloaded ones.
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-$root/sanguina-reader}
case $out in /* | test) ;; *) out=$PWD/$out ;; esac
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/reader"
cp -R "$root/engine" "$root"/reader/*.blood "$stage/reader"
cd "$stage/reader"
if [ -n "$BLOOD_SRC" ]; then
    mkdir "$stage/pkg"
    cp -R "$BLOOD_SRC/pkg/abi" "$BLOOD_SRC/pkg/motion" "$BLOOD_SRC/pkg/ui" "$BLOOD_SRC/pkg/verify" "$stage/pkg"
    sed -i.bak -e '/toolchain:/d' -e 's/source: .Blood, //' -e 's/, allow_callbacks: \[[^]]*\]//' package.blood
    echo 'Workspace { toolchain: "0.0.23", members: ["reader", "pkg/abi", "pkg/motion", "pkg/ui", "pkg/ui/authority", "pkg/ui/desktop", "pkg/ui/doc", "pkg/ui/handoff", "pkg/ui/render_plan", "pkg/ui/tokens", "pkg/verify"] }' > "$stage/workspace.blood"
else
    cp "$root/reader/package.lock" .
    blood pkg fetch
fi
if [ "$out" = test ]; then blood test -k 'reader: '; else blood build sanguina.reader.main -o "$out"; fi

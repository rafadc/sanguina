#!/bin/sh
# Builds the reader: sh reader/build.sh [OUTPUT]     (or: sh reader/build.sh test)
# On macOS, `sh reader/build.sh app` leaves sanguina-reader.app in this folder, to open with a double click.
#
# On Linux and Windows, set BLOOD_SRC to a checkout of Blood v0.0.23: its `ui` package has assembly there, and Blood
# only takes assembly from packages of the same workspace, never from downloaded ones.
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-$root/sanguina-reader}
case $out in /* | test | app) ;; *) out=$PWD/$out ;; esac
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/reader"
cp -R "$root/engine" "$root"/reader/*.blood "$root"/reader/*.m "$stage/reader"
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
if [ "$out" = test ]; then
    blood test -k 'reader: '
elif [ "$out" != app ]; then
    blood build sanguina.reader.main -o "$out"
else
    # put together aside, and it only takes the place of the one before if all went well
    app=$stage/sanguina-reader.app
    mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources" "$stage/icon.iconset"
    blood build sanguina.reader.main -o "$app/Contents/MacOS/sanguina-reader"
    for n in 16 32 128 256 512; do
        sips -z $n $n "$root/reader/icon.png" --out "$stage/icon.iconset/icon_${n}x$n.png" > /dev/null
        sips -z $((n * 2)) $((n * 2)) "$root/reader/icon.png" --out "$stage/icon.iconset/icon_${n}x$n@2x.png" > /dev/null
    done
    iconutil -c icns "$stage/icon.iconset" -o "$app/Contents/Resources/sanguina.icns"
    version=$(sed -n 's/^const VERSION: str = "\(.*\)"$/\1/p' "$root/app/main.blood")
    sed "s/@VERSION@/$version/" "$root/reader/Info.plist" > "$app/Contents/Info.plist"
    plutil -lint -s "$app/Contents/Info.plist"
    # nobody's signature (that is what the `-` means): only the seal that covers the whole folder, and not the program alone
    codesign --force --sign - "$app"
    rm -rf "$root/sanguina-reader.app"
    mv "$app" "$root"
fi

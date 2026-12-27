#!/bin/sh
# Puts what was built in files to download, in dist/: sh tools/pack.sh SYSTEM FOLDER_OF_BLOOD
# With TAG, it has to be the one of this version. Without it, the names carry the commit too.
set -e
cd "$(dirname "$0")/.."
system=$1
blood=$2
version=$(sed -n 's/^const VERSION: str = "\(.*\)"$/\1/p' app/main.blood)
if [ -z "$TAG" ]; then
    version=$version-$(git rev-parse --short HEAD)
elif [ "$TAG" != "v$version" ]; then
    echo "the tag is $TAG, and the program says $version" >&2
    exit 1
fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
rm -rf dist
mkdir dist

# a folder with what every download has
folder() {
    mkdir -p "$stage/$1/licences/blood"
    cp docs/downloads.md "$stage/$1/READ ME.txt"
    cp LICENSE THIRD-PARTY-NOTICES.md "$stage/$1/licences"
    cp "$blood/LICENSE" "$blood/THIRD-PARTY-NOTICES.md" "$blood/UNICODE-LICENSE.txt" "$stage/$1/licences/blood"
}

command=sanguina-$version-$system
folder "$command"
cp sanguina "$stage/$command"
tar -czf "dist/$command.tar.gz" -C "$stage" "$command"

reader=sanguina-reader-$version-$system
folder "$reader"
case $system in
macos-*)
    cp -R sanguina-reader.app "$stage/$reader"
    # ditto and not zip: it keeps all that the seal covers
    ditto -c -k --norsrc --keepParent "$stage/$reader" "dist/$reader.zip" ;;
linux-*)
    mkdir "$stage/$reader/lib"
    cp sanguina-reader reader/sanguina-reader.desktop "$stage/$reader"
    cp reader/icon.svg "$stage/$reader/sanguina-reader.svg"
    cp libwgpu_native.so "$stage/$reader/lib"
    cp -R wgpu-papers "$stage/$reader/licences/wgpu-native"
    tar -czf "dist/$reader.tar.gz" --owner=0 --group=0 -C "$stage" "$reader" ;;
esac

cd dist
shasum -a 256 sanguina* > "$stage/sums"
mv "$stage/sums" "SHA256SUMS-$system.txt"
cat "SHA256SUMS-$system.txt"

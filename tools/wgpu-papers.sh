#!/bin/bash
# The licences of wgpu-native and of all the packages inside it, in wgpu-papers/: tools/wgpu-papers.sh RUST_TARGET. Needs cargo.
set -euo pipefail
out=$PWD/wgpu-papers
work=$(mktemp -d)
mkdir -p "$out"
cd "$work"
# v29.0.1.1, by its commit
git init -q .
git fetch -q --depth 1 https://github.com/gfx-rs/wgpu-native 6aed50955d934ac36049ba8d002034841633ae02
git checkout -q FETCH_HEAD
cp LICENSE.MIT LICENSE.APACHE "$out"
cargo vendor --locked --versioned-dirs vendor > /dev/null 2>&1
cargo tree --locked -e normal --target "$1" --prefix none -f '{p}|{l}' | sed 's/ (\*)$//' | sort -u > list
while IFS='|' read -r what licence; do
    set -- $what
    case $1 in wgpu-native) continue ;; esac
    echo "==== $1 ${2#v}: $licence"
    found=$(find "vendor/$1-${2#v}" -maxdepth 1 -type f \( -iname 'licen*' -o -iname 'copying*' -o -iname 'notice*' \) | sort)
    for f in $found; do echo "-- $(basename "$f")"; cat "$f"; echo; done
    [ -n "$found" ] || echo "(it carries no text of its own: see its licence above)"
done < list > "$out/PACKAGES.txt"
grep -c '^====' "$out/PACKAGES.txt"

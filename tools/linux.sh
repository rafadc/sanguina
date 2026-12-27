#!/bin/bash
# What downloads.yml runs inside containers, as root, with the repository in the current folder.
#   tools/linux.sh build                 builds the command and the reader, and brings the library of its window
#   tools/linux.sh try FILES_FOLDER      opens the files to download as a desktop with nothing special would do
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
arch=$(uname -m)
# a file from the network, only if it is the one expected
bring() { curl -sfL --retry 3 -o "$2" "$1"; echo "$3  $2" | sha256sum -c -; }

case $1 in
build)
    case $arch in
    x86_64)
        blood=blood-0.0.23-linux-x86_64.tar.gz blood_sum=22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a
        wgpu_sum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;;
    aarch64)
        blood=blood-0.0.23-linux-arm64.tar.gz blood_sum=d91624e00ac7560d213b17b6e0e44bd147710971a15a4fbd6985bf6efb506d7e
        wgpu_sum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;;
    esac
    apt-get -qq update
    apt-get -qq install -y --no-install-recommends ca-certificates curl git unzip patchelf binutils libc6-dev libgcc-12-dev clang-19 lld-19 \
        libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev > /dev/null
    export PATH=/usr/lib/llvm-19/bin:$PATH
    mkdir -p /opt/blood /opt/src
    cd /opt
    bring "https://github.com/anomalyco/blood/releases/download/v0.0.23/$blood" blood.tar.gz "$blood_sum"
    tar xzf blood.tar.gz -C blood
    home=$(dirname "$(find /opt/blood -name blood -type f | head -1)")
    export PATH=$home:$PATH
    bring "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$arch-release.zip" wgpu.zip "$wgpu_sum"
    unzip -q wgpu.zip -d wgpu
    cp -R wgpu/include/webgpu /usr/local/include
    cp wgpu/lib/libwgpu_native.so /usr/local/lib
    # v0.0.23, by its commit
    git init -q src
    git -C src fetch -q --depth 1 https://github.com/anomalyco/blood f3fc22cb0beab5bef698feaf274a7d472deb61af
    git -C src checkout -q FETCH_HEAD
    cd - > /dev/null
    # without it the programs only start with glibc 2.36
    export BLOOD_NO_RELR=1
    blood build sanguina.main -o sanguina
    BLOOD_SRC=/opt/src sh reader/build.sh
    # the library goes beside the program, and Blood only takes whole paths for it
    patchelf --set-rpath '$ORIGIN/lib' sanguina-reader
    cp /usr/local/lib/libwgpu_native.so .
    mkdir -p blood-papers
    cp "$home/LICENSE" "$home/THIRD-PARTY-NOTICES.md" "$home/UNICODE-LICENSE.txt" blood-papers
    objdump -p sanguina-reader | grep -E 'NEEDED|RUNPATH'
    for f in sanguina sanguina-reader libwgpu_native.so; do echo "$f: $(objdump -T $f | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1)"; done
    ;;
try)
    here=$PWD
    apt-get -qq update
    # what any desktop has, a screen that nobody sees, and Vulkan by software
    apt-get -qq install -y --no-install-recommends libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libfreetype6 libharfbuzz0b \
        libfontconfig1 fonts-dejavu-core mesa-vulkan-drivers xvfb imagemagick desktop-file-utils python3 > /dev/null
    . /etc/os-release
    echo "$PRETTY_NAME, $(ldd --version | head -1)"
    files=$(cd "$2" && pwd)
    mkdir /tmp/got /tmp/run
    cd /tmp/got
    for f in "$files"/*.tar.gz; do tar xzf "$f"; done
    python3 "$here/test/smoke.py" sanguina-[0-9]*/sanguina
    # as docs/downloads.md says, and started by its name
    mkdir -p ~/.local/bin ~/.local/share/applications ~/.local/share/icons/hicolor/scalable/apps
    mv sanguina-reader-* ~/.local/sanguina-reader
    ln -s ~/.local/sanguina-reader/sanguina-reader ~/.local/bin/
    cp ~/.local/sanguina-reader/sanguina-reader.desktop ~/.local/share/applications/
    cp ~/.local/sanguina-reader/sanguina-reader.svg ~/.local/share/icons/hicolor/scalable/apps/
    desktop-file-validate ~/.local/share/applications/sanguina-reader.desktop
    python3 "$here/test/window.py" make page.pdf
    export XDG_RUNTIME_DIR=/tmp/run PATH=$HOME/.local/bin:$PATH
    Xvfb :7 -screen 0 1280x900x24 > /dev/null 2>&1 &
    sleep 2
    DISPLAY=:7 sanguina-reader page.pdf &
    sleep 15
    DISPLAY=:7 import -window root "$files/../screen-$ID-$VERSION_ID.png"
    convert "$files/../screen-$ID-$VERSION_ID.png" -type TrueColor bmp3:screen.bmp
    python3 "$here/test/window.py" look screen.bmp
    kill %2
    ;;
esac

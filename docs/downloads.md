# sanguina: the downloads

Each version has, in https://github.com/rafadc/sanguina/releases, the reader and the command, each in a file of its own with
its version and its system in the name. They come out some minutes after the version itself, or later if GitHub has no
machine free to build them. A file that is not there could not be built, or did not pass its checks.

| File | What it is | Where it runs |
|---|---|---|
| `sanguina-reader-VERSION-macos-arm64.zip` | The reader | macOS 15 or newer, on Apple processors (M1 and later) |
| `sanguina-VERSION-macos-arm64.tar.gz` | The command | The same |
| `sanguina-reader-VERSION-linux-x86_64.tar.gz` | The reader | Linux with glibc 2.34 or newer (Ubuntu 22.04, Debian 12, Fedora 35, RHEL 9), on processors with AVX2, from about 2013 on |
| `sanguina-VERSION-linux-x86_64.tar.gz` | The command | The same |
| `sanguina-reader-VERSION-linux-arm64.tar.gz`, `sanguina-VERSION-linux-arm64.tar.gz` | The reader and the command | Linux with glibc 2.34 or newer, on ARM of 64 bits |
| `sanguina-reader-VERSION-windows-x86_64.zip`, `sanguina-VERSION-windows-x86_64.zip` | The reader and the command, as an experiment | Windows 10 or 11, on processors with AVX2, from about 2013 on |

`SHA256SUMS-SYSTEM.txt` has the sums of the files of a system. To check them, with the files in the same folder:

    shasum -a 256 --ignore-missing -c SHA256SUMS-macos-arm64.txt        # macOS
    sha256sum --ignore-missing -c SHA256SUMS-linux-x86_64.txt           # Linux

Every file has a folder `licences` with those of all that goes inside.

## macOS: the first time

sanguina is not signed with an Apple account, because nobody has paid for one. So macOS cannot tell who made it, and does not
open it the first time. It says:

> "sanguina-reader" Not Opened. Apple could not verify "sanguina-reader" is free of malware that may harm your Mac or
> compromise your privacy.

To allow it, if you trust this page:

1. Open the zip and move `sanguina-reader` to Applications.
2. Open it, and in that message press Done. Do not press Move to Trash.
3. Open System Settings, Privacy & Security, and go down to Security. There it says that "sanguina-reader" was blocked. Press
   Open Anyway. The button is there for about an hour after step 2.
4. macOS asks once more: press Open Anyway, and give your password.

It does not ask again until you download another version. If it says instead that the app "is damaged", the file did not
arrive whole: check its sum and download it again.

The command gives the same message if a browser downloaded it. It is allowed in the same way, or by taking away the mark that
the browser left:

    xattr -d com.apple.quarantine sanguina

What `curl` downloads has no mark, and runs at once.

## Linux

The reader needs a driver of Vulkan, which desktops usually have (`mesa-vulkan-drivers` in Debian, Ubuntu and Fedora), and works
on Wayland and on X11. The library that draws its window, wgpu-native, comes in the folder `lib`: leave it beside the program.

    tar xzf sanguina-reader-*-linux-*.tar.gz
    sanguina-reader-*/sanguina-reader FILE.pdf

To have it in the menu and in "Open with", for your user only:

    mkdir -p ~/.local/bin ~/.local/share/applications ~/.local/share/icons/hicolor/scalable/apps
    mv sanguina-reader-*/ ~/.local/sanguina-reader
    ln -s ~/.local/sanguina-reader/sanguina-reader ~/.local/bin/
    cp ~/.local/sanguina-reader/sanguina-reader.desktop ~/.local/share/applications/
    cp ~/.local/sanguina-reader/sanguina-reader.svg ~/.local/share/icons/hicolor/scalable/apps/

`~/.local/bin` has to be in the `PATH`; in many systems it is, after the next login. To take it away, delete those files.

On Wayland, a desktop that leaves the title bar to the programs shows the window without one: Ctrl+Q closes it.

## Windows

This is an experiment: Blood itself calls Windows experimental, and nobody has used the reader there for long. Take the whole
folder out of the zip first, and leave `vcruntime140.dll` beside the program. Nothing is installed. For "Open with", choose
`sanguina-reader.exe` in the list of other programs.

The programs are not signed, so Windows may say the first time that it "protected your PC". If you trust this page, press More
info and then Run anyway. A computer with Smart App Control on does not let them run.

The sums are checked in PowerShell with `Get-FileHash FILE`.

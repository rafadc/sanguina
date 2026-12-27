# sanguina: the downloads

Each version has, in https://github.com/rafadc/sanguina/releases, the reader and the command, each in a file of its own with
its version and its system in the name. They come out some minutes after the version itself, or later if GitHub has no
machine free to build them. A file that is not there could not be built, or did not pass its checks.

| File | What it is | Where it runs |
|---|---|---|
| `sanguina-reader-VERSION-macos-arm64.zip` | The reader | macOS 15 or newer, on Apple processors (M1 and later) |
| `sanguina-VERSION-macos-arm64.tar.gz` | The command | The same |

`SHA256SUMS-SYSTEM.txt` has the sums of the files of a system. To check them, with the files in the same folder:

    shasum -a 256 --ignore-missing -c SHA256SUMS-macos-arm64.txt

Every file has a folder `licences` with those of all that goes inside.

## macOS: the first time

sanguina is not signed with an Apple account, because nobody has paid for one. So macOS cannot tell who made it, and does not
open it the first time. It says:

> "sanguina-reader" Not Opened. Apple could not verify "sanguina-reader" is free of malware that may harm your Mac or
> compromise your privacy.

To allow it, if you trust this page:

1. Open the zip and move `sanguina-reader` to Applications.
2. Open it, and in that message press Done. Do not press Move to Trash.
3. Open System Settings, Privacy & Security, and go down to Security. There it says: "sanguina-reader" was
   blocked to protect your Mac. Press Open Anyway beside it. The button is there for about an hour after step 2.
4. macOS asks once more: press Open Anyway, and give your password.

It does not ask again until you download another version. If it says instead that the app "is damaged", the file did not
arrive whole: check its sum and download it again.

The command may give the same message if a browser downloaded it. It is allowed in the same way, or by taking away the mark
that the browser left:

    xattr -d com.apple.quarantine sanguina

What `curl` downloads has no mark, and runs at once.

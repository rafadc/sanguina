# Building sanguina

This is how to build the programs from the source; the files to download are in [downloads.md](downloads.md). Blood is installed
as [its own page](https://github.com/anomalyco/blood) says, and the version has to be 0.0.23.

## The command

You need Blood 0.0.23 and clang 16 or newer, on Linux x86-64 or macOS arm64.

    blood build sanguina.main -o sanguina
    blood test --release --timeout 90
    python3 test/smoke.py ./sanguina

    ./sanguina FILE.pdf 1000 out 1 2 3     # pages 1, 2 and 3 to out_p1.ppm...

The command follows the arena's adapter protocol. `"parcial":true` in its output means that something was
left undrawn or had to be guessed: a limit was reached, no font had the letters, something that the page asks for is missing
or cannot be read, or the document is still locked. What does not count is at the end of
[COVERAGE.md](../COVERAGE.md#what-is-left-out-without-saying-so).

A document that needs a password takes it from the variable `SANGUINA_PASSWORD`, or before its name, `--password TEXT
FILE.pdf ...`, after `--profile` if both are given. The variable is the safer way: the other users of a computer can see
the arguments of a program while it runs.

A page that is not done in 30 s comes out as it is by then, with `"parcial":true`. For a slow computer, `SANGUINA_LIMIT=80` gives it 80,
and it may be up to 3600.

`--profile FILE` writes where the time goes: see [measuring.md](measuring.md#where-the-time-goes).
What happens with fonts that a file does not carry is in [reader.md](reader.md#fonts).

[COVERAGE.md](../COVERAGE.md) says what the engine does of the PDF 2.0 standard, and what not.

The other checks are in [testing.md](testing.md).

## The reader

A small window over the engine, made with Blood's own `ui` library:

    sh reader/build.sh                     # macOS
    BLOOD_SRC=/path/to/blood-0.0.23 sh reader/build.sh          # Linux
    ./sanguina-reader FILE.pdf

`sh reader/build.sh test` runs its unit tests.

### The app of macOS

`sh reader/build.sh app`, on macOS, leaves `sanguina-reader.app` in the folder of the repository instead: a double click opens
it, and it is offered in "Open with" for PDFs, without becoming the usual program for them. Nothing is installed: move it to
Applications, or delete it, as you like. A PDF opened while it runs takes the place of the one in its window.

The app is not signed by anybody: it only has the seal that programs need to run on Apple's processors. macOS says nothing of that in the computer where it was built, because it only checks what
comes from outside: downloaded, or received by AirDrop or by mail. Copied so to another Mac, it will say that it cannot
check who made it, and it has to be allowed there in System Settings, Privacy & Security. It is better to build it there.

### Linux

On Linux it needs clang 19, a Vulkan driver, the development packages of Wayland, XCB, xkbcommon, FreeType,
HarfBuzz and Fontconfig, [wgpu-native](https://github.com/gfx-rs/wgpu-native) v29 in `/usr/local`, and a checkout
of Blood at v0.0.23: Blood does not accept the assembly in its own `ui` package when it comes as a download.

For the menu of a Linux desktop, put `sanguina-reader` in a folder of the `PATH`, `reader/sanguina-reader.desktop` in
`~/.local/share/applications`, and `reader/icon.svg`, called `sanguina-reader.svg`, in `~/.local/share/icons/hicolor/scalable/apps`.

How to use it is in [reader.md](reader.md).

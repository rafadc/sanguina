# sanguina

A PDF reader written in [Blood](https://github.com/anomalyco/blood), with a rendering engine of its own:
parser, fonts, image codecs, colour, transparency and rasteriser, without any PDF library underneath.
It is measured with [pdf-arena](https://pdf-arena.com).

Work in progress: Blood 0.0.23 is pre-alpha, and so is this.

## Build

You need Blood 0.0.23 and clang 16 or newer, on Linux x86-64 or macOS arm64.

    blood build sanguina.main -o sanguina
    blood test
    python3 test/smoke.py ./sanguina

    ./sanguina FILE.pdf 1000 out 1 2 3     # pages 1, 2 and 3 to out_p1.ppm...

The command follows the arena's adapter protocol. `"parcial":true` in its output means that something was
left undrawn because of a limit.

## The reader

A small window over the engine, made with Blood's own `ui` library:

    sh reader/build.sh                     # macOS
    BLOOD_SRC=/path/to/blood-0.0.23 sh reader/build.sh          # Linux
    ./sanguina-reader FILE.pdf

Wheel, arrows, Page Up/Down, Home/End and dragging move the page. Ctrl or Cmd with `+`, `-` or the wheel changes
the zoom; with `0` it fits the width and with `1` it goes back to 100%. The box in the bar goes to a page. If a page could not be drawn whole, the reader says so.

On Linux it needs clang 19, a Vulkan driver, the development packages of Wayland, XCB, xkbcommon, FreeType,
HarfBuzz and Fontconfig, [wgpu-native](https://github.com/gfx-rs/wgpu-native) v29 in `/usr/local`, and a checkout
of Blood at v0.0.23: Blood does not accept the assembly in its own `ui` package when it comes as a download.

## Results

Measured on Linux x86-64 (8 threads, container capped at 12 GB), seed 525608750. PDFKit, one of the arena's
four judges, only exists on macOS, so on Linux a real page counts when MuPDF, PDFium and Poppler agree on it.

| Suite | Passed |
|---|---|
| Everyday pages | 320 / 320 |
| Conformance | 99 / 99 |
| Real PDFs, pdf.js | 725 / 725 judged here (813 published) |
| Real PDFs, internet | 2321 / 2321 judged here (2432 published) |
| Stability, monsters, interactivity, fidelity | in progress |

## Licence

MIT. The stand-in fonts and the glyph list have their own: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

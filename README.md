# sanguina

A PDF reader written in [Blood](https://github.com/anomalyco/blood), with a rendering engine of its own:
parser, fonts, image codecs, colour, transparency and rasteriser, without any PDF library underneath.
It is measured with [pdf-arena](https://pdf-arena.com).

Blood 0.0.23 is pre-alpha, and so is this.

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

Measured with the arena's own scripts on a shared Linux x86-64 server (8 threads, container capped at 12 GB). The
first seed is the published one; the other two were drawn at random and never used while developing the engine, except
to find the errors that were then fixed.

| Suite | Seed 525608750 | Seed 317411074 | Seed 488967245 |
|---|---|---|---|
| Everyday pages | 320 / 320 | 320 / 320 | 320 / 320 |
| Conformance | 99 / 99 | 99 / 99 | 99 / 99 |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 | 16 / 16 |
| Stability, hostile files | 127 / 127 | 127 / 127 | 127 / 127 |
| Stability, mutations | 150 / 150 | 150 / 150 | 150 / 150 |
| Fidelity | 0.937 | 0.944 | 0.940 |
| Interactivity | 0.594 | 0.602 | 0.597 |
| **Overall, as the arena computes it** | **0.906** | **0.909** | **0.907** |

The real pages do not depend on the seed: 725 / 725 of pdf.js and 2321 / 2321 of the internet.

What these numbers do not say:

- PDFKit, one of the arena's four judges, only exists on macOS. On Linux a real page counts when MuPDF, PDFium and
  Poppler agree on it, so 88 of the 813 pages of pdf.js and 111 of the 2432 of the internet are not judged.
- Memory is not measured either: the arena reads it from macOS. The most that one process used here, as `time` sees
  it, is 3.9 GB, in the monster called helipuerto.
- Interactivity compares times with those of other readers on the arena's machine, an Apple M1 Pro. Here they
  depend on what else the server is doing: between 0.54 and 0.60 in the last runs. No page was wrong.
- The monsters have 90 seconds each. On this server, when idle, the slowest takes 47; with other jobs running, one
  drawing reached the engine's own limit of time (it says so, `"parcial":true`) and had to be measured again.

### Reproduce

Nothing in the arena was changed: its scripts run as they are, from a checkout of
[pdf-arena](https://github.com/devruso-php-caca/pdf-arena) at 2e92a6a, inside a container with a hard limit of 12 GB
(`docker run --memory 12g --memory-swap 12g --cpu-shares 128 --shm-size 1g`, Debian trixie with clang, cmake, Python 3
with numpy, Pillow and fontTools, Poppler and Node). Some scripts describe the machine with macOS's `sysctl`; on Linux put
one in the PATH that answers `hw.memsize` and `hw.ncpu`.

    S=525608750
    python3 generar.py todos --semilla $S
    python3 conforme.py todos --semilla $S
    python3 hostil.py todos --semilla $S
    python3 corrientes.py --semilla $S
    python3 medir/referencia.py                          # the exact answers of the monsters; hours of CPU
    python3 medir/arena.py compilar                      # the judges, MuPDF, PDFium and Poppler
    python3 medir/reales.py bajar && python3 medir/internet.py bajar
    python3 medir/reales.py consenso && python3 medir/internet.py consenso

    cp /path/to/sanguina lectores/bin/
    echo '{"id": "sanguina", "orden": 99, "nota": "own engine, written in Blood", "autor": "rafadc",
           "repo": "https://github.com/rafadc/sanguina", "comando": "estandar"}' > medir/contrincantes/sanguina.json
    for suite in arena conformidad paginas_corrientes estabilidad reales internet interactividad; do
        python3 medir/$suite.py medir --lectores sanguina
    done

The overall score is the one that the arena's own page computes (`datosPortada` in `docs/visor.js`):

    for suite in conformidad estabilidad interactividad reales; do python3 medir/$suite.py web; done
    python3 /path/to/this/test/arena/score.py $PWD
    node /path/to/this/test/arena/score.js docs

## Licence

MIT. The stand-in fonts and the glyph list have their own: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

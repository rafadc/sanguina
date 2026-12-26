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
left undrawn, because of a limit or because no font had the letters.

Text in a font that the file does not carry uses the free fonts inside the engine. They only have the letters of
western Europe. On macOS, Arial, Times New Roman, Impact and a few more that a document names come from the system, and
so do Chinese, Japanese, Korean, Cyrillic and others, from its Arial Unicode. Where there is no font with a letter, the
page says that it is partial. The encodings of Asian fonts that PDF only names are inside the engine too.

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

## Where the time goes

`--profile FILE`, before everything else, writes how often a page goes through each part of the engine and how long it
stays there. The command and the reader take it alike:

    ./sanguina --profile times.txt FILE.pdf 1000 out 1 2 3
    ./sanguina-reader --profile times.txt FILE.pdf       # written when the window closes

The file is plain text. First comes what was asked for and how long it took: opening and each page, or in the reader
each scroll, zoom and jump. Then a table of the parts in the order of the work, and the same table as a summary, the
slowest first. The last line says how much of the time the named parts cover.

              own      %       total     slowest     threads      passes  part
           14.316   46.2      14.316      14.316      14.316           1  JPEG
           12.981   41.9      12.981      12.981      12.981           1  output
            3.055    9.8      17.371      17.371      15.393           1  pictures: samples to pixels
            0.277    0.8       0.277       0.074       1.866          32  * compose: pictures, shadings

- `own` is the column to look at: milliseconds in that part and in none of those that it calls. `total` counts them too.
- `slowest` is the longest single pass.
- `own`, `total` and `slowest` are time on the clock. `threads` adds up what every thread worked, so where it is much more
  than `own`, the work was shared out. Parts with `*` run in the threads that paint, and split the time that the painting
  took by the work of each. JPEG and JPEG 2000 are timed from outside: their `threads` is only the clock.
  In a huge picture `inflate` is only the wait for the thread that unpacks.
- `output` is writing the image file, which the arena does not count in the time of a page.

It holds names of parts, page numbers and times: nothing from the document, not even its name. If it cannot be
written, the program says so and draws the page all the same. It replaces an earlier profile, but never a file of
another kind. On or off, it makes no difference that can be told from the noise (under 1% on the pages it was tried on).

## Results

### macOS

Measured with the arena's own scripts, unchanged, on a MacBook with an Apple M4 (4 fast cores and 6 efficient ones) and
16 GB, macOS 27.2.1, on mains power and in use by its owner. The arena measures on an M1 Pro with 32 GB. No process
could take more than 8 GB of real memory, watched from outside. All four judges ran here: MuPDF 1.28.7, PDFium 8206,
Poppler 26.12.0 and PDFKit.

| Suite | 525608750 | 728853170 | 346899775 |
|---|---|---|---|
| Everyday pages | 320 / 320 | 320 / 320 | 320 / 320 |
| Conformance | 99 / 99 | 99 / 99 | 99 / 99 |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 | 16 / 16 |
| Stability, hostile files | 142 / 142 | 142 / 142 | 142 / 142 |
| Stability, mutations | 150 / 150 | 150 / 150 | 150 / 150 |
| Fidelity | 0.937 | 0.942 | 0.938 |
| Interactivity | 0.902 | 0.901 | 0.901 |
| **Overall, as the arena computes it** | **0.966** | **0.966** | **0.965** |
| The same, before the speed work (d3d819c) | 0.961 | 0.962 | 0.961 |

The first seed is the published one. The other two were drawn at random for this measurement, and this is the first time
that they were run. Both engines were measured the same day, one after the other. The hostile file that the older one
failed on every seed, `diccionario_hondo` (dictionaries that never close, one inside another), had been seen and fixed
before this run. With an earlier version of the arena, the first run of one of five seeds had a monster, helipuerto, that
went over the 8 GB; since then pages are painted in batches.

The real pages do not depend on the seed: **779 / 792** of pdf.js and **2431 / 2433** of the internet, of those on which
three of the four judges agree here, the same with both engines. The arena's published lists have other totals: they come
from other versions of PDFKit and Poppler, and cannot be used without the drawings of its judges, which are not published.
The arena no longer accepts a blank page where the judges draw something, and that is most of what fails:

- Blank, for text in a font that the file does not carry, with a Chinese or Japanese encoding: `noembed-eucjp`,
  `noembed-sjis`, `noembed-identity-2`, `issue2128r`, `issue3521`, `issue11555`, and page 2 of 4106747. These pages say
  that they are partial.
- Blank, cause not known yet: `issue20453` and `pr6531_2` say that they are partial. `issue19532` and `issue8586` do not,
  and they should; both have a font whose encoding carries an empty list of differences.
- `issue4934`, `bug1050040`, `issue10542_reduced` and 1861254 ask for Impact, Times New Roman, Helvetica and Arial
  Narrow without carrying them, or with a broken copy. The judges take those of macOS and the engine draws with its own
  free ones, which are not the same.

Memory: the arena notes up to 4.3 GB (helipuerto, the seed changes it) and 3.5 GB in the hostile files. It counts
resident memory, and macOS compresses part of it when it is short. The slowest monster is gigapixel, 13 to 15 s (20 to
21 before the speed work); the others take less than 10.

What these numbers do not say:

- Three quarters of interactivity compare with the judges on pages of the internet, and here the judges were timed on this
  same MacBook. The Linux numbers below compare with the arena's published times. The other quarter uses fixed times.
- An M4 is faster than the arena's M1 Pro: these times cannot be put next to the published ones.
- Its owner was using the computer.

### Linux

Measured before the last changes to fonts and shadings, with the arena's own scripts on a shared Linux x86-64 server (8
threads, container capped at 12 GB). The first seed is the published one; the other two were drawn at random and never
used while developing the engine, except to find the errors that were then fixed.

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
- Memory is not measured either: the arena reads it from macOS. The most that one process used here, as `time` sees it,
  is 3.9 GB, in the monster called helipuerto.
- Interactivity compares times with those of other readers on the arena's machine, an Apple M1 Pro. Here they depend on
  what else the server is doing: between 0.54 and 0.60 in the last runs. No page was wrong.
- The monsters have 90 seconds each. On this server, when idle, the slowest takes 47; with other jobs running, one
  drawing reached the engine's own limit of time (it says so, `"parcial":true`) and had to be measured again.

## Reproduce

Nothing in the arena was changed: its scripts run as they are, from a checkout of
[pdf-arena](https://github.com/devruso-php-caca/pdf-arena) at 92f3a3e (2e92a6a for the Linux results), inside a
container with a hard limit of 12 GB (`docker run --memory 12g --memory-swap 12g --cpu-shares 128 --shm-size 1g`, Debian
trixie with clang, cmake, Python 3 with numpy, Pillow and fontTools, Poppler and Node). Some scripts describe the
machine with macOS's `sysctl`; on Linux put one in the PATH that answers `hw.memsize` and `hw.ncpu`.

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

On macOS there is no container. Put everything in one folder and make `out` and `lectores` links to folders whose names
end in `.noindex`, or Spotlight will read thousands of broken PDFs while you measure. The system does not enforce a limit
of memory: watch `ri_phys_footprint` from outside. The arena's adapter of Poppler needs its library installed.
`medir/arena.py compilar` also builds the adapter of PDFKit there.

The overall score is the one that the arena's own page computes (`datosPortada` in `docs/visor.js`):

    for suite in conformidad estabilidad interactividad reales; do python3 medir/$suite.py web; done
    python3 /path/to/this/test/arena/score.py $PWD
    node /path/to/this/test/arena/score.js docs

## Licence

MIT. The stand-in fonts and the glyph list have their own: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

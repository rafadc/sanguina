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

A document that needs a password takes it from the variable `SANGUINA_PASSWORD`, or before its name, `--password TEXT
FILE.pdf ...`, after `--profile` if both are given. The variable is the safer way: the other users of a computer can see
the arguments of a program while it runs.

Text in a font that the file does not carry uses the free fonts inside the engine. They only have the letters of
western Europe. On macOS, Arial, Times New Roman, Impact and a few more that a document names come from the system, and
so do Chinese, Japanese, Korean, Cyrillic and others, from its Arial Unicode. On Linux the engine looks for them in the
fonts installed in `/usr/share/fonts`, `/usr/local/share/fonts`, `~/.local/share/fonts` and `~/.fonts`. Where there is no font with a letter, the
page says that it is partial. The encodings of Asian fonts that PDF only names are inside the engine too.

## The reader

A small window over the engine, made with Blood's own `ui` library:

    sh reader/build.sh                     # macOS
    BLOOD_SRC=/path/to/blood-0.0.23 sh reader/build.sh          # Linux
    ./sanguina-reader FILE.pdf

`sh reader/build.sh app`, on macOS, leaves `sanguina-reader.app` in the folder of the repository instead: a double click opens
it, and it is offered in "Open with" for PDFs, without becoming the usual program for them. Nothing is installed: move it to
Applications, or delete it, as you like. A PDF opened while it runs takes the place of the one in its window.

The app is not signed by anybody: it only has the seal that programs need to run on Apple's processors. macOS says nothing of that in the computer where it was built, because it only checks what
comes from outside: downloaded, or received by AirDrop or by mail. Copied so to another Mac, it will say that it cannot
check who made it, and it has to be allowed there in System Settings, Privacy & Security. It is better to build it there.

For the menu of a Linux desktop, put `sanguina-reader` in a folder of the `PATH`, `reader/sanguina-reader.desktop` in
`~/.local/share/applications`, and `reader/icon.svg`, called `sanguina-reader.svg`, in `~/.local/share/icons/hicolor/scalable/apps`.

The bar has the name of the document. A click on it shows its path, to write another one; on macOS there is also a dialog
to choose it. With Ctrl, or Cmd on macOS:

- `F` finds words, whatever their case and accents. Enter goes to the next place and Shift+Enter to the one before.
- The mouse selects text, across pages too, and `C` copies it. Two clicks take a word, three a line, and `A` the page.
  Out of the text, the mouse moves the page, and at the right edge there is a scroll bar.
- Links go to their place, and Alt+Left comes back. One to the web shows its address, and the browser only opens if you
  say so: `http`, `https` and `mailto`. Programs, scripts and other files are never opened.
- `I` shows the properties of the document: title, author, dates, version, number and size of the pages, fonts, and whether it
  has a password.
- F7 shows small pictures of the pages, F9 the outline of the document, and F6 its layers, to see them or not. The page box takes the names that the document gives its pages.
- `+`, `-` and the wheel change the zoom; `0` fits the width, `1` is the real size and `2` fits the page. `3` shows two
  pages side by side, `R` turns them, Shift+`F` takes the whole screen, and F8 makes the window dark.

F1 lists all the keys. A document with a password asks for it. If a page could not be drawn whole, the reader says so.
When the file changes, it is read again in the same place, once it is whole: with `%%EOF` at its end and its table of objects
where it says. One that needs a password, or a repair, has to be opened again: nobody
keeps the password, and a repair may take long. Nothing is remembered about the
documents. A file of more than 256 MB is not kept in memory nor read again: if another program cuts it short while it is open,
the reader ends.

It does not print, edit, sign or check signatures, nor fill in forms. Blood's window library sets some limits too: it takes
no files dropped on the window, does not say whether the system is dark or light, and on Linux has no dialog for files and
does not talk to screen readers. Arabic and Hebrew are found, selected and copied in the order in which they are read, with
a simple version of the algorithm of Unicode: writing of several directions, one inside another, may come out in another order.

Pages are drawn in another thread. Meanwhile the window goes on: it shows the page as it was, enlarged or shrunk, or blank
if it was never drawn, and what is no longer needed is dropped half way.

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
- In the reader, pages are drawn while the window works, so the parts may cover more than the whole time.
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

| Suite | 525608750 | 929882226 | 840069937 | 301844034 |
|---|---|---|---|---|
| Everyday pages | 320 / 320 | 320 / 320 | 320 / 320 | 320 / 320 |
| Conformance | 99 / 99 | 99 / 99 | 99 / 99 | 99 / 99 |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 | 16 / 16 | 16 / 16 |
| Stability, hostile files | 142 / 142 | 142 / 142 | 142 / 142 | 142 / 142 |
| Stability, mutations | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 |
| Real pages, pdf.js | 791 / 792 | the same | the same | the same |
| Real pages, internet | 2433 / 2433 | the same | the same | the same |
| Fidelity | 0.974 | 0.972 | 0.972 | 0.975 |
| Interactivity | 0.983 | 0.983 | 0.982 | 0.984 |
| **Overall, as the arena computes it** | **0.991** | **0.991** | **0.991** | **0.992** |
| The same, before the work on huge and crowded pages (v0.1.6) | 0.990 | 0.988 | 0.989 | 0.990 |
| The same, before the work on pictures and scans (v0.1.5) | 0.986 | 0.986 | 0.986 | not measured |
| The same, before the work on shared sides (v0.1.3) | 0.984 | 0.982 | 0.982 | not measured |
| The same, before the work on interactivity (v0.1.2) | 0.979 | 0.977 | 0.978 | not measured |
| The same, before the work on fidelity (v0.1.1) | 0.972 | 0.972 | 0.972 | not measured |
| The same, before the work on text (dd64f1f) | 0.966 | 0.966 | 0.966 | not measured |

The first seed is the published one. The next two were drawn at random to measure v0.1.1, and nothing was adjusted to
them. The last one was drawn when this engine was finished, and run once with it and once with v0.1.6: a new one is drawn
for each release. This engine (v0.1.7), v0.1.6 and v0.1.5 were measured on 27 December 2026, and the others the day before.

The real pages do not depend on the seed, and those that count are the ones on which three of the four judges agree here.
Before v0.1.1 they were 779 and 2431, and most of what failed was blank: text in fonts that the file does not carry. No
page that was accepted before is refused now. The arena's published lists have other totals: they come from other versions
of PDFKit and Poppler, and cannot be used without the drawings of its judges, which are not published.

The one that fails, `bug1050040`, is a line of text that reads well. It asks for Times New Roman with a broken copy; the
engine draws it with its own free font, as MuPDF does (its page is the same as ours), and three judges show another of a
slightly different shape.

Fidelity costs some time in the monsters: about 1 s in cebolla and in ovillo, 0.4 to 1.4 s in the enlarged page of babel,
0.3 s in fractal and 0.1 s in infinito. Ordinary pages take the same, and guiones, the page of tiny dashes, a tenth. The
reader draws them away from its window, which stops for up to 0.1 s in guiones and babel; with v0.1.2 it was up to 1.7 s.

A better score is not always a better drawing. All or nothing for every shape on the finer grid gave the same fidelity here,
and took pages of the internet up to 1 level of 255 away from the same pages drawn eight times larger and averaged, by
PDFium, by MuPDF and by this engine. It is only done where the sides are shared.

Memory: the arena notes up to 2.6 GB in the monsters and 3.5 GB in the hostile files. It counts
resident memory, and macOS compresses part of it when it is short. The slowest monster is firmamento, about 7 s;
gigapixel and cebolla take 4 to 6 and the others about 3 or less.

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
[pdf-arena](https://github.com/devruso-php-caca/pdf-arena) at 3377830 (2e92a6a for the Linux results), inside a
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

## Measure a round

[test/arena/results.jsonl](test/arena/results.jsonl) keeps what every engine got: a line for each seed, with the counts, the
scores, the times, the memory and the conditions. So the engine of before is not measured again in each round. On macOS, with
Blood in the PATH and the Python that runs the arena's scripts:

    python3 test/arena/round.py HEAD --before v0.1.0 ARENA ARENA_B ARENA_C

Each ARENA is a checkout prepared as in "Reproduce", with one of the three seeds to compare with: 525608750, 929882226 and
840069937. They share `out/reales`, `out/internet` and `lectores` by links. The command builds both commits, measures what
is not stored, adds it to the file and prints the table of before and after. With `--table` and without arenas it only
prints it. Commit the new lines with the change that they measure.

The engine of before is measured again, by itself, when:

- the arena's scripts or lists change, but not when it only adds readers;
- the machine, macOS, a judge or the pages that the judges agree on change;
- the check of the clock fails: 120 pages of the internet, four times, against the stored times. More than 5% apart, or more
  than the noise if that is higher, and the stored times are not used. It takes less than a minute. The monsters are not in
  it: the arena times them only once, so take a small difference in their times as noise.

If the passes of that check differ from each other by more than 10%, the machine is busy: the command stops without
measuring.

The judges draw again only if they or the lists change. The suites without a clock run at the same time; those with one run
alone, and the command does not start if another measurement is running.

The table also has an estimate of the score on the arena's own Mac, an M1 Pro: the times measured here, 1.45 times longer,
with the arena's own sums and the times of the judges that it publishes. It takes for granted that every page slows down the
same and that nothing else changes, so it is good to choose what to work on, not to announce. `--table` with the arenas
gives it for older results too, while the checkouts keep them.

A seed that was never run is for the last check before a release, because after that it is not new: other seeds need
`--release`, and the table marks the first run of each one.

## Licence

MIT. The stand-in fonts and the glyph list have their own: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

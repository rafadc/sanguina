# Working on sanguina

A PDF engine and a small desktop reader in Blood 0.0.23. Blood has its own agent skill
(in github.com/anomalyco/blood): read it before writing any.

    blood check                                # while working: does it compile
    blood test -k TEXT                         # while working: the tests with TEXT in their names
    blood build --dev sanguina.main -o sanguina-dev      # while working: an engine to try. Slow, the same pixels
    blood build sanguina.main -o sanguina      # the command the arena drives

    blood test --release --timeout 90          # once before handing over, from here on: unit tests, next to the code they test
    python3 test/smoke.py ./sanguina           # draws a page and looks at it
    python3 test/compare.py OLD NEW            # which pages of a sample of PDFs differ between two engines; --all before a merge. It keeps what OLD draws (--time: no)
    python3 test/odd.py ./sanguina             # the odd pages of earlier reviews. Before asking for a review; a reviewer who finds a fault adds its page
    python3 test/gate.py                       # all of the above against main, with the hostile files, the hard pages and the faults of before (docs/gate.md)
    sh reader/build.sh [test]                  # the reader (docs/build.md for Linux)

Needs clang 16 or newer.

## Documents

The README is for who would use sanguina: keep it short, and put the rest in `docs/`.

- [docs/build.md](docs/build.md): before building the command or the reader, above all on Linux, or changing how they are used.
- [docs/downloads.md](docs/downloads.md): before changing what a version brings to download, or what macOS says of it.
- [docs/reader.md](docs/reader.md): before changing what the reader does, its keys or its limits, and to write the change there.
- [docs/results.md](docs/results.md): before saying anything about the score, and after running a whole suite.
- [COVERAGE.md](COVERAGE.md): what is done of PDF 2.0, clause by clause. Change it with what the engine draws.
- [docs/testing.md](docs/testing.md): before handing over a change, merging or releasing, when a test passes its time, and before
  changing a check: what each one looks for, how long it takes and when it is run.
- [docs/gate.md](docs/gate.md): before asking for the review of a change in the engine, and to add a page that showed a fault.
- [docs/measuring.md](docs/measuring.md): before measuring against the arena, comparing two versions or looking for a slow part.
- [docs/knowledge/](docs/knowledge/index.md): what the code does not say by itself, one card for each part. Read the card before changing
  that part. If your change makes a card untrue, or you try something and leave it out, change the card in the same pull request.

## Layout

- `app/main.blood`: the arena's adapter protocol. `engine/`: everything else, namespace `sg`.
- `reader/`: the desktop reader, a package of its own that `reader/build.sh` puts next to the engine in a temporary
  folder. In the same package or workspace, `blood build sanguina.main` would have to download `ui` first.
  Pages are drawn in another thread (`work`); to drop one, its scope is cancelled, and the engine looks at that with the clock.
- `obj` lexer and values; `doc` cross-references, repair, object cache, page tree; `crypt`, `flate` and the image
  codecs (`jpeg`, with `arith` and `ljpeg` for its rarer kinds, `jpx`, `jbig2`, `ccitt`, `mq`); `brotli`;
  `page` page boxes and `Doc.draw`.
- `skim` finds a page far down in a tree of very many levels, with many threads.
- `pieces` cuts a huge content, of the page or of a form, and runs the pieces in many threads; `wide` inflates a long stream in many threads.
- `interp` runs a content stream, or a piece of one, in one thread, and writes a `Scene`: flat lists of edges, clips, paints
  and operations. `scene` draws it in bands of rows, in parallel. `raster` has coverage, `path`
  flattening and strokes, `shade` shadings and tiles, `image`, `color`, `func`, `font`, `face` (outlines of glyphs),
  `hint` (programs of TrueType glyphs, only for the fonts that cannot do without them),
  `profile` ICC profiles with a table, `batch` calculator functions over many points at once.
- `ink` makes an isolated group of four inks blend in them, if it has only plain colours: it is painted twice and put together.
- `annot` draws the annotations and fields that bring no drawing, with `rtl` for Arabic and Hebrew. `system` looks for fonts in the
  folders of the system, and `Doc.draw_whole` there draws the page again with them.
- `leap` reads a JPEG scan without restart markers in many threads, each from a place in the middle, and joins them where they meet.
- `nest` paints opaque shapes under clips that are one inside another, with 64 points in each pixel, where a band is crowded with them.
- `later` keeps the pictures of a page waiting until its content is read, and then many threads unpack them at once.
- `speck` has the shapes smaller than a pixel: where a band is crowded with them they share out each pixel, with no finer grid.
  In the threads of `pieces`, long runs of them, and thin or long strokes, are added up as they are read and never listed (`Dots`, `Sums`).
- `seam` paints pictures that lie side by side, as the strips of a scan: they share out the pixels where they meet.
- `text` reads a page: `Gen` runs with `reads` on, does nothing but the text, and the letters are put in reading order.
  `bidi` turns the lines that go from right to left, and `actual` has what the document says that a piece stands for.
- `layers` has the list of layers (optional content). `Doc.shown` is what somebody chose of them, by the number of their objects;
  `Doc.hidden` in `interp` decides, and is given the reference, not the dictionary.
- `nav` has the links of a page and the places they go to, and the outline and the labels of the pages. `info` has what a document
  says about itself.
- In `reader/`: `main` has the window and the two threads, `find` the search, `select` the selection, `travel` links and history,
  `panel` the outline, `layers` the layers (`App.again` draws and reads all again without moving), `strip` the small pages, `facts` the properties, `again` a file that changes (a thread looks at it), `open`
  choosing a file (`asked.m`: the one that macOS asks for), `views` turns, fits, pairs and the list of keys.
- `.github/workflows/downloads.yml` builds what people download when a tag is pushed, `tools/pack.sh` puts it in files, and
  `test/window.py` looks for a page in a picture of the screen. If a job finds no machine: `gh run rerun ID --failed`.
- `prof` times the parts for `--profile`. A new slow part goes between `enter` and `leave`; look first at where time goes.
- `font_data.blood` is generated data (stand-in fonts, glyph names), and so is `cmap_data.blood` (encodings of Asian
  fonts, by `tools/cmaps.py`) and `brotli_data.blood` (by `tools/brotli.py`). Don't edit them by hand.

## Rules

- A PDF is hostile input. Every count, length, index, recursion and allocation that comes from a file
  needs a bound. Nothing may trap, hang or grow without limit.
- A page that is not wholly drawn must say so (`partial`).
- Never recognise a file, a name, a seed or a generator. A fast path checks its own conditions and
  falls back to the slow one.
- Never copy or translate code from another reader. The classic ones (MuPDF, PDFium, Poppler, pdf.js...) may be read for
  ideas only: several are AGPL or GPL. Never look at the source of the readers that compete in PDF Arena, only at their
  published times and results.
- Third-party data needs a compatible licence and its notice in `THIRD-PARTY-NOTICES.md`.
- Simple code, few files, one check for each piece that is not trivial.
- Everything in English. No PDFs in the repo.

## Traps of the compiler

- `(if c { a.x } else { a.y })[i]` copies the whole vector. Index inside each branch.
- Only reachable code is checked, and errors come in phases: build again after fixing.
- A function that ends in a parallel loop needs `needs { std.tasks.Tasks }`, and so do its callers.

## Measuring

See "Reproduce" in `docs/measuring.md`. Update the table of `docs/results.md`, and the score in the README, whenever you run a
whole suite.

To compare with an earlier version: `test/arena/round.py` (`docs/measuring.md`, "Measure a round"). It decides whether
the old engine must be measured again; don't do it by hand, nor edit `test/arena/results.jsonl`. No new seeds except before a release. A change
that is seen from outside goes in `CHANGELOG.md`, under Unreleased.

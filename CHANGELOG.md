# Changelog

What changes for whoever uses sanguina. Each version has its figures in the [arena](https://pdf-arena.com), on a MacBook
with an Apple M4 and 16 GB. They come from [results.jsonl](test/arena/results.jsonl), which also has the times and the
memory, and `python3 test/arena/round.py --check` fails if they are not those. The columns are seeds: each writes the
arena's files in another way. The README says what these numbers do not prove.

## Unreleased

Nothing yet.

## 0.1.2 (2026-12-26)

Pages closer to the exact drawing, where many sides meet in a pixel.

- Where more sides pass than there are pixels, coverage is worked out on a grid two or four times finer. Ordinary pages
  seldom need it, and take the same time.
- A page that is not a whole number of pixels is cut at its edge, not stretched to fill the last one.
- Patterns and groups drawn as shrunk pictures are read between their points, not at the nearest one.
- The measurements are kept in the repository, and one command compares two versions (README, "Measure a round").

Known cost: crowded pages take longer, also when zooming in the reader. The worst of the arena's, cebolla, takes about 1 s
more.

Against 0.1.1. Measured at 9ee1367; only texts, results and the number of the version changed after it.

<!-- figures 9ee1367 fd46941 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 790 / 792 → 791 / 792 | 790 / 792 → 791 / 792 | 790 / 792 → 791 / 792 |
| Fidelity | 0.937 → 0.968 | 0.936 → 0.961 | 0.938 → 0.962 |
| Interactivity | 0.923 → 0.928 | 0.924 → 0.926 | 0.924 → 0.927 |
| **Overall, as the arena computes it** | 0.972 → 0.979 | 0.972 → 0.977 | 0.972 → 0.978 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations, internet.

On a seed that no engine had seen before, 716626589, run once: the same suites full, 791 / 792 of pdf.js, fidelity 0.966,
interactivity 0.928, overall 0.979.

## 0.1.1 (2026-12-26)

Mostly text: pages that came out blank now have their letters, and a page that lacks something says so.

- Chinese, Japanese and Korean text in fonts that the file does not carry. The encodings that PDF only names are inside the
  engine; the letters come from macOS's Arial Unicode.
- On macOS, Arial, Times New Roman, Georgia, Verdana and six more families come from the system when a document names them
  without carrying them.
- Files whose empty password is the owner's, not the user's, open.
- Type 3 fonts may name their codes by a known encoding, and CFF fonts may use the Expert one.
- Gradients keep their narrow stripes.
- Which TrueType fonts run the programs of their glyphs depends on what those programs do, not on a list of names.
- A missing letter, an unknown encoding or a picture that cannot be read marks the page as partial.

Known limits: pictures compressed with Brotli are not read. Without macOS's fonts, only the letters of western Europe are
there.

Against 0.1.0. Measured at 31bdac6; only the README and the number of the version changed after it.

<!-- figures 31bdac6 dd64f1f 2026-12-26 -->
| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Real pages, pdf.js | 779 / 792 → 790 / 792 | 779 / 792 → 790 / 792 | 779 / 792 → 790 / 792 |
| Real pages, internet | 2431 / 2433 → 2433 / 2433 | 2431 / 2433 → 2433 / 2433 | 2431 / 2433 → 2433 / 2433 |
| Fidelity | 0.937 | 0.936 | 0.938 |
| Interactivity | 0.902 → 0.926 | 0.904 → 0.926 | 0.904 → 0.925 |
| **Overall, as the arena computes it** | 0.966 → 0.972 | 0.966 → 0.972 | 0.966 → 0.972 |

Full before and after: everyday pages, conformance, monsters, hostile files, mutations.

## 0.1.0 (2026-12-26)

First version of the engine and of its small desktop reader, both written in Blood 0.0.23.

- The engine draws PDF pages with its own parser, fonts, image codecs, colour, transparency and rasteriser.
- `sanguina FILE.pdf SIDE PREFIX PAGE...` draws pages to PPM files, with the arena's adapter protocol.
- `--profile FILE` writes where the time of each page goes, in the command and in the reader.
- It builds on Linux x86-64 and macOS arm64.

Known limits: some Chinese and Japanese pages come out blank, and not every page that lacks something says so.

<!-- figures dd64f1f 2026-12-26 -->
| Suite | 525608750 | 929882226 (first run) | 840069937 (first run) |
|---|---|---|---|
| Real pages, pdf.js | 779 / 792 | 779 / 792 | 779 / 792 |
| Real pages, internet | 2431 / 2433 | 2431 / 2433 | 2431 / 2433 |
| Fidelity | 0.937 | 0.936 | 0.938 |
| Interactivity | 0.902 | 0.904 | 0.904 |
| **Overall, as the arena computes it** | 0.966 | 0.966 | 0.966 |

Full: everyday pages, conformance, monsters, hostile files, mutations.

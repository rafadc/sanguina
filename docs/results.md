# Results

[PDF Arena](https://pdf-arena.com) is a set of tests that compares PDF readers: whether they draw the right thing, how
long they take, and what they do with broken or hostile files. These are the results of sanguina, measured here with its
scripts, not by the arena. How to repeat them is in [measuring.md](measuring.md).

## macOS

Measured with the arena's own scripts, unchanged, on a MacBook with an Apple M4 (4 fast cores and 6 efficient ones) and
16 GB, macOS 27.2.1, on mains power and in use by its owner. The arena measures on an M1 Pro with 32 GB. No process
could take more than 8 GB of real memory, watched from outside. All four judges ran here: MuPDF 1.28.7, PDFium 8206,
Poppler 26.12.0 and PDFKit.

### v0.3.4

One whole round, on 2 January 2027, with the arena at 1b47b15 and a new seed, 123107003. The engine is c7b1479, that of the version but for its number, and v0.3.3 was measured with the same seed and the same files.
**It was measured here, not by the arena.** The arena's own figure for v0.3.3 is 99.448, with another seed and another computer: it does not compare with these.

| | v0.3.3 | v0.3.4 |
|---|---|---|
| **Overall, out of 100, by the arena's sums** | **99.285** | **99.609** |
| The same, as if all took 1.45 times longer | 99.235 | 99.584 |
| Conformance | 482 / 489 | 489 / 489 |
| Everyday pages | | 408 / 408 |
| Text | | 177 / 177 |
| Real PDFs of pdf.js | | 792 / 792 |
| Surprise PDFs | 1261 / 1263 | 1260 / 1263 |
| Hard pages, out of 100 | 99.027 | 99.027 |
| Interactivity, out of 100 | 99.93 | 99.99 |
| Stability, hostile files | 318 / 318 | 318 / 318 |
| Stability, mutations | 150 / 150 | 150 / 150 |
| What turning pages takes off the overall, in points of 100 | 0.0255 | 0.0041 |
| The same, as if all took 1.45 times longer | 0.0932 | 0.0431 |

- **Page 1 of 3248349, a surprise PDF, passes with v0.3.3 and not with this version.** Between its coloured cells there is a real gap of 0.24 points, and it is kept.
- Two hostile files, `forms_casi_iguales` and `forms_diez_veces`, take up to 33 s of the 45 that they are allowed there, in both versions.
- `copias_colores` seemed to take 16% longer than in v0.3.3, by a mistake of measurement. In ten turns, with the instructions counted, both take the same: 0.4% fewer instructions now, and equal cycles, memory and time.
- The 490 unit tests pass on macOS.
- What was seen on Linux is [further down](#v034-on-linux).

### v0.3.3

**The whole score was not measured again**, so there is no total here: the last one is of [v0.3.1](#v031). These parts were, on 1 January 2027, on mains power, with the engine of 6c34a1d, which is that of the version but for its number.
The everyday pages, the surprise PDFs, the real documents and what is compared with 613fbbc are of 92be842, before the last two corrections ([192](https://github.com/rafadc/sanguina/pull/192) and [193](https://github.com/rafadc/sanguina/pull/193)).
The arena was at 5c64ab2d, with the files of its tests that changed up to 9ac6c22c.

| Suite | 647351059 | 512907364 |
|---|---|---|
| Conformance | 353 / 353 | 353 / 353 |
| Everyday pages, with 92be842 | 408 / 408 | 407 / 408 |
| Text | 177 / 177 | 177 / 177 |
| Stability, hostile files | 288 / 288 | 288 / 288 |
| Stability, mutations | 150 / 150 | 150 / 150 |

- The everyday page that fails is 401, as in v0.3.1.
- Surprise PDFs, judged without Ghostscript, which the arena does use: 1268 / 1268 with seed 792533160 and 1326 / 1326 with 1000001, of the pages on which the other four judges agree. 0111810, the page that failed in the arena with v0.3.1, is good now.
- The real pages of pdf.js and the internet were drawn, and none changes from 92be842 to 6c34a1d, but they were not scored. Nor were the hard pages. Interactivity was not measured.
- No hard page is partial. With seed 904417731, those that are not in the tables below take the same as in v0.3.2, within 5%, but for page 2 of babel: 0.579 → 0.502 s.

Copies of groups are sharper, and take longer. **From v0.3.2 to this version**, in turns, the distance from the arena's answer in levels of 255:

| | 904417731 | 647351059 | 512907364 | 792533160 | 525608750 |
|---|---|---|---|---|---|
| infinito, page 1 | 0.262 → 0.249 | 0.217 → 0.167 | 0.253 → 0.189 | 0.630 → 0.382 | 0.264 → 0.161 |
| infinito, page 982335 | 0.384 → 0.255 | 0.030 → 0.027 | 0.247 → 0.149 | 0.375 → 0.273 | 0.276 → 0.212 |
| infinito, page 999999 | 0.230 → 0.175 | 0.018 → 0.018 | 0.534 → 0.346 | 0.257 → 0.153 | 0.245 → 0.218 |
| fractal | 0.508 → 0.392 | 0.489 → 0.389 | 0.513 → 0.397 | 0.470 → 0.377 | 0.506 → 0.405 |

And the seconds:

| | 904417731 | 647351059 | 512907364 | 792533160 | 525608750 |
|---|---|---|---|---|---|
| infinito, page 1 | 0.125 → 0.186 | 0.106 → 0.191 | 0.109 → 0.153 | 0.160 → 0.190 | 0.068 → 0.134 |
| infinito, page 982335 | 0.439 → 0.523 | 0.375 → 0.409 | 0.379 → 0.440 | 0.468 → 0.453 | 0.422 → 0.470 |
| infinito, page 999999 | 0.420 → 0.501 | 0.380 → 0.409 | 0.453 → 0.502 | 0.386 → 0.454 | 0.424 → 0.496 |
| fractal | 0.286 → 0.320 | 0.269 → 0.287 | 0.282 → 0.317 | 0.295 → 0.340 | 0.289 → 0.304 |

- 19 of the 20 are nearer, and one is the same. fractal is some 20% nearer.
- Page 1 of infinito takes 1.2 to 2 times as long, 0.19 s at most. Its other pages take from 3% less to 19% more, and fractal 5 to 15% more.
- fractal goes from 250 to 310 MB to some 220. infinito takes up to 110 MB more or less, and 593 MB at most.
- Two hostile files take longer than in v0.3.2, with both seeds of the first table: `codigos_rangos` 0.016 → 0.021 s, and `funciones_cosidas` 0.0005 → 0.018 s and 11 → 47 MB. They are partial in both versions.

**Against 613fbbc**, the engine just before the last changes, and not v0.3.2. Both were run by turns:

| Time | 647351059, before | Now | 512907364, before | Now |
|---|---|---|---|---|
| `ocmd_miles`, about 3 s in other runs of before | 3.56 s | 0.004 s | 3.83 s | 0.004 s |
| `letras_translucidas` | 2.77 s | 0.60 s | 3.21 s | 0.71 s |
| `forms_cuartos` | 11.87 s | 11.89 s | 11.82 s | 11.74 s |

- Five pages of real documents with JPEG 2000: 92 → 85, 20.2 → 18.1, 41.0 → 30.3, 25.4 → 22.0 and 32.0 → 21.8 ms. The third goes from 114 to 68 MB and the fifth from 53 to 38.
- 20 real documents take the same, within the noise: 0.7% more in their pages.
- **Hundreds of turned copies of a heavy group may take two to three times as long.** An isolated group of 300 small rectangles, on Linux with 3 threads at side 1000, against v0.3.2. The most found is 12 s more of processor.
  Pages that v0.3.2 finished just before the limit of 30 s may come out partial: with one thread, 9,300 copies of 27 pixels were whole in 3 runs of 4 (27 to 30 s), and now in none of 4. With 7,800 or fewer both are whole, and with 12,000 both partial:

| Copies | Time | Processor |
|---|---|---|
| 2,000 of 27 pixels | 3.6 → 7.6 s | 8.3 → 18.5 s |
| 500 of 60 pixels | 3.7 → 9.7 s | 9.6 → 21.4 s |
| 150 of 120 pixels | 2.6 → 7.1 s | 6.7 → 16.6 s |

### v0.3.2

**The whole score was not measured again**, so there is no total here: the one below is of v0.3.1. These parts were, on 31 December 2026, on mains power, with the arena at 5c64ab2d:

| Suite | 647351059 | 512907364 |
|---|---|---|
| Conformance | 353 / 353 | 353 / 353 |
| Everyday pages | 408 / 408 | 407 / 408 |
| Stability, hostile files | 288 / 288 | 288 / 288 |
| Stability, mutations | 150 / 150 | 150 / 150 |

- **Not all is of the engine of the version**, which is 72f3896 with the turned cells of [PR 153](https://github.com/rafadc/sanguina/pull/153) and the exact sides of copied shapes of [PR 168](https://github.com/rafadc/sanguina/pull/168). That last one came after these measurements. Stability is of 72f3896, and what is said of 792add8 is of an engine somewhat earlier.
- The everyday page that fails is 401, as in v0.3.1.
- Real pages: the files of pdf.js whose drawing changes are judged right. Three pages of the internet change from v0.3.1, by one level, and are judged right. The others were not judged again.
- Hard pages: 11 were compared with v0.3.1, in four writings and with both seeds. All are the same pixel for pixel, but for abismo in writings 2 and 3, by 0.011 levels on average, and with PR 168 it is the same too. babel changes with PR 153, and is as near to its answer.
- Text, interactivity and the surprise PDFs were not measured.

| Time and memory | Before | Now |
|---|---|---|
| `patrones_dobles`, 647351059 | 14.75 s | 0.80 s |
| `patrones_dobles`, 512907364 | 33.10 s, partial | 0.87 s, whole |
| Its memory, with both | 4.1 to 4.6 GB | 0.13 GB |
| infinito, far pages (792add8 against v0.3.1) | 1.5 s, 1.37 GB | 0.38 s, 0.28 GB |
| cebolla (792add8 against v0.3.1) | 2.4 s | 0.6 to 0.7 s |
| `ocmd_miles`, slower than v0.3.1 | 2.46 s | 2.75 s |
| `forms_cuartos`, slower than v0.3.1 | 11.65 s | 11.93 s |

- Documents with AES-256 whose password is checked in full open about 2.7 times faster. On Linux it was almost five.
- Turned patterns, PR 153 against 72f3896, at 1008 and 3000 pixels: `perf_patterns_tiling_images` -31 and -32%, `issue21878` -35 and -38%, `perf_patterns_tiling_colored` -27 and -30%. babel -27%, and enlarged -18 and -23%.

### v0.3.1

Measured on 31 December 2026 with two seeds and the arena at 5c64ab2d, but for the parts of fe30a05 (below), which are with it at 872c6a20, of some hours before. In between it went to 353 tests of conformance
and 288 hostile files.

| Suite | 647351059 | 512907364 |
|---|---|---|
| Everyday pages | 408 / 408 | 407 / 408 |
| Text | 177 / 177 | 177 / 177 |
| Conformance | 353 / 353 | 353 / 353 |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 |
| The monsters in other writings | 48 / 48 | 48 / 48 |
| Stability, hostile files | 288 / 288 | 288 / 288 |
| Stability, mutations | 150 / 150 | 150 / 150 |
| Real pages, pdf.js | 796 / 796 | 796 / 796 |
| Real pages, internet | 2429 / 2429 | 2429 / 2429 |
| Real pages, surprise | 1404 / 1404 | 1311 / 1312 |
| Hard pages, by how near they are | 0.9910 | 0.9875 |
| Interactivity | 1.000 | 1.000 |
| **Overall, as the arena computes it** | **0.9977** | **0.9939** |
| The same for v0.3.0, on this Mac, with the arena before the tests of that day | 0.9624 | 0.9738 |
| Interactivity, estimate for the arena's M1 Pro | 0.9999 | 0.9998 |
| Overall, estimate for the arena's M1 Pro | 0.9977 | 0.9939 |
| Internet: turn a page / open / zoom, ms | 1.2 / 2.7 / 4.8 | 1.2 / 2.6 / 4.7 |
| Slowest monster, s | 6.7 gigapixel | 6.8 gigapixel |
| Slowest in another writing, s | 8.2 gigapixel, writing 3 | 7.1 gigapixel, writing 2 |
| All the monsters, s | 21.2 | 19.6 |
| Most memory, monsters / hostile, MB | 3768 / 4280 | 3510 / 4326 |

- **It is not one round of one engine.** Conformance and text are of d4cd888, the last one; the everyday pages and the real ones of pdf.js and the internet, of ddac831; stability, of 298d21a; the hard pages, interactivity and the surprise PDFs, of fe30a05.
  The arena's program does not join parts of different engines, so the two totals were worked out from them with its formula. The same sum gives exactly the totals that it gave to fe30a05.
- 298d21a finds a key sooner in dictionaries of many keys. The 64 drawings of the hard pages came out with it as with fe30a05. ddac831 is the one where the letters of one text object no longer mix.
- **The engine of the version is d4cd888**, one change after ddac831: text with no opacity leaves what is below it, a fault that only ddac831 had. Besides conformance and text, the 386 unit tests were run with it on the Mac,
  and the standard checks on Linux: no page of a sample of 1,181 files changed against ddac831.
- What is left: how near the hard pages are takes away 0.0023 and 0.0031; with 512907364, also one everyday page, which v0.3.0 fails too, 0.0024, and one of the surprise PDFs, 0.0005.
- By the arena's own measure, v0.3.0 passes 344 of the 353 tests of conformance.
- Text was also run with a third seed, 980886247: 177 of 177.
- helipuerto, writing 1 of 512907364, goes from 2.92 s and 8.8 GB in v0.3.0 to 1.63 s and 2.1 GB in 298d21a.
- Slower than v0.3.0, and all accepted: the hostile files `blancos_dobles`, 0.84 → 1.11 s, `flate_dos_veces`, 0.43 → 0.57 s, and `bomba_flate`, 0.37 → 0.42 s. `flujo_repetido` uses 4.2 GB, and used 3.5.
- Thousands of very large translucent letters in one text object take 3 to 5 times longer since ddac831, in line with their number: `letras_translucidas`, 0.55 → 2.74 s. [v0.3.3](#v033) paints them sooner.
- With seed 512907364 the arena's own generator fails at `jbig2_dobles`. That file was made by hand, with the largest size that it allows.
- `results.jsonl` does not have these rounds: `round.py` lacked the text and the sums of now until 1 January 2027.
- What was seen on Linux, with earlier engines, is [further down](#v031-on-linux).

### v0.3.0

**0.9738 by the rules of now**, on the MacBook with an M4 of this section, with seed 512907364:

| Part | Result | Note | Arena at |
|---|---|---|---|
| Hard pages, by how near they are | 16 / 16 drawn | 0.9845 | 87e449d1 |
| Interactivity | | 0.9998 | 87e449d1 |
| Stability | 277 / 277 and 150 / 150 | 1 | 87e449d1 |
| Conformance | 237 / 239 | 0.9916 | 112527f3 |
| Everyday pages | 407 / 408 | 0.9975 | 112527f3 |
| Text | 174 / 177 | 0.9831 | 112527f3 |
| Real PDFs: pdf.js and surprise | 795 / 796 and 1311 / 1312 | 0.9991 | 112527f3 |
| **Overall: the mean of the first four, times each of the other three** | | **0.9738** | |

- These rules are of the evening of 30 December 2026 (112527f3). On 31 December, at 61c43e93, the sums are the same. Since then the arena has corrected the width of one letter in the answer of a page of
  text, 133, and what ends in the 5 s after its time always fails.
- It is put together from two states of the arena, as the table says, and not from one round. `results.jsonl` has the one at 87e449d1, and not the other parts.
- What fails: `type3_modo` and `tinta_diminuta` in conformance; pages 105, 124 and 172 of text, the same with seed 980886247; `bug1050040` of pdf.js; page 1 of 4272707 of the surprise PDFs; and page 401 of
  the everyday ones, only in the close look, where MuPDF, PDFium, Poppler and PDFKit fail too on this Mac.
- The real PDFs were judged without Ghostscript, which the arena does use.

**The round of 87e449d1**, by the rules of before:

Measured on 30 December 2026 with the arena at 87e449d1 and one seed, 512907364, with the engine of c50da4b, which is that of the version but for its number. `results.jsonl` does not
mark the seed as new.

| Suite | 512907364 |
|---|---|
| Everyday pages | 400 / 400 |
| Conformance | 234 / 236 |
| Performance (monsters drawn and accepted) | 16 / 16 |
| The monsters in other writings | 48 / 48 |
| Stability, hostile files | 277 / 277 |
| Stability, mutations | 150 / 150 |
| Real pages, pdf.js | 791 / 792 |
| Real pages, internet | 2429 / 2429 |
| Real pages, surprise | 1253 / 1254 |
| Hard pages, by how near they are | 0.984 |
| Interactivity | 1.000 |
| **Overall, as the arena computes it** | 0.993 |
| Interactivity, estimate for the arena's M1 Pro | 0.9998 |
| Overall, estimate for the arena's M1 Pro | 0.9935 |
| Internet: turn a page / open / zoom, ms | 1.6 / 2.6 / 4.8 |
| Slowest monster, s | 6.4 gigapixel |
| Slowest in another writing, s | 7.0 gigapixel, writing 2 |
| All the monsters, s | 19.8 |
| Most memory, monsters / hostile, MB | 3506 / 4359 |

**The 0.993 of this table does not compare with the 0.9738 above**: later that day the arena added an axis for text and changed its formula.

**Nor does it compare with those below.** At 87e449d1 the arena had already changed how it scores: it has no fidelity apart, counts how near each hard page is inside performance, draws PDFs of
the internet by lot in each round, and has 277 hostile files, with 45 s for each. With that arena and another seed, 638306376, v0.2.1 got 0.966, and this version, before the work
on pictures that touch, 0.994. Those two rounds are not in `results.jsonl`.

- What is left: how near the hard pages are takes away 0.0039, conformance 0.0021 and the real pages 0.0005.
- Two pages of conformance fail, `type3_modo`, where the arena says that its test is wrong ([ideas left out](knowledge/left-out.md)), and `tinta_diminuta`; one of pdf.js, `bug1050040`, as before; and one of the surprise PDFs, page 1 of 4272707.
- The memory in the table is of the hard pages as the arena gives them. In another writing helipuerto took 6.9 GB, and the most that a process held, with what macOS
  compresses, was 8.1 GB. The limit was 12 GB here, and not the 8 of the rounds below; the arena allows 24.
- It was not measured by turns against v0.2.1, so there are no times of before beside these.

### After v0.2.1

Main at 5e55e98, measured on 29 December 2026 beside v0.2.1 (v0.2.1 → 5e55e98), with the arena at f390635b and only the published seed. It is not a version:
that is measured with the other seeds and a new one.

| Suite | 525608750 |
|---|---|
| Everyday pages | 320 / 320 |
| Conformance | 101 / 101 |
| Performance (monsters drawn and accepted) | 16 / 16 |
| The monsters in other writings | 48 / 48 |
| Stability, hostile files | 199 / 199 |
| Stability, mutations | 150 / 150 |
| Real pages, pdf.js | 791 / 792 |
| Real pages, internet | 2433 / 2433 |
| Fidelity | 0.978 → 0.987 |
| Interactivity | 0.989 |
| **Overall, as the arena computes it** | 0.993 → 0.995 |
| Interactivity, estimate for the arena's M1 Pro | 0.9848 → 0.9846 |
| Overall, estimate for the arena's M1 Pro | 0.9924 → 0.9941 |
| Internet: turn a page / open / zoom, ms | 1.8 / 2.7 / 5.0 → 1.7 / 3.6 / 5.1 |
| Slowest monster, s | 12.9 gigapixel → 7.9 gigapixel |
| All the monsters, s | 41.0 → 29.0 |
| Most memory, monsters / hostile, MB | 2670 / 3351 → 3425 / 2336 |

No page is partial and nothing stops by a trap. Opening pages in 3.6 ms and not in 2.7 is noise: by turns it is the same (below).

**The hard pages, by turns**, 1008 pixels: the median, and from the least to the most where it matters. The memory is what the process holds, without the pages of the
file. The load of the computer was under 5 before starting, and up to 15 with the work itself. Distances are in levels of 255.

| Page | Turns | s | s of processor | MB | Distance |
|---|---|---|---|---|---|
| abismo | 10 | 0.54 (0.52 to 0.57) → 0.43 (0.42 to 0.45) | 4.24 → 3.66 | 1712 → 1627 | no answer |
| malla | 5 | 3.13 → 0.36 | 3.17 → 2.72 | 304 → 398 | no answer |
| oraculo | 5 | 1.49 → 1.31 | 12.8 → 11.2 | 26 → 33 | 0.318 |
| ovillo | 5 | 1.86 → 1.72 | 16.0 → 14.7 | 1245 → 1334 | 0.483 → 0.397 |
| babel | 5 | 0.03 | 0.23 | 15 → 14 | 0.629 → 0.328 |
| babel, enlarged | 5 | 0.42 → 0.28 | 2.20 → 1.59 | 229 → 221 | 0.427 → 0.333 |
| cebolla | 3 | 4.34 → 2.03 | 36.9 → 8.9 | 715 → 1140 | 0.301 → 0.111 |
| helipuerto | 3 | 1.81 → 1.56 | 14.9 → 13.7 | 2170 → 2150 | 0.157 |
| enigma | 3 | 2.43 → 2.41 | 21.2 | 77 → 71 | 0.052 |
| fractal | 3 | 0.48 → 0.11 | 1.18 → 0.79 | 60 → 208 | 0.824 → 0.190 |
| infinito | 3 | 0.15 → 0.05 | 0.39 → 0.30 | 217 → 320 | 0.485 → 0.246 |
| guiones | 3 | 0.04 | 0.34 → 0.35 | 13 | 0.276 → 0.116 |
| firmamento, in its four writings | 2 | 6.6 to 7.3 → 6.5 to 6.9 | 61 to 66 → 59 to 62 | 36 to 50 → 40 to 43 | 0.056 |
| gigapixel, in its four writings | 2 | 9.4 to 15.5 → 5.1 to 8.2 | 16 to 17 → 26 | 83 to 248 → 990 to 1140 | 0.106 |

- The giant page came out in ten ways in ten turns with v0.2.1, and in one now.
- The times of gigapixel spread because its file, of 2.5 GB, is not always in memory: the least ones say more, 9.4 → 5.1 s.

**Pages of the internet, by turns**, three series of six rounds, the geometric mean against v0.2.1: turning, 576 pages of about 2.2 ms, +0.7%, −2.3% and +2.1%;
opening, 60 pages of 2.8 ms, −0.3%, −0.5% and −0.6%; enlarging, 60 pages of 5.0 ms, −0.9%, −1.9% and −1.0%. So they are the same.

**Slower:** six pages of the eleven that looked so, drawn 30 times each by turns, with the same pixels as before:

| Page | ms |
|---|---|
| 3949439, page 11, enlarged | 9.96 → 11.38 (+14%) |
| 5163761, page 1, enlarged | 3.98 → 4.36 (+9%) |
| 7719563, page 2, enlarged | 7.04 → 7.64 (+8%) |
| 5612918, page 15 | 6.36 → 6.76 (+6%) |
| 1811171, page 2 | 1.95 → 2.04 (+5%) |
| 1716169, page 4 | 1.39 → 1.46 (+5%) |

In the first two the profile says where: "paths: long ones" takes 2.6 times as long, 0.88 → 2.27 ms and 0.24 → 0.67. The others were not looked into.

PR 53 gives back about half of that. By turns again, 30 times each, at 1000 pixels, with the same pixels:

| Page | v0.2.1, ms | Before PR 53 | With PR 53 |
|---|---|---|---|
| 3949439, page 11 | 4.12 | 5.65 (+37%) | 4.86 (+18%) |
| 5163761, page 1 | 2.17 | 2.64 (+21%) | 2.34 (+8%) |
| 7719563, page 2 | 4.86 | 5.40 (+11%) | 5.06 (+4%) |

Enlarged, 4 to 5% is left in the three. "paths: long ones" still takes about twice what it did in v0.2.1, 0.59 → 1.09 ms and 0.24 → 0.49.

### v0.2.1

Measured on 28 December 2026 with the arena at f390635b, beside v0.1.9 (v0.1.9 → v0.2.1). Since 3377830 the arena has more hostile
files, two more pages of conformance, other hard pages and three other writings of each, so v0.1.9 has not the figures here that it has
further down. v0.2.0 was not measured on macOS.

| Suite | 525608750 | 929882226 | 840069937 |
|---|---|---|---|
| Everyday pages | 320 / 320 | 320 / 320 | 320 / 320 |
| Conformance | 101 / 101 | 101 / 101 | 101 / 101 |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 | 16 / 16 |
| The monsters in other writings | 48 / 48 | 48 / 48 | 48 / 48 |
| Stability, hostile files | 195 / 199 → 199 / 199 | 195 / 199 → 199 / 199 | 195 / 199 → 199 / 199 |
| Stability, mutations | 150 / 150 | 150 / 150 | 150 / 150 |
| Real pages, pdf.js | 791 / 792 | 791 / 792 | 791 / 792 |
| Real pages, internet | 2433 / 2433 | 2433 / 2433 | 2433 / 2433 |
| Fidelity | 0.974 → 0.978 | 0.969 → 0.972 | 0.968 → 0.972 |
| Interactivity | 0.988 → 0.989 | 0.987 → 0.988 | 0.989 |
| **Overall, as the arena computes it** | 0.988 → 0.993 | 0.987 → 0.992 | 0.987 → 0.992 |
| Interactivity, as if all took 1.45 times longer | 0.9777 → 0.9778 | 0.9701 → 0.9774 | 0.9785 → 0.9790 |
| Overall, as if all took 1.45 times longer | 0.9862 → 0.9910 | 0.9837 → 0.9896 | 0.9852 → 0.9900 |
| Turn a page, as if all took 1.45 times longer | 0.988 → 0.987 | 0.980 → 0.986 | 0.985 → 0.988 |
| Zoom, as if all took 1.45 times longer | 0.992 → 0.990 | 0.979 → 0.991 | 0.994 → 0.992 |
| Giant page, as if all took 1.45 times longer | 0.725 → 0.739 | 0.741 → 0.729 | 0.742 → 0.744 |
| Internet: turn a page / open / zoom, ms | 1.7 / 2.7 / 5.0 → 1.8 / 2.7 / 5.0 | 2.0 / 3.6 / 5.3 → 1.8 / 2.7 / 5.0 | 1.9 / 2.7 / 4.9 → 1.7 / 2.7 / 5.0 |
| Slowest monster, s | 12.8 gigapixel → 12.9 gigapixel | 13.9 gigapixel → 13.8 gigapixel | 13.6 gigapixel → 13.5 gigapixel |
| All the monsters, s | 40.6 → 41.0 | 42.7 → 43.8 | 43.5 → 44.1 |

- v0.1.9 fails four hostile files: two pass 8 GB and two do not end. It also stops by a trap in three that the arena does not count. v0.2.1
  does none of that.
- Fidelity goes up in oraculo, from 1.19 to 0.64 levels of 255 with 840069937, and in guiones, from 0.36 to 0.21. fractal is a little further,
  0.79 → 0.83 ([monsters](knowledge/monsters.md)).
- **Slower:** malla, the page of shaded triangles, about 16% in all its writings and seeds: 2.71 → 3.14 s, by turns, five times each.
  cebolla seems to take 4 to 7% more, but the noise is as large.
- The giant page takes the same: 0.52 s (0.51 to 0.54) → 0.53 (0.52 to 0.53), by turns, five times each. But v0.2.1 does not draw exactly the
  same pixels each time, and v0.1.9 did.
- Pages of the internet take the same: by turns, four times each, 0.4% more to turn and to open, and 3% less to enlarge. In the round
  with 929882226, v0.1.9 opened pages in 3.6 ms and not in 2.7: that is noise, and most of what interactivity gains there is that.
- gigapixel takes 13 to 14 s with both, and 4 before: the arena's file is another.
- helipuerto, written inside a form, takes 7.1 to 7.9 GB with what macOS compresses, just under the limit of 8 GB that is set here.
- What is left, as if all took 1.45 times longer, with 525608750 (0.9910): fidelity takes away 0.0044, the giant page 0.0033, turning
  pages 0.0007 and enlarging 0.0005. That is too much time: the published times of v0.1.9 say that the arena's M1 Pro takes 1.0 to 1.4 times
  ours, by the kind of page. So the giant page takes about 0.0027, and turning and enlarging 0.0001 each
  ([how the arena scores](knowledge/arena-score.md#where-the-margin-is)).

### v0.1.9 and before

With the arena as it was at 3377830.

| Suite | 525608750 | 935381044 | 759649128 | 929882226 | 840069937 | 301844034 |
|---|---|---|---|---|---|---|
| Everyday pages | 320 / 320 | 320 / 320 |  |  |  |  |
| Conformance | 99 / 99 | 99 / 99 |  |  |  |  |
| Performance (monsters drawn and accepted) | 16 / 16 | 16 / 16 |  |  |  |  |
| Stability, hostile files | 142 / 142 | 142 / 142 |  |  |  |  |
| Stability, mutations | 150 / 150 | 150 / 150 |  |  |  |  |
| Real pages, pdf.js | 791 / 792 | the same |  |  |  |  |
| Real pages, internet | 2433 / 2433 | the same |  |  |  |  |
| Fidelity | 0.974 | 0.975 |  |  |  |  |
| Interactivity | 0.991 | 0.989 |  |  |  |  |
| **Overall, as the arena computes it** | **0.993** | **0.993** | not measured | not measured | not measured | not measured |
| The same, before the work on the giant page (v0.1.8) | 0.991 | 0.992 | 0.991 | not measured | not measured | not measured |
| The same, before the work on letters and photographs (v0.1.7) | 0.991 | not measured | 0.990 | 0.991 | 0.991 | 0.992 |
| The same, before the work on huge and crowded pages (v0.1.6) | 0.990 | not measured | not measured | 0.988 | 0.989 | 0.990 |
| The same, before the work on pictures and scans (v0.1.5) | 0.986 | not measured | not measured | 0.986 | 0.986 | not measured |
| The same, before the work on shared sides (v0.1.3) | 0.984 | not measured | not measured | 0.982 | 0.982 | not measured |
| The same, before the work on interactivity (v0.1.2) | 0.979 | not measured | not measured | 0.977 | 0.978 | not measured |
| The same, before the work on fidelity (v0.1.1) | 0.972 | not measured | not measured | 0.972 | 0.972 | not measured |
| The same, before the work on text (dd64f1f) | 0.966 | not measured | not measured | 0.966 | 0.966 | not measured |

The first seed is the published one. The second was drawn when v0.1.9 was finished, and run once with it and once
with v0.1.8, one after the other: a new one is drawn for each release. The third was the new one of v0.1.8 and the last one that of
v0.1.7, and both had the same suites full. The other two were drawn at random to measure v0.1.1, and nothing was adjusted to them.
v0.1.9, v0.1.8, v0.1.7, v0.1.6 and v0.1.5 were measured on 27 December 2026, and the others the day before. v0.1.7 opened
pages slower in its run with the third seed than in the others, and part of that difference is noise.

The engine of v0.1.9 was measured at aeccfb3 with the first seed and at f781af3 with the second: between them only the number of the
version changes. v0.1.8 was measured again just before it with the first seed. Interactivity goes from 0.982 to 0.991 with that one,
and from 0.985 to 0.989 with the new one: the giant page goes from 848 to 506 ms and from 722 to 574, and the rest moves as much as
the noise. In two earlier rounds of that day, with the first seed, v0.1.8 had 0.984 and 0.985, and 0.992 overall.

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

Memory: the arena notes up to 2.5 GB in the monsters and 3.5 GB in the hostile files. It counts
resident memory, and macOS compresses part of it when it is short. The slowest monster is firmamento, about 7 s;
gigapixel and cebolla take 4 to 7 and the others about 3 or less.

What these numbers do not say:

- Three quarters of interactivity compare with the judges on pages of the internet, and here the judges were timed on this
  same MacBook. The Linux numbers below compare with the arena's published times. The other quarter uses fixed times.
- An M4 is faster than the arena's M1 Pro: these times cannot be put next to the published ones.
- Its owner was using the computer.

## Linux

### v0.3.4 on Linux

Seen on 2 January 2027 on a shared Linux server, with c7b1479, the engine of the version but for its number. **It is not a score**, which is [above](#v034), and no time of it is to be compared with the others here: the server was busy.

- **Conformance**: 489 of 489 with seeds 222333, 905061207 and 148513242, with the arena at 0489c056.
- **Hostile files**: two writings of those of seed 512907364, 606 files in all, with one thread and with three. None stops the engine by a fault.
- **Hard pages**: all of them with two seeds, in the writings that each has: 106 files and 130 pages. None is blank, partial or late, and all were looked at. 118 have the same pixels as in v0.3.3, and in the other 12 (gigapixel, helipuerto and pergamino) the mean changes by 0.002 levels of 255 at most, and the worst of their pixels by 13.
- **With the address and the thread sanitizers**: the same hostile files, the pages of conformance with one seed, the faults of earlier versions and the 308 odd pages. Neither finds a fault. The one of threads did not get to the end of 19 of the hostile files, which were stopped when they took 3.7 GB with it.
- The everyday pages, the real documents, text and interactivity were not scored on Linux.

### v0.3.1 on Linux

Seen on 31 December 2026 on a shared Linux server, against v0.3.0 on the same one, with the arena at 3fb6027f. **Neither engine tried is that of the version.** 13e4b8b and
331a750 have its first changes, six and eight, and some forty more have come since. They are not measured here.

| Check | v0.3.0 | 13e4b8b | 331a750 |
|---|---|---|---|
| Conformance, seed 512907364 | 237 / 239 | 238 / 239 | 238 / 239 |
| Text, seeds 512907364 and 980886247 | 174 / 177 in both | 177 / 177 in both | not run |
| Everyday pages, seed 512907364 | 407 / 408 | 407 / 408 | not run |
| Hard pages, seeds 344430630 and 525608750, all their writings: 106 files | | the same pixels | fractal, infinito and babel: the same pixels, but for babel enlarged |
| Hostile files, seed 512907364, and mutations | all end | all end: 277 and 150 | not run |

- `tinta_diminuta` is right now, and so are pages 105, 124 and 172 of text. `type3_modo` still fails, and page 401 of the everyday ones, with the same pixels as before.
- babel enlarged is nearer to its answer with seed 344430630, from 0.418 to 0.330 levels of 255, in less than half of the processor time. With the other seed it does not change.
- **These are not a score.** The hard pages had 400 s each and not 90, because the server is slow and busy, and interactivity and the real PDFs were not measured.

### Before v0.1.0

Of an engine from before v0.1.0: the table is from f9521a8, 26 December 2026, which does not say the exact commit that
was measured. Measured with the arena's own scripts on a shared Linux x86-64 server (8 threads, container capped at 12
GB). The first seed is the published one; the other two were drawn at random and never used while developing the engine,
except to find the errors that were then fixed.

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

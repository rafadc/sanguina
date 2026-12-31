# Results

[PDF Arena](https://pdf-arena.com) is a set of tests that compares PDF readers: whether they draw the right thing, how
long they take, and what they do with broken or hostile files. These are the results of sanguina, measured here with its
scripts, not by the arena. How to repeat them is in [measuring.md](measuring.md).

## macOS

Measured with the arena's own scripts, unchanged, on a MacBook with an Apple M4 (4 fast cores and 6 efficient ones) and
16 GB, macOS 27.2.1, on mains power and in use by its owner. The arena measures on an M1 Pro with 32 GB. No process
could take more than 8 GB of real memory, watched from outside. All four judges ran here: MuPDF 1.28.7, PDFium 8206,
Poppler 26.12.0 and PDFKit.

### v0.3.0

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

**This is not the score by the rules of now.** Later that day the arena added an axis for text and changed its formula. This version is not measured with them.

**Nor do these compare with those below.** At 87e449d1 the arena had already changed how it scores: it has no fidelity apart, counts how near each hard page is inside performance, draws PDFs of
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

---
type: Decision record
title: Ideas left out
description: What was tried or thought of and is not in main, with the reason and the number.
---

# Ideas left out

Before trying one of these again, see whether its reason is still true.

| Idea | Why not | Where |
|---|---|---|
| Blending in CMYK | The pages that use it take two to three times as long (0.02 → 0.04 s, 0.17 → 0.54 s). The score falls (below). Most of the pages looked at go away from PDFium and Poppler, which never do it | [PR 15](https://github.com/rafadc/sanguina/pull/15), closed. The branch `rafadc/engine-cmyk` stays |
| Overprint | The score falls a little more. No reader of the four shows it on a screen by default | PR 15, a commit of its own |
| All or nothing for every shape on the finer grid | The same fidelity, and pages of the internet up to 1 level further from the same page drawn eight times larger. It is done only where sides are shared | [results.md](../results.md), [PR 7](https://github.com/rafadc/sanguina/pull/7) |
| A list of names of fonts that need their glyph programs | Nobody knew where it came from, and it recognises names. Now they are known by what they do, with the same pages | 97800e9 |
| Courier New of the system | Paler than in any other reader | 4ba27a5 |
| Drawing the cells of a pattern one by one | The joints between them are seen. They come from one finer picture | 1fd1e7d |
| firmamento with numbers of 32 bits | Its sines need 64 bits. What it had left was in rounds that nobody needs, not in the size of its numbers | [PR 14](https://github.com/rafadc/sanguina/pull/14), [monsters](monsters.md) |
| Paeth in one vector for a pixel, in rows alone | By itself 3.1 ns a pixel on x86-64, where `nearest` takes 3.5 and the old way 18. By the model of an M1 (llvm-mca) 21 cycles, and 19 for `nearest`. Not worth a second way | [monsters](monsters.md) |
| Without the checks of the bounds in `paeth_three` | The compiler then puts two of the three colours in vectors and moves them back and forth. Seen in its code, not timed | the same |
| Rounding a pixel of a deep layer (`round_to`) in vectors | `Band.join` has the same 34% of the samples of fractal | the same |
| The giant page in 210 ms | Drawing it as it is read leaves 510 ms. Inflating and the first reading alone are 240, and they come before | [monsters](monsters.md) |
| Larger blocks to inflate it, or more of them at once | No gain that can be told from the noise. On the M4 batches of 40, 48 or 64 strands, or strands of 128 KB, are worse than 32 | the same |
| Reading the numbers of the giant page eight digits at a time, or with masks | Nothing, or slower: 484 ms of thread in `Gen.quick`, and 500 to 668 with each of three ways. It already runs at 4.8 instructions for each cycle | the same |
| The main thread making pieces while it has nothing to join, with smaller pieces where only it can go on | 443 ms against 436. The threads wait less, but the scan costs 7 ms more. With 128 or 256 pieces waiting, the same | the same |
| Keeping the runs of specks by bands, and not a whole page for each thread | The same time. **It takes 19% less memory at the peak** (1630 → 1314 MB), so it is worth another look if memory matters | the same |
| More samples for each pixel of a pattern (36 instead of 16) | babel goes from 0.64 to 0.60 levels off, and takes about twice as long. With cells 8 times larger than the page and 16 samples it is worse (0.77), and enlarged it does not end in 80 s. What is under the pixel is now added up instead, and it is 0.40 | [PR 35](https://github.com/rafadc/sanguina/pull/35) |
| Looking only at a page drawn 8 times larger by this engine to judge a change in the rounding | It has the same rounding inside: each engine comes out better against its own. Judge it with sums in numbers with decimals | the same |
| Rounding each row of the finer grid from another place, to stop the drift of faint layers in bytes | Only crowded bands had it, and there was a line between them and the next (231 and 225 where 230.6 is right). Some stacks were worse: 100 layers of 0.01, black and white by turns, from 1.4 to 5.4 levels off. Now they are added up in 16 bits | the same |
| Blending pictures seen through a matrix on the finer grid | Three over a whole page took 14 times longer, and chosen band by band it left a line inside a picture | the same |
| Unpacking with many threads a content in ASCII85 over Flate | No gain that can be told from the noise on a busy server (4.6 s against 4.4 and 4.8). With the content in ten streams, 3 s more of processor and 300 MB more | `rafadc/forms-021` |
| One limit of finer grid (`FINE_WORK`) for all the parts of a page, adding up what the earlier ones painted | A form of 4.6 million shapes took the same, 206 s of processor time against 103 in 0.2.1: its first four million fit in the limit by themselves, and nobody knows yet that more come | `rafadc/forms-021` |
| 64 samples for each pixel of a pattern | babel goes from 0.643 to 0.613 levels off in four times the time, and enlarged from 0.452 to 0.508. With cells twice as large as well it does not end in 80 s | [monsters](monsters.md) |
| A picture for every isolated group from its first copy | infinito goes from 0.356 to 0.318, in 2.5 times the processor time | the same |
| Closer points in the pictures of large copies | infinito goes from 0.340 to 0.28, but copies of small text go from 0.91 to 1.54, in up to twice the time | the same |
| Pictures of groups with 8 points across each pixel, of up to 4096 | infinito is nearer to the exact page (0.47 to 0.34, 0.28 to 0.23, 0.43 to 0.32) and farther from the arena's answer (0.34 to 0.52, 0.24 to 0.31, 0.33 to 0.50), which then mixed textures of its own and was 0.31 to 0.58 from the exact page. One picture of 4096 uses up `GROUP_ROOM`, so the others were of 512 (`MODEST`) | [monsters](monsters.md) |
| Counting once the ink of a stroke that folds back over itself: its exact areas, in the pixels that a side goes through, times the points covered for each turn counted there | A flower of 300 curves that fold, stroked at 128 pixels, goes from 0.44 levels to 0.06, a page of 960 zigzags from 2.89 to 1.56, and infinito from 0.342, 0.238, 0.333 to 0.313, 0.219, 0.306 with one seed and from 0.240, 0.299, 0.265 to 0.240, 0.279, 0.249 with another: some 0.00003 of the score. With 64 × 16 points for each pixel the zigzags took 5 to 9 times the processor time, and with 16 × 4, only for strokes with one sharp bend in 16, twice (0.36 → 0.79 s), 4000 random curves 3.8 → 6.6 s. The share of sharp bends does not tell a map (0.23) from the flowers (0.15 to 0.40). The code is in 3377546 (`Dense.thin_out`) | [PR 49](https://github.com/rafadc/sanguina/pull/49) |
| Painting such strokes only from points | As near on average, but leaves noise in lines almost flat | the same |
| Two lines at least for each curve, however short | Letters of radius 1 go from 1.05 to 0.05 levels, from radius 2 on nothing changes, and small text has more sides. Its time was not measured | [edges](edges.md) |
| Pictures for all large copies | Nearer only where they lie exactly one over another (0.9 and not 7.5). Apart they are 0.03 to 1.6 levels further, in 2 to 3 times the time | the same |
| Blending single points of a group, as the arena does, and not what each pixel has in it | In a model, 2.69 levels in fractal with 4 points across each pixel and 1.38 with 8, where the squares give 0.51 with 4: it is noise. infinito is worse than before | the same |
| Small pictures of groups from 1024 pixels, and not from 512 | Pages in Difference go up to 7% farther | the same |
| Reading between sixteen points on the page too, and not only inside pictures | Hairs and small text go up to 6% farther | the same |
| A page with copies on a grid 2 times finer, and not 4, now that each point knows what it has | The same in fractal, in two thirds of the time, but copies with crisp edges go from 0.52 to 0.72 levels | the same |
| Asking a shading at 16 points of each pixel in the pictures of groups | 0.02 levels in fractal and 0.01 in infinito | the same |
| Twice as many rows of points for piled hairs, as before, with the closer points | ovillo 0.273 and not 0.339, in 1.5 times the time | the same |
| Curves with four times less straying everywhere, and not only in clips inside others | 0.002 levels in fractal, 0.007 in infinito. It doubles the sides of all the curves | the same |
| Points of a turned cell nearer to the middle of the pixel, to undo the blur of reading between pixels | babel 0.643 → 0.640 and 0.629 → 0.632: nothing | the same |
| 12 times finer also for the cells of up to 100 × 100 pixels (`SMALL_CELL` 10000) | babel enlarged stays as it was to the last figure: its cells are larger still, and finer ones of that size would cost several times its 16 to 47 s of processor | the same |
| Large turned cells painted one by one also when they have no patterns inside | A page of plain shapes in cells of 600 pixels goes from 0.218 levels to 0.377 from its exact answer: a picture 4 times finer weighs shapes that overlap in a pixel better | [monsters](monsters.md) |
| A picture twice as fine as the page below the large cells that are painted one by one | babel enlarged stays at 0.368, in 56 s of processor and not 35, and with 157 MB and not 80 | the same |
| The picture below the cells of a million pixels or more too, which are painted one by one without it | Their joints no longer show the page (0.383 → 0.300 levels in cells of 1050 pixels), but light cells take 0.89 s of processor and not 0.14, and 2.12 and not 0.20 in cells of 1650 | the same |
| Adding up large cells in the pixels where they meet, each a group cut by its sides, with no picture below | A background that ends with its cell is cut twice, by its own side and by that of the cell, and the page is seen | the same |
| One line for abismo, from the stream to the pieces, without ever holding its 562 MB | Not built. Pieces that were brought to the cache just before were read and made in the same time as the others (three runs, 3 threads, x86-64), and touching the 562 MB for the first time is about 1% of the thread time. At best some 0.43 s where it takes 0.445 | [monsters](monsters.md) |
| Going over each speck once, on the grid of sixteenths, and taking its whole pixels from there | Not faster, with vectors or without, and it changed 822 of 3 million values | the same |
| Adding up the bar of a tiny text as a rectangle, and not by its four sides | Nothing in making a page of labels (5335 without it and 5638 with it, five turns), with the same drawing | [monsters](monsters.md) |
| Entries of a letter and the copy after it together, in the strands of a long stream (`marked`) | The same time as without them, 0.66 ns a byte with both on x86-64, for a table more in each block. Not measured on the M4 | [monsters](monsters.md) |
| Reading the numbers of a content eight digits at once | On x86-64 nothing that can be told from the noise, and 3% more in long paths: a loop over some ten digits is already quick. Not measured on the M4 | `rafadc/giant-numbers` |
| Copying at once the groups of 32 bytes without marks when a batch is written (`translate`) | Not built. 46% of what a strand leaves are marks, and only 6% of the groups have none | [monsters](monsters.md) |
| Going between the centres of the samples in turned pictures enlarged less than 3 times | The hard pages gain 0.004 levels on average. But a turned QR code enlarged 2 times goes from 13 to 31 levels from its squares, one enlarged 1.5 times is read at 1 of 12 angles where it was at 4, scans in greys get a little worse, and a photograph as large as the page takes 1.5 times longer. What is done instead, in [pictures](pictures.md), gains 0.001 | `Image.warp_row` |
| More points in pictures that are very skewed | Not tried. Skewed some 48 degrees at their own size, 2 of 30 are about 10% farther inside than before, because `step`, that decides whether more points are read, is measured along the row and from row to row. Looking also at `hypot(m.a, m.c)` and `hypot(m.b, m.d)` might mend it | `Scene.paint_row` |
| Asking macOS for its interactive priority in all the threads | Tried from outside, on the M4: the giant page takes 443 (440-460) → 429 (427-434) ms after 4 s of rest, 24 runs, and the same without a rest (431 → 429). Blood has no call for it, and it was not tried on the arena's machine | [monsters](monsters.md) |
| Showing the letters of a Type 3 font with `3 Tr`, as the arena's `type3_modo` asks | Both editions of the standard hide them, in 9.3.6. ISO 32000-1:2008 says that 3 is the only mode with any effect on them, and ISO 32000-2 that with 3 or 7 they are not rendered, as MuPDF quotes it in `pdf-op-run.c`. MuPDF 1.28, PDFium and Poppler 25.03 hide them with 3. It would win that test and lose `issue5421` and `type3_advance` of pdf.js, and no rule tells them apart: in the three a letter with `d1` that is a filled rectangle is shown with `3 Tr` on a plain page. The arena says in LECTORES.md that the fault is of its test ([its issue 186](https://github.com/devruso-php-caca/pdf-arena/issues/186)) | [PR 76](https://github.com/rafadc/sanguina/pull/76) |
| Hiding them with `7 Tr` too, as the same clause says | MuPDF does, and PDFium and Poppler paint them. Not looked for in real documents | the same |
| Obeying a CropBox that does not meet the MediaBox | The four readers looked at do four different things. The MediaBox is shown | [PR 18](https://github.com/rafadc/sanguina/pull/18) |
| Lines thinner than a pixel drawn as a whole pixel, as Poppler does | About 10 of 336 public documents look paler than there. The engine aims for the exact ink | the study of real documents, December 2026 |
| Saying partial when a Flate, JPEG, CCITT or JBIG2 picture ends early | Of 1,517 files only 2 have Flate or JPEG pictures that lose rows, and both pages say it already. 2 more end a few bytes early and lose nothing: they would be false notices. Damaged CCITT and JBIG2 pictures were not looked for | the same |
| Keeping the small inline pictures that a page repeats | Not built. One page has 78,916 of 16 × 16 in CCITT, many of them the same, in 17 MB of content, and takes some 4 s of processor. It needs a key made from the bytes of each one, and a limit: larger than it looks for one document | the same |
| Sooner JBIG2 pictures, and pages of thousands of shadings and pictures one over another | Not tried. One page with 14 JBIG2 pictures takes 4 s, 3.6 of them there; another, with 21,160 passes of blending and 2,640 shadings, 4.4 s. One document each | the same |
| Guessing what a content damaged in its middle meant to draw | One document, with wild lines after the damage. The page says that it is partial | the same |
| Keeping what is unpacked of a large Flate picture that is drawn many times | Estimated from the profile, not built: at most 25 to 28% less for pages 361 and 385 of the arena and for a real page whose emoji is one picture of 2556 x 2406 drawn 73 times. It costs 25 to 31 MB more at the peak for one picture, twice the limit of the photographs that are kept | [pictures](pictures.md) |
| Keeping such a picture as it was made smaller, for the uses of the same size and the same fraction of a pixel | They do not coincide. In that real page, of 73 uses 73 are different at 512, 1000 and 2000 pixels, 65 at 504 and 54 at 720; only at 792 (25), 1056 and 1584 (19) would it pay. By the fraction across alone there are 19 at any size, so its rows made narrower could be kept for 54 of the 73 uses with the same sums. Not tried | the same |
| Weighing the colours of a picture by their opacity when it is made smaller, so that what lies under clear samples does not count | More exact, and away from MuPDF, PDFium and Poppler, which make colours and mask smaller apart as we do: a noise of opaque red and clear black gives them a red of 191 to 193, and weighed it is 255. Of 44 real pages whose masked pictures move by a level or more, MuPDF is nearer to what is drawn now in 37, PDFium in 33 and Poppler in 32. Never written, only measured | [PR 77](https://github.com/rafadc/sanguina/pull/77), `22060_A1_01_Plans` |
| Joining each letter's own covering with the next as a union, for glyphs with parts drawn both ways or that cross themselves, which still make a hole where they lie on the next letter | Not built. Of 46,525 glyphs in the fonts of 824 real files, 1 has it, a `©`, and it has to touch the next letter besides. Of 27,148 of the DejaVu fonts, 34, all of them letters whose accent turns the other way. Each string with letters that touch would be painted in several goes | the study of text, December 2026 |
| Letting the strings of a text object take each other's place (`Gen.knock_text`) also when there are letters of a Type 3 font, letters that are filled and stroked, a cell of a pattern painted by itself, a soft mask that begins or something that is not text among them, or when the list was painted and forgotten half way | Not built: they mix, as before. The group is only made at the end of the object, if everything in it is a string or a letter that is one op. A letter with its fill and its line is a group, and a group takes the place of others in whole pixels: tried, it left a nearly white line (254, and 127 to 130 without it) where one letter ended on the one before. A soft mask set before `BT` is taken as coverage: under one of a half, blue written twice at half over yellow leaves 159 of the yellow, where 191 is right and 143 is what mixing gives. Real files with one of these were not looked for. PDF Arena says that MuPDF, PDFium and almost all the others mix all the strings; 9.3.8 of the standard says that they do not | [COVERAGE.md](../../COVERAGE.md), clause 9 |

PR 15 was measured after its text was written, on the M4 with the seed 525608750. These numbers are not in `results.jsonl`:

| | Overall | Interactivity | Fidelity |
|---|---|---|---|
| Without it | 0.991 | 0.983 | 0.974 |
| Blending in CMYK | 0.989 | 0.971 | 0.974 |
| Overprint too | 0.988 | 0.967 | 0.974 |

One page of the internet is no longer accepted, and 132 pages change, not the few that the pull request says from its
smaller sample. The fall comes from interactivity.

What the standard has and the engine does not do is in [COVERAGE.md](../../COVERAGE.md), and what the reader does not do in
[reader.md](../reader.md#what-it-does-not-do).

A closed pull request is not always an idea left out: 10, 12, 21, 24 and 25 are closed, but their commits are in main.

**Change this card when** something is tried and left out: write the reason and the number the same day. If it comes in later,
take it out of here.

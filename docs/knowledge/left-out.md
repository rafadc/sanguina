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
| firmamento with numbers of 32 bits | Its sines need 64 bits, and at most 1.4 times is left | [PR 14](https://github.com/rafadc/sanguina/pull/14) |
| The giant page in 210 ms | Drawing it as it is read leaves 510 ms. Inflating and the first reading alone are 240, and they come before | [monsters](monsters.md) |
| Larger blocks to inflate it, or more of them at once | No gain that can be told from the noise | the same |
| More samples for each pixel of a pattern (36 instead of 16) | babel goes from 0.64 to 0.60 levels off, and takes about twice as long. With cells 8 times larger than the page and 16 samples it is worse (0.77), and enlarged it does not end in 80 s | [PR 35](https://github.com/rafadc/sanguina/pull/35) |
| Clips on a grid finer than 4 × 4 | It is where half of the error of cebolla comes from (0.20 of 0.39: the arena's own sum with 4 × 4 samples is that far from its answer). Four times the work on the page that already takes longest | the same |
| Being as near to the arena's answer of fractal and infinito as the best | That answer blends means, and moves when it is computed with more detail: by 0.51 and 0.41 levels. Nearer to it than that is not nearer to the page | [monsters](monsters.md) |
| Looking only at a page drawn 8 times larger by this engine to judge a change in the rounding | It has the same rounding inside: each engine comes out better against its own. Judge it with sums in numbers with decimals | the same |
| Rounding each row of the finer grid from another place, to stop the drift of faint layers in bytes | Only crowded bands had it, and there was a line between them and the next (231 and 225 where 230.6 is right). Some stacks were worse: 100 layers of 0.01, black and white by turns, from 1.4 to 5.4 levels off. Now they are added up in 16 bits | the same |
| Blending pictures seen through a matrix on the finer grid | Three over a whole page took 14 times longer, and chosen band by band it left a line inside a picture | the same |
| The same only for the copies of a group, chosen once for the page | infinito goes from 0.55 to 0.38 levels off, and fractal from 0.67 to 0.55 against a finer answer. A page full of blended copies takes 2.5 to 2.7 times longer | the same |
| Copies from a picture only up to 90 pixels, and not 160 | A page of blended copies of 130 pixels takes 8 times longer | the same |
| Unpacking with many threads a content in ASCII85 over Flate | No gain that can be told from the noise on a busy server (4.6 s against 4.4 and 4.8). With the content in ten streams, 3 s more of processor and 300 MB more | `rafadc/forms-021` |
| One limit of finer grid (`FINE_WORK`) for all the parts of a page, adding up what the earlier ones painted | A form of 4.6 million shapes took the same, 206 s of processor time against 103 in 0.2.1: its first four million fit in the limit by themselves, and nobody knows yet that more come | `rafadc/forms-021` |
| Obeying a CropBox that does not meet the MediaBox | The four readers looked at do four different things. The MediaBox is shown | [PR 18](https://github.com/rafadc/sanguina/pull/18) |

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

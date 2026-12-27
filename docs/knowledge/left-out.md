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
| The giant page in 210 ms | Drawing it as it is read leaves 515 ms. Inflating and the first reading alone are 240, and they come before | [monsters](monsters.md) |
| Larger blocks to inflate it, or more of them at once | No gain that can be told from the noise | the same |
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

---
type: Decision record
title: Ideas left out
description: What was tried or thought of and is not in main, with the reason and the number.
---

# Ideas left out

Before trying one of these again, see whether its reason is still true.

| Idea | Why not | Where |
|---|---|---|
| Blending in CMYK | The pages that use it take two to three times as long (0.02 → 0.04 s, 0.17 → 0.54 s). Of some 3,400 pages, seven change, and most go away from PDFium and Poppler, which never do it | [PR 15](https://github.com/rafadc/sanguina/pull/15), closed. The branch `rafadc/engine-cmyk` stays |
| Overprint | Three pages change. No reader of the four shows it on a screen by default | PR 15, a commit of its own |
| All or nothing for every shape on the finer grid | The same fidelity, and pages of the internet up to 1 level further from the same page drawn eight times larger. It is done only where sides are shared | [results.md](../results.md), [PR 7](https://github.com/rafadc/sanguina/pull/7) |
| A list of names of fonts that need their glyph programs | Nobody knew where it came from, and it recognises names. Now they are known by what they do, with the same pages | 97800e9 |
| Courier New of the system | Paler than in any other reader | 4ba27a5 |
| Drawing the cells of a pattern one by one | The joints between them are seen. They come from one finer picture | 1fd1e7d |
| firmamento with numbers of 32 bits | Its sines need 64 bits, and at most 1.4 times is left | [PR 14](https://github.com/rafadc/sanguina/pull/14) |
| Obeying a CropBox that does not meet the MediaBox | The four readers looked at do four different things. The MediaBox is shown | [PR 18](https://github.com/rafadc/sanguina/pull/18) |

About PR 15: **the score with it was never measured.** What the pull request says is that a score that compares with PDFium or
Poppler would lose a little. The time and the pages that change are measured.

What the standard has and the engine does not do is in [COVERAGE.md](../../COVERAGE.md), and what the reader does not do in
[reader.md](../reader.md#what-it-does-not-do).

A closed pull request is not always an idea left out: 10, 12, 21, 24 and 25 are closed, but their commits are in main.

**Change this card when** something is tried and left out: write the reason and the number the same day. If it comes in later,
take it out of here.

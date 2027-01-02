---
type: Measurement note
title: How PDF Arena scores
description: The sums of the score, and which parts still have margin.
---

# How PDF Arena scores

From the arena's own scripts at 3377830: `docs/visor.js`, `medir/interactividad.py`, `medir/arena.py`; the sums are the same at f390635b. `overall` in
[round.py](../../test/arena/round.py) does the same sums. Never look at the source of the readers that compete, only at their
results.

    overall = mean(performance, stability, conformance, fidelity, interactivity) × mean(real pages, everyday pages)

- Real and everyday pages **multiply**. A fault that is seen in one page of each hundred costs about 0.005, as much as all the
  fidelity that is left.
- Performance and stability are only "drawn in time and accepted". Being faster gives nothing there.
- Since 26 December 2026 each hard page is also given in three other writings of the same drawing (`medir/versiones.py`): other operators and
  names, many streams, ASCII85, or all of it in a Form or a group. If one of them is not drawn in 90 s, or is more than 8 levels away from
  the first (16 in babel), the page counts for nothing. Interactivity still times abismo as it was.
- Fidelity: each page with a computed answer is worth 1 - difference / 16, in levels of 255, and zero if it was not drawn
  well.
- Interactivity is ¾ pages of the internet (turn, open, enlarge) and ¼ fixed tests (scroll, jump, zoom, giant page).

**Since 87e449d1 (30 December 2026) it is otherwise**, and what follows is of before: there is no fidelity apart, and each hard page is worth in performance 1 less a sixteenth
of its distance. The real pages are those of pdf.js and 600 PDFs that are drawn by lot with the seed, looked at closely. The hostile files are 277.

**Since that evening (112527f3) the sums are others too**, and at 5c64ab2d, of 31 December, they are still these. Text is an axis of its own, of 177 pages:

    overall = mean(performance, interactivity, stability, conformance) × everyday pages × text × real PDFs

So a page of text costs about 0.0055, one of the everyday ones 0.0024, and one of conformance 0.0007, since there are 353 (0.001 with 239). `overall` in `round.py` does these sums since 1 January 2027, and those of before for the lines of before.

**Since 1e17ac8c, of 1 January 2027**, there are 489 tests of conformance, 0.0005 each, and 318 hostile files. The sums did not change: with what the arena published of 0.3.3 at 0489c056
(483 of 489, all the basic ones right), `round.py` gives its 0.9945 to the last figure. In the other writings, infinito may now be only 4 levels away from the first, and not 8. A hole of the
everyday pages 266 and 314 had a seam that depended on the seed: its cells now overlap. Page 1 of the surprise PDF 0562840, with the ink `All`, no longer counts.

## The notes for time

- **Internet** (arena at 0489c056): 1 up to 16 ms to turn a page, 100 to open and 50 to enlarge to 4000 pixels. Zero at 20 times that,
  and by logarithm in between. **Half of the note is the mean of the worst tenth**, so a slow page counts far more than many
  that are fast already.
- **Fixed tests:** from 1 to 0, by logarithm. Scroll 2 to 50 ms, jump 10 to 300, zoom 15 to 500, giant page 300 to 15000.
- Each time is the median of three.

## Where the margin is

What each part takes from the overall score, in thousandths. The first column is what the arena published of 0.1.9 (cbeed07, M1 Pro, 27 and 28
December 2026), with its own sums. The second is an **estimate** for 0.2.1: those same pages, with what changed from 0.1.9 to 0.2.1 here.
The third is the estimate of `round.py` for 5e55e98, with another seed, so it is not compared line by line.

| Part | 0.1.9, published | 0.2.1, estimate | 5e55e98, estimate |
|---|---|---|---|
| Overall | 0.9878 | 0.992 | 0.9941 |
| Fidelity | 5.8 | 5.1 | 2.7 |
| Hostile files | 3.0 | 0 | 0 |
| Giant page | 2.6 | 2.7 | 2.6 |
| Real pages | 0.5 | 0.15 | 0.15 |
| Enlarging | 0.14 | 0.09 | 0.03 |
| Turning pages | 0.12 | 0.12 | 0.06 |
| Opening, scroll, jump, zoom | 0 | under 0.01 | 0.36, which was noise |
| Monsters in time, conformance, everyday pages | 0 | 0 | 0 |

A level of 255 in one of the 14 pages with a computed answer is 0.9 thousandths. 10% less time in the giant page is 0.34. The slowest hard
page took 16 s of the 90 it has, so none of them takes anything for its time, but abismo as the giant page.

## The arena's machine against ours

`SLOWER` in [slowest.py](../../test/arena/slowest.py) has what its M1 Pro takes for each time of our M4, for the estimates of `slowest.py` and
`round.py`. It comes from the published times of 0.1.9 and the median of our four runs of 0.1.9 in `results.jsonl` (f781af3); turning, opening
and enlarging are geometric means of all their pages in both.

| Kind | M1 Pro, ms | M4, ms, four runs | Factor | From run to run | How sure |
|---|---|---|---|---|---|
| Turning | 1.77 | 1.68 to 2.02 | 1.0 | 0.88 to 1.06 | little: the runs differ by 20% |
| Opening | 3.74 | 2.67 to 2.73, and one of 3.61 | 1.38 | 1.37 to 1.40, and 1.04 | fairly, without the noisy run |
| Enlarging | 6.36 | 4.92 to 5.31 | 1.27 | 1.20 to 1.29 | fairly |
| Scroll | 1.46 | 0.85 to 1.17 | 1.35 | 1.25 to 1.72 | little, and it does not matter: far under its limit |
| Jump | 1.65 | 1.23 to 1.31 | 1.31 | 1.26 to 1.34 | fairly |
| Zoom | 4.19 | 2.98 to 3.59 | 1.31 | 1.17 to 1.41 | little, and it does not matter |
| Giant page | 681.5 | 568 to 606 | 1.19 | 1.12 to 1.20 | fairly |
| Hard pages, each | 0.04 to 16 s | 0.05 to 14 s | 1.22, the median | 0.77 to 1.45 from page to page | only as an order of size |

- There is **one** published run, so nothing says how much that side moves. The seed is another too, which changes the hard pages and the giant one.
- A factor is a mean: one page may be far from it, and half of a note is the worst tenth. We store only means of our pages, so it
  cannot be looked at page by page. With the published times a page is known, and that is better than any factor.
- Before, it was 1.45 for everything. That made turning and enlarging take 0.7 and 0.5 thousandths, five times too much, and the giant page 3.3
  and not 2.7. The lines of `results.jsonl` without `slower` in `strict` are from then, and the tables say so.

- Making fast pages faster gives nothing. Neither do the monsters, but for abismo ([monsters](monsters.md)).
- The clock is noisy: interactivity moved from 0.951 to 0.960 with the same program on the same day (results.jsonl, seed
  525608750, 4a19d53 and fc1cf65). Do not believe a smaller gain without the check that
  [measuring.md](../measuring.md#measure-a-round) explains.
- A better score is not always a better drawing: results.md has a case that was refused for that.

**Change this card when** the arena changes its sums or its lists, or after a whole round.

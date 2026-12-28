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

## The notes for time

- **Internet:** 1 up to 8 ms, or up to half the time of the fastest mature reader if that is longer. Zero at 20 times that,
  and by logarithm in between. **Half of the note is the mean of the worst tenth**, so a slow page counts far more than many
  that are fast already.
- **Fixed tests:** from 1 to 0, by logarithm. Scroll 2 to 50 ms, jump 10 to 300, zoom 15 to 500, giant page 300 to 15000.
- Each time is the median of three.

## Where the margin is

With v0.2.1 and seed 525608750, notes for the arena's M1 Pro, as `round.py` estimates them:

| Part | Note | What the overall score gains if it were 1 |
|---|---|---|
| Fidelity | 0.978 | 0.004 |
| Giant page | 0.739 | 0.003 |
| Turning pages | 0.987 | 0.0007 |
| Enlarging | 0.990 | 0.0005 |
| Opening, scroll, jump, zoom | 1.0 | nothing |
| Everything else | 1, but for one real page | under 0.001 |

The last column is computed from the sums above: a fifth for each part, a quarter of it for each of the internet tests and a
sixteenth for each fixed one. The estimate of the overall score is 0.991; measured on the M4 it is 0.993
([results.md](../results.md)).

- Making fast pages faster gives nothing. Neither do the monsters, but for abismo ([monsters](monsters.md)).
- The clock is noisy: interactivity moved from 0.951 to 0.960 with the same program on the same day (results.jsonl, seed
  525608750, 4a19d53 and fc1cf65). Do not believe a smaller gain without the check that
  [measuring.md](../measuring.md#measure-a-round) explains.
- A better score is not always a better drawing: results.md has a case that was refused for that.

**Change this card when** the arena changes its sums or its lists, or after a whole round.

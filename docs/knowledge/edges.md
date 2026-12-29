---
type: Engine note
title: Curves and strokes
description: How a curve is cut into lines and a stroke into sides so that they cover what they should, and what counts ink twice.
---

# Curves and strokes

Coverage is a sum of areas with a sign (`Acc`, `raster.blood`): exact for the sides that it is given, so what is wrong comes from the
sides (`path.blood`), or from ink that is there twice. Both are seen in any page with letters or round shapes.

- **The points of a curve are not on the curve.** Lines between points of it leave a sliver out on each, always at the same side: every
  round shape came out small, and every hole large. `curve_point` moves the inner points out so that the area is that of the curve.
  The same number of sides is 2 to 4 times nearer.
- **In a stroke they are moved out half as much.** The pieces that cover what a curve does are longer than it by what they were shorter before, and the ink of a line goes with its length. Moved out whole,
  the thin lines of fractal came out too dark, and it went from 0.166 to 0.174 levels with one seed and from 0.190 to 0.204 with another; with a half it is 0.166 and 0.194. `Stroker.arc` moves its points out whole: round ends and joins are areas.
- **The inner sides of a bend meet where they cross** (`Stroker.join`), and not at the vertex. Through the vertex, what the two bars share counts
  twice: in a ring that is π h² too much, h being half the width. If a segment is too short for its width (`reach`), they go through the
  vertex as before.
- **A stroke that folds back over itself still counts the fold twice**, wherever the pixel is not full, unless `piled` sends it to `Dense`. It can be corrected, and it
  takes too long: see [ideas left out](left-out.md).

## Figures

Mean distance per pixel of the edge, in levels of 255, from the exact areas:

| Made page | Before | Now |
|---|---|---|
| Discs of radius 1.5, 3, 6, 12, 30 and 90 | 1.11, 0.50, 1.10, 1.17, 0.86, 0.42 | 0.31, 0.16, 0.33, 0.41, 0.33, 0.18 |
| Ellipses | 0.75 | 0.24 |
| Waves, wide and small | 0.43, 0.50 | 0.13, 0.19 |
| Rings 0.3, 1 and 3 wide | 0.50, 1.29, 2.74 | 0.27, 0.58, 0.78 |
| Letters of rounds of radius 2, 3, 4 and 6 | 0.75, 1.62, 1.17, 1.63 | 0.17, 0.62, 0.51, 0.76 |

Of the 28 pages of the sample that change most and can be judged so, 25 are nearer to themselves drawn 8 times larger and 3 farther, by up to 0.002. The processor time of real pages stays the same.

To judge a page without an exact answer, draw it 8 times larger and take the mean of each 8 × 8 (not for patterns: see [monsters](monsters.md)).

**Change this card when** `curve_point` or `Stroker` changes.

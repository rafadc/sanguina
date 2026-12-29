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
  the thin lines of fractal came out too dark, and it went from 0.166 to 0.172 levels; with a half it is 0.163. `Stroker.arc` moves its points out whole: round ends and joins are areas.
- **The inner sides of a bend meet where they cross** (`Stroker.join`), and not at the vertex. Through the vertex, what the two bars share counts
  twice: in a ring that is π h² too much, h being half the width. If a segment is too short for its width (`reach`), they go through the
  vertex as before. A stroke with one such bend in 16 or more is marked (`Bounds.folds`): with fewer, what is gained is less than what looking for it costs.
- **A marked stroke lies over itself**, and its areas add the ink of the fold twice wherever the pixel is not full. `Dense.thin_out` keeps the exact areas and multiplies them, in the pixels
  that a side goes through, by the points covered over the turns counted at the same points. Where nothing is folded that is 1, whatever the points are: a thin line
  keeps its exact ink. Painting such strokes only from the points is as good on average, but leaves noise in lines almost flat.
  It costs: a page of 960 zigzags takes twice the processor time. With more points and every fold it was twice as near (3.23 to 1.56 levels); with these it has not been measured. By the number of such bends it cannot be told from the
  flowers of infinito (0.23 of them, and 0.15 to 0.40).
- Not covered: two different parts of one stroke that cross far from any sharp turn, unless `piled` sends it to `Dense`; the parts that
  `pieces.blood` joins; and fills that lie over themselves.

## Figures

Measured before the rebase on f07821e, the last with the rule of one bend in 16 and the others with more points for the folds.

Mean distance per pixel of the edge, in levels of 255, from the exact areas:

| Made page | Before | Now |
|---|---|---|
| Discs of radius 1.5, 3, 6, 12, 30 and 90 | 1.11, 0.50, 1.10, 1.17, 0.86, 0.42 | 0.31, 0.16, 0.33, 0.41, 0.33, 0.18 |
| Ellipses | 0.75 | 0.24 |
| Waves, wide and small | 0.43, 0.50 | 0.13, 0.19 |
| Rings 0.3, 1 and 3 wide | 0.50, 1.29, 2.74 | 0.27, 0.58, 0.78 |
| Letters of rounds of radius 2, 3, 4 and 6 | 0.75, 1.62, 1.17, 1.63 | 0.17, 0.62, 0.51, 0.76 |

A made flower of 300 curves that fold back, stroked: its ink is 3.89 at any size, and at 128 and 512 pixels it came out 0.37 too dark; now 0.04 and 0.02.

To judge a page without an exact answer, draw it 8 times larger and take the mean of each 8 × 8 (not for patterns: see [monsters](monsters.md)).

**Change this card when** `curve_point`, `Stroker` or `Dense` changes.
